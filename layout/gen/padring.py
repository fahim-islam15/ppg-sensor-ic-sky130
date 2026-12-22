"""Simple pad ring: 80x80 um bond pads (m3/m4/m5 stack + glass opening),
ESD diodes (p+/nwell to vdda, n+/psub to vssa) under concentric m5
supply rails, and two-layer (m3 vertical / m4 horizontal) routing from the
core's top-edge pins to the pads."""
from lay import Cell

PADW = 100000      # pad cell pitch (x)
PADH = 120000      # pad cell depth (y); y=PADH is the inner (core) edge
# rail bands measured from the inner edge of the pad cells
VSS_RAIL = (8000, 18000)
VDD_RAIL = (22000, 32000)


def _stack_to_m5(c, x1, y1, x2, y2):
    """m1 -> m5 via stack on rect (must be >= 2.2 um wide)."""
    c.rect('m1', x1, y1, x2, y2)
    c.rect('via1', x1 + 100, y1 + 100, x2 - 100, y2 - 100)
    c.rect('m2', x1, y1, x2, y2)
    c.rect('via2', x1 + 100, y1 + 100, x2 - 100, y2 - 100)
    c.rect('m3', x1, y1, x2, y2)
    c.rect('via3', x1 + 100, y1 + 100, x2 - 100, y2 - 100)
    c.rect('m4', x1, y1, x2, y2)
    c.rect('via4', x1 + 200, y1 + 200, x2 - 200, y2 - 200)
    c.rect('m5', x1, y1, x2, y2)


def _diode(c, kind, x0, y0, xstrip):
    """ESD diode 12 x 2 um at (x0, y0). kind 'p' (pdiode in nwell, tap=nsd)
    or 'n' (ndiode in psub, tap=psd). Diode terminal -> m2 lateral to the
    signal strip at xstrip; tap ring -> stack up to the m5 rail above."""
    dl, dc, tap, tc = (('pdiode', 'pdiodec', 'nsd', 'nsc') if kind == 'p'
                       else ('ndiode', 'ndiodec', 'psd', 'psc'))
    L, H = 12000, 2000
    c.rect(dl, x0, y0, x0 + L, y0 + H)
    c.rect(dc, x0 + 200, y0 + 200, x0 + L - 200, y0 + H - 200)
    c.rect('li', x0 + 200, y0 + 120, x0 + L - 200, y0 + H - 120)
    c.rect('mcon', x0 + 300, y0 + 300, x0 + L - 300, y0 + H - 300)
    c.rect('m1', x0 + 200, y0 + 200, x0 + L - 200, y0 + H - 200)
    c.rect('via1', x0 + L - 2000, y0 + 400, x0 + L - 400, y0 + H - 400)
    c.rect('m2', x0 + L - 2100, y0 + 300, xstrip + 1100, y0 + H - 300)
    # tap ring
    o = (x0 - 1100, y0 - 1100, x0 + L + 1100, y0 + H + 1100)
    bars = [(o[0], o[1], o[0] + 600, o[3]), (o[2] - 600, o[1], o[2], o[3]),
            (o[0], o[1], o[2], o[1] + 600), (o[0], o[3] - 600, o[2], o[3])]
    for (a, b, cc, d) in bars:
        c.rect(tap, a, b, cc, d)
    for (a, b, cc, d) in bars:
        c.rect(tc, a + 215, b + 215, cc - 215, d - 215)
        c.rect('li', a + 135, b + 135, cc - 135, d - 135)
    # m1 only on the left bar (+ stack area further left)
    c.rect('mcon', o[0] + 215, o[1] + 215, o[0] + 385, o[3] - 215)
    c.rect('m1', o[0] + 155, o[1] + 155, o[0] + 445, o[3] - 155)
    _stack_to_m5(c, o[0] - 2600, o[1] - 400, o[0] + 445, o[3] + 400)
    if kind == 'p':
        c.rect('nwell', o[0] - 400, o[1] - 400, o[2] + 400, o[3] + 400)


def pad_cell(name, kind, sw=2000):
    """kind: 'sig' (both diodes), 'sign' (n diode only), 'vdda', 'vssa'.
    Bottom-side orientation: pad at the bottom, core above (y = PADH).
    sw = width of the m3/m4 entry strip at x = PADW/2."""
    c = Cell(name)
    # pad stack
    c.rect('m3', 10000, 0, 90000, 80000)
    c.rect('via3', 10500, 500, 89500, 79500)
    c.rect('m4', 10000, 0, 90000, 80000)
    c.rect('via4', 11000, 1000, 89000, 79000)
    c.rect('m5', 10000, 0, 90000, 80000)
    c.rect('glass', 15000, 5000, 85000, 75000)
    # entry strip (m3 + m4) from the pad to the inner edge
    xs1, xs2 = PADW // 2 - sw // 2, PADW // 2 + sw // 2
    c.rect('m3', xs1, 79000, xs2, PADH)
    c.rect('m4', xs1, 79000, xs2, PADH)
    c.rect('via3', xs1 + 100, 81000, xs2 - 100, PADH - 1000)
    yvss = PADH - (VSS_RAIL[0] + VSS_RAIL[1]) // 2
    yvdd = PADH - (VDD_RAIL[0] + VDD_RAIL[1]) // 2
    if kind in ('sig', 'sign'):
        # n diode under the vss rail, p diode under the vdd rail
        _diode(c, 'n', 20000, yvss - 1000, xs1 + 500)
        c.rect('via2', xs1 + 100, yvss - 700, xs1 + min(1500, sw - 100), yvss + 700)
        if kind == 'sig':
            _diode(c, 'p', 20000, yvdd - 1000, xs1 + 500)
            c.rect('via2', xs1 + 100, yvdd - 700, xs1 + min(1500, sw - 100), yvdd + 700)
    elif kind == 'vdda':
        y1, y2 = PADH - VDD_RAIL[1], PADH - VDD_RAIL[0]
        c.rect('m5', 40000, 79000, 60000, y2)
    elif kind == 'vssa':
        y1, y2 = PADH - VSS_RAIL[1], PADH - VSS_RAIL[0]
        c.rect('m4', 40000, 79000, 60000, y2)
        c.rect('via4', 40500, y1 + 500, 59500, y2 - 500)
        c.rect('m5', 40000, y1, 60000, y2)
    c.bbox = (0, 0, PADW, PADH)
    c.entry = (PADW // 2, PADH, sw)
    return c


def rotate(cell, k, name):
    """Return a flat copy of cell rotated k*90 deg counter-clockwise, with
    its bbox moved to (0,0). Also transforms cell.entry -> (x, y)."""
    def tr(x, y):
        for _ in range(k % 4):
            x, y = -y, x
        return x, y
    b = cell.bbox
    corners = [tr(b[0], b[1]), tr(b[2], b[3])]
    ox = min(p[0] for p in corners)
    oy = min(p[1] for p in corners)
    n = Cell(name)
    for (layer, x1, y1, x2, y2) in cell.rects:
        a = tr(x1, y1)
        bb = tr(x2, y2)
        n.rect(layer, a[0] - ox, a[1] - oy, bb[0] - ox, bb[1] - oy)
    a = tr(b[0], b[1]); bb = tr(b[2], b[3])
    n.bbox = (0, 0, abs(bb[0] - a[0]), abs(bb[1] - a[1]))
    ex, ey = tr(cell.entry[0], cell.entry[1])
    n.entry = (ex - ox, ey - oy, cell.entry[2])
    return n
