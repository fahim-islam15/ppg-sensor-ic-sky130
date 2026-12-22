#!/usr/bin/env python3
"""Graph-based LVS: flat extracted netlist vs. flattened schematic netlist.

usage: lvs.py <extracted.spice> <reference.spice> <topcell>

* parallel MOS / cap merging (count = m), series merging of resistors
  (internal 2-terminal nodes), MOS source/drain are interchangeable
* global '0' in the reference and magic's substrate node map to the
  ground port (default vssa)
* nets are matched by iterative refinement (Weisfeiler-Lehman) anchored on
  port names; the result lists any unmatched devices / nets."""
import sys
import os
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from netlist import parse  # noqa: E402

GND = os.environ.get('LVS_GND', 'vssa')


def unit(v):
    v = v.lower()
    mult = {'u': 1e-6, 'n': 1e-9, 'p': 1e-12, 'm': 1e-3, 'k': 1e3, 'f': 1e-15}
    if v[-1] in mult and not v[-1].isdigit():
        return float(v[:-1]) * mult[v[-1]]
    return float(v)


def flatten(subs, top):
    devs = []          # (model, nodes, params)

    def rec(name, nmap, prefix):
        for inst in subs[name]['inst']:
            nodes = []
            for n in inst['nodes']:
                if n == '0':
                    nodes.append(GND)
                elif n in nmap:
                    nodes.append(nmap[n])
                else:
                    nodes.append(prefix + n)
            if inst['model'] in subs:
                child = subs[inst['model']]
                rec(inst['model'], dict(zip(child['pins'], nodes)),
                    prefix + inst['name'] + '/')
            else:
                devs.append((inst['model'], nodes, inst['params']))
    pins = subs[top]['pins']
    rec(top, {p: p for p in pins}, '')
    return devs, pins


def normalize(devs, ports, subsnode=None):
    """-> list of (kind, params-key, roles: [(role, net)]) after merging."""
    out = []
    res = []
    for (model, nodes, p) in devs:
        nodes = [GND if (subsnode and n == subsnode) else n for n in nodes]
        if 'fet' in model:
            d, g, s, b = nodes
            W = round(unit(p['w']) * 1e3, 3) if unit(p['w']) < 1e-3 else round(unit(p['w']), 3)
            L = round(unit(p['l']) * 1e3, 3) if unit(p['l']) < 1e-3 else round(unit(p['l']), 3)
            m = int(float(p.get('m', 1))) * int(float(p.get('nf', 1)))
            out.append([model, (W, L), (('g', g), ('sd', d), ('sd', s), ('b', b)), m])
        elif 'res' in model:
            L = unit(p['l'])
            L = L * 1e6 if L < 1e-3 else L
            res.append([model, nodes[0], nodes[1], L])
        elif 'cap' in model:
            W = unit(p['w']); L = unit(p['l'])
            W = W * 1e6 if W < 1e-3 else W
            L = L * 1e6 if L < 1e-3 else L
            m = int(float(p.get('m', 1)))
            out.append([model, (round(W, 3), round(L, 3)), (('c0', nodes[0]), ('c1', nodes[1])), m])
        elif 'diode' in model:
            a = float(p.get('area', p.get('a', 0)))
            pj = float(p.get('pj', p.get('perim', p.get('p', 0))))
            a = a / 1e12 if a > 1e6 else a
            pj = pj / 1e6 if pj > 1e3 else pj
            out.append([model, (round(a, 2), round(pj, 2)), (('da', nodes[0]), ('dk', nodes[1])), 1])
        else:
            raise ValueError(model)
    # series-merge resistors through internal nodes touching only 2 resistors
    use = Counter()
    for (model, nodes, p) in devs:
        for n in nodes[:3] if 'fet' in model else nodes[:2]:
            use[n] += 1
    changed = True
    while changed:
        changed = False
        cnt = defaultdict(list)
        for i, r in enumerate(res):
            cnt[r[1]].append(i)
            cnt[r[2]].append(i)
        other = Counter()
        for o in out:
            for (_, n) in o[2]:
                if _ != 'b':
                    other[n] += 1
        for n, idx in cnt.items():
            if len(idx) == 2 and other[n] == 0 and n not in ports and idx[0] != idx[1]:
                a, b = res[idx[0]], res[idx[1]]
                ea = a[2] if a[1] == n else a[1]
                eb = b[2] if b[1] == n else b[1]
                res[idx[0]] = [a[0], ea, eb, a[3] + b[3]]
                del res[idx[1]]
                changed = True
                break
    for r in res:
        # 5 nm grid tolerance: compare L to 0.1 um (<100 um) or 1 um
        q = round(r[3], 1) if r[3] < 100 else float(round(r[3]))
        out.append([r[0], (q,), (('r', r[1]), ('r', r[2])), 1])
    # parallel merge
    merged = {}
    for (model, key, roles, m) in out:
        k = (model, key, tuple(sorted(roles)))
        merged[k] = merged.get(k, 0) + m
    return [(model, key, roles, m) for (model, key, roles), m in merged.items()]


def refine(devs, ports, rounds=30):
    netcol = {}
    for (_, _, roles, _) in devs:
        for (_, n) in roles:
            netcol[n] = ('PORT', n) if n in ports else ('NET',)
    devcol = [hash((m, k, c)) for (m, k, _, c) in devs]
    netcol = {n: hash(v) for n, v in netcol.items()}
    adj = defaultdict(list)
    for i, (_, _, roles, _) in enumerate(devs):
        for (r, n) in roles:
            adj[n].append((i, r))
    for _ in range(rounds):
        nd = [hash((devcol[i], tuple(sorted((r, netcol[n]) for (r, n) in d[2]))))
              for i, d in enumerate(devs)]
        nn = {n: hash((netcol[n], tuple(sorted((nd[i], r) for (i, r) in adj[n]))))
              for n in netcol}
        if len(set(nd)) == len(set(devcol)) and len(set(nn.values())) == len(set(netcol.values())):
            devcol, netcol = nd, nn
            break
        devcol, netcol = nd, nn
    return devcol, netcol


def summary(devs):
    c = Counter()
    for (m, k, _, n) in devs:
        c[(m.replace('sky130_fd_pr__', ''), k)] += n
    return c


def main():
    ext, ref, top = sys.argv[1], sys.argv[2], sys.argv[3]
    rs = parse(ref)
    rdevs, rports = flatten(rs, top)
    es = parse(ext)
    etop = top if top in es else list(es)[-1]
    edevs, eports = flatten(es, etop)
    eports = [p for p in eports]
    # magic substrate node
    subs = None
    for (m, nodes, p) in edevs:
        for n in nodes:
            if n.upper() == 'VSUBS' or n.endswith('/VSUBS'):
                subs = n
    edevs = [(m, [GND if n.upper().endswith('VSUBS') else n for n in nodes], p)
             for (m, nodes, p) in edevs]
    R = normalize(rdevs, set(rports))
    E = normalize(edevs, set(rports))
    sr, se = summary(R), summary(E)
    ok = True
    print(f"devices after merging: reference {len(R)}, layout {len(E)}")
    for k in sorted(set(sr) | set(se), key=str):
        flag = '' if sr[k] == se[k] else '   <-- MISMATCH'
        if flag:
            ok = False
        print(f"  {k[0]:22s} {str(k[1]):16s} ref {sr[k]:5d}  lay {se[k]:5d}{flag}")
    missing = [p for p in rports if p not in {n for d in E for (_, n) in d[2]}]
    if missing:
        print("ports not found in layout:", missing)
        ok = False
    dr, nr = refine(R, set(rports))
    de, ne = refine(E, set(rports))
    cdr, cde = Counter(dr), Counter(de)
    cnr, cne = Counter(nr.values()), Counter(ne.values())
    bad_dev = (cdr - cde) + (cde - cdr)
    bad_net = (cnr - cne) + (cne - cnr)
    print(f"nets: reference {len(nr)}, layout {len(ne)}")
    if bad_dev or bad_net:
        ok = False
        print(f"topology mismatch: {sum(bad_dev.values())} device classes, "
              f"{sum(bad_net.values())} net classes differ")
        inv_r = defaultdict(list)
        for n, c in nr.items():
            inv_r[c].append(n)
        inv_e = defaultdict(list)
        for n, c in ne.items():
            inv_e[c].append(n)
        for c in (cnr - cne):
            print("  ref-only net:", inv_r[c][:5])
        for c in (cne - cnr):
            print("  lay-only net:", inv_e[c][:5])
        for i, c in enumerate(dr):
            if c in (cdr - cde):
                print("  ref-only dev:", R[i][0], R[i][1], R[i][2], R[i][3])
        for i, c in enumerate(de):
            if c in (cde - cdr):
                print("  lay-only dev:", E[i][0], E[i][1], E[i][2], E[i][3])
    print("LVS RESULT:", "MATCH" if ok else "MISMATCH")
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
