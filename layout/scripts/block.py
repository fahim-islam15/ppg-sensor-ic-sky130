"""Row placement + channel routing.

A block is a stack of rows of macros. Every macro exposes pins as vertical
strips (m1 or m3) on its top edge. Above every row there is a channel of
horizontal m2 tracks, one per net (left-edge packing). Pin stubs run up on
their own layer and drop a via onto their net's track. Nets that appear in
more than one row, or that are block ports, get a vertical m3 spine to the
right of all rows; ports continue up to the block's top edge where they
become the block's own pins (m3)."""
from lay import Cell, Pin

GAP_X = 1500        # space between macros in a row
TRK_W = 400         # default m2 track width
TRK_SP = 400        # m2 track gap
SPINE_W = 400       # default spine width
SPINE_SP = 500


def r5(v):
    return int(-(-int(v) // 5) * 5)


def via12(c, cx, y1, y2, x1, x2):
    """via1 between m1 stub [x1,x2] and m2 track [y1,y2]. Returns nothing."""
    w = x2 - x1
    if w >= 320:
        vx1, vx2 = x1 + 30, x2 - 30
    else:
        cxx = r5((x1 + x2) // 2 - 130)
        vx1, vx2 = cxx, cxx + 260
    h = y2 - y1
    if h >= 320:
        vy1, vy2 = y1 + 30, y2 - 30
    else:
        cyy = r5((y1 + y2) // 2 - 130)
        vy1, vy2 = cyy, cyy + 260
    c.rect('via1', vx1, vy1, vx2, vy2)
    c.rect('m1', vx1 - 0, vy1 - 30, vx2 + 0, vy2 + 30)
    c.rect('m1', min(vx1, x1), vy1 - 30, max(vx2, x2), vy2 + 30)
    c.rect('m2', vx1 - 30, vy1, vx2 + 30, vy2)


def via23(c, x1, x2, y1, y2):
    """via2 joining m3 [x1,x2] (vertical) and m2 track [y1,y2]."""
    w = x2 - x1
    if w >= 400:
        vx1, vx2 = x1 + 60, x2 - 60
    else:
        cxx = r5((x1 + x2) // 2 - 140)
        vx1, vx2 = cxx, cxx + 280
    h = y2 - y1
    if h >= 360:
        vy1, vy2 = y1 + 40, y2 - 40
    else:
        cyy = r5((y1 + y2) // 2 - 140)
        vy1, vy2 = cyy, cyy + 280
    c.rect('via2', vx1, vy1, vx2, vy2)
    c.rect('m2', vx1 - 40, vy1 - 40, vx2 + 40, vy2 + 40)
    c.rect('m3', vx1 - 65, vy1 - 65, vx2 + 65, vy2 + 65)


def build(name, rows, ports, widths=None, spine_widths=None, gap_x=GAP_X,
          row_gap=1500):
    """rows: list of lists of macro Cells. ports: nets exported at top.
    widths: {net: m2 track width}. spine_widths: {net: m3 spine width}."""
    widths = widths or {}
    spine_widths = spine_widths or {}
    c = Cell(name)
    rows = [[(m if isinstance(m, tuple) else (m, None)) for m in row] for row in rows]

    def mpins(m, nm, ox):
        out = []
        for p in m.pins:
            q = p.moved(ox)
            if nm is not None:
                if p.net not in nm:
                    continue
                q.net = nm[p.net]
            out.append(q)
        return out
    # ---- placement ------------------------------------------------------
    y = 0
    placed_rows = []     # list of (pins_abs, ytop_row, xr)
    for row in rows:
        x = 0
        pins = []        # (Pin abs, y_pin_top)
        rowh = max(m.bbox[3] - m.bbox[1] for m, _ in row)
        for m, nm in row:
            ox, oy = c.place(m, x, y)
            for q in mpins(m, nm, ox):
                pins.append((q, m.bbox[3] + oy))
            x += (m.bbox[2] - m.bbox[0]) + gap_x
        placed_rows.append([pins, y + rowh, x - gap_x])
        # channel height is computed below, rows are stacked afterwards
        y = None
        break_y = True
        # temporary: stack later
        y = 0
        placed_rows[-1].append(row)
    # we need channel heights before stacking rows; do two passes
    c.uses = []
    nets_rows = {}
    for ri, (pins, _, _, _) in enumerate(placed_rows):
        for (p, _) in pins:
            nets_rows.setdefault(p.net, set()).add(ri)
    ports = [n for n in ports if n in nets_rows]
    spine_nets = [n for n in ports]
    for n, rs in sorted(nets_rows.items()):
        if len(rs) > 1 and n not in spine_nets:
            spine_nets.append(n)
    xr_max = max(pr[2] for pr in placed_rows)
    spine_x = {}
    sx = xr_max + 2000
    for n in spine_nets:
        w = spine_widths.get(n, SPINE_W)
        spine_x[n] = (sx, sx + w)
        sx += w + SPINE_SP
    # ---- real placement + channels ---------------------------------------
    y = 0
    spine_span = {}      # net -> [ymin, ymax] of tracks
    for ri, row in enumerate(rows):
        x = 0
        pins = []
        rowh = max(m.bbox[3] - m.bbox[1] for m, _ in row)
        for m, nm in row:
            ox, oy = c.place(m, x, y)
            for q in mpins(m, nm, ox):
                pins.append((q, m.bbox[3] + oy))
            x += (m.bbox[2] - m.bbox[0]) + gap_x
        # intervals
        bynet = {}
        for (p, yt) in pins:
            bynet.setdefault(p.net, []).append((p, yt))
        iv = []
        for n, lst in bynet.items():
            x1 = min(p.x1 for p, _ in lst)
            x2 = max(p.x2 for p, _ in lst)
            if n in spine_x:
                x2 = max(x2, spine_x[n][1])
            elif len(lst) < 2:
                continue        # single-pin local net (shouldn't happen)
            iv.append((x1, x2, n))
        iv.sort()
        tracks = []          # list of [end_x, width, [nets]]
        assign = {}
        for (x1, x2, n) in iv:
            w = widths.get(n, TRK_W)
            for ti, t in enumerate(tracks):
                if t[0] + 1500 < x1:
                    t[0] = x2
                    t[1] = max(t[1], w)
                    t[2].append(n)
                    assign[n] = ti
                    break
            else:
                tracks.append([x2, w, [n]])
                assign[n] = len(tracks) - 1
        ych = y + rowh + 1500
        tr_y = []
        yy = ych
        for t in tracks:
            tr_y.append((yy, yy + t[1]))
            yy += t[1] + TRK_SP
        ych_top = yy
        # draw tracks
        for (x1, x2, n) in iv:
            ty1, ty2 = tr_y[assign[n]]
            w = widths.get(n, TRK_W)
            c.rect('m2', x1, ty1, x2, ty1 + w)
        # stubs + vias
        for (p, yt) in pins:
            n = p.net
            if n not in assign:
                continue
            ty1 = tr_y[assign[n]][0]
            ty2 = ty1 + widths.get(n, TRK_W)
            if p.layer == 'm1':
                c.rect('m1', p.x1, yt, p.x2, ty2)
                via12(c, None, ty1, ty2, p.x1, p.x2)
            else:
                c.rect(p.layer, p.x1, yt, p.x2, ty2)
                via23(c, p.x1, p.x2, ty1, ty2)
        # spine connections
        for n in assign:
            if n in spine_x:
                ty1 = tr_y[assign[n]][0]
                ty2 = ty1 + widths.get(n, TRK_W)
                sx1, sx2 = spine_x[n]
                via23(c, sx1, sx2, ty1, ty2)
                s = spine_span.setdefault(n, [ty1, ty2])
                s[0] = min(s[0], ty1)
                s[1] = max(s[1], ty2)
        y = ych_top + row_gap
    ytop = y
    for n in spine_nets:
        if n not in spine_span:
            raise ValueError(f"{name}: port/spine net {n} has no pins")
        sx1, sx2 = spine_x[n]
        y1, y2 = spine_span[n]
        if n in ports:
            y2 = ytop
        c.rect('m3', sx1, y1, sx2, y2)
    for n in ports:
        sx1, sx2 = spine_x[n]
        c.pins.append(Pin(n, sx1, sx2, 'm3'))
        c.label('m3', sx1, ytop - 400, sx2, ytop, n, port=True)
    bb = c.compute_bbox()
    c.bbox = (bb[0], bb[1], max(bb[2], sx), ytop)
    return c
