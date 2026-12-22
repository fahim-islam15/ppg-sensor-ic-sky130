"""Minimal sky130A layout generator for magic.

All coordinates are integers in nm (must be multiples of 5).
Each Cell is written as a magic Tcl script that paints rectangles, places
subcells by origin and saves <name>.mag.
"""
import os

MAG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'magic')


def um(v):
    return f"{v//5}"


ORDER = {'nwell': 0,
         'ndiff': 1, 'pdiff': 1, 'mvndiff': 1, 'psd': 1, 'nsd': 1, 'mvpsd': 1,
         'poly': 2, 'nfet': 3, 'pfet': 3, 'nfetlvt': 3, 'pfetlvt': 3, 'mvnfet': 3,
         'xpc': 3, 'uhrpoly': 3,
         'ndc': 4, 'pdc': 4, 'mvndc': 4, 'psc': 4, 'nsc': 4, 'mvpsc': 4, 'pc': 4,
         'li': 5, 'mcon': 6, 'm1': 7, 'via1': 8, 'm2': 9, 'via2': 10, 'm3': 11,
         'mimcap': 12, 'mimcc': 13, 'via3': 13, 'm4': 14, 'via4': 15, 'm5': 16,
         'glass': 17}


class Pin:
    """A pin on the top edge of a macro: vertical strip [x1,x2] on `layer`."""

    def __init__(self, net, x1, x2, layer='m1'):
        self.net, self.x1, self.x2, self.layer = net, x1, x2, layer

    def moved(self, dx):
        return Pin(self.net, self.x1 + dx, self.x2 + dx, self.layer)

    def __repr__(self):
        return f"Pin({self.net},{self.x1},{self.x2},{self.layer})"


class Cell:
    def __init__(self, name):
        self.name = name
        self.rects = []      # (layer, x1, y1, x2, y2)
        self.labels = []     # (layer, x1, y1, x2, y2, text, is_port)
        self.uses = []       # (cell, x, y)
        self.pins = []       # top-edge pins
        self.bbox = None     # (x1, y1, x2, y2) set explicitly or computed

    # -- drawing ---------------------------------------------------------
    def rect(self, layer, x1, y1, x2, y2):
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for v in (x1, y1, x2, y2):
            assert v % 5 == 0, (self.name, layer, x1, y1, x2, y2)
        if x2 > x1 and y2 > y1:
            self.rects.append((layer, x1, y1, x2, y2))

    def label(self, layer, x1, y1, x2, y2, text, port=False):
        self.labels.append((layer, x1, y1, x2, y2, text, port))

    def place(self, cell, x, y):
        """Place subcell so that its bbox lower-left is at (x, y)."""
        bx, by = cell.bbox[0], cell.bbox[1]
        self.uses.append((cell, x - bx, y - by))
        return (x - bx, y - by)

    def compute_bbox(self):
        xs1, ys1, xs2, ys2 = [], [], [], []
        for (_, x1, y1, x2, y2) in self.rects:
            xs1.append(x1); ys1.append(y1); xs2.append(x2); ys2.append(y2)
        for (c, x, y) in self.uses:
            b = c.bbox
            xs1.append(b[0] + x); ys1.append(b[1] + y)
            xs2.append(b[2] + x); ys2.append(b[3] + y)
        return (min(xs1), min(ys1), max(xs2), max(ys2))

    # -- output ----------------------------------------------------------
    def tcl(self):
        out = [f"load {self.name} -silent", "select top cell", "erase *",
               "snap internal"]
        # paint wells first, then diffusion/poly, contacts, metals
        for (layer, x1, y1, x2, y2) in sorted(self.rects, key=lambda r: ORDER.get(r[0], 50)):
            out.append(f"box values {um(x1)} {um(y1)} {um(x2)} {um(y2)}")
            out.append(f"paint {layer}")
        for (c, x, y) in self.uses:
            out.append(f"getcell {c.name} child 0 0 parent {um(x)} {um(y)}")
        for i, (layer, x1, y1, x2, y2, text, port) in enumerate(self.labels):
            out.append(f"box values {um(x1)} {um(y1)} {um(x2)} {um(y2)}")
            out.append(f"label {text} FreeSans 0.3um 0 0 0 c {layer}")
            if port:
                out.append(f"port make {i+1}")
        out.append("select clear")
        out.append(f"save {self.name}")
        return "\n".join(out) + "\n"


class Lib:
    """Collects cells in dependency order and writes a build script."""

    def __init__(self):
        self.cells = []
        self.names = set()

    def add(self, cell):
        if cell.name in self.names:
            return cell
        for (c, _, _) in cell.uses:
            self.add(c)
        self.cells.append(cell)
        self.names.add(cell.name)
        return cell

    def write(self, path):
        with open(path, 'w') as f:
            f.write("drc off\n")
            for c in self.cells:
                f.write(c.tcl())
            f.write("quit -noprompt\n")
