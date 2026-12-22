#!/usr/bin/env python3
"""Draw ppg_chip_floorplan.svg/.png from the Block_List sheet of ppg_chip_floorplan.xlsm.

pip install openpyxl cairosvg
"""
import os
from html import escape

import cairosvg
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = os.path.join(HERE, 'ppg_chip_floorplan')
DIE_W, DIE_H = 1240, 1040
X0, Y0 = 70, 130            # die origin on the page (1 px = 1 um)
W, H = 1720, 1250

COLORS = {'signal': '#4cc9f0', 'bias': '#b392f0', 'led': '#ff9f68', 'logic': '#7ee2a8'}
BLOCKS = {                  # cell: (group, description)
    'photo': ('signal', 'Phototransistor input'),
    'stage1': ('signal', '40 dB LNA'),
    'stage2': ('signal', 'Programmable gain amp'),
    'comp': ('signal', 'Beat comparator'),
    'ppgbuf': ('signal', 'PPG_OUT buffer'),
    'bias': ('bias', '50 nA PTAT bias'),
    'vref': ('bias', 'Reference ladder'),
    'prrep': ('bias', 'Pseudo-resistor replica bias'),
    'leddrv': ('led', '4-bit LED current sink'),
    'inv': ('logic', '10 control inverters'),
}
GROUPS = [('signal', 'Signal path'), ('bias', 'Bias and reference'),
          ('led', 'LED driver'), ('logic', 'Control logic')]
# pad names by side, sorted by x (top, bottom) or by y from the bottom (left, right)
PADS = {'bottom': ['en0', 'en1', 'en2', 'en3'],
        'top': ['pd', 'pulse', 'rst', 'rl0', 'rl1', 'rl2', 'rl3'],
        'left': ['g3', 'g2', 'g1', 'g0'],
        'right': ['ppg_out', 'beat', 'pt_e', 'led_k', 'vssa', 'vdda']}

out = []


def rect(x, y, w, h, **kw):
    """Rectangle in die coordinates (um, y up)."""
    a = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in kw.items())
    out.append(f'<rect x="{X0 + x:.2f}" y="{Y0 + DIE_H - y - h:.2f}" width="{w:.2f}" height="{h:.2f}" {a}/>')


def text(x, y, s, size=14, fill='#e6edf3', anchor='middle', weight=400):
    out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
               f'text-anchor="{anchor}" font-weight="{weight}">{escape(s)}</text>')


ws = openpyxl.load_workbook(NAME + '.xlsm')['Block_List']
rows = [dict(zip(('inst', 'cell', 'type', 'x', 'y', 'w', 'h'), r[:7]), level=r[9], path=r[15])
        for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]

text(X0, 58, 'ppg_chip floorplan', 34, anchor='start', weight=700)
text(X0, 90, 'PPG heartbeat sensor IC, sky130A, 1240 x 1040 um', 18, '#9aa7b4', 'start')

rect(0, 0, DIE_W, DIE_H, fill='#111a24', stroke='#41566b', stroke_width=2, rx=6)
for v in range(0, DIE_W + 1, 200):
    text(X0 + v, Y0 + DIE_H + 22, str(v), 13, '#7d8b99')
for v in range(0, DIE_H + 1, 200):
    text(X0 - 10, Y0 + DIE_H - v + 5, str(v), 13, '#7d8b99', 'end')

core = next(r for r in rows if r['cell'] == 'ppg_top')
rect(core['x'] - 8, core['y'] - 8, core['w'] + 16, core['h'] + 16, fill='#0d151e',
     stroke='#5b7188', stroke_width=1.5, stroke_dasharray='7 5', rx=4)
text(X0 + core['x'] - 4, Y0 + DIE_H - core['y'] - core['h'] - 17, 'ppg_top core', 14, '#9aa7b4', 'start')

# pads
sides = {k: [] for k in PADS}
for r in rows:
    if r['type'] == 'I/O PAD':
        side = ('bottom' if r['y'] == 0 else 'top' if r['y'] + r['h'] == DIE_H
                else 'left' if r['x'] == 0 else 'right')
        sides[side].append(r)
for side, pads in sides.items():
    pads.sort(key=lambda r: r['x'] if side in ('top', 'bottom') else r['y'])
    assert len(pads) == len(PADS[side])
    for r, name in zip(pads, PADS[side]):
        # bond pad is the outer 80 x 80 um, the rest is the ESD diode strip
        px = r['x'] + (r['w'] - 80 if side == 'right' else 0)
        py = r['y'] + (r['h'] - 80 if side == 'top' else 0)
        rect(r['x'], r['y'], r['w'], r['h'], fill='#2a3440', rx=3)
        supply = name in ('vdda', 'vssa')
        rect(px + 4, py + 4, 72, 72, fill='#e9c46a' if not supply else '#e76f51', rx=5)
        text(X0 + px + 40, Y0 + DIE_H - py - 35, name, 17 if len(name) < 7 else 15, '#1b1b1b', weight=700)

# blocks and the cells inside them
top = [r for r in rows if r['level'] == 2]
for r in top:
    c = COLORS[BLOCKS[r['cell']][0]]
    rect(r['x'], r['y'], r['w'], r['h'], fill=c, fill_opacity=0.16, stroke=c, stroke_width=1.6, rx=2)
for r in rows:
    if r['level'] < 3:
        continue
    p = next(t for t in top if t['x'] - .01 <= r['x'] and t['y'] - .01 <= r['y']
             and r['x'] + r['w'] <= t['x'] + t['w'] + .01 and r['y'] + r['h'] <= t['y'] + t['h'] + .01)
    c = COLORS[BLOCKS[p['cell']][0]]
    leaf = r['type'] == 'CELL'
    rect(r['x'], r['y'], r['w'], r['h'], fill=c, fill_opacity=0.30 if leaf else 0.06,
         stroke=c, stroke_opacity=0.75, stroke_width=0.6)

# numbered tags on the map, details in the table
order = sorted(BLOCKS, key=lambda b: ([g for g, _ in GROUPS].index(BLOCKS[b][0]), list(BLOCKS).index(b)))
num = {b: i + 1 for i, b in enumerate(order)}
for b in order:
    rs = [r for r in top if r['cell'] == b]
    x, y = min(r['x'] for r in rs), min(r['y'] for r in rs)
    w = max(r['x'] + r['w'] for r in rs) - x
    h = max(r['y'] + r['h'] for r in rs) - y
    c = COLORS[BLOCKS[b][0]]
    label = f'{num[b]}  {b}'
    tw = len(label) * 9.2 + 14
    cx = X0 + x + w / 2
    cy = Y0 + DIE_H - y - h / 2 if b not in ('inv', 'photo') else Y0 + DIE_H - y - h - 16
    out.append(f'<rect x="{cx - tw / 2:.1f}" y="{cy - 13:.1f}" width="{tw:.1f}" height="26" rx="13" '
               f'fill="#0b1118" fill-opacity="0.92" stroke="{c}" stroke-width="1.4"/>')
    text(cx, cy + 5.5, label, 15.5, c, weight=700)

# table
tx, ty = 1370, 160
for g, title in GROUPS:
    out.append(f'<rect x="{tx}" y="{ty - 13}" width="14" height="14" rx="3" fill="{COLORS[g]}"/>')
    text(tx + 24, ty, title, 18, COLORS[g], 'start', 700)
    ty += 32
    for b in [b for b in order if BLOCKS[b][0] == g]:
        r = next(r for r in top if r['cell'] == b)
        text(tx + 24, ty, f'{num[b]}  {b}', 16, anchor='start', weight=700)
        text(tx + 310, ty, f'{r["w"]:.0f} x {r["h"]:.0f} um' + (' each' if b == 'inv' else ''),
             14, '#9aa7b4', 'end')
        text(tx + 24, ty + 20, BLOCKS[b][1], 14, '#9aa7b4', 'start')
        ty += 50
    ty += 18
for c, s in (('#e9c46a', 'Signal pad (19)'), ('#e76f51', 'Supply pad (2)')):
    out.append(f'<rect x="{tx}" y="{ty - 13}" width="14" height="14" rx="3" fill="{c}"/>')
    text(tx + 24, ty, s, 16, anchor='start')
    ty += 28
out.append(f'<path d="M{tx} {ty + 24}v8h200v-8" fill="none" stroke="#e6edf3" stroke-width="2"/>')
text(tx + 100, ty + 54, '200 um', 14)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'font-family="Inter, Segoe UI, Helvetica, Arial, DejaVu Sans, sans-serif">'
       f'<rect width="{W}" height="{H}" fill="#0b1118"/>' + '\n'.join(out) + '</svg>\n')
open(NAME + '.svg', 'w').write(svg)
cairosvg.svg2png(bytestring=svg.encode(), write_to=NAME + '.png')
