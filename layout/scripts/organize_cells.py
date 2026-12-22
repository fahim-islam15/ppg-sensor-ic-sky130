#!/usr/bin/env python3
"""Sort layout/magic/*.mag into one folder per block and write the folder into
every cell reference ("use inv inv_0 ../inv").

The explicit paths matter: Magic 8.3 can crash when it finds subcells only
through its search path.
"""
import glob
import os
import re

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'magic'))


def folder(cell):
    if cell in ('ppg_top', 'ppg_chip'):
        return 'top'
    if cell.startswith('pad_'):
        return 'pads'
    return cell.split('_')[0]


for f in glob.glob('*.mag'):
    d = folder(f[:-4])
    os.makedirs(d, exist_ok=True)
    os.replace(f, os.path.join(d, f))

for f in glob.glob('*/*.mag'):
    here = os.path.dirname(f)

    def fix(m):
        d = folder(m[2])
        return m[1] if d == here else f'{m[1]}  ../{d}'

    old = open(f).read()
    new = re.sub(r'^(use (\S+)  \S+).*$', fix, old, flags=re.M)
    if new != old:
        open(f, 'w').write(new)
