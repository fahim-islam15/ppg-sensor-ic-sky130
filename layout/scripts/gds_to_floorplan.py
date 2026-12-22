#!/usr/bin/env python3
"""
gds_to_floorplan.py - draw a GDSII layout's hierarchy as an Excel floorplan.

    python gds_to_floorplan.py design.gds TOP_CELL [-o floorplan.xlsm] [--scale UM]

Reads only the GDS file. Writes one file, floorplan.xlsm, with the
click-to-highlight macros already embedded (a vbaProject.bin is built by this
script, no Excel needed). Nothing else is written.

Sheets
    Floorplan_Map  die grid, pads, blocks, nested blocks, legend
    Block_List     one row per placed reference (AREFs expanded), with the
                   classification rule that was applied
    Hierarchy      indented tree of the GDS cell hierarchy

Every number comes from the GDS: cell bounding boxes, SREF/AREF origins,
rotation, mirroring, magnification and reference counts. Instance names come
from GDS property 61 (written by Magic, KLayout and most P&R tools); when a
reference has none, the cell says "Not available in GDS".

Options
    --scale UM            µm per Excel cell (default: chosen so the die fits
                          about 150 x 150 cells)
    --stdcell-regex RX    names that count as standard cells
                          (default: sky130_fd_sc_*, sky130_ef_sc_*, gf180mcu_*, sg13g2_*)
    --min-region-cells N  std-cell references needed to call a parent a
                          VARIABLE-SHAPED block / region (default 20)
    --fixed-area-pct P    a cell with children is FIXED-SHAPED when its box is
                          at least P % of the die area (default 2)
    --max-aref-expand N   AREFs with more copies than N (default 100) stay one
                          row, with the exact copy count and joint box
    --pad-band-pct P      a reference lying within P % of the smaller die side
                          from an edge counts as an I/O pad (default 10)
    --print-vba           print the VBA source to the terminal (no file)
"""

from __future__ import annotations

import argparse
import io
import math
import os
import re
import struct
import sys
import uuid
import zipfile
from collections import OrderedDict
from dataclasses import dataclass, field

try:
    import gdstk
except ImportError:
    sys.exit("gdstk is required:  pip install gdstk openpyxl")
try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.workbook.defined_name import DefinedName
except ImportError:
    sys.exit("openpyxl is required:  pip install gdstk openpyxl")

NA = "Not available in GDS"

PAD, BLOCK, FIXED, VARIABLE, CELL = ("I/O PAD", "BLOCK", "FIXED-SHAPED BLOCK",
                                     "VARIABLE-SHAPED BLOCK", "CELL")
STYLE = {   # type: (fill, pattern, pattern color)
    PAD: ("A6A6A6", "solid", None),
    BLOCK: ("F8CBAD", "solid", None),
    FIXED: ("9DC3E6", "solid", None),
    VARIABLE: ("C6E0B4", "lightHorizontal", "38761D"),
    CELL: ("E4DFEC", "solid", None),
}
HIGHLIGHT, FADE = "FFFF00", "D9D9D9"
FONT = "Arial"

DEFAULT_STDCELL = r"^(sky130_fd_sc_|sky130_ef_sc_|sky130_osu_sc|gf180mcu_|sg13g2_)"
PAD_NAME = r"pad|(^|[_/])io($|[_\d])"
MACRO_NAME = r"sram|(^|_)ram|rom($|_)|macro|(^|_)ip($|_)"

MAP_TOP_ROW, MAP_LEFT_COL = 9, 2

# Block_List columns
LIST_HEADERS = ["Instance Name", "GDS Cell Name", "Type", "X (µm)", "Y (µm)", "Width (µm)",
                "Height (µm)", "Area (µm²)", "Orientation", "Hierarchy Level", "Parent",
                "Child Cell Count", "Classification Rule", "Origin X (µm)", "Origin Y (µm)",
                "GDS Reference Path", "Map cells", "Fill", "Striped", "Outline"]
COL_KEY, COL_AREAS, COL_FILL, COL_STRIPE, COL_OUTLINE = 16, 17, 18, 19, 20


# --------------------------------------------------------------------------
# hierarchy walk
# --------------------------------------------------------------------------
@dataclass
class Node:
    key: str                 # GDS reference path, unique
    inst: str                # property-61 name or NA
    cell: str
    level: int
    parent: "Node | None"
    bbox: tuple              # x0, y0, x1, y1 in top-cell µm
    origin: tuple
    orient: str
    nrefs: int = 0           # direct child references (AREF expanded)
    nstd: int = 0            # of which standard cells
    kind: str = ""
    rule: str = ""
    region: bool = False     # pseudo row for a group of std cells
    children: list = field(default_factory=list)
    rects: list = field(default_factory=list)
    outline: tuple | None = None


def affine(ref):
    """2x3 matrix of a gdstk Reference (reflect about x, rotate, scale)."""
    c, s = math.cos(ref.rotation), math.sin(ref.rotation)
    m = ref.magnification or 1.0
    r = -1.0 if ref.x_reflection else 1.0
    return (m * c, -m * s * r, m * s, m * c * r)


def compose(outer, inner):
    a, b, c, d, tx, ty = outer
    e, f, g, h, ux, uy = inner
    return (a * e + b * g, a * f + b * h, c * e + d * g, c * f + d * h,
            a * ux + b * uy + tx, c * ux + d * uy + ty)


def apply(t, x, y):
    a, b, c, d, tx, ty = t
    return a * x + b * y + tx, c * x + d * y + ty


def orient_text(ref):
    deg = round(math.degrees(ref.rotation)) % 360
    s = f"R{deg}"
    if ref.x_reflection:
        s = "MX " + s
    if ref.magnification and abs(ref.magnification - 1) > 1e-12:
        s += f" x{ref.magnification:g}"
    return s


def prop61(ref):
    for p in ref.properties or []:
        try:
            if p[1] == 61:
                v = p[2]
                return (v.decode("utf-8", "replace") if isinstance(v, bytes) else str(v)).rstrip("\x00")
        except (IndexError, TypeError):
            continue
    return None


class Walker:
    def __init__(self, top, args):
        self.top = top
        self.args = args
        self.std = re.compile(args.stdcell_regex, re.I)
        self.padrx = re.compile(PAD_NAME, re.I)
        self.macrorx = re.compile(MACRO_NAME, re.I)
        self._bb = {}
        (x0, y0), (x1, y1) = top.bounding_box()
        self.die = (x0, y0, x1, y1)
        self.die_area = (x1 - x0) * (y1 - y0)
        self.band = args.pad_band_pct / 100.0 * min(x1 - x0, y1 - y0)
        self.nodes = []

    def cell_bbox(self, cell):
        if cell.name not in self._bb:
            bb = cell.bounding_box()
            self._bb[cell.name] = None if bb is None else (bb[0][0], bb[0][1], bb[1][0], bb[1][1])
        return self._bb[cell.name]

    def expanded(self, cell):
        """Placed copies: (label, reference, local transform, origin, copies, spread).

        AREFs are expanded one copy per entry. An array with more copies than
        --max-aref-expand stays one entry: copies = its size and spread = the
        (min dx, min dy, max dx, max dy) of its offsets, so its box is exact.
        """
        out = []
        for k, ref in enumerate(cell.references, 1):
            if not isinstance(ref.cell, gdstk.Cell):
                continue
            a, b, c, d = affine(ref)
            ox, oy = ref.origin
            n = ref.repetition.size if ref.repetition.size > 1 else 1
            if n == 1:
                out.append((f"{k}", ref, (a, b, c, d, ox, oy), (ox, oy), 1, None))
                continue
            # get_offsets() lists every copy of an AREF (or other repetition), (0, 0) included
            offs = ref.repetition.get_offsets()
            if n > self.args.max_aref_expand:
                xs, ys = offs[:, 0], offs[:, 1]
                out.append((f"{k}[1..{n}]", ref, (a, b, c, d, ox, oy), (ox, oy), n,
                            (float(xs.min()), float(ys.min()), float(xs.max()), float(ys.max()))))
            else:
                for e, (dx, dy) in enumerate(offs, 1):
                    dx, dy = float(dx), float(dy)
                    out.append((f"{k}[{e}]", ref, (a, b, c, d, ox + dx, oy + dy),
                                (ox + dx, oy + dy), 1, None))
        return out

    def count_refs(self, cell, std_only=False):
        """Direct child references with AREFs counted copy by copy."""
        n = 0
        for ref in cell.references:
            if isinstance(ref.cell, gdstk.Cell) and (not std_only or self.std.search(ref.cell.name)):
                n += ref.repetition.size if ref.repetition.size > 1 else 1
        return n

    def entry_box(self, cell, t_parent, local, spread):
        """Box in top-cell µm of one entry. AREF offsets live in the parent
        cell's own coordinates, so the spread is added before t_parent."""
        lb = self.box_of(cell, local)
        if lb is None:
            return None
        if spread is not None:
            lb = (lb[0] + spread[0], lb[1] + spread[1], lb[2] + spread[2], lb[3] + spread[3])
        pts = [apply(t_parent, x, y) for x in (lb[0], lb[2]) for y in (lb[1], lb[3])]
        return (min(p[0] for p in pts), min(p[1] for p in pts),
                max(p[0] for p in pts), max(p[1] for p in pts))

    def box_of(self, cell, t):
        bb = self.cell_bbox(cell)
        if bb is None:
            return None
        pts = [apply(t, x, y) for x in (bb[0], bb[2]) for y in (bb[1], bb[3])]
        return (min(p[0] for p in pts), min(p[1] for p in pts),
                max(p[0] for p in pts), max(p[1] for p in pts))

    def in_band(self, bb):
        x0, y0, x1, y1 = self.die
        b = self.band
        return (bb[2] <= x0 + b or bb[0] >= x1 - b or bb[3] <= y0 + b or bb[1] >= y1 - b)

    def classify(self, node, cell, parent_is_pad):
        name = cell.name
        w, h = node.bbox[2] - node.bbox[0], node.bbox[3] - node.bbox[1]
        pct = 100.0 * w * h / self.die_area if self.die_area else 0
        if self.std.search(name):
            return CELL, f"cell name matches standard-cell pattern {self.args.stdcell_regex}"
        if not parent_is_pad:
            if self.padrx.search(name):
                return PAD, f"cell name matches /{PAD_NAME}/"
            if self.in_band(node.bbox) and node.nrefs == 0:
                return PAD, (f"leaf cell whose box lies within {self.band:g} µm of a die edge "
                             f"({self.args.pad_band_pct:g}% of the smaller die side)")
        if node.nrefs == 0:
            return CELL, "leaf cell: contains no SREF/AREF"
        if (node.nstd >= self.args.min_region_cells and node.nstd >= 0.5 * node.nrefs):
            return VARIABLE, (f"{node.nstd} of {node.nrefs} child references are standard cells "
                              f"(≥ {self.args.min_region_cells} and ≥ 50%)")
        if self.macrorx.search(name):
            return FIXED, f"has {node.nrefs} child refs and cell name matches /{MACRO_NAME}/"
        if pct >= self.args.fixed_area_pct:
            return FIXED, (f"has {node.nrefs} child refs; box is {pct:.2f}% of die area "
                           f"(≥ {self.args.fixed_area_pct:g}%)")
        return BLOCK, (f"has {node.nrefs} child refs; box is {pct:.2f}% of die area "
                       f"(< {self.args.fixed_area_pct:g}%)")

    def walk(self):
        ident = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
        self._walk(self.top, ident, None, 0, self.top.name, False)
        return self.nodes

    def _walk(self, cell, t, parent, level, path, parent_is_pad):
        kids = self.expanded(cell)
        std_kids = [k for k in kids if self.std.search(k[1].cell.name)]
        n_std = sum(k[4] for k in std_kids)
        summarize_std = n_std >= self.args.min_region_cells
        # a non-top parent made mostly of std cells is itself the VARIABLE block
        parent_is_region = (parent is not None and parent.kind == VARIABLE)
        if summarize_std and not parent_is_region:
            boxes = [self.entry_box(k[1].cell, t, k[2], k[5]) for k in std_kids]
            boxes = [b for b in boxes if b]
            if boxes:
                bb = (min(b[0] for b in boxes), min(b[1] for b in boxes),
                      max(b[2] for b in boxes), max(b[3] for b in boxes))
                types = len({k[1].cell.name for k in std_kids})
                reg = Node(f"{path} > std-cell region", NA, f"{NA} (region of {n_std} "
                           f"standard-cell refs, {types} cell types)", level + 1, parent, bb,
                           (None, None), NA, n_std, n_std, VARIABLE,
                           (f"{n_std} standard-cell references placed directly in "
                            f"{cell.name} (≥ {self.args.min_region_cells}); box = their joint "
                            f"bounding box; no wrapping cell exists in the GDS"), True)
                reg.parent_node = parent
                self.nodes.append(reg)
                if parent:
                    parent.children.append(reg)
        for label, ref, local, origin, copies, spread in kids:
            child = ref.cell
            is_std = self.std.search(child.name) is not None
            if is_std and summarize_std:
                continue
            gt = compose(t, local)
            bb = self.entry_box(child, t, local, spread)
            if bb is None:
                continue
            gx, gy = apply(t, origin[0], origin[1])
            node = Node(f"{path}:{label}", prop61(ref) or NA, child.name, level + 1, parent, bb,
                        (gx, gy), orient_text(ref), self.count_refs(child),
                        self.count_refs(child, std_only=True))
            node.kind, node.rule = self.classify(node, child, parent_is_pad)
            if copies > 1:
                node.rule += (f"; AREF of {copies} copies kept as ONE row (more than "
                              f"--max-aref-expand {self.args.max_aref_expand}); box spans all "
                              f"copies, origin is the first copy")
            node.parent_node = parent
            self.nodes.append(node)
            if parent:
                parent.children.append(node)
            if node.nrefs and copies == 1:
                self._walk(child, gt, node, level + 1, f"{path}:{label} > {child.name}",
                           parent_is_pad or node.kind == PAD)


# --------------------------------------------------------------------------
# grid
# --------------------------------------------------------------------------
NICE = [0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000,
        2000, 5000, 10000]


class Grid:
    def __init__(self, die, scale):
        self.x0, self.y0, self.x1, self.y1 = die
        self.s = scale
        self.ncols = max(1, math.ceil((self.x1 - self.x0) / scale - 1e-9))
        self.nrows = max(1, math.ceil((self.y1 - self.y0) / scale - 1e-9))
        self.occ = {}

    def rect(self, bb):
        x0, y0, x1, y1 = bb
        c1 = round((x0 - self.x0) / self.s)
        c2 = max(c1, round((x1 - self.x0) / self.s) - 1)
        r1 = round((self.y1 - y1) / self.s)
        r2 = max(r1, round((self.y1 - y0) / self.s) - 1)
        clamp = lambda v, n: max(0, min(v, n - 1))
        return (clamp(r1, self.nrows) + MAP_TOP_ROW, clamp(c1, self.ncols) + MAP_LEFT_COL,
                clamp(r2, self.nrows) + MAP_TOP_ROW, clamp(c2, self.ncols) + MAP_LEFT_COL)

    def free_runs(self, r1, c1, r2, c2):
        runs = []
        for r in range(r1, r2 + 1):
            c = c1
            while c <= c2:
                if (r, c) in self.occ:
                    c += 1
                    continue
                s = c
                while c <= c2 and (r, c) not in self.occ:
                    c += 1
                runs.append((r, s, r, c - 1))
        merged = []
        for rr in runs:
            for k, m in enumerate(merged):
                if m[1] == rr[1] and m[3] == rr[3] and m[2] == rr[0] - 1:
                    merged[k] = (m[0], m[1], rr[2], m[3])
                    break
            else:
                merged.append(rr)
        return merged


def addr(r1, c1, r2=None, c2=None):
    a = f"{get_column_letter(c1)}{r1}"
    if r2 is None or (r1, c1) == (r2, c2):
        return a
    return f"{a}:{get_column_letter(c2)}{r2}"


# --------------------------------------------------------------------------
# workbook
# --------------------------------------------------------------------------
def pfill(kind_or_hex):
    if kind_or_hex in STYLE:
        color, pat, pcol = STYLE[kind_or_hex]
        if pat == "solid":
            return PatternFill("solid", start_color=color, end_color=color)
        return PatternFill(pat, start_color=pcol, end_color=color)   # fg = stripes, bg = fill
    return PatternFill("solid", start_color=kind_or_hex, end_color=kind_or_hex)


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


def fmt_um(v):
    return f"{v:.4f}".rstrip("0").rstrip(".")


def build_workbook(gds_path, top, lib_unit, walker, nodes, grid, core, args):
    wb = Workbook()
    wb.code_name = "ThisWorkbook"
    thin = Side(style="thin", color="000000")
    base = Font(name=FONT, size=10)
    hdr_font, hdr_fill = Font(name=FONT, bold=True, color="FFFFFF"), pfill("1F3864")
    die = walker.die
    flattened = flatten_note(top, nodes)

    # ---------------- Floorplan_Map ----------------
    fm = wb.active
    fm.title = "Floorplan_Map"
    fm.sheet_properties.codeName = "Sheet1"
    fm.sheet_view.showGridLines = False
    fm.sheet_view.zoomScale = 85
    fm.column_dimensions["A"].width = 12
    last_col = MAP_LEFT_COL + grid.ncols - 1
    for c in range(MAP_LEFT_COL, max(last_col, MAP_LEFT_COL + 90) + 1):
        fm.column_dimensions[get_column_letter(c)].width = 2.86     # 20 px
    for r in range(MAP_TOP_ROW, MAP_TOP_ROW + grid.nrows):
        fm.row_dimensions[r].height = 15                          # 20 px
    info = [
        (f"{top.name} — floorplan from GDS", Font(name=FONT, bold=True, size=13)),
        (f"GDS file: {os.path.basename(gds_path)}   |   top cell: {top.name}   |   GDS user unit "
         f"{lib_unit:g} m (coordinates shown in µm)", base),
        (f"Die = bounding box of {top.name}: ({fmt_um(die[0])}, {fmt_um(die[1])}) – "
         f"({fmt_um(die[2])}, {fmt_um(die[3])}) µm,  {fmt_um(die[2]-die[0])} × "
         f"{fmt_um(die[3]-die[1])} µm", base),
        (core[1], base),
        (f"Map scale: 1 Excel cell = {grid.s:g} µm ({grid.ncols} × {grid.nrows} cells). "
         f"{flattened}", base),
        ("Click a block to select its row in Block_List; click a Block_List row to highlight "
         "its block here. Instances smaller than one map cell are listed but not drawn.",
         Font(name=FONT, italic=True, size=9)),
    ]
    for k, (text, font) in enumerate(info, 1):
        c = fm.cell(k, 1, text)
        c.font = font
    # legend (row 7)
    fm.cell(7, 1, "Legend").font = Font(name=FONT, bold=True)
    col = MAP_LEFT_COL
    legend = [(PAD, PAD), (BLOCK, BLOCK), (FIXED, FIXED), (VARIABLE, VARIABLE), (CELL, CELL),
              ("Selected", HIGHLIGHT), ("Not selected", FADE)]
    for text, style in legend:
        span = 12 if len(text) > 12 else 8
        fm.merge_cells(start_row=7, start_column=col, end_row=7, end_column=col + span - 1)
        a = fm.cell(7, col, text)
        a.fill = pfill(style)
        a.font = Font(name=FONT, size=9, bold=True)
        a.alignment = Alignment(horizontal="center", vertical="center")
        outline(fm, 7, col, 7, col + span - 1, thin)
        col += span + 1
    button_cell = addr(7, col + 1)
    fm.row_dimensions[7].height = 20

    # rulers
    step = max(1, round(10 * (10 / grid.s))) if grid.s <= 10 else 10
    for k in range(0, grid.ncols, step):
        a = fm.cell(MAP_TOP_ROW - 1, MAP_LEFT_COL + k, fmt_um(grid.x0 + k * grid.s))
        a.font = Font(name=FONT, size=7, color="808080")
    for k in range(0, grid.nrows, max(1, step // 2)):
        a = fm.cell(MAP_TOP_ROW + k, 1, f"{fmt_um(grid.y1 - k * grid.s)} µm")
        a.font = Font(name=FONT, size=7, color="808080")
        a.alignment = Alignment(horizontal="right")
    fm.freeze_panes = fm.cell(MAP_TOP_ROW, MAP_LEFT_COL)

    # draw: deepest level first so children get clean merges inside their parent
    drawn = [n for n in nodes if max(n.bbox[2] - n.bbox[0], n.bbox[3] - n.bbox[1]) >= grid.s]
    drawn.sort(key=lambda n: (-n.level, -(n.bbox[2] - n.bbox[0]) * (n.bbox[3] - n.bbox[1])))
    for n in drawn:
        r1, c1, r2, c2 = grid.rect(n.bbox)
        n.outline = (r1, c1, r2, c2)
        rects = grid.free_runs(r1, c1, r2, c2)
        if not rects:
            continue
        n.rects = rects
        f = pfill(n.kind)
        for a1, b1, a2, b2 in rects:
            for r in range(a1, a2 + 1):
                for c in range(b1, b2 + 1):
                    grid.occ[(r, c)] = n.key
                    fm.cell(r, c).fill = f
        a1, b1, a2, b2 = max(rects, key=lambda t: (t[2] - t[0] + 1) * (t[3] - t[1] + 1))
        lab = fm.cell(a1, b1, n.cell if not n.region else "std-cell region")
        lab.font = Font(name=FONT, size=7, bold=(n.kind != CELL))
        lab.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        for a1, b1, a2, b2 in rects:
            if (a1, b1) != (a2, b2):
                fm.merge_cells(start_row=a1, start_column=b1, end_row=a2, end_column=b2)
    for n in sorted(drawn, key=lambda n: n.level):
        if n.rects:
            outline(fm, *n.outline, thin)
    core_rect = None
    if core[0]:
        core_rect = grid.rect(core[0])
        outline(fm, *core_rect, Side(style="mediumDashed", color="000000"))
    die_rect = (MAP_TOP_ROW, MAP_LEFT_COL, MAP_TOP_ROW + grid.nrows - 1, last_col)
    outline(fm, *die_rect, Side(style="thick", color="000000"))

    # ---------------- Block_List ----------------
    bl = wb.create_sheet("Block_List")
    bl.sheet_properties.codeName = "Sheet2"
    for c, h in enumerate(LIST_HEADERS, 1):
        cell = bl.cell(1, c, h)
        cell.font, cell.fill = hdr_font, hdr_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for r, n in enumerate(nodes, 2):
        x0, y0, x1, y1 = n.bbox
        parent = n.parent
        if parent is None:
            ptxt = top.name
        else:
            ptxt = parent.inst if parent.inst != NA else parent.key
        vals = [n.inst, n.cell, n.kind, round(x0, 4), round(y0, 4), round(x1 - x0, 4),
                round(y1 - y0, 4), f"=F{r}*G{r}", n.orient, n.level, ptxt, n.nrefs, n.rule,
                NA if n.origin[0] is None else round(n.origin[0], 4),
                NA if n.origin[1] is None else round(n.origin[1], 4), n.key,
                ";".join(addr(*t) for t in n.rects), STYLE[n.kind][0],
                1 if STYLE[n.kind][1] != "solid" else 0,
                addr(*n.outline) if n.rects else ""]
        f = pfill(STYLE[n.kind][0])
        for c, v in enumerate(vals, 1):
            cell = bl.cell(r, c, v)
            cell.font = base
            if c <= COL_KEY:
                cell.fill = f
            if c in (4, 5, 6, 7, 14, 15) and isinstance(v, float):
                cell.number_format = "0.0000"
            elif c == 8:
                cell.number_format = "#,##0.00"
    last = len(nodes) + 1
    widths = [22, 30, 22, 11, 11, 11, 11, 13, 11, 9, 22, 10, 60, 12, 12, 34]
    for c, w in enumerate(widths, 1):
        bl.column_dimensions[get_column_letter(c)].width = w
    for c in (COL_AREAS, COL_FILL, COL_STRIPE, COL_OUTLINE):
        bl.column_dimensions[get_column_letter(c)].hidden = True
    bl.freeze_panes = "A2"
    bl.auto_filter.ref = f"A1:{get_column_letter(COL_KEY)}{last}"
    bl.row_dimensions[1].height = 30

    # ---------------- Hierarchy ----------------
    hs = wb.create_sheet("Hierarchy")
    hs.sheet_properties.codeName = "Sheet3"
    hh = ["Level", "Cell (tree)", "Type(s) in Block_List", "Placements under parent",
          "Cell box W (µm)", "Cell box H (µm)", "Direct child refs (AREF expanded)"]
    for c, h in enumerate(hh, 1):
        cell = hs.cell(1, c, h)
        cell.font, cell.fill = hdr_font, hdr_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    types = {}
    for n in nodes:
        if not n.region:
            types.setdefault(n.cell, set()).add(n.kind)
    stdrx = re.compile(args.stdcell_regex, re.I)
    rows = []

    def tree(cell, level, count):
        if len(rows) > args.max_tree_rows:
            return
        bb = walker.cell_bbox(cell)
        kids = walker.expanded(cell)
        if level == 0:
            t = "top cell (die)"
        elif stdrx.search(cell.name):
            t = CELL + " (standard cell)"
        else:
            t = ", ".join(sorted(types.get(cell.name, {NA})))
        rows.append((level, cell, t, count, bb, walker.count_refs(cell)))
        grouped = OrderedDict()
        for _, ref, _, _, copies, _ in kids:
            grouped.setdefault(ref.cell.name, [ref.cell, 0])[1] += copies
        for name, (child, cnt) in grouped.items():
            tree(child, level + 1, cnt)

    tree(top, 0, 1)
    for r, (level, cell, t, cnt, bb, nk) in enumerate(rows, 2):
        hs.cell(r, 1, level).font = base
        prefix = "" if level == 0 else "└─ "
        c = hs.cell(r, 2, prefix + cell.name)
        c.font = Font(name=FONT, size=10, bold=(level <= 1))
        c.alignment = Alignment(indent=min(level * 2, 30))
        hs.cell(r, 3, t).font = base
        hs.cell(r, 4, cnt).font = base
        if bb:
            hs.cell(r, 5, round(bb[2] - bb[0], 4)).number_format = "0.0000"
            hs.cell(r, 6, round(bb[3] - bb[1], 4)).number_format = "0.0000"
        hs.cell(r, 7, nk).font = base
        kind = t.split(" (")[0] if t.split(" (")[0] in STYLE else None
        if kind and "," not in t:
            for cc in range(1, 8):
                hs.cell(r, cc).fill = pfill(STYLE[kind][0])
    end = len(rows) + 3
    hs.cell(end, 1, flattened).font = Font(name=FONT, italic=True, size=9)
    if len(rows) > args.max_tree_rows:
        hs.cell(end + 1, 1, f"Tree cut at {args.max_tree_rows} rows (--max-tree-rows).").font = \
            Font(name=FONT, italic=True, size=9)
    for c, w in zip("ABCDEFG", (7, 50, 30, 14, 14, 14, 16)):
        hs.column_dimensions[c].width = w
    hs.freeze_panes = "A2"

    # names the macros read (text constants, not data)
    wb.defined_names["MapDie"] = DefinedName("MapDie", attr_text=f'"{addr(*die_rect)}"')
    wb.defined_names["MapCore"] = DefinedName(
        "MapCore", attr_text=f'"{addr(*core_rect)}"' if core_rect else '""')

    return wb, button_cell


def flatten_note(top, nodes):
    if not top.references:
        return (f"Hierarchy: {top.name} contains no SREF/AREF, so the layout is flattened; "
                "no blocks, pads or cell names can be recovered.")
    real = [n for n in nodes if n.level == 1 and not n.region]
    if real and all(n.kind == CELL for n in real):
        return (f"Hierarchy: {top.name} holds only leaf/standard-cell references (flattened to "
                "cells); the logical modules they came from are not in the GDS.")
    return f"Hierarchy: {len([n for n in nodes if n.level == 1])} references directly under {top.name}."


def core_area(walker, nodes):
    inner = [n for n in nodes if n.level == 1 and n.kind != PAD]
    pads = [n for n in nodes if n.level == 1 and n.kind == PAD]
    if not inner or not pads:
        return None, ("Core area: not drawn — " + ("no I/O pads were found, so no core can be "
                      "told apart from the die" if not pads else "no non-pad references"))
    bb = (min(n.bbox[0] for n in inner), min(n.bbox[1] for n in inner),
          max(n.bbox[2] for n in inner), max(n.bbox[3] for n in inner))
    return bb, (f"Core area (dashed) = joint bounding box of the {len(inner)} non-pad references "
                f"directly under the top cell: ({fmt_um(bb[0])}, {fmt_um(bb[1])}) – "
                f"({fmt_um(bb[2])}, {fmt_um(bb[3])}) µm")


# --------------------------------------------------------------------------
# VBA source
# --------------------------------------------------------------------------
VBA_MODULE = r'''Attribute VB_Name = "FloorplanMacros"
Option Explicit
' Click-to-highlight for the floorplan written by gds_to_floorplan.py

Public Const MAP_SHEET As String = "Floorplan_Map"
Public Const LIST_SHEET As String = "Block_List"
Private Const COL_KEY As Long = %(COL_KEY)d
Private Const COL_AREAS As Long = %(COL_AREAS)d
Private Const COL_FILL As Long = %(COL_FILL)d
Private Const COL_STRIPE As Long = %(COL_STRIPE)d
Private Const COL_OUTLINE As Long = %(COL_OUTLINE)d
Private Const FIRST_ROW As Long = 2
Private mBusy As Boolean

Private Function HexColor(ByVal h As String) As Long
    If Len(h) <> 6 Then
        HexColor = RGB(255, 255, 255)
    Else
        HexColor = RGB(CLng("&H" & Mid$(h, 1, 2)), CLng("&H" & Mid$(h, 3, 2)), CLng("&H" & Mid$(h, 5, 2)))
    End If
End Function

Private Function ListData() As Variant
    Dim ws As Worksheet, lastR As Long
    Set ws = ThisWorkbook.Worksheets(LIST_SHEET)
    lastR = ws.Cells(ws.Rows.Count, COL_KEY).End(xlUp).Row
    If lastR < FIRST_ROW Then lastR = FIRST_ROW
    ListData = ws.Range(ws.Cells(FIRST_ROW, 1), ws.Cells(lastR, COL_OUTLINE)).Value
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

' mode 0 = own colors, 1 = selected (yellow), 2 = faded (light gray)
Private Sub PaintFill(ByVal map As Worksheet, ByVal areas As String, ByVal fillHex As String, _
                      ByVal striped As Boolean, ByVal mode As Long)
    Dim parts() As String, i As Long
    If Len(areas) = 0 Then Exit Sub
    parts = Split(areas, ";")
    For i = LBound(parts) To UBound(parts)
        If Len(parts(i)) > 0 Then
            With map.Range(parts(i)).Interior
                If mode = 1 Then
                    .Pattern = xlPatternSolid
                    .Color = RGB(255, 255, 0)
                ElseIf mode = 2 Then
                    .Pattern = xlPatternSolid
                    .Color = RGB(217, 217, 217)
                ElseIf striped Then
                    .Pattern = xlPatternLightHorizontal
                    .PatternColor = RGB(56, 118, 29)
                    .Color = HexColor(fillHex)
                Else
                    .Pattern = xlPatternSolid
                    .Color = HexColor(fillHex)
                End If
            End With
        End If
    Next i
End Sub

Private Function NameText(ByVal nm As String) As String
    On Error Resume Next
    NameText = CStr(Application.Evaluate(ThisWorkbook.Names(nm).RefersTo))
End Function

' Repaint every drawn block; selRow > 0 marks that Block_List row as selected.
Private Sub Repaint(ByVal selRow As Long)
    Dim d As Variant, i As Long, map As Worksheet, mode As Long, s As String
    Set map = ThisWorkbook.Worksheets(MAP_SHEET)
    d = ListData()
    For i = 1 To UBound(d, 1)
        If Len(CStr(d(i, COL_AREAS))) > 0 Then
            If selRow = 0 Then
                mode = 0
            ElseIf i + FIRST_ROW - 1 = selRow Then
                mode = 1
            Else
                mode = 2
            End If
            PaintFill map, CStr(d(i, COL_AREAS)), CStr(d(i, COL_FILL)), (CStr(d(i, COL_STRIPE)) = "1"), mode
        End If
    Next i
    ' thin black outlines (as drawn by the script), parents before children
    For i = 1 To UBound(d, 1)
        If Len(CStr(d(i, COL_OUTLINE))) > 0 Then
            map.Range(CStr(d(i, COL_OUTLINE))).BorderAround LineStyle:=xlContinuous, Weight:=xlThin, Color:=RGB(0, 0, 0)
        End If
    Next i
    s = NameText("MapCore")
    If Len(s) > 0 Then map.Range(s).BorderAround LineStyle:=xlDash, Weight:=xlMedium, Color:=RGB(0, 0, 0)
    s = NameText("MapDie")
    If Len(s) > 0 Then map.Range(s).BorderAround LineStyle:=xlContinuous, Weight:=xlThick, Color:=RGB(0, 0, 0)
    If selRow > 0 Then
        s = CStr(d(selRow - FIRST_ROW + 1, COL_OUTLINE))
        If Len(s) > 0 Then map.Range(s).BorderAround LineStyle:=xlContinuous, Weight:=xlThick, Color:=RGB(255, 0, 0)
    End If
End Sub

' Block_List sheet module calls this.
Public Sub OnListSelect(ByVal Target As Range)
    Dim ws As Worksheet, r As Long
    If mBusy Then Exit Sub
    If Target.CountLarge <> 1 Then Exit Sub
    r = Target.Row
    If r < FIRST_ROW Or Target.Column > COL_KEY Then Exit Sub
    Set ws = Target.Worksheet
    If Len(CStr(ws.Cells(r, COL_KEY).Value)) = 0 Then Exit Sub
    If Len(CStr(ws.Cells(r, COL_AREAS).Value)) = 0 Then
        Application.StatusBar = ws.Cells(r, 2).Value & " is not drawn: smaller than one map cell at this scale."
        Exit Sub
    End If
    BeginWork
    On Error GoTo Done
    Repaint r
    Application.StatusBar = "Highlighted " & ws.Cells(r, 1).Value & " (" & ws.Cells(r, 2).Value & ") on " & MAP_SHEET
Done:
    EndWork
End Sub

' Floorplan_Map sheet module calls this.
Public Sub OnMapSelect(ByVal Target As Range)
    Dim d As Variant, i As Long, j As Long, parts() As String, cell As Range, hit As Long
    Dim ws As Worksheet
    If mBusy Then Exit Sub
    Set cell = Target.Cells(1, 1)
    d = ListData()
    For i = 1 To UBound(d, 1)
        If Len(CStr(d(i, COL_AREAS))) > 0 Then
            parts = Split(CStr(d(i, COL_AREAS)), ";")
            For j = LBound(parts) To UBound(parts)
                If Not Intersect(Target.Worksheet.Range(parts(j)), cell) Is Nothing Then
                    hit = i + FIRST_ROW - 1
                    Exit For
                End If
            Next j
        End If
        If hit > 0 Then Exit For
    Next i
    If hit = 0 Then Exit Sub
    BeginWork
    On Error GoTo Done
    Repaint hit
    Set ws = ThisWorkbook.Worksheets(LIST_SHEET)
    Application.Goto ws.Cells(hit, 1), False
    ws.Range(ws.Cells(hit, 1), ws.Cells(hit, COL_KEY)).Select
Done:
    EndWork
End Sub

' "Reset Colors" button
Public Sub ResetColors()
    BeginWork
    On Error GoTo Done
    Repaint 0
    Application.StatusBar = False
Done:
    EndWork
End Sub

' Adds the "Reset Colors" buttons (runs when the workbook opens; safe to rerun).
Public Sub EnsureButtons()
    AddResetButton ThisWorkbook.Worksheets(MAP_SHEET), "%(MAP_BUTTON)s"
    AddResetButton ThisWorkbook.Worksheets(LIST_SHEET), "%(LIST_BUTTON)s"
End Sub

Private Sub AddResetButton(ByVal ws As Worksheet, ByVal anchor As String)
    Dim b As Object
    On Error Resume Next
    Set b = ws.Buttons("btnResetColors")
    On Error GoTo 0
    If b Is Nothing Then
        With ws.Range(anchor)
            Set b = ws.Buttons.Add(.Left, .Top, 110, 20)
        End With
        b.Name = "btnResetColors"
    End If
    b.Caption = "Reset Colors"
    b.OnAction = "ResetColors"
End Sub
'''

DOC_ATTRS = '''Attribute VB_Name = "%s"
Attribute VB_Base = "%s"
Attribute VB_GlobalNameSpace = False
Attribute VB_Creatable = False
Attribute VB_PredeclaredId = True
Attribute VB_Exposed = True
Attribute VB_TemplateDerived = False
Attribute VB_Customizable = True
'''
WORKBOOK_BASE = "0{00020819-0000-0000-C000-000000000046}"
SHEET_BASE = "0{00020820-0000-0000-C000-000000000046}"

SHEET_CODE = {
    "Sheet1": '''Private Sub Worksheet_SelectionChange(ByVal Target As Range)
    FloorplanMacros.OnMapSelect Target
End Sub
''',
    "Sheet2": '''Private Sub Worksheet_SelectionChange(ByVal Target As Range)
    FloorplanMacros.OnListSelect Target
End Sub
''',
    "Sheet3": "",
}
WORKBOOK_CODE = '''Private Sub Workbook_Open()
    FloorplanMacros.EnsureButtons
End Sub
'''


def vba_sources(map_button, list_button):
    std = VBA_MODULE % dict(COL_KEY=COL_KEY, COL_AREAS=COL_AREAS, COL_FILL=COL_FILL,
                            COL_STRIPE=COL_STRIPE, COL_OUTLINE=COL_OUTLINE,
                            MAP_BUTTON=map_button, LIST_BUTTON=list_button)
    mods = [("ThisWorkbook", "document", DOC_ATTRS % ("ThisWorkbook", WORKBOOK_BASE) + WORKBOOK_CODE)]
    for name, code in SHEET_CODE.items():
        mods.append((name, "document", DOC_ATTRS % (name, SHEET_BASE) + code))
    mods.append(("FloorplanMacros", "standard", std))
    return mods


# --------------------------------------------------------------------------
# vbaProject.bin  (MS-OVBA in an MS-CFB container)
# --------------------------------------------------------------------------
def ovba_compress(data: bytes) -> bytes:
    """MS-OVBA 2.4.1 compression."""
    out = bytearray(b"\x01")
    for start in range(0, len(data), 4096):
        chunk = data[start:start + 4096]
        body = _compress_chunk(chunk)
        if len(body) > 4094:
            if len(chunk) != 4096:
                raise ValueError("incompressible final chunk")
            out += struct.pack("<H", 0x3000 | 4095) + chunk           # raw chunk
        else:
            out += struct.pack("<H", 0x8000 | 0x3000 | (len(body) + 2 - 3)) + body
    return bytes(out)


def _compress_chunk(chunk: bytes) -> bytes:
    out = bytearray()
    n = len(chunk)
    index = {}
    d = 0

    def remember(p):
        if p + 3 <= n:
            index.setdefault(chunk[p:p + 3], []).append(p)

    while d < n:
        flag_pos = len(out)
        out.append(0)
        flags = 0
        for bit in range(8):
            if d >= n:
                break
            bitcount = max((d - 1).bit_length(), 4) if d > 0 else 4
            max_len = (0xFFFF >> bitcount) + 3
            best_len, best_off = 0, 0
            if d + 3 <= n:
                for c in reversed(index.get(chunk[d:d + 3], [])):
                    ln = 0
                    while ln < max_len and d + ln < n and chunk[c + ln] == chunk[d + ln]:
                        ln += 1
                    if ln > best_len:
                        best_len, best_off = ln, d - c
                        if ln == max_len:
                            break
            if best_len >= 3:
                token = ((best_off - 1) << (16 - bitcount)) | (best_len - 3)
                out += struct.pack("<H", token)
                flags |= 1 << bit
                for p in range(d, d + best_len):
                    remember(p)
                d += best_len
            else:
                out.append(chunk[d])
                remember(d)
                d += 1
        out[flag_pos] = flags
    return bytes(out)


def _rec(rid, data=b""):
    return struct.pack("<HI", rid, len(data)) + data


def _dir_stream(modules, cp="cp1252"):
    u = lambda s: s.encode("utf-16-le")
    m = lambda s: s.encode(cp)
    out = bytearray()
    out += _rec(0x0001, struct.pack("<I", 1))                 # SYSKIND win32
    out += _rec(0x0002, struct.pack("<I", 0x409))             # LCID
    out += _rec(0x0014, struct.pack("<I", 0x409))             # LCIDINVOKE
    out += _rec(0x0003, struct.pack("<H", 1252))              # CODEPAGE
    out += _rec(0x0004, m("VBAProject"))                      # NAME
    out += _rec(0x0005) + _rec(0x0040)                        # DOCSTRING (+unicode)
    out += _rec(0x0006) + _rec(0x003D)                        # HELPFILEPATH
    out += _rec(0x0007, struct.pack("<I", 0))                 # HELPCONTEXT
    out += _rec(0x0008, struct.pack("<I", 0))                 # LIBFLAGS
    out += struct.pack("<HIIH", 0x0009, 4, 1, 0)              # VERSION (special layout)
    out += _rec(0x000C) + _rec(0x003C)                        # CONSTANTS
    # reference to OLE Automation (stdole), as Excel writes it
    libid = m("*\\G{00020430-0000-0000-C000-000000000046}#2.0#0#"
              "C:\\Windows\\System32\\stdole2.tlb#OLE Automation")
    out += _rec(0x0016, m("stdole")) + _rec(0x003E, u("stdole"))
    reg = struct.pack("<I", len(libid)) + libid + struct.pack("<IH", 0, 0)
    out += _rec(0x000D, reg)
    out += _rec(0x000F, struct.pack("<H", len(modules)))      # MODULES count
    out += _rec(0x0013, struct.pack("<H", 0xFFFF))            # PROJECTCOOKIE
    for name, kind, _ in modules:
        out += _rec(0x0019, m(name))
        out += _rec(0x0047, u(name))
        out += _rec(0x001A, m(name)) + _rec(0x0032, u(name))
        out += _rec(0x001C) + _rec(0x0048)
        out += _rec(0x0031, struct.pack("<I", 0))             # source starts at offset 0
        out += _rec(0x001E, struct.pack("<I", 0))
        out += _rec(0x002C, struct.pack("<H", 0xFFFF))
        out += _rec(0x0021 if kind == "standard" else 0x0022)
        out += _rec(0x002B)
    out += _rec(0x0010)
    return bytes(out)


def _encrypt(data: bytes, proj_id: str, seed: int = 0x07) -> str:
    """MS-OVBA 2.4.3 data encryption (used for CMG / DPB / GC)."""
    version = 2
    proj_key = sum(proj_id.encode("ascii")) & 0xFF
    out = bytearray([seed, version ^ seed, proj_key ^ seed])
    unenc1, enc1, enc2 = proj_key, proj_key ^ seed, version ^ seed
    ignored = (seed & 6) // 2
    payload = bytes([0] * ignored) + struct.pack("<I", len(data)) + data
    for b in payload:
        e = b ^ ((enc2 + unenc1) & 0xFF)
        out.append(e)
        enc2, enc1, unenc1 = enc1, e, b
    return out.hex().upper()


def _project_stream(modules, proj_id):
    lines = [f'ID="{proj_id}"']
    for name, kind, _ in modules:
        lines.append(f"Document={name}/&H00000000" if kind == "document" else f"Module={name}")
    cmg = _encrypt(struct.pack("<I", 0), proj_id, 0x15)   # protection state: none
    dpb = _encrypt(bytes([0]), proj_id, 0x23)              # no password
    gc = _encrypt(bytes([0xFF]), proj_id, 0x31)            # project visible
    lines += ['Name="VBAProject"', 'HelpContextID="0"', 'VersionCompatible32="393222000"',
              f'CMG="{cmg}"', f'DPB="{dpb}"', f'GC="{gc}"',
              "", "[Host Extender Info]",
              "&H00000001={3832D640-CF90-11CF-8E43-00A0C911005A};VBE;&H00000000",
              "", "[Workspace]"]
    for name, _, _ in modules:
        lines.append(f"{name}=0, 0, 0, 0, C")
    return ("\r\n".join(lines) + "\r\n").encode("cp1252")


def _projectwm(modules):
    out = bytearray()
    for name, _, _ in modules:
        out += name.encode("cp1252") + b"\x00" + name.encode("utf-16-le") + b"\x00\x00"
    return bytes(out + b"\x00\x00")


def build_vba_project(modules) -> bytes:
    proj_id = "{" + str(uuid.uuid4()).upper() + "}"
    vba = OrderedDict()
    vba["_VBA_PROJECT"] = b"\xCC\x61\xFF\xFF\x00\x00\x00"   # version 0xFFFF: Excel recompiles
    vba["dir"] = ovba_compress(_dir_stream(modules))
    for name, _, src in modules:
        vba[name] = ovba_compress(src.replace("\r\n", "\n").replace("\n", "\r\n").encode("cp1252"))
    tree = {"PROJECT": _project_stream(modules, proj_id), "PROJECTwm": _projectwm(modules),
            "VBA": vba}
    return cfb_write(tree)


# ---- MS-CFB writer (version 3, 512-byte sectors) ----
ENDOFCHAIN, FREESECT, FATSECT, NOSTREAM = 0xFFFFFFFE, 0xFFFFFFFF, 0xFFFFFFFD, 0xFFFFFFFF


def cfb_write(tree) -> bytes:
    # flatten into directory entries: [name, type, data, children]
    entries = [["Root Entry", 5, None, []]]

    def add(parent_idx, content):
        for name, val in content.items():
            idx = len(entries)
            if isinstance(val, dict):
                entries.append([name, 1, None, []])
                entries[parent_idx][3].append(idx)
                add(idx, val)
            else:
                entries.append([name, 2, val, []])
                entries[parent_idx][3].append(idx)

    add(0, tree)

    sectors = []          # list of 512-byte blocks
    fat = []

    def alloc(data):
        if not data:
            return ENDOFCHAIN
        first = len(sectors)
        n = (len(data) + 511) // 512
        for k in range(n):
            sectors.append(data[k * 512:(k + 1) * 512].ljust(512, b"\x00"))
            fat.append(first + k + 1 if k < n - 1 else ENDOFCHAIN)
        return first

    start, size = {}, {}
    mini = bytearray()
    minifat = []
    for i, (name, typ, data, _) in enumerate(entries):
        if typ != 2:
            continue
        size[i] = len(data)
        if len(data) >= 4096:
            start[i] = alloc(data)
        elif data:
            first = len(mini) // 64
            n = (len(data) + 63) // 64
            mini += data.ljust(n * 64, b"\x00")
            for k in range(n):
                minifat.append(first + k + 1 if k < n - 1 else ENDOFCHAIN)
            start[i] = first
        else:
            start[i] = ENDOFCHAIN
    root_start = alloc(bytes(mini)) if mini else ENDOFCHAIN
    mf_bytes = b"".join(struct.pack("<I", v) for v in minifat)
    mf_bytes += b"\xff" * ((-len(mf_bytes)) % 512)
    minifat_start = alloc(mf_bytes) if minifat else ENDOFCHAIN
    n_minifat = len(mf_bytes) // 512 if minifat else 0

    # red-black tree as a balanced binary tree, all nodes black
    def key(idx):
        nm = entries[idx][0]
        return (len(nm), nm.upper())

    left = {i: NOSTREAM for i in range(len(entries))}
    right = dict(left)
    child = dict(left)

    def bst(ids):
        if not ids:
            return NOSTREAM
        mid = len(ids) // 2
        left[ids[mid]] = bst(ids[:mid])
        right[ids[mid]] = bst(ids[mid + 1:])
        return ids[mid]

    for i, e in enumerate(entries):
        if e[3]:
            child[i] = bst(sorted(e[3], key=key))

    dir_bytes = bytearray()
    for i, (name, typ, data, _) in enumerate(entries):
        nm = (name + "\x00").encode("utf-16-le")
        if typ == 5:
            st, sz = root_start, len(mini)
        elif typ == 1:
            st, sz = 0, 0
        else:
            st, sz = start[i], size[i]
        dir_bytes += nm.ljust(64, b"\x00") + struct.pack("<HBB", len(nm), typ, 1)
        dir_bytes += struct.pack("<III", left[i], right[i], child[i])
        dir_bytes += b"\x00" * 16 + struct.pack("<I", 0) + b"\x00" * 16
        dir_bytes += struct.pack("<IQ", st, sz)
    while len(dir_bytes) % 512:
        dir_bytes += (b"\x00" * 64 + struct.pack("<HBB", 0, 0, 0)
                      + struct.pack("<III", NOSTREAM, NOSTREAM, NOSTREAM) + b"\x00" * 44)
    dir_start = alloc(bytes(dir_bytes))

    # FAT sectors go last; they must also describe themselves
    n_fat = 1
    while (len(sectors) + n_fat) > n_fat * 128:
        n_fat += 1
    fat_start = len(sectors)
    fat += [FATSECT] * n_fat
    fat += [FREESECT] * (n_fat * 128 - len(fat))
    fat_bytes = b"".join(struct.pack("<I", v) for v in fat)
    for k in range(n_fat):
        sectors.append(fat_bytes[k * 512:(k + 1) * 512])
    if n_fat > 109:
        raise ValueError("vbaProject too large for this simple CFB writer")
    difat = [fat_start + k for k in range(n_fat)] + [FREESECT] * (109 - n_fat)

    hdr = bytearray()
    hdr += bytes.fromhex("D0CF11E0A1B11AE1") + b"\x00" * 16
    hdr += struct.pack("<HHHHH", 0x003E, 0x0003, 0xFFFE, 9, 6) + b"\x00" * 6
    hdr += struct.pack("<IIII", 0, n_fat, dir_start, 0)
    hdr += struct.pack("<IIIII", 4096, minifat_start, n_minifat, ENDOFCHAIN, 0)
    hdr += b"".join(struct.pack("<I", v) for v in difat)
    assert len(hdr) == 512
    return bytes(hdr) + b"".join(sectors)


def vba_archive(vba_bin: bytes) -> zipfile.ZipFile:
    """In-memory package openpyxl merges into the .xlsm (bin + content type + rels)."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("xl/vbaProject.bin", vba_bin)
        z.writestr("[Content_Types].xml",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="bin" ContentType="application/vnd.ms-office.vbaProject"/>'
                   '<Override PartName="/xl/vbaProject.bin" '
                   'ContentType="application/vnd.ms-office.vbaProject"/></Types>')
        z.writestr("_rels/.rels",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
                   'relationships"></Relationships>')
    buf.seek(0)
    return zipfile.ZipFile(buf, "r")


# --------------------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gds", nargs="?")
    ap.add_argument("top_cell", nargs="?", help="top cell (default: the only top-level cell)")
    ap.add_argument("-o", "--out", default="floorplan.xlsm")
    ap.add_argument("--scale", type=float, help="µm per Excel cell (default: auto, ~150 cells)")
    ap.add_argument("--target-cells", type=int, default=150)
    ap.add_argument("--stdcell-regex", default=DEFAULT_STDCELL)
    ap.add_argument("--min-region-cells", type=int, default=20)
    ap.add_argument("--fixed-area-pct", type=float, default=2.0)
    ap.add_argument("--pad-band-pct", type=float, default=10.0)
    ap.add_argument("--max-tree-rows", type=int, default=20000)
    ap.add_argument("--max-aref-expand", type=int, default=100,
                    help="AREFs with more copies stay one row (default 100)")
    ap.add_argument("--print-vba", action="store_true", help="print the VBA source and exit")
    args = ap.parse_args(argv)

    if args.print_vba:
        for name, _, src in vba_sources("<map cell>", "V1"):
            print(f"'===== {name} =====")
            print(src)
        return

    if not args.gds:
        ap.error("the GDS file is required")
    if not args.out.lower().endswith(".xlsm"):
        sys.exit("output must end in .xlsm")
    lib = gdstk.read_gds(args.gds, unit=1e-6)        # all coordinates in µm
    raw_unit = gdstk.gds_units(args.gds)[0]
    tops = lib.top_level()
    if args.top_cell:
        cands = [c for c in lib.cells if isinstance(c, gdstk.Cell) and c.name == args.top_cell]
        if not cands:
            sys.exit(f"cell {args.top_cell!r} not in {args.gds}; top-level cells: "
                     + ", ".join(c.name for c in tops))
        top = cands[0]
    elif len(tops) == 1:
        top = tops[0]
    else:
        sys.exit("several top-level cells, name one: " + ", ".join(c.name for c in tops))
    if top.bounding_box() is None:
        sys.exit(f"{top.name} is empty")

    walker = Walker(top, args)
    nodes = walker.walk()
    core = core_area(walker, nodes)
    die = walker.die
    span = max(die[2] - die[0], die[3] - die[1])
    scale = args.scale or next((s for s in NICE if span / s <= args.target_cells), NICE[-1])
    grid = Grid(die, scale)
    if grid.ncols > 3000 or grid.nrows > 3000:
        sys.exit(f"map would be {grid.ncols} x {grid.nrows} cells; use a larger --scale")

    wb, map_button = build_workbook(args.gds, top, raw_unit, walker, nodes, grid, core, args)
    list_button = addr(1, COL_OUTLINE + 2)
    wb.vba_archive = vba_archive(build_vba_project(vba_sources(map_button, list_button)))
    wb.save(args.out)

    counts = {}
    for n in nodes:
        counts[n.kind] = counts.get(n.kind, 0) + 1
    print(f"{top.name}: die {fmt_um(die[2]-die[0])} x {fmt_um(die[3]-die[1])} µm, "
          f"{len(nodes)} rows ({', '.join(f'{v} {k}' for k, v in counts.items())}), "
          f"map {grid.ncols} x {grid.nrows} cells at {scale:g} µm")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
