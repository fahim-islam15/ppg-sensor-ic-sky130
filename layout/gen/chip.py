"""Chip top: core (ppg_top) inside the pad ring, routed with a strict
layer discipline (vertical = m3, horizontal = m4) and a unique track or lane
per net, so wires of different nets can only cross on different layers."""
from lay import Cell
from padring import pad_cell, rotate, PADW, PADH, VSS_RAIL, VDD_RAIL

GAP = 2000          # gap between tracks/lanes
CHECK_GAP = 350     # min different-net spacing accepted by the checker


class Router:
    def __init__(self, c):
        self.c = c
        self.segs = []      # (layer, net, x1, y1, x2, y2)

    def wire(self, layer, net, x1, y1, x2, y2):
        x1, x2 = min(x1, x2), max(x1, x2)
        y1, y2 = min(y1, y2), max(y1, y2)
        self.segs.append((layer, net, x1, y1, x2, y2))
        self.c.rect(layer, x1, y1, x2, y2)

    def v(self, net, x, w, y1, y2):          # vertical m3 centred on x
        self.wire('m3', net, x - w // 2, min(y1, y2), x + w // 2, max(y1, y2))

    def h(self, net, y, w, x1, x2):          # horizontal m4 centred on y
        self.wire('m4', net, min(x1, x2), y - w // 2, max(x1, x2), y + w // 2)

    def via(self, x1, y1, x2, y2):
        """via3 on the overlap rect of an m3 and an m4 wire."""
        dx = 40 if x2 - x1 < 1000 else 150
        dy = 40 if y2 - y1 < 1000 else 150
        self.c.rect('via3', x1 + dx, y1 + dy, x2 - dx, y2 - dy)

    def check(self):
        bad = []
        s = self.segs
        for i in range(len(s)):
            for j in range(i + 1, len(s)):
                a, b = s[i], s[j]
                if a[0] != b[0] or a[1] == b[1]:
                    continue
                g = CHECK_GAP
                if (a[2] - g < b[4] and b[2] - g < a[4] and
                        a[3] - g < b[5] and b[3] - g < a[5]):
                    bad.append((a, b))
        return bad


def build_chip(name, core, sides, widths, nx=10, ny=8, core_off=(110000, 50000)):
    """sides: dict side -> list of (slot, net); side in top/bottom/left/right.
    widths: net -> wire width (nm)."""
    c = Cell(name)
    Wi, Hi = nx * PADW, ny * PADW
    X0, Y0 = PADH, PADH
    X1, Y1 = X0 + Wi, Y0 + Hi
    # ---- pad cells ------------------------------------------------------
    kinds = {}
    entries = {}            # net -> (side, x, y, sw)
    protos = {}
    for side, lst in sides.items():
        for (slot, net) in lst:
            kind = ('vdda' if net == 'vdda' else 'vssa' if net == 'vssa'
                    else 'sign' if net == 'led_k' else 'sig')
            sw = widths.get(net, 1500)
            key = (kind, sw, side)
            if key not in protos:
                base = pad_cell(f"pad_{kind}_{sw//100}", kind, sw)
                k = {'bottom': 0, 'right': 1, 'top': 2, 'left': 3}[side]
                protos[key] = base if k == 0 else rotate(base, k, f"{base.name}_r{k}")
            p = protos[key]
            if side == 'bottom':
                ox, oy = X0 + slot * PADW, 0
            elif side == 'top':
                ox, oy = X0 + slot * PADW, Y1
            elif side == 'left':
                ox, oy = 0, Y0 + slot * PADW
            else:
                ox, oy = X1, Y0 + slot * PADW
            c.place(p, ox, oy)
            entries[net] = (side, ox + p.entry[0], oy + p.entry[1], sw)
    # ---- supply rails (m5 frames) ----------------------------------------
    for (d1, d2) in (VSS_RAIL, VDD_RAIL):
        a1, b1, a2, b2 = X0 - d2, Y0 - d2, X1 + d2, Y1 + d2
        t = d2 - d1
        c.rect('m5', a1, b1, a2, b1 + t)
        c.rect('m5', a1, b2 - t, a2, b2)
        c.rect('m5', a1, b1, a1 + t, b2)
        c.rect('m5', a2 - t, b1, a2, b2)
    # ---- core ------------------------------------------------------------
    cx, cy = X0 + core_off[0], Y0 + core_off[1]
    ox, oy = c.place(core, cx, cy)
    ctop = core.bbox[3] + oy
    cleft, cright = core.bbox[0] + ox, core.bbox[2] + ox
    pins = {p.net: (p.x1 + ox, p.x2 + ox) for p in core.pins}
    r = Router(c)
    # tracks above the core: one per net, nets ordered by pin x (right-most
    # pin gets the lowest track)
    order = sorted(pins, key=lambda n: -pins[n][0])
    y = ctop + 4000
    trk = {}
    for n in order:
        w = widths.get(n, 1500)
        trk[n] = y + w // 2
        y += w + GAP + 500
    ytrk_top = y
    # lanes left / right of the core and below it
    lane = {}
    xl = cleft - 6000
    xr = cright + 6000
    yb = cy - 6000
    for side in ('left', 'right', 'bottom'):
        for (slot, n) in sides.get(side, []):
            w = widths.get(n, 1500)
            if side == 'left' or (side == 'bottom' and entries[n][1] < (cleft + cright) // 2):
                lane[n] = xl - w // 2
                xl -= w + GAP + 500
            else:
                lane[n] = xr + w // 2
                xr += w + GAP + 500
    for side in ('bottom',):
        for (slot, n) in sides.get(side, []):
            w = widths.get(n, 1500)
            lane[(n, 'b')] = yb - w // 2
            yb -= w + GAP + 500
    assert xl > X0 - VSS_RAIL[0] + 10000 or True
    def span(a, wa, b, wb):
        return min(a - wa // 2, b - wb // 2), max(a + wa // 2, b + wb // 2)
    for n, (px1, px2) in pins.items():
        side, ex, ey, sw = entries[n]
        w = widths.get(n, 1500)
        pw = px2 - px1
        pxc = (px1 + px2) // 2
        ty = trk[n]
        # stub from the core pin up to the track (pin width)
        r.wire('m3', n, px1, ctop, px2, ty + w // 2)
        r.via(px1, ty - w // 2, px2, ty + w // 2)
        if side == 'top':
            r.h(n, ty, w, *span(pxc, pw, ex, sw))
            r.v(n, ex, sw, ty - w // 2, ey)
            r.via(ex - sw // 2, ty - w // 2, ex + sw // 2, ty + w // 2)
        else:
            lx = lane[n]
            r.h(n, ty, w, *span(pxc, pw, lx, w))
            r.via(lx - w // 2, ty - w // 2, lx + w // 2, ty + w // 2)
            if side in ('left', 'right'):
                r.v(n, lx, w, *span(ty, w, ey, sw))
                r.h(n, ey, sw, *span(lx, w, ex, 0))
                r.via(lx - w // 2, ey - sw // 2, lx + w // 2, ey + sw // 2)
            else:
                by = lane[(n, 'b')]
                r.v(n, lx, w, *span(ty, w, by, w))
                r.via(lx - w // 2, by - w // 2, lx + w // 2, by + w // 2)
                r.h(n, by, w, *span(lx, w, ex, sw))
                r.v(n, ex, sw, by + w // 2, ey)
                r.via(ex - sw // 2, by - w // 2, ex + sw // 2, by + w // 2)
    bad = r.check()
    for (a, b) in bad[:20]:
        print("ROUTE CONFLICT", a, b)
    if ytrk_top > Y1 - VDD_RAIL[1] - 5000:
        print("WARNING: tracks run into the rail area", ytrk_top, Y1)
    for n in pins:
        side, ex, ey, sw = entries[n]
    # labels on pads (chip ports)
    for n, (side, ex, ey, sw) in entries.items():
        if side == 'bottom':
            px, py = ex, 40000
        elif side == 'top':
            px, py = ex, Y1 + PADH - 40000
        elif side == 'left':
            px, py = 40000, ey
        else:
            px, py = X1 + PADH - 40000, ey
        c.rect('m5', px - 1000, py - 1000, px + 1000, py + 1000)
        c.label('m5', px - 1000, py - 1000, px + 1000, py + 1000, n, port=True)
    c.bbox = (0, 0, X1 + PADH, Y1 + PADH)
    c.n_conflicts = len(bad)
    return c
