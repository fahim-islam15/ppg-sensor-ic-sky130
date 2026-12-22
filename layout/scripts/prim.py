"""sky130A primitive device macros. Every macro exposes its terminals as
vertical m1 strips reaching the top edge of its bbox (Cell.pins)."""
from lay import Cell, Pin

CT = 170          # licon / mcon size
M1E = 30          # m1 enclosure of mcon (sides)

MOS = {
    #        diff    contact   tap-diff   tap-contact well   gate-type
    'n':    dict(diff='ndiff', dc='ndc', tap='psd', tc='psc', well=None, fet='nfet', mv=False),
    'nlvt': dict(diff='ndiff', dc='ndc', tap='psd', tc='psc', well=None, fet='nfetlvt', mv=False),
    'p':    dict(diff='pdiff', dc='pdc', tap='nsd', tc='nsc', well='nwell', fet='pfet', mv=False),
    'plvt': dict(diff='pdiff', dc='pdc', tap='nsd', tc='nsc', well='nwell', fet='pfetlvt', mv=False),
    'nmv':  dict(diff='mvndiff', dc='mvndc', tap='mvpsd', tc='mvpsc', well=None, fet='mvnfet', mv=True),
}

MODEL2TYPE = {
    'sky130_fd_pr__nfet_01v8': 'n',
    'sky130_fd_pr__nfet_01v8_lvt': 'nlvt',
    'sky130_fd_pr__pfet_01v8': 'p',
    'sky130_fd_pr__pfet_01v8_lvt': 'plvt',
    'sky130_fd_pr__nfet_g5v0d10v5': 'nmv',
}


def r5(v):
    """round nm value up to 5 nm grid"""
    return int(-(-int(round(v)) // 5) * 5)


def mos(name, typ, W, L, nf, d, g, s, b):
    """Multi-finger MOS. W, L in nm. Fingers alternate S D S D ...
    Returns Cell with pins: B (tap), S/D strips, G."""
    t = MOS[typ]
    mv = t['mv']
    c = Cell(name)
    gc = 85 if mv else 60          # licon to gate
    de = 60                        # diff enclosure of licon (x)
    dey = 60 if mv else 40         # diff enclosure of licon (y)
    endcap = 130 if not mv else 160
    tenc = 125                     # tap enclosure of licon
    tapw = CT + 2 * tenc
    tsp = 400 if mv else 300       # tap to diff spacing
    pitch = CT + 2 * gc + L
    x0 = tapw + tsp
    cx = [x0 + de + i * pitch for i in range(nf + 1)]
    dxr = cx[-1] + CT + de
    # diffusion (paint first, fets painted over channel)
    c.rect(t['diff'], x0, 0, dxr, W)
    for i in range(nf):
        gx = cx[i] + CT + gc
        c.rect('poly', gx, -endcap, gx + L, W + 200)
        c.rect(t['fet'], gx, 0, gx + L, W)
    # gate bar + contact
    pcsp = 260 if mv else 200
    pcx = dxr + pcsp
    gx0 = cx[0] + CT + gc
    c.rect('poly', gx0, W + 200, pcx + CT + 80, W + 530)
    c.rect('pc', pcx, W + 280, pcx + CT, W + 450)
    c.rect('li', pcx, W + 190, pcx + CT, W + 540)
    c.rect('mcon', pcx, W + 280, pcx + CT, W + 450)
    ytop = W + 900
    c.rect('m1', pcx - M1E, W + 220, pcx + CT + M1E, ytop)
    c.pins.append(Pin(g, pcx - M1E, pcx + CT + M1E))
    # source/drain columns
    for i, x in enumerate(cx):
        c.rect(t['dc'], x, dey, x + CT, W - dey)
        c.rect('li', x, dey - 80, x + CT, W - dey + 80)
        c.rect('mcon', x, dey, x + CT, W - dey)
        c.rect('m1', x - M1E, min(0, dey - 60), x + CT + M1E, ytop)
        c.pins.append(Pin(s if i % 2 == 0 else d, x - M1E, x + CT + M1E))
    # body tap ring (left column, bottom strip, right column) joined in li.
    # Keeps every diffusion point within 15 um of a tap (LU.2/LU.3).
    th = max(W, 420)
    yb1 = -endcap - (450 if mv else 350) - tapw     # bottom strip
    yb2 = yb1 + tapw
    xrt = pcx + CT + 80 + (450 if mv else 350)       # right column
    for (x1, y1, x2, y2) in ((0, yb1, tapw, th),
                             (0, yb1, xrt + tapw, yb2),
                             (xrt, yb1, xrt + tapw, th)):
        c.rect(t['tap'], x1, y1, x2, y2)
        c.rect(t['tc'], x1 + tenc, y1 + tenc, x2 - tenc, y2 - tenc)
        c.rect('li', x1 + tenc, y1 + tenc - 80, x2 - tenc, y2 - tenc + 80)
        c.rect('li', x1 + tenc - 80, y1 + tenc, x2 - tenc + 80, y2 - tenc)
        c.rect('mcon', x1 + tenc, y1 + tenc, x2 - tenc, y2 - tenc)
        c.rect('m1', x1 + tenc - M1E, y1 + tenc - 60, x2 - tenc + M1E, y2 - tenc + 60)
    c.rect('m1', tenc - M1E, yb1 + tenc - 60, tenc + CT + M1E, ytop)
    c.pins.insert(0, Pin(b, tenc - M1E, tenc + CT + M1E))
    xmax = xrt + tapw
    ymin = yb1
    if t['well']:
        we = 180 if not mv else 330
        c.rect('nwell', -we, yb1 - we, xmax + we, max(th + we, W + 300))
        ymin = yb1 - we
        x_min = -we
        xmax = xmax + we
    else:
        x_min = 0
    c.bbox = (x_min, ymin, xmax, ytop)
    return c


def res(name, Ltot, a, b, nseg=2):
    return resarray(name, [(Ltot, a, b, nseg)])


def resarray(name, items, w=350):
    """Array of xhigh_po resistors (uhrpoly 0.35 um wide). items: list of
    (Ltot_nm, a, b, nseg). Every resistor is nseg vertical segments in
    series; all segments sit side by side with 0.6 um gaps so the URPM
    implant merges into one region. Extracted L = drawn uhrpoly + 160 nm.
    Pins (m1, top edge) at the segment columns."""
    c = Cell(name)
    hd = 2160
    sp = 600
    pitch = w + sp
    cols = []   # (x, seglen, idx, nseg, a, b)
    k = 0
    for (Lt, a, b, nseg) in items:
        seglen = r5(Lt / nseg - 160)
        assert seglen >= 350, (name, Lt, nseg, seglen)
        for i in range(nseg):
            cols.append((k * pitch, seglen, i, nseg, a, b))
            k += 1
    assert k >= 2, "need >= 2 segments for URPM width"
    ytopmax = max(2 * hd + s for (_, s, *_r) in cols)
    yvia = ytopmax + 400
    ytop = ytopmax + 1200
    for (x, seglen, i, nseg, a, b) in cols:
        yt0 = hd + seglen
        c.rect('xpc', x, 0, x + w, hd)
        c.rect('uhrpoly', x, hd, x + w, yt0)
        c.rect('xpc', x, yt0, x + w, yt0 + hd)
        for (y0, y1) in ((0, hd), (yt0, yt0 + hd)):
            c.rect('li', x, y0, x + w, y1)
            c.rect('mcon', x + 90, y0 + 200, x + w - 90, y1 - 200)
            c.rect('m1', x, y0 + 130, x + w, y1 - 130)
        # jumpers: segment i joins i+1 at top if i even, bottom if odd
        if i < nseg - 1:
            if i % 2 == 0:
                c.rect('m1', x, yt0 + 130, x + pitch + w, yt0 + hd - 130)
            else:
                c.rect('m1', x, 130, x + pitch + w, hd - 130)
        # terminals
        term = []
        if i == 0:
            term.append(('bot', a))
        if i == nseg - 1:
            term.append(('top' if (nseg - 1) % 2 == 0 else 'bot', b))
        for (where, net) in term:
            if where == 'top':
                c.rect('m1', x + 25, yt0 + 130, x + 325, ytop)
                c.pins.append(Pin(net, x + 25, x + 325))
                continue
            c.rect('via1', x + 45, 400, x + 305, 660)
            c.rect('m2', x + 45, 370, x + 305, yvia + 290)
            # single-segment resistor: both ends would use this column, so
            # the bottom end jogs to the gap on the right
            px = x + 475 if nseg == 1 else x
            c.rect('m2', x + 45, yvia, px + 305, yvia + 260)
            c.rect('m2', px + 15, yvia, px + 335, yvia + 260)
            c.rect('via1', px + 45, yvia, px + 305, yvia + 260)
            c.rect('m1', px + 25, yvia - 30, px + 325, ytop)
            c.pins.append(Pin(net, px + 25, px + 325))
    c.bbox = (-200, -200, (k - 1) * pitch + w + 600, ytop)
    return c


def cap(name, n, top, bot, u=10000):
    """Array of n MIM (cap_mim_m3_1) units of u x u nm. top = mimcap top plate
    (m4) net, bot = m3 bottom plate net. Pins on m1 at the top edge."""
    import math
    c = Cell(name)
    nx = int(math.ceil(math.sqrt(n)))
    ny = int(math.ceil(n / nx))
    sp = 1200
    pitch = u + sp
    enc = 1000   # m3 bottom plate margin
    # units
    k = 0
    for j in range(ny):
        for i in range(nx):
            if k >= n:
                break
            x = enc + i * pitch
            y = enc + j * pitch
            c.rect('mimcap', x, y, x + u, y + u)
            c.rect('mimcc', x + 400, y + 400, x + u - 400, y + u - 400)
            c.rect('m4', x + 100, y + 100, x + u - 100, y + u - 100)
            k += 1
    W = enc * 2 + nx * pitch - sp
    H = enc * 2 + ny * pitch - sp
    c.rect('m3', 0, 0, W, H)
    # m4 straps joining all units (horizontal rows + one vertical on the left)
    for j in range(ny):
        y = enc + j * pitch
        cnt = min(nx, n - j * nx)
        xr = enc + (cnt - 1) * pitch + u - 100
        c.rect('m4', enc + 100, y + u // 2 - 1000, xr, y + u // 2 + 1000)
    c.rect('m4', enc + 100, enc + 100, enc + 2100, H - enc - 100)
    # top plate tap: m4 runs up out of the array to an m3 island
    yt = H + 1200
    c.rect('m4', enc + 100, H - enc - 100, enc + 2100, yt + 2000)
    c.rect('m3', enc + 100, yt, enc + 2100, yt + 2000)
    c.rect('via3', enc + 300, yt + 300, enc + 1900, yt + 1700)
    c.rect('m2', enc + 100, yt, enc + 2100, yt + 2000)
    c.rect('via2', enc + 300, yt + 300, enc + 1900, yt + 1700)
    # bottom plate tap: m3 tongue from the plate
    xb = W - 2100
    c.rect('m3', xb, H - 100, W, yt + 2000)
    c.rect('m2', xb, yt, W, yt + 2000)
    c.rect('via2', xb + 200, yt + 300, W - 200, yt + 1700)
    ytop = yt + 3000
    for (x1, x2, net) in ((enc + 100, enc + 2100, top), (xb, W, bot)):
        c.rect('via1', x1 + 200, yt + 300, x2 - 200, yt + 1700)
        c.rect('m1', x1, yt, x2, ytop)
        c.pins.append(Pin(net, x1, x2))
    c.bbox = (0, 0, W, ytop)
    return c
