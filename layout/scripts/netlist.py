"""Tiny SPICE subckt parser for the xschem netlist."""
import re


def parse(path):
    lines = []
    for raw in open(path):
        raw = raw.rstrip('\n')
        if raw.startswith('+') and lines:
            lines[-1] += ' ' + raw[1:]
        else:
            lines.append(raw)
    subs = {}
    cur = None
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith('*'):
            continue
        tok = s.split()
        k = tok[0].lower()
        if k == '.subckt':
            cur = dict(name=tok[1], pins=tok[2:], inst=[])
            subs[tok[1]] = cur
        elif k == '.ends':
            cur = None
        elif cur is not None and k[0] == 'x':
            params = {}
            pos = []
            for t in tok[1:]:
                if '=' in t:
                    a, b = t.split('=', 1)
                    params[a.lower()] = b
                else:
                    pos.append(t)
            cur['inst'].append(dict(name=tok[0], nodes=pos[:-1], model=pos[-1],
                                    params=params))
    return subs


def val(s):
    return float(s)
