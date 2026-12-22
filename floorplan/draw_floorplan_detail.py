#!/usr/bin/env python3
"""Draw ppg_chip_floorplan_detail.svg/.png: every block and cell, in the colours of
the Floorplan_Detail sheet, from the Block_List sheet of ppg_chip_floorplan.xlsm.

pip install openpyxl cairosvg
"""
import os

import cairosvg
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'ppg_chip_floorplan.xlsm')
OUT = os.path.join(HERE, 'ppg_chip_floorplan_detail')
DIE_W, DIE_H = 1240, 1040
S = 2                                   # px per um
X0, Y0 = 110, 170
W, H = DIE_W * S + X0 + 50, DIE_H * S + Y0 + 50
FILL = {'I/O PAD': '#a6a6a6', 'FIXED-SHAPED BLOCK': '#9dc3e6', 'BLOCK': '#f8cbad', 'CELL': '#e4dfec'}
LEGEND = [('I/O PAD', 'I/O pad'), ('FIXED-SHAPED BLOCK', 'Fixed-shaped block'), ('BLOCK', 'Block'), ('CELL', 'Cell')]

out = []


def text(x, y, s, size, anchor='middle', weight=400, extra=''):
    out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size:.1f}" text-anchor="{anchor}" '
               f'font-weight="{weight}" fill="#111" {extra}>{s}</text>')


def fit_label(x, y, w, h, s, biggest, weight=400):
    """Label centred in a px box, turned 90 degrees if that fits better; skipped if under 5 px."""
    flat = min(biggest, h * 0.8, w * 0.92 / (0.58 * len(s)))
    tall = min(biggest, w * 0.8, h * 0.92 / (0.58 * len(s)))
    size, turn = (flat, False) if flat >= min(tall, 9) else (tall, True)
    if size < 5:
        return
    cx, cy = x + w / 2, y + h / 2
    text(cx, cy + size * 0.35, s, size, weight=weight,
         extra=f'transform="rotate(-90 {cx:.1f} {cy:.1f})"' if turn else '')


ws = openpyxl.load_workbook(SRC)['Block_List']
rows = [dict(cell=r[1], type=r[2], x=r[3], y=r[4], w=r[5], h=r[6], level=r[9])
        for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
rows.sort(key=lambda r: r['level'])

text(X0, 60, 'ppg_chip floorplan, detailed view', 40, 'start', 700)
x = X0
for t, name in LEGEND:
    out.append(f'<rect x="{x}" y="84" width="26" height="26" fill="{FILL[t]}" stroke="#111"/>')
    text(x + 36, 105, name, 22, 'start')
    x += 70 + 12.5 * len(name)
for v in range(0, DIE_W + 1, 100):
    text(X0 + v * S, Y0 - 14, v, 18)
for v in range(0, DIE_H + 1, 100):
    text(X0 - 14, Y0 + (DIE_H - v) * S + 6, v, 18, 'end')
text(X0 + DIE_W * S, 105, 'um', 20, 'end')
out.append(f'<rect x="{X0}" y="{Y0}" width="{DIE_W * S}" height="{DIE_H * S}" fill="#fff" stroke="#111" stroke-width="5"/>')

px = [(r, X0 + r['x'] * S, Y0 + (DIE_H - r['y'] - r['h']) * S, r['w'] * S, r['h'] * S) for r in rows]
for r, x, y, w, h in px:
    top = r['cell'] == 'ppg_top'
    out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{FILL[r["type"]]}" '
               f'stroke="#111" stroke-width="{4 if top else 1.6 if r["level"] == 2 else 0.8}"'
               + (' stroke-dasharray="14 8"' if top else '') + '/>')
for r, x, y, w, h in px:                # labels last, so nothing covers them
    kids = [k for k in px if k[0]['level'] == r['level'] + 1 and k[1] >= x - 1 and k[2] >= y - 1
            and k[1] + k[3] <= x + w + 1 and k[2] + k[4] <= y + h + 1]
    if r['type'] == 'CELL' or not kids:
        fit_label(x, y, w, h, r['cell'], 20)
        continue
    # blocks: put the name in the emptiest spot
    size = 34 if r['cell'] == 'ppg_top' else 24 if r['level'] == 2 else 16
    inner = [k for k in px if k[0]['level'] > r['level']]
    while size >= 7:
        lw, lh = 0.62 * size * len(r['cell']), size * 1.2
        spots = [(x + 3 + i * 4, y + 3 + j * 4) for j in range(int(max(0, h - lh - 6) // 4) + 1)
                 for i in range(int(max(0, w - lw - 6) // 4) + 1)] if w > lw + 6 and h > lh + 6 else []
        free = [s for s in spots if not any(k[1] < s[0] + lw and s[0] < k[1] + k[3] and
                                            k[2] < s[1] + lh and s[1] < k[2] + k[4] for k in inner)]
        if free:
            cx, cy = x + w / 2 - lw / 2, y + h / 2 - lh / 2
            sx, sy = min(free, key=lambda s: (s[0] - cx) ** 2 + (s[1] - cy) ** 2)
            text(sx + lw / 2, sy + size, r['cell'], size, weight=700)
            break
        size -= 2

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'font-family="Inter, Segoe UI, Helvetica, Arial, DejaVu Sans, sans-serif">'
       f'<rect width="{W}" height="{H}" fill="#fff"/>' + '\n'.join(out) + '</svg>\n')
open(OUT + '.svg', 'w').write(svg)
cairosvg.svg2png(bytestring=svg.encode(), write_to=OUT + '.png')
