#!/usr/bin/env python3
"""
make_floorplan_xlsx.py - turn a placed DEF into an interactive Excel floorplan.

    python make_floorplan_xlsx.py design.def --lef cells/*.lef [options]

Writes
    <out>.xlsx            Block_List, Floorplan_Map, Summary (+ hidden _Index).
                          The no-macro highlighting (dropdown + conditional
                          formatting) works in this file as it is.
    <out>_vba/            VBA source for the click-to-highlight macros and the
                          "Reset Colors" button. Import it into Excel and save
                          the workbook as .xlsm (see README.txt in that folder),
                          or pass --inject-vba on Windows with Excel installed
                          to get the .xlsm in one step.

Why not write the .xlsm directly: openpyxl can keep the macros of an .xlsm it
loaded, but it cannot create a VBA project. Excel has to compile the code once.

DEF gives positions but not sizes, so pass the LEF files of every cell/macro
(standard-cell LEF, macro LEF, pad LEF; a tech LEF for the SITE is optional).

Options worth knowing
    --scale 10            microns per Excel cell (default 10)
    --expand I=child.def  draw instance I one level deeper using its own DEF
                          (repeatable, nests: --expand top_0/sub_0=sub.def)
    --magic-origin        DEF written by Magic: PLACED is the cell origin, not
                          the lower-left of its bounding box (use LEF ORIGIN)
    --group-level N       aggregate instances by the first N levels of their
                          hierarchical name (auto when there are > --max-blocks)
    --colors rules.json   your own block-type rules (see DEFAULT_RULES)
    --core X0 Y0 X1 Y1    core area in um when the DEF has no ROWs
"""

from __future__ import annotations

import argparse
import colorsys
import glob
import json
import math
import os
import re
import sys
from dataclasses import dataclass, field

try:
    from openpyxl import Workbook
    from openpyxl.chart import PieChart, Reference
    from openpyxl.chart.label import DataLabelList
    from openpyxl.chart.series import DataPoint
    from openpyxl.comments import Comment
    from openpyxl.formatting.rule import FormulaRule
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.workbook.defined_name import DefinedName
    from openpyxl.worksheet.datavalidation import DataValidation
except ImportError:
    sys.exit("openpyxl is required:  pip install openpyxl")

# --------------------------------------------------------------------------
# Block-type rules: first match wins. "pattern" is a case-insensitive regex
# tried on the instance name and on the cell/module name. "lef_class" matches
# the LEF MACRO CLASS (PAD, BLOCK, CORE, ...). Unmatched cell types get an
# automatic color each, so every block type still has its own fill.
# --------------------------------------------------------------------------
DEFAULT_RULES = [
    {"category": "I/O pad", "color": "A6A6A6", "lef_class": "PAD",
     "pattern": r"(^|[_/])pad|sky130_fd_io|sky130_ef_io|gf180mcu_fd_io|(^|_)io_|_io$"},
    {"category": "Memory macro", "color": "B4A7D6",
     "pattern": r"sram|(^|_)ram|rom(_|$)|memory|(^|_)mem(_|$|\d)|dffram|openram"},
    {"category": "ALU", "color": "6FA8DC",
     "pattern": r"(^|_)alu|adder|multiplier|(^|_)mul(_|$)|shifter"},
    {"category": "Register file", "color": "93C47D",
     "pattern": r"regfile|reg_file|register_file|(^|_)rf(_|$)|registers"},
    {"category": "Control unit", "color": "F6B26B",
     "pattern": r"ctrl|control|(^|_)fsm|decod|sequencer"},
    {"category": "Standard cells", "color": "E2E2E2", "lef_class": "CORE",
     "pattern": r"^(sky130_fd_sc|sky130_ef_sc|gf180mcu_fd_sc|sg13g2_)"},
]

# Pastel colors for unmatched cell types. Yellow, red and light gray are kept
# out: they mean "selected", "selected border" and "faded".
AUTO_PALETTE = ["8DD3C7", "BEBADA", "FB8072", "80B1D3", "FDB462", "B3DE69",
                "FCCDE5", "BC80BD", "CCEBC5", "66C2A5", "FC8D62", "8DA0CB",
                "E78AC3", "A6D854", "E5C494", "7FC97F", "BEAED4", "FDC086",
                "386CB0", "F0027F", "BF5B17", "1B9E77", "D95F02", "7570B3"]

HIGHLIGHT = "FFFF00"
FADE = "D9D9D9"
RING_FILL = "EDEDED"
DIE_FILL = "FAFAFA"
FONT = "Arial"

MAP_TOP_ROW = 9        # first Excel row of the die grid
MAP_LEFT_COL = 2       # first Excel column of the die grid (A holds the y ruler)
NOT_DRAWN = "(not drawn)"
EXPANDED = "(expanded - see children)"


# --------------------------------------------------------------------------
# data
# --------------------------------------------------------------------------
@dataclass
class Macro:
    name: str
    w: float = 0.0
    h: float = 0.0
    ox: float = 0.0          # LEF ORIGIN
    oy: float = 0.0
    cls: str = ""


@dataclass
class Inst:
    name: str
    cell: str
    status: str              # PLACED / FIXED / COVER / UNPLACED
    orient: str
    px: float = 0.0          # placement point from the DEF, um
    py: float = 0.0
    x: float = 0.0           # lower-left of the placed bounding box, um
    y: float = 0.0
    w: float = 0.0
    h: float = 0.0
    level: int = 1
    leaf: bool = True
    has_size: bool = True
    category: str = ""
    color: str = ""
    block: str = ""


@dataclass
class Pin:
    name: str
    x: float
    y: float


@dataclass
class Def:
    design: str = ""
    dbu: float = 1000.0
    divider: str = "/"
    die: tuple = (0.0, 0.0, 0.0, 0.0)
    rows: list = field(default_factory=list)     # (site, x, y, orient, nx, ny, sx, sy)
    comps: list = field(default_factory=list)    # (name, cell, status, x, y, orient)
    pins: list = field(default_factory=list)


@dataclass
class Block:
    name: str
    cell: str
    category: str
    color: str
    x: float
    y: float
    w: float
    h: float
    members: int = 1
    rects: list = field(default_factory=list)    # (r1, c1, r2, c2) Excel cells
    pins: list = field(default_factory=list)


# --------------------------------------------------------------------------
# parsing
# --------------------------------------------------------------------------
def parse_lef(paths, macros, sites):
    num = r"(-?[\d.]+(?:[eE][-+]?\d+)?)"
    for path in paths:
        cur = None
        kind = None
        with open(path, errors="replace") as f:
            for raw in f:
                line = raw.split("#", 1)[0].strip()
                if not line:
                    continue
                tok = line.split()
                if tok[0] == "MACRO" and len(tok) > 1:
                    cur, kind = Macro(tok[1]), "macro"
                    macros[tok[1]] = cur
                elif tok[0] == "SITE" and len(tok) > 1 and cur is None:
                    cur, kind = tok[1], "site"
                elif tok[0] == "END" and cur is not None and len(tok) > 1:
                    name = cur.name if kind == "macro" else cur
                    if tok[1] == name:
                        cur = kind = None
                elif cur is None:
                    continue
                elif tok[0] == "SIZE":
                    m = re.match(r"SIZE\s+" + num + r"\s+BY\s+" + num, line)
                    if m:
                        w, h = float(m.group(1)), float(m.group(2))
                        if kind == "macro" and cur.w == 0:
                            cur.w, cur.h = w, h
                        elif kind == "site":
                            sites[cur] = (w, h)
                elif kind == "macro" and tok[0] == "ORIGIN" and len(tok) >= 3:
                    cur.ox, cur.oy = float(tok[1]), float(tok[2])
                elif kind == "macro" and tok[0] == "CLASS" and not cur.cls and len(tok) > 1:
                    cur.cls = tok[1].rstrip(";").upper()


def _statements(lines):
    """Join section lines into ';'-terminated statements."""
    buf = []
    for line in lines:
        buf.append(line)
        if line.rstrip().endswith(";"):
            yield " ".join(buf)
            buf = []
    if buf:
        yield " ".join(buf)


def parse_def(path):
    d = Def()
    section = None
    sect_lines = {"COMPONENTS": [], "PINS": []}
    with open(path, errors="replace") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            tok = line.split()
            if section:
                if tok[0] == "END" and len(tok) > 1 and tok[1] == section:
                    section = None
                elif section in sect_lines:
                    sect_lines[section].append(line)
                continue
            key = tok[0]
            if key in ("COMPONENTS", "PINS"):
                section = key
            elif key in ("VIAS", "NETS", "SPECIALNETS", "BLOCKAGES", "REGIONS", "GROUPS",
                         "FILLS", "NONDEFAULTRULES", "STYLES", "SCANCHAINS",
                         "PINPROPERTIES", "PROPERTYDEFINITIONS", "SLOTS"):
                section = key      # skipped
            elif key == "DESIGN" and len(tok) > 1:
                d.design = tok[1]
            elif key == "UNITS":
                m = re.search(r"MICRONS\s+(\d+)", line)
                if m:
                    d.dbu = float(m.group(1))
            elif key == "DIVIDERCHAR":
                m = re.search(r'"(.)"', line)
                if m:
                    d.divider = m.group(1)
            elif key == "DIEAREA":
                pts = [(float(a), float(b)) for a, b in re.findall(r"\(\s*(-?\d+)\s+(-?\d+)\s*\)", line)]
                xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                d.die = (min(xs), min(ys), max(xs), max(ys))
            elif key == "ROW":
                m = re.match(r"ROW\s+\S+\s+(\S+)\s+(-?\d+)\s+(-?\d+)\s+(\S+)"
                             r"(?:\s+DO\s+(\d+)\s+BY\s+(\d+)(?:\s+STEP\s+(-?\d+)\s+(-?\d+))?)?", line)
                if m:
                    g = m.groups()
                    d.rows.append((g[0], float(g[1]), float(g[2]), g[3],
                                   int(g[4] or 1), int(g[5] or 1),
                                   float(g[6] or 0), float(g[7] or 0)))

    s = d.dbu
    d.die = tuple(v / s for v in d.die)
    d.rows = [(site, x / s, y / s, o, nx, ny, sx / s, sy / s)
              for site, x, y, o, nx, ny, sx, sy in d.rows]

    place = re.compile(r"\+\s*(PLACED|FIXED|COVER)\s*\(\s*(-?[\d.]+)\s+(-?[\d.]+)\s*\)\s*(\S+)")
    for st in _statements(sect_lines["COMPONENTS"]):
        st = st.strip()
        if not st.startswith("-"):
            continue
        tok = st[1:].split()
        if len(tok) < 2:
            continue
        name, cell = tok[0], tok[1]
        m = place.search(st)
        if m:
            d.comps.append((name, cell, m.group(1), float(m.group(2)) / s,
                            float(m.group(3)) / s, m.group(4).rstrip(";")))
        else:
            d.comps.append((name, cell, "UNPLACED", 0.0, 0.0, "N"))

    for st in _statements(sect_lines["PINS"]):
        st = st.strip()
        if not st.startswith("-"):
            continue
        name = st[1:].split()[0]
        for m in place.finditer(st):
            d.pins.append(Pin(name, float(m.group(2)) / s, float(m.group(3)) / s))
    return d


# --------------------------------------------------------------------------
# geometry
# --------------------------------------------------------------------------
def map_in_box(px, py, w, h, orient):
    """Map a point of an unrotated w x h box into the placed box (DEF rules)."""
    o = orient.upper()
    if o == "N":
        return px, py
    if o == "S":
        return w - px, h - py
    if o == "FN":
        return w - px, py
    if o == "FS":
        return px, h - py
    if o == "W":
        return h - py, px
    if o == "E":
        return py, w - px
    if o == "FW":
        return py, px
    if o == "FE":
        return h - py, w - px
    return px, py


def rotate_vec(vx, vy, orient):
    """Rotate a vector about the origin by a DEF orientation (Magic transform)."""
    o = orient.upper()
    return {"N": (vx, vy), "S": (-vx, -vy), "FN": (-vx, vy), "FS": (vx, -vy),
            "W": (-vy, vx), "E": (vy, -vx), "FW": (-vy, -vx), "FE": (vy, vx)}.get(o, (vx, vy))


def placed_box(px, py, mac, orient, magic_origin):
    """Lower-left x, y and w, h of an instance's bounding box in um."""
    w, h = mac.w, mac.h
    rot = orient.upper() in ("E", "W", "FE", "FW")
    pw, ph = (h, w) if rot else (w, h)
    if not magic_origin:
        return px, py, pw, ph
    # Magic: the placement point is the cell's own (0,0); the box spans
    # (-ox, -oy) .. (-ox + w, -oy + h) in cell coordinates.
    xs, ys = [], []
    for cx, cy in ((-mac.ox, -mac.oy), (-mac.ox + w, -mac.oy + h)):
        vx, vy = rotate_vec(cx, cy, orient)
        xs.append(px + vx)
        ys.append(py + vy)
    return min(xs), min(ys), pw, ph


def hier_parts(name, extra_seps):
    """Split a hierarchical instance name, honoring backslash escapes."""
    parts, cur, esc = [], [], False
    for ch in name:
        if esc:
            cur.append(ch)
            esc = False
        elif ch == "\\":
            esc = True
        elif ch in extra_seps:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    parts.append("".join(cur))
    return [p for p in parts if p] or [name]


# --------------------------------------------------------------------------
# classification
# --------------------------------------------------------------------------
class Classifier:
    def __init__(self, rules):
        self.rules = []
        for r in rules:
            self.rules.append((r["category"], r["color"].lstrip("#").upper(),
                               re.compile(r["pattern"], re.I) if r.get("pattern") else None,
                               (r.get("lef_class") or "").upper()))
        self.auto = {}

    def __call__(self, inst_name, cell, lef_class=""):
        base = inst_name.split("/")[-1]
        for cat, color, rx, lc in self.rules:
            if lc and lef_class.upper() == lc:
                return cat, color
            if rx and (rx.search(base) or rx.search(cell)):
                return cat, color
        key = cell or base
        if key not in self.auto:
            self.auto[key] = AUTO_PALETTE[len(self.auto) % len(AUTO_PALETTE)] \
                if len(self.auto) < len(AUTO_PALETTE) else _golden_color(len(self.auto))
        return key, self.auto[key]


def _golden_color(i):
    r, g, b = colorsys.hls_to_rgb((i * 0.618034) % 1.0, 0.72, 0.55)
    return "%02X%02X%02X" % (int(r * 255), int(g * 255), int(b * 255))


def text_color(hex_fill):
    r, g, b = (int(hex_fill[i:i + 2], 16) for i in (0, 2, 4))
    return "000000" if (0.299 * r + 0.587 * g + 0.114 * b) > 140 else "FFFFFF"


# --------------------------------------------------------------------------
# build the instance list
# --------------------------------------------------------------------------
def build_instances(top, args, macros):
    insts = []
    missing = set()

    def add_from(d, parent=None, parent_inst=None):
        for name, cell, status, px, py, orient in d.comps:
            mac = macros.get(cell)
            full = f"{parent}/{name}" if parent else name
            if mac is None:
                missing.add(cell)
                mac = Macro(cell)
            if parent_inst is not None:
                # child DEF coordinates -> parent coordinates
                cdx0, cdy0, cdx1, cdy1 = d.die
                cw, ch = cdx1 - cdx0, cdy1 - cdy0
                bx, by, bw, bh = placed_box(px, py, mac, orient, args.magic_origin)
                pts = []
                for cx, cy in ((bx, by), (bx + bw, by + bh)):
                    mx, my = map_in_box(cx - cdx0, cy - cdy0, cw, ch, parent_inst.orient)
                    pts.append((parent_inst.x + mx, parent_inst.y + my))
                x, y = min(p[0] for p in pts), min(p[1] for p in pts)
                w, h = abs(pts[1][0] - pts[0][0]), abs(pts[1][1] - pts[0][1])
                level = parent_inst.level + 1
                orient_out = orient if parent_inst.orient.upper() == "N" else f"{orient}*"
            else:
                x, y, w, h = placed_box(px, py, mac, orient, args.magic_origin)
                level = 1 + max(0, len(hier_parts(name, d.divider + args.hier_sep)) - 1)
                orient_out = orient
            ins = Inst(full, cell, status, orient_out, px, py, x, y, w, h, level,
                       has_size=(mac.w > 0 and mac.h > 0))
            ins.lef_class = mac.cls
            insts.append(ins)

    add_from(top)

    expands = dict(e.split("=", 1) for e in args.expand)
    done = set()
    while True:
        todo = [i for i in insts if i.name in expands and i.name not in done]
        if not todo:
            break
        for parent in todo:
            done.add(parent.name)
            if parent.status == "UNPLACED":
                print(f"warning: {parent.name} is unplaced, not expanded", file=sys.stderr)
                continue
            child = parse_def(expands[parent.name])
            parent.leaf = False
            add_from(child, parent.name, parent)
    for k in expands:
        if k not in done:
            print(f"warning: --expand {k}: no such instance", file=sys.stderr)
    if missing:
        print(f"warning: no LEF SIZE for {len(missing)} cell type(s), drawn as 1 grid cell: "
              + ", ".join(sorted(missing)[:10]) + (" ..." if len(missing) > 10 else ""),
              file=sys.stderr)
    return insts


def core_area(top, sites, insts, args):
    if args.core:
        return tuple(args.core), "--core option"
    if top.rows:
        xs0, ys0, xs1, ys1 = [], [], [], []
        ys = sorted({r[2] for r in top.rows})
        pitch = min((b - a for a, b in zip(ys, ys[1:]) if b > a), default=0)
        for site, x, y, o, nx, ny, sx, sy in top.rows:
            sw, sh = sites.get(site, (sx or 0, pitch))
            w = nx * sx if nx > 1 and sx else nx * sw
            h = ny * sy if ny > 1 and sy else (sh or pitch)
            xs0.append(x); ys0.append(y); xs1.append(x + w); ys1.append(y + h)
        return (min(xs0), min(ys0), max(xs1), max(ys1)), "ROW statements in the DEF"
    # top-level instances that are not pads (an expanded core counts as one box)
    inner = [i for i in insts if i.level == 1 and i.status != "UNPLACED"
             and i.category != "I/O pad" and i.has_size]
    if inner and any(i.category == "I/O pad" for i in insts):
        return (min(i.x for i in inner), min(i.y for i in inner),
                max(i.x + i.w for i in inner), max(i.y + i.h for i in inner)), \
            "bounding box of the top-level non-pad instances (DEF has no ROWs)"
    return top.die, "die area (DEF has no ROWs and no pads)"


# --------------------------------------------------------------------------
# blocks drawn on the map
# --------------------------------------------------------------------------
def build_blocks(insts, args, classify, scale):
    placed = [i for i in insts if i.leaf and i.status != "UNPLACED"]
    group_level = args.group_level
    if group_level is None:
        group_level = 1 if len(placed) > args.max_blocks else 0
    big = 2 * scale

    blocks = {}
    for i in placed:
        individual = (group_level == 0 or i.category in ("I/O pad", "Memory macro")
                      or getattr(i, "lef_class", "") in ("BLOCK", "PAD", "RING")
                      or (i.w >= big and i.h >= big))
        if individual:
            blocks[i.name] = Block(i.name, i.cell, i.category, i.color, i.x, i.y, i.w, i.h)
            i.block = i.name
            continue
        parts = hier_parts(i.name, "/" + args.hier_sep)
        if len(parts) <= group_level:
            i.block = NOT_DRAWN + " flat logic"
            continue
        gname = "/".join(parts[:group_level])
        b = blocks.get(gname)
        if b is None:
            cat, col = classify(gname, "")
            b = blocks[gname] = Block(gname, "(group)", cat, col, i.x, i.y, i.w, i.h, 0)
        x1, y1 = max(b.x + b.w, i.x + i.w), max(b.y + b.h, i.y + i.h)
        b.x, b.y = min(b.x, i.x), min(b.y, i.y)
        b.w, b.h = x1 - b.x, y1 - b.y
        b.members += 1
        i.block = gname
    for i in insts:
        if not i.leaf:
            i.block = EXPANDED
        elif i.status == "UNPLACED":
            i.block = NOT_DRAWN + " unplaced"
    return list(blocks.values()), group_level


class Grid:
    """Die coordinates (um) -> Excel rows/columns, plus an occupancy map."""

    def __init__(self, die, scale):
        self.x0, self.y0, self.x1, self.y1 = die
        self.s = scale
        self.ncols = max(1, round((self.x1 - self.x0) / scale))
        self.nrows = max(1, round((self.y1 - self.y0) / scale))
        self.occ = {}

    def rect(self, x, y, w, h):
        c1 = round((x - self.x0) / self.s)
        c2 = max(c1, round((x + w - self.x0) / self.s) - 1)
        r1 = round((self.y1 - (y + h)) / self.s)
        r2 = max(r1, round((self.y1 - y) / self.s) - 1)
        c1, c2 = max(0, min(c1, self.ncols - 1)), max(0, min(c2, self.ncols - 1))
        r1, r2 = max(0, min(r1, self.nrows - 1)), max(0, min(r2, self.nrows - 1))
        return (r1 + MAP_TOP_ROW, c1 + MAP_LEFT_COL, r2 + MAP_TOP_ROW, c2 + MAP_LEFT_COL)

    def point(self, x, y):
        c = int((x - self.x0) / self.s)
        r = int((self.y1 - y) / self.s)
        c, r = max(0, min(c, self.ncols - 1)), max(0, min(r, self.nrows - 1))
        return r + MAP_TOP_ROW, c + MAP_LEFT_COL


def rect_addr(r1, c1, r2, c2):
    a = f"{get_column_letter(c1)}{r1}"
    return a if (r1, c1) == (r2, c2) else f"{a}:{get_column_letter(c2)}{r2}"


def free_runs(grid, r1, c1, r2, c2):
    """Rectangles (one per row run) of the cells in a rect that are still free."""
    out = []
    for r in range(r1, r2 + 1):
        c = c1
        while c <= c2:
            if (r, c) in grid.occ:
                c += 1
                continue
            start = c
            while c <= c2 and (r, c) not in grid.occ:
                c += 1
            out.append((r, start, r, c - 1))
    # merge identical runs on consecutive rows into taller rectangles
    merged = []
    for rr in out:
        for k, m in enumerate(merged):
            if m[1] == rr[1] and m[3] == rr[3] and m[2] == rr[0] - 1:
                merged[k] = (m[0], m[1], rr[2], m[3])
                break
        else:
            merged.append(rr)
    return merged


# --------------------------------------------------------------------------
# workbook
# --------------------------------------------------------------------------
def fill(hex_color):
    return PatternFill("solid", start_color=hex_color, end_color=hex_color)


def set_side(cell, **sides):
    b = cell.border
    cell.border = Border(left=sides.get("left", b.left), right=sides.get("right", b.right),
                         top=sides.get("top", b.top), bottom=sides.get("bottom", b.bottom))


def outline(ws, r1, c1, r2, c2, side):
    for c in range(c1, c2 + 1):
        set_side(ws.cell(r1, c), top=side)
        set_side(ws.cell(r2, c), bottom=side)
    for r in range(r1, r2 + 1):
        set_side(ws.cell(r, c1), left=side)
        set_side(ws.cell(r, c2), right=side)


def q(s):
    """Quote a string for an Excel formula."""
    return '"' + s.replace('"', '""') + '"'


def write_workbook(path, top, insts, blocks, grid, core, core_src, args, group_level):
    wb = Workbook()
    hdr_font = Font(name=FONT, bold=True, color="FFFFFF")
    hdr_fill = fill("1F3864")
    base = Font(name=FONT, size=10)
    thin = Side(style="thin", color="404040")

    # ---------------- Block_List ----------------
    bl = wb.active
    bl.title = "Block_List"
    headers = ["Instance Name", "Module/Cell Type", "X (µm)", "Y (µm)", "Width (µm)",
               "Height (µm)", "Orientation", "Placement Status", "Hierarchy Level",
               "Block Type", "Area (µm²)", "Map Block", "Leaf", "Color"]
    for c, h in enumerate(headers, 1):
        cell = bl.cell(1, c, h)
        cell.font, cell.fill = hdr_font, hdr_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    order = sorted(insts, key=lambda i: (i.block.startswith("("), i.block, i.level, i.name))
    for r, i in enumerate(order, 2):
        vals = [i.name, i.cell,
                None if i.status == "UNPLACED" else round(i.x, 3),
                None if i.status == "UNPLACED" else round(i.y, 3),
                round(i.w, 3), round(i.h, 3), i.orient, i.status, i.level, i.category,
                f"=E{r}*F{r}", i.block, 1 if i.leaf else 0, i.color]
        f = fill(i.color)
        for c, v in enumerate(vals, 1):
            cell = bl.cell(r, c, v)
            cell.font = base
            if c <= 12:
                cell.fill = f
            if c in (3, 4, 5, 6):
                cell.number_format = "0.000"
            elif c == 11:
                cell.number_format = "#,##0.00"
        if not i.has_size:
            bl.cell(r, 5).comment = Comment("No LEF SIZE for this cell type: width/height unknown.",
                                            "make_floorplan_xlsx")
    last = len(order) + 1
    widths = [34, 22, 11, 11, 11, 11, 11, 15, 10, 18, 13, 30, 6, 9]
    for c, w in enumerate(widths, 1):
        bl.column_dimensions[get_column_letter(c)].width = w
    bl.column_dimensions["M"].hidden = True
    bl.column_dimensions["N"].hidden = True
    bl.freeze_panes = "A2"
    bl.auto_filter.ref = f"A1:L{last}"
    bl.row_dimensions[1].height = 30

    # legend
    cats = {}
    for i in insts:
        cats.setdefault(i.category, i.color)
    bl["P1"] = "Legend (block type → fill)"
    bl["P1"].font = Font(name=FONT, bold=True)
    for k, (cat, col) in enumerate(cats.items(), 2):
        a = bl.cell(k, 16, cat)
        a.fill, a.font = fill(col), Font(name=FONT, size=10, color=text_color(col))
    k = len(cats) + 3
    extra = [("Selected block", HIGHLIGHT), ("Faded (not selected)", FADE)]
    for j, (t, col) in enumerate(extra):
        a = bl.cell(k + j, 16, t)
        a.fill, a.font = fill(col), base
    k += len(extra) + 1
    bl.cell(k, 16, "Dropdown selection:").font = Font(name=FONT, bold=True)
    bl.cell(k + 1, 16, '=IF(SelBlock="","(none - pick one on Floorplan_Map)",SelBlock)').font = base
    bl.cell(k + 3, 16, "Click any row (with macros) to highlight its block on Floorplan_Map.").font = \
        Font(name=FONT, italic=True, size=9)
    bl.column_dimensions["P"].width = 30
    bl.column_dimensions["O"].width = 3

    # ---------------- Floorplan_Map ----------------
    fm = wb.create_sheet("Floorplan_Map")
    fm.sheet_view.showGridLines = False
    fm.sheet_view.zoomScale = args.zoom
    fm.column_dimensions["A"].width = 24
    cell_w = args.cell_width
    last_col = MAP_LEFT_COL + grid.ncols - 1
    for c in range(MAP_LEFT_COL, max(last_col, MAP_LEFT_COL + 40) + 1):
        fm.column_dimensions[get_column_letter(c)].width = cell_w
    for r in range(MAP_TOP_ROW, MAP_TOP_ROW + grid.nrows):
        fm.row_dimensions[r].height = args.cell_height

    panel_end = get_column_letter(MAP_LEFT_COL + 39)
    fm["A1"] = f"{top.design} floorplan  (1 cell = {grid.s:g} µm)"
    fm["A1"].font = Font(name=FONT, bold=True, size=13)
    labels = ["Select block ▼", "Showing", "Position / size", "Area / utilization", "Hierarchy"]
    for k, t in enumerate(labels, 2):
        a = fm.cell(k, 1, t)
        a.font = Font(name=FONT, bold=True, size=10)
        a.alignment = Alignment(horizontal="right")
        fm.merge_cells(f"B{k}:{panel_end}{k}")
        fm.cell(k, 2).font = base
        fm.cell(k, 2).alignment = Alignment(horizontal="left")
    fm["B2"].fill = fill("FFF2CC")
    fm["B2"].border = Border(left=thin, right=thin, top=thin, bottom=thin)
    look = "INDEX('_Index'!${col}$2:${col}$%d,MATCH(ShowBlock,'_Index'!$A$2:$A$%d,0))" % (
        len(blocks) + 1, len(blocks) + 1)
    L = lambda col: look.replace("{col}", col)
    fm["B3"] = ('=IF(ShowBlock="","Click a block on the map (macros) or pick one in the dropdown",'
                'ShowBlock&"   ["&%s&", "&%s&"]")' % (L("E"), L("D")))
    fm["B4"] = ('=IFERROR("X = "&TEXT(%s,"0.00")&" µm,  Y = "&TEXT(%s,"0.00")&" µm,  W × H = "'
                '&TEXT(%s,"0.00")&" × "&TEXT(%s,"0.00")&" µm","")' % (L("F"), L("G"), L("H"), L("I")))
    fm["B5"] = ('=IFERROR("cell area "&TEXT(%s,"#,##0.0")&" µm²  |  bounding box "&TEXT(%s,"#,##0.0")'
                '&" µm²  |  utilization "&TEXT(%s,"0.0%%")&"  |  "&TEXT(%s,"0.00%%")&" of core area",""'
                ')' % (L("J"), L("K"), L("L"), L("M")))
    fm["B6"] = ('=IFERROR(%s&" instance(s)"&IF(%s="","","  |  pins: "&%s),"")' % (L("N"), L("O"), L("O")))
    fm["A7"] = "Die = thick black · Core = dashed blue · I/O ring = gray band · pins = dark marks"
    fm["A7"].font = Font(name=FONT, italic=True, size=9)
    fm.freeze_panes = fm.cell(MAP_TOP_ROW, MAP_LEFT_COL)

    # rulers
    step = max(1, round(100 / grid.s)) if grid.s < 100 else 1
    for k in range(0, grid.ncols, step * 2):
        a = fm.cell(MAP_TOP_ROW - 1, MAP_LEFT_COL + k, f"{grid.x0 + k * grid.s:g}")
        a.font = Font(name=FONT, size=7, color="808080")
    for k in range(0, grid.nrows, step):
        a = fm.cell(MAP_TOP_ROW + k, 1, f"{grid.y1 - k * grid.s:g} µm")
        a.font = Font(name=FONT, size=7, color="808080")
        a.alignment = Alignment(horizontal="right")

    # background: die, ring, core
    cr1, cc1, cr2, cc2 = grid.rect(core[0], core[1], core[2] - core[0], core[3] - core[1])
    ring_f, die_f = fill(RING_FILL), fill(DIE_FILL)
    has_ring = core != top.die and (cr1, cc1) != (MAP_TOP_ROW, MAP_LEFT_COL)
    for r in range(MAP_TOP_ROW, MAP_TOP_ROW + grid.nrows):
        for c in range(MAP_LEFT_COL, last_col + 1):
            inside = cr1 <= r <= cr2 and cc1 <= c <= cc2
            fm.cell(r, c).fill = die_f if (inside or not has_ring) else ring_f

    # blocks: largest first gets a clean merge; anything overlapping keeps its free cells
    for b in sorted(blocks, key=lambda b: -b.w * b.h):
        r1, c1, r2, c2 = grid.rect(b.x, b.y, b.w, b.h)
        rects = free_runs(grid, r1, c1, r2, c2)
        if not rects:
            # fully covered by bigger blocks: take its center cell anyway
            rects = [((r1 + r2) // 2, (c1 + c2) // 2, (r1 + r2) // 2, (c1 + c2) // 2)]
        b.rects = rects
        f = fill(b.color)
        for (a1, b1, a2, b2) in rects:
            for r in range(a1, a2 + 1):
                for c in range(b1, b2 + 1):
                    grid.occ[(r, c)] = b.name
                    fm.cell(r, c).fill = f
        biggest = max(rects, key=lambda t: (t[2] - t[0] + 1) * (t[3] - t[1] + 1))
        a1, b1, a2, b2 = biggest
        anchor = fm.cell(a1, b1, b.name)
        anchor.font = Font(name=FONT, size=args.label_size, color=text_color(b.color))
        anchor.alignment = Alignment(horizontal="center", vertical="center",
                                     wrap_text=True, shrink_to_fit=False)
        for (a1, b1, a2, b2) in rects:
            if (a1, b1) != (a2, b2):
                fm.merge_cells(start_row=a1, start_column=b1, end_row=a2, end_column=b2)
            outline(fm, a1, b1, a2, b2, thin)

    # pins: attach to the block they sit in, otherwise draw a marker
    by_name = {b.name: b for b in blocks}
    pin_mark = fill("404040")
    free_pins = 0
    for p in top.pins:
        r, c = grid.point(p.x, p.y)
        owner = grid.occ.get((r, c))
        if owner:
            by_name[owner].pins.append(p.name)
        else:
            free_pins += 1
            cell = fm.cell(r, c)
            cell.fill = pin_mark
            cell.comment = Comment(f"pin {p.name}\n({p.x:g}, {p.y:g}) µm", "make_floorplan_xlsx")
    for b in blocks:
        if b.pins:
            a1, b1, _, _ = max(b.rects, key=lambda t: (t[2] - t[0] + 1) * (t[3] - t[1] + 1))
            fm.cell(a1, b1).value = f"{b.name}\n[{', '.join(sorted(set(b.pins)))}]"

    # expanded parents: dotted purple outline
    for i in insts:
        if not i.leaf and i.status != "UNPLACED":
            r1, c1, r2, c2 = grid.rect(i.x, i.y, i.w, i.h)
            outline(fm, r1, c1, r2, c2, Side(style="mediumDashDot", color="7030A0"))

    # core and die boundaries last so they stay on top
    if core != top.die:
        outline(fm, cr1, cc1, cr2, cc2, Side(style="mediumDashed", color="1F4E79"))
    outline(fm, MAP_TOP_ROW, MAP_LEFT_COL, MAP_TOP_ROW + grid.nrows - 1, last_col,
            Side(style="thick", color="000000"))

    # ---------------- _Index (hidden lookup used by formulas and VBA) ----------------
    ix = wb.create_sheet("_Index")
    ih = ["Block", "Map areas", "Color", "Cell/Module", "Block Type", "X (µm)", "Y (µm)",
          "W (µm)", "H (µm)", "Cell area (µm²)", "BBox area (µm²)", "Utilization",
          "% of core", "Instances", "Pins"]
    for c, h in enumerate(ih, 1):
        ix.cell(1, c, h).font = Font(name=FONT, bold=True)
    nb = len(blocks)
    for r, b in enumerate(blocks, 2):
        ix.cell(r, 1, b.name)
        ix.cell(r, 2, ";".join(rect_addr(*t) for t in b.rects))
        ix.cell(r, 3, b.color)
        ix.cell(r, 4, b.cell)
        ix.cell(r, 5, b.category)
        for c, v in zip((6, 7, 8, 9), (b.x, b.y, b.w, b.h)):
            ix.cell(r, c, round(v, 3)).number_format = "0.000"
        ix.cell(r, 10, f"=SUMIFS(Block_List!$K$2:$K${last},Block_List!$L$2:$L${last},A{r},"
                       f"Block_List!$M$2:$M${last},1)").number_format = "#,##0.00"
        ix.cell(r, 11, f"=H{r}*I{r}").number_format = "#,##0.00"
        ix.cell(r, 12, f"=IF(K{r}>0,J{r}/K{r},0)").number_format = "0.0%"
        ix.cell(r, 13, f"=IF(CoreArea>0,J{r}/CoreArea,0)").number_format = "0.00%"
        ix.cell(r, 14, f"=COUNTIFS(Block_List!$L$2:$L${last},A{r},Block_List!$M$2:$M${last},1)")
        ix.cell(r, 15, ", ".join(sorted(set(b.pins))))
    ix["Q1"], ix["Q2"], ix["Q3"] = "ClickBlock (set by VBA)", None, "ShowBlock"
    ix["R1"] = "Shown block = dropdown if set, else last clicked"
    ix["Q4"] = '=IF(SelBlock<>"",SelBlock,IF(ClickBlock<>"",ClickBlock,""))'
    ix["Q5"] = "Die range on map / core range (VBA redraws these outlines)"
    ix["Q6"] = rect_addr(MAP_TOP_ROW, MAP_LEFT_COL, MAP_TOP_ROW + grid.nrows - 1, last_col)
    ix["Q7"] = rect_addr(cr1, cc1, cr2, cc2) if core != top.die else ""
    for c, w in zip("ABCDEFGHIJKLMNO", (30, 40, 9, 18, 16, 10, 10, 10, 10, 14, 14, 11, 10, 10, 30)):
        ix.column_dimensions[c].width = w
    ix.sheet_state = "hidden"

    # ---------------- Summary ----------------
    sm = wb.create_sheet("Summary")
    sm.column_dimensions["A"].width = 34
    sm.column_dimensions["B"].width = 18
    sm.column_dimensions["C"].width = 14
    sm.column_dimensions["D"].width = 60
    sm["A1"] = f"{top.design} - floorplan summary"
    sm["A1"].font = Font(name=FONT, bold=True, size=14)
    dx0, dy0, dx1, dy1 = top.die
    rows = [
        ("Design", top.design, None, f"DEF: {os.path.basename(args.def_file)}"),
        ("Die width (µm)", round(dx1 - dx0, 3), "0.000", "DIEAREA in the DEF"),
        ("Die height (µm)", round(dy1 - dy0, 3), "0.000", "DIEAREA in the DEF"),
        ("Die area (µm²)", "=B4*B5", "#,##0.0", "width × height"),
        ("Die area (mm²)", "=B6/1e6", "0.0000", ""),
        ("Core width (µm)", round(core[2] - core[0], 3), "0.000", f"Core from: {core_src}"),
        ("Core height (µm)", round(core[3] - core[1], 3), "0.000", f"Core from: {core_src}"),
        ("Core area (µm²)", "=B8*B9", "#,##0.0", ""),
        ("Total cell area (µm²)", f"=SUMIFS(Block_List!K2:K{last},Block_List!M2:M{last},1)",
         "#,##0.0", "Sum of leaf instance boxes (LEF SIZE), pads included"),
        ("Cell area inside core (µm²)",
         f'=SUMIFS(Block_List!K2:K{last},Block_List!M2:M{last},1,Block_List!J2:J{last},"<>I/O pad")',
         "#,##0.0", "Same, I/O pads excluded"),
        ("Core utilization %", "=IF(B10>0,B12/B10,0)", "0.0%",
         "Cell area inside core ÷ core area. For hard-macro / analog blocks this is block "
         "footprint, not transistor density."),
        ("Number of blocks (leaf instances)", f"=COUNTIF(Block_List!M2:M{last},1)", "0", ""),
        ("Blocks drawn on Floorplan_Map", f"=COUNTA('_Index'!A2:A{nb + 1})", "0",
         f"grouped by hierarchy level {group_level}" if group_level else "one per instance"),
        ("I/O pins in DEF", len({p.name for p in top.pins}), "0",
         f"{free_pins} drawn as markers, the rest shown inside their pad"),
        ("Map scale (µm per cell)", grid.s, "0.###", "--scale"),
    ]
    for r, (k, v, fmt, note) in enumerate(rows, 3):
        sm.cell(r, 1, k).font = Font(name=FONT, bold=True, size=10)
        c = sm.cell(r, 2, v)
        c.font = Font(name=FONT, size=10, color="0000FF" if not str(v).startswith("=") else "000000")
        if fmt:
            c.number_format = fmt
        sm.cell(r, 4, note).font = Font(name=FONT, size=9, italic=True, color="595959")
    end = 3 + len(rows)
    sm.cell(end + 1, 1, "Blue numbers come straight from the DEF/LEF; black ones are formulas.").font = \
        Font(name=FONT, size=9, italic=True)

    t0 = end + 3
    for c, h in enumerate(["Block type", "Area (µm²)", "% of total"], 1):
        cell = sm.cell(t0, c, h)
        cell.font, cell.fill = hdr_font, hdr_fill
    leaf_cats = {}
    for i in insts:
        if i.leaf:
            leaf_cats.setdefault(i.category, i.color)
    cat_list = sorted(leaf_cats.items(), key=lambda kv: kv[0])
    for k, (cat, col) in enumerate(cat_list, t0 + 1):
        a = sm.cell(k, 1, cat)
        a.fill, a.font = fill(col), Font(name=FONT, size=10, color=text_color(col))
        sm.cell(k, 2, f"=SUMIFS(Block_List!$K$2:$K${last},Block_List!$J$2:$J${last},A{k},"
                      f"Block_List!$M$2:$M${last},1)").number_format = "#,##0.0"
        sm.cell(k, 3, f"=IF($B$11>0,B{k}/$B$11,0)").number_format = "0.0%"
    t1 = t0 + len(cat_list)
    pie = PieChart()
    pie.title = "Cell area by block type"
    pie.title.overlay = False
    pie.roundedCorners = False
    pie.add_data(Reference(sm, min_col=2, min_row=t0, max_row=t1), titles_from_data=True)
    pie.set_categories(Reference(sm, min_col=1, min_row=t0 + 1, max_row=t1))
    s0 = pie.series[0]
    for k, (cat, col) in enumerate(cat_list):
        pt = DataPoint(idx=k)
        pt.graphicalProperties.solidFill = col
        pt.graphicalProperties.line.solidFill = "FFFFFF"
        s0.dPt.append(pt)
    s0.dLbls = DataLabelList()
    s0.dLbls.showPercent = True
    s0.dLbls.showVal = s0.dLbls.showCatName = s0.dLbls.showSerName = s0.dLbls.showLeaderLines = False
    pie.legend.position = "r"
    pie.legend.overlay = False
    pie.height, pie.width = 10, 16
    sm.add_chart(pie, "F3")

    # ---------------- names, dropdown, conditional formatting ----------------
    def name(n, ref):
        wb.defined_names[n] = DefinedName(n, attr_text=ref)
    name("SelBlock", "Floorplan_Map!$B$2")
    name("ClickBlock", "'_Index'!$Q$2")
    name("ShowBlock", "'_Index'!$Q$4")
    name("CoreArea", "Summary!$B$10")
    name("BlockNames", f"'_Index'!$A$2:$A${nb + 1}")

    # formula1 is stored without "=" (an "=" here makes Excel repair the file)
    dv = DataValidation(type="list", formula1="BlockNames", allow_blank=True,
                        showErrorMessage=False, showInputMessage=True)
    dv.promptTitle, dv.prompt = "No-macro highlight", "Pick a block; clear the cell to stop highlighting."
    fm.add_data_validation(dv)
    dv.add("B2")

    yellow = fill(HIGHLIGHT)
    red = Side(style="thin", color="FF0000")
    sel_font = Font(name=FONT, bold=True, color="000000")
    # one rule per block (added first = higher priority), then one "fade" rule for all
    for b in blocks:
        sq = " ".join(rect_addr(*t) for t in b.rects)
        fm.conditional_formatting.add(sq, FormulaRule(
            formula=[f"SelBlock={q(b.name)}"], fill=yellow, font=sel_font,
            border=Border(left=red, right=red, top=red, bottom=red)))
    all_sq = " ".join(rect_addr(*t) for b in blocks for t in b.rects)
    if all_sq:
        fm.conditional_formatting.add(all_sq, FormulaRule(
            formula=['SelBlock<>""'], fill=fill(FADE), font=Font(color="808080")))
    bl.conditional_formatting.add(f"A2:L{last}", FormulaRule(
        formula=['AND(SelBlock<>"",OR($L2=SelBlock,$A2=SelBlock))'], fill=yellow,
        font=Font(name=FONT, bold=True)))

    wb.active = 1  # open on the map
    wb.save(path)


# --------------------------------------------------------------------------
# VBA
# --------------------------------------------------------------------------
VBA_MODULE = r'''Attribute VB_Name = "FloorplanMacros"
Option Explicit
' Click-to-highlight macros for the workbook written by make_floorplan_xlsx.py.
' Import this file (VBA editor: File > Import File...), paste the three short
' event handlers from the *_code.txt files, then save the workbook as .xlsm.

Public Const MAP_SHEET As String = "Floorplan_Map"
Public Const LIST_SHEET As String = "Block_List"
Public Const INDEX_SHEET As String = "_Index"
' True: clicking a row jumps to the block on the map (and the reverse).
Public Const JUMP_TO_OTHER_SHEET As Boolean = False

Private Const LIST_COL_NAME As Long = 1     ' A  Instance Name
Private Const LIST_COL_BLOCK As Long = 12   ' L  Map Block
Private Const LIST_COL_COLOR As Long = 14   ' N  original fill (hex, hidden)
Private Const LIST_LAST_COL As Long = 12
Private Const FIRST_ROW As Long = 2

Private mListLit As Collection
Private mBusy As Boolean

Private Function HexColor(ByVal h As String) As Long
    If Len(h) <> 6 Then
        HexColor = RGB(255, 255, 255)
    Else
        HexColor = RGB(CLng("&H" & Mid$(h, 1, 2)), CLng("&H" & Mid$(h, 3, 2)), CLng("&H" & Mid$(h, 5, 2)))
    End If
End Function

Private Function IndexData() As Variant
    Dim ws As Worksheet, lastR As Long
    Set ws = ThisWorkbook.Worksheets(INDEX_SHEET)
    lastR = ws.Cells(ws.Rows.Count, 1).End(xlUp).Row
    If lastR < FIRST_ROW Then lastR = FIRST_ROW
    IndexData = ws.Range("A" & FIRST_ROW & ":C" & lastR).Value
End Function

Private Sub BeginWork()
    mBusy = True
    Application.ScreenUpdating = False
    Application.EnableEvents = False
End Sub

Private Sub EndWork()
    Application.EnableEvents = True
    Application.ScreenUpdating = True
    mBusy = False
End Sub

Private Sub PaintAreas(ByVal ws As Worksheet, ByVal areas As String, ByVal fillColor As Long, ByVal selected As Boolean)
    Dim parts() As String, i As Long, r As Range
    If Len(areas) = 0 Then Exit Sub
    parts = Split(areas, ";")
    For i = LBound(parts) To UBound(parts)
        If Len(parts(i)) > 0 Then
            Set r = ws.Range(parts(i))
            r.Interior.Color = fillColor
            If selected Then
                r.BorderAround LineStyle:=xlContinuous, Weight:=xlThick, Color:=RGB(255, 0, 0)
            Else
                r.BorderAround LineStyle:=xlContinuous, Weight:=xlThin, Color:=RGB(64, 64, 64)
            End If
        End If
    Next i
End Sub

Private Function FirstArea(ByVal areas As String) As String
    Dim p() As String
    p = Split(areas, ";")
    If UBound(p) >= 0 Then FirstArea = p(0)
End Function

' Map: the chosen block turns yellow with a thick red border, the rest fade to gray.
' An empty name restores every block's own color.
Public Sub HighlightBlock(ByVal blockName As String)
    Dim d As Variant, i As Long, map As Worksheet
    Set map = ThisWorkbook.Worksheets(MAP_SHEET)
    d = IndexData()
    For i = 1 To UBound(d, 1)
        If Len(CStr(d(i, 1))) > 0 Then
            If Len(blockName) = 0 Then
                PaintAreas map, CStr(d(i, 2)), HexColor(CStr(d(i, 3))), False
            ElseIf CStr(d(i, 1)) = blockName Then
                PaintAreas map, CStr(d(i, 2)), RGB(255, 255, 0), True
            Else
                PaintAreas map, CStr(d(i, 2)), RGB(217, 217, 217), False
            End If
        End If
    Next i
    ThisWorkbook.Names("ClickBlock").RefersToRange.Value = blockName
    RedrawFrame map
End Sub

' Block outlines touch the die and core edges; put those lines back on top.
Private Sub RedrawFrame(ByVal map As Worksheet)
    Dim idx As Worksheet
    Set idx = ThisWorkbook.Worksheets(INDEX_SHEET)
    If Len(CStr(idx.Range("Q7").Value)) > 0 Then
        map.Range(CStr(idx.Range("Q7").Value)).BorderAround LineStyle:=xlDash, Weight:=xlMedium, Color:=RGB(31, 78, 121)
    End If
    If Len(CStr(idx.Range("Q6").Value)) > 0 Then
        map.Range(CStr(idx.Range("Q6").Value)).BorderAround LineStyle:=xlContinuous, Weight:=xlThick, Color:=RGB(0, 0, 0)
    End If
End Sub

Private Function BlockAreas(ByVal blockName As String) As String
    Dim d As Variant, i As Long
    d = IndexData()
    For i = 1 To UBound(d, 1)
        If CStr(d(i, 1)) = blockName Then BlockAreas = CStr(d(i, 2)): Exit Function
    Next i
End Function

Private Sub RestoreListRows()
    Dim ws As Worksheet, v As Variant
    If mListLit Is Nothing Then Set mListLit = New Collection: Exit Sub
    Set ws = ThisWorkbook.Worksheets(LIST_SHEET)
    For Each v In mListLit
        With ws.Range(ws.Cells(v, 1), ws.Cells(v, LIST_LAST_COL))
            .Interior.Color = HexColor(CStr(ws.Cells(v, LIST_COL_COLOR).Value))
            .Font.Bold = False
        End With
    Next v
    Set mListLit = New Collection
End Sub

' Block_List: rows of the block (or the single instance) turn yellow and bold.
' Returns the first highlighted row, 0 if none.
Public Function HighlightListRows(ByVal blockName As String, ByVal instName As String) As Long
    Dim ws As Worksheet, lastR As Long, d As Variant, i As Long, hit As Boolean
    Set ws = ThisWorkbook.Worksheets(LIST_SHEET)
    RestoreListRows
    lastR = ws.Cells(ws.Rows.Count, LIST_COL_NAME).End(xlUp).Row
    If lastR < FIRST_ROW Then Exit Function
    d = ws.Range(ws.Cells(FIRST_ROW, 1), ws.Cells(lastR, LIST_COL_BLOCK)).Value
    For i = 1 To UBound(d, 1)
        hit = False
        If Len(instName) > 0 Then hit = (CStr(d(i, LIST_COL_NAME)) = instName)
        If Not hit And Len(blockName) > 0 And Left$(blockName, 1) <> "(" Then
            hit = (CStr(d(i, LIST_COL_BLOCK)) = blockName)
        End If
        If hit Then
            With ws.Range(ws.Cells(i + FIRST_ROW - 1, 1), ws.Cells(i + FIRST_ROW - 1, LIST_LAST_COL))
                .Interior.Color = RGB(255, 255, 0)
                .Font.Bold = True
            End With
            mListLit.Add i + FIRST_ROW - 1
            If HighlightListRows = 0 Then HighlightListRows = i + FIRST_ROW - 1
        End If
    Next i
End Function

' Called from the Block_List sheet module.
Public Sub OnListSelect(ByVal Target As Range)
    Dim ws As Worksheet, inst As String, blk As String, areas As String
    If mBusy Then Exit Sub
    If Target.CountLarge <> 1 Then Exit Sub
    If Target.Row < FIRST_ROW Or Target.Column > LIST_LAST_COL Then Exit Sub
    Set ws = Target.Worksheet
    inst = CStr(ws.Cells(Target.Row, LIST_COL_NAME).Value)
    If Len(inst) = 0 Then Exit Sub
    blk = CStr(ws.Cells(Target.Row, LIST_COL_BLOCK).Value)
    BeginWork
    On Error GoTo Done
    areas = BlockAreas(blk)
    If Len(areas) > 0 Then
        HighlightBlock blk
        Application.StatusBar = "Highlighted " & blk & " on " & MAP_SHEET
    Else
        Application.StatusBar = inst & ": " & blk
    End If
    HighlightListRows blk, inst
    If JUMP_TO_OTHER_SHEET And Len(areas) > 0 Then
        Application.Goto ThisWorkbook.Worksheets(MAP_SHEET).Range(FirstArea(areas)), False
    End If
Done:
    EndWork
End Sub

' Called from the Floorplan_Map sheet module.
Public Sub OnMapSelect(ByVal Target As Range)
    Dim d As Variant, i As Long, j As Long, parts() As String, cell As Range
    Dim blk As String, firstRow As Long
    If mBusy Then Exit Sub
    Set cell = Target.Cells(1, 1)
    d = IndexData()
    For i = 1 To UBound(d, 1)
        If Len(CStr(d(i, 2))) > 0 Then
            parts = Split(CStr(d(i, 2)), ";")
            For j = LBound(parts) To UBound(parts)
                If Not Intersect(Target.Worksheet.Range(parts(j)), cell) Is Nothing Then
                    blk = CStr(d(i, 1))
                    Exit For
                End If
            Next j
        End If
        If Len(blk) > 0 Then Exit For
    Next i
    If Len(blk) = 0 Then Exit Sub
    BeginWork
    On Error GoTo Done
    HighlightBlock blk
    firstRow = HighlightListRows(blk, "")
    If firstRow > 0 Then
        Application.StatusBar = blk & "  ->  " & LIST_SHEET & " row " & firstRow
        If JUMP_TO_OTHER_SHEET Then
            Application.Goto ThisWorkbook.Worksheets(LIST_SHEET).Cells(firstRow, 1), True
        End If
    End If
Done:
    EndWork
End Sub

' "Reset Colors" button: every block and row gets its own color back.
Public Sub ResetColors()
    Dim ws As Worksheet, lastR As Long, r As Long
    BeginWork
    On Error GoTo Done
    HighlightBlock ""
    Set ws = ThisWorkbook.Worksheets(LIST_SHEET)
    lastR = ws.Cells(ws.Rows.Count, LIST_COL_NAME).End(xlUp).Row
    For r = FIRST_ROW To lastR
        With ws.Range(ws.Cells(r, 1), ws.Cells(r, LIST_LAST_COL))
            .Interior.Color = HexColor(CStr(ws.Cells(r, LIST_COL_COLOR).Value))
            .Font.Bold = False
        End With
    Next r
    Set mListLit = New Collection
    ThisWorkbook.Names("SelBlock").RefersToRange.Value = ""
    ThisWorkbook.Names("ClickBlock").RefersToRange.Value = ""
    Application.StatusBar = False
Done:
    EndWork
End Sub

' Adds a "Reset Colors" button to both sheets (runs on open; safe to run again).
Public Sub EnsureButtons()
    AddResetButton ThisWorkbook.Worksheets(MAP_SHEET), "AQ2"
    AddResetButton ThisWorkbook.Worksheets(LIST_SHEET), "R1"
End Sub

Private Sub AddResetButton(ByVal ws As Worksheet, ByVal anchor As String)
    Dim b As Object
    On Error Resume Next
    Set b = ws.Buttons("btnResetColors")
    On Error GoTo 0
    If b Is Nothing Then
        With ws.Range(anchor)
            Set b = ws.Buttons.Add(.Left, .Top, 110, 24)
        End With
        b.Name = "btnResetColors"
    End If
    b.Caption = "Reset Colors"
    b.OnAction = "ResetColors"
    b.Placement = xlFreeFloating
End Sub
'''

VBA_LIST_SHEET = '''Private Sub Worksheet_SelectionChange(ByVal Target As Range)
    FloorplanMacros.OnListSelect Target
End Sub
'''

VBA_MAP_SHEET = '''Private Sub Worksheet_SelectionChange(ByVal Target As Range)
    FloorplanMacros.OnMapSelect Target
End Sub
'''

VBA_THISWORKBOOK = '''Private Sub Workbook_Open()
    FloorplanMacros.EnsureButtons
End Sub
'''

VBA_README = """Floorplan macros - how to install
=================================

1. Open {xlsx} in Excel.
2. Press Alt+F11 (VBA editor). On a Mac: Tools > Macro > Visual Basic Editor.
3. File > Import File...  pick FloorplanMacros.bas  (it appears under Modules).
4. In the Project pane, under "Microsoft Excel Objects":
     double-click  Sheet1 (Block_List)     -> paste Block_List_code.txt
     double-click  Sheet2 (Floorplan_Map)  -> paste Floorplan_Map_code.txt
     double-click  ThisWorkbook            -> paste ThisWorkbook_code.txt
5. Back in Excel: Alt+F8, run EnsureButtons once (adds the two
   "Reset Colors" buttons; afterwards it runs by itself on open).
6. File > Save As > "Excel Macro-Enabled Workbook (*.xlsm)".
   Answer "No" if Excel asks to save as a macro-free workbook.
7. Reopen the .xlsm and click "Enable Content" in the yellow bar.
   If the file came from another machine, right-click it > Properties >
   Unblock first, or Excel blocks the macros silently.

Use
  * Click any row of Block_List   -> its block turns yellow with a thick red
                                     border on Floorplan_Map, the rest go gray.
  * Click a block on Floorplan_Map -> its row(s) in Block_List turn yellow and
                                     rows 3-6 of the map show name, position,
                                     area and utilization.
  * Reset Colors                   -> original colors back, dropdown cleared.
  * Set JUMP_TO_OTHER_SHEET = True at the top of FloorplanMacros to make a
    click switch to the other sheet.

The dropdown in Floorplan_Map!B2 is the no-macro version: it works without
macros through conditional formatting. While it holds a name, its colors take
priority over the macro colors; clear it (or press Reset Colors) to return to
click mode.
"""


def write_vba(folder, xlsx_name):
    os.makedirs(folder, exist_ok=True)
    files = {
        "FloorplanMacros.bas": VBA_MODULE,
        "Block_List_code.txt": VBA_LIST_SHEET,
        "Floorplan_Map_code.txt": VBA_MAP_SHEET,
        "ThisWorkbook_code.txt": VBA_THISWORKBOOK,
    }
    for fn, text in files.items():
        with open(os.path.join(folder, fn), "w", newline="\r\n", encoding="ascii") as f:
            f.write(text)
    with open(os.path.join(folder, "README.txt"), "w", newline="\r\n", encoding="utf-8") as f:
        f.write(VBA_README.format(xlsx=xlsx_name))


def inject_vba(xlsx_path, vba_dir):
    """Windows + Excel only: import the macros and save as .xlsm.

    Needs pywin32 and, in Excel, File > Options > Trust Center > Trust Center
    Settings > Macro Settings > "Trust access to the VBA project object model".
    """
    try:
        import win32com.client  # type: ignore
    except ImportError:
        sys.exit("--inject-vba needs Windows, Excel and pywin32 (pip install pywin32)")
    xlsx_path = os.path.abspath(xlsx_path)
    xlsm_path = os.path.splitext(xlsx_path)[0] + ".xlsm"
    xl = win32com.client.DispatchEx("Excel.Application")
    xl.Visible = False
    xl.DisplayAlerts = False
    wb = None
    try:
        wb = xl.Workbooks.Open(xlsx_path)
        try:
            proj = wb.VBProject
            comps = proj.VBComponents
        except Exception:
            sys.exit("Excel refused access to the VBA project: enable 'Trust access to the "
                     "VBA project object model' in the Trust Center and run again.")
        comps.Import(os.path.join(os.path.abspath(vba_dir), "FloorplanMacros.bas"))
        for sheet, fn in (("Block_List", VBA_LIST_SHEET), ("Floorplan_Map", VBA_MAP_SHEET)):
            comps.Item(wb.Worksheets(sheet).CodeName).CodeModule.AddFromString(fn)
        comps.Item(wb.CodeName).CodeModule.AddFromString(VBA_THISWORKBOOK)
        xl.Run(f"'{wb.Name}'!FloorplanMacros.EnsureButtons")
        wb.SaveAs(xlsm_path, FileFormat=52)  # xlOpenXMLWorkbookMacroEnabled
        print(f"wrote {xlsm_path}")
    finally:
        if wb is not None:
            wb.Close(SaveChanges=False)
        xl.Quit()


# --------------------------------------------------------------------------
def expand_globs(items):
    out = []
    for it in items:
        hits = sorted(glob.glob(it))
        out.extend(hits if hits else [it])
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("def_file")
    ap.add_argument("--lef", nargs="+", default=[], help="LEF files or globs (cells, macros, pads, tech)")
    ap.add_argument("-o", "--out", help="output .xlsx (default <design>_floorplan.xlsx next to the DEF)")
    ap.add_argument("--scale", type=float, default=10.0, help="µm per Excel cell (default 10)")
    ap.add_argument("--expand", action="append", default=[], metavar="INST=child.def")
    ap.add_argument("--magic-origin", action="store_true",
                    help="DEF from Magic: PLACED is the cell origin, shift by LEF ORIGIN")
    ap.add_argument("--group-level", type=int, default=None,
                    help="aggregate by N hierarchy levels (0 = every instance)")
    ap.add_argument("--max-blocks", type=int, default=400,
                    help="above this many instances, group automatically (default 400)")
    ap.add_argument("--hier-sep", default="", help="extra hierarchy separators, e.g. '.'")
    ap.add_argument("--colors", help="JSON list of {category, color, pattern, lef_class}")
    ap.add_argument("--core", type=float, nargs=4, metavar=("X0", "Y0", "X1", "Y1"))
    ap.add_argument("--cell-width", type=float, default=2.86,
                    help="Excel column width of a grid cell (2.86 = 20 px, square with 15 pt rows)")
    ap.add_argument("--cell-height", type=float, default=15.0, help="Excel row height (pt) of a grid cell")
    ap.add_argument("--label-size", type=float, default=7, help="font size of block labels")
    ap.add_argument("--zoom", type=int, default=85, help="zoom %% of Floorplan_Map")
    ap.add_argument("--inject-vba", action="store_true",
                    help="Windows + Excel: also write the .xlsm with the macros installed")
    args = ap.parse_args(argv)

    top = parse_def(args.def_file)
    if top.die[2] <= top.die[0]:
        sys.exit("no DIEAREA found in the DEF")
    macros, sites = {}, {}
    lefs = expand_globs(args.lef)
    for p in lefs:
        if not os.path.isfile(p):
            sys.exit(f"LEF not found: {p}")
    parse_lef(lefs, macros, sites)
    if not lefs:
        print("warning: no --lef given; every instance is drawn as one grid cell", file=sys.stderr)

    rules = DEFAULT_RULES
    if args.colors:
        with open(args.colors) as f:
            rules = json.load(f)
    classify = Classifier(rules)

    insts = build_instances(top, args, macros)
    for i in insts:
        i.category, i.color = classify(i.name, i.cell, getattr(i, "lef_class", ""))

    grid = Grid(top.die, args.scale)
    if grid.ncols > 2000 or grid.nrows > 2000:
        sys.exit(f"map would be {grid.ncols} x {grid.nrows} cells; use a larger --scale")
    if grid.ncols > 400 or grid.nrows > 400:
        print(f"note: map is {grid.ncols} x {grid.nrows} cells; a larger --scale opens faster",
              file=sys.stderr)

    core, core_src = core_area(top, sites, insts, args)
    blocks, group_level = build_blocks(insts, args, classify, args.scale)

    out = args.out or os.path.join(os.path.dirname(os.path.abspath(args.def_file)),
                                   f"{top.design or 'design'}_floorplan.xlsx")
    if out.lower().endswith(".xlsm"):
        out = out[:-5] + ".xlsx"
        print("note: writing .xlsx; the .xlsm comes from importing the VBA (see README)",
              file=sys.stderr)
    write_workbook(out, top, insts, blocks, grid, core, core_src, args, group_level)
    vba_dir = os.path.splitext(out)[0] + "_vba"
    write_vba(vba_dir, os.path.basename(out))

    leaf = sum(1 for i in insts if i.leaf)
    print(f"design {top.design}: die {top.die[2]-top.die[0]:g} x {top.die[3]-top.die[1]:g} µm, "
          f"{leaf} leaf instances, {len(blocks)} blocks on a {grid.ncols} x {grid.nrows} grid")
    print(f"core: {core_src}")
    print(f"wrote {out}")
    print(f"wrote {vba_dir}{os.sep} (macros + README.txt)")
    if args.inject_vba:
        inject_vba(out, vba_dir)


if __name__ == "__main__":
    main()
