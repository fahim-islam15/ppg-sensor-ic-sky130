#!/usr/bin/env python3
"""Generate the sky130A magic layout of ppg_top from simulation/ppg_top.spice."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lay import Lib                      # noqa: E402
from netlist import parse                # noqa: E402
import prim                              # noqa: E402
import block                             # noqa: E402

NETLIST = os.path.join(HERE, '..', '..', 'simulation', 'ppg_top.spice')

# m2 track / m3 spine widths (nm). The LED current (up to 9 mA) flows
# led_k -> XOC -> dk -> XO* -> vss, so those nets are wide.
WIDE = {'vdd': 1000, 'vss': 1000, 'vdda': 2000, 'vssa': 4000,
        'ledk': 4000, 'led_k': 4000, 'dk': 4000}
SPW = {'vdd': 1000, 'vss': 1000, 'vdda': 2000, 'vssa': 4000,
       'ledk': 4000, 'led_k': 4000}
BLOCK_WIDE = {'leddrv': {'vss': 4000}}
MAX_FING = 60        # max fingers per MOS macro
MAX_SEG = 50000      # max resistor segment length (nm)


def nm(v):
    return int(round(float(v) * 1000))


def arrange(items, aspect=1.0):
    """Split macro items into rows (tallest first, greedy fill)."""
    def wh(it):
        cell = it[0] if isinstance(it, tuple) else it
        b = cell.bbox
        return b[2] - b[0], b[3] - b[1]
    area = sum(w * h for w, h in map(wh, items))
    wmax = max(wh(it)[0] for it in items)
    target = max(wmax, int(math.sqrt(area) * 1.4 * aspect))
    items = sorted(items, key=lambda it: -wh(it)[1])
    rows, cur, cw = [], [], 0
    for it in items:
        w = wh(it)[0]
        if cur and cw + w > target:
            rows.append(cur)
            cur, cw = [], 0
        cur.append(it)
        cw += w + block.GAP_X
    if cur:
        rows.append(cur)
    return rows


def build_sub(name, subs, lib, built):
    if name in built:
        return built[name]
    sub = subs[name]
    items = []
    res_items = []
    extra_ports = []

    def net(n):
        if n == '0':
            if 'vss' not in extra_ports:
                extra_ports.append('vss')
            return 'vss'
        return n
    for inst in sub['inst']:
        mdl = inst['model']
        iname = f"{name}_{inst['name'][1:].lower()}"
        nodes = [net(n) for n in inst['nodes']]
        p = inst['params']
        if mdl in prim.MODEL2TYPE:
            d, g, s, b = nodes
            W, L = nm(p['w']), nm(p['l'])
            m = int(float(p.get('m', 1))) * int(float(p.get('nf', 1)))
            k = 0
            while m > 0:
                nf = min(m, MAX_FING)
                cname = iname if k == 0 else f"{iname}_{k}"
                items.append(prim.mos(cname, prim.MODEL2TYPE[mdl], W, L, nf, d, g, s, b))
                m -= nf
                k += 1
        elif mdl == 'sky130_fd_pr__res_xhigh_po_0p35':
            a, b_ = nodes[0], nodes[1]
            L = nm(p['l'])
            nseg = 1 if L <= 3000 else max(2, math.ceil(L / MAX_SEG))
            res_items.append((L, a, b_, nseg))
        elif mdl == 'sky130_fd_pr__cap_mim_m3_1':
            assert p['w'] == '10' and p['l'] == '10'
            n = int(float(p.get('m', 1)))
            items.append(prim.cap(iname, n, nodes[0], nodes[1]))
        else:
            child = build_sub(mdl, subs, lib, built)
            cpins = subs[mdl]['pins'] + child.extra_ports
            nmap = dict(zip(subs[mdl]['pins'], nodes))
            for e in child.extra_ports:
                nmap[e] = 'vss' if 'vss' in sub['pins'] else e
            items.append((child, nmap))
    if res_items:
        if sum(r[3] for r in res_items) < 2:
            L, a, b_, _ = res_items[0]
            res_items[0] = (L, a, b_, 2)
        items.append(prim.resarray(f"{name}_res", res_items))
    rows = arrange(items)
    ports = list(sub['pins']) + extra_ports
    w = dict(WIDE, **BLOCK_WIDE.get(name, {}))
    sw = dict(SPW, **BLOCK_WIDE.get(name, {}))
    cell = block.build(name, rows, ports, widths=w, spine_widths=sw)
    cell.extra_ports = extra_ports
    lib.add(cell)
    built[name] = cell
    return cell


def main():
    subs = parse(NETLIST)
    lib = Lib()
    built = {}
    top = sys.argv[1] if len(sys.argv) > 1 else 'ppg_top'
    build_sub(top, subs, lib, built)
    out = os.path.join(HERE, 'build.tcl')
    lib.write(out)
    for c in lib.cells:
        if c.name in subs:
            b = c.bbox
            print(f"{c.name:10s} {(b[2]-b[0])/1000:8.1f} x {(b[3]-b[1])/1000:8.1f} um")
    return lib, built


if __name__ == '__main__':
    main()
