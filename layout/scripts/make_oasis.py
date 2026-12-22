#!/usr/bin/env python3
"""Write oasis/ppg_chip.oas and oasis/ppg_top.oas from the GDS files for the browser viewers.

Same geometry, plus text labels for Tiny Tapeout GDS Explorer. It only reads labels
that sit on li1-met4 shapes of the top cell, and needs supplies called VDD and VSS.

pip install klayout
"""
import os

import klayout.db as db

HERE = os.path.dirname(os.path.abspath(__file__))
RENAME = {'vdda': 'VDD', 'vssa': 'VSS'}
MET3, MET4 = 70, 71

for name in ('ppg_chip', 'ppg_top'):
    ly = db.Layout()
    ly.read(os.path.join(HERE, '..', 'gds', name + '.gds'))
    top = ly.top_cell()
    own = {m: db.Region(top.shapes(ly.layer(m, 20))) for m in (MET3, MET4)}
    pins = {}
    for li in ly.layer_indexes():
        if ly.get_info(li).datatype == 5:
            for s in top.shapes(li).each():
                if s.is_text():
                    pins[s.text.string] = db.Point(s.text.x, s.text.y)
    # chip wires stop 80 um from the pad centre, at the pad cell edge (pads are 100 um apart)
    reach = 85000 if name == 'ppg_chip' else 0
    for pin, at in pins.items():
        area = db.Region(db.Box(at.x - reach - 5, at.y - reach - 5, at.x + reach + 5, at.y + reach + 5))
        for m in (MET4, MET3):
            hit = (own[m] & area).merged()
            if not hit.is_empty():
                p = hit[0].bbox().center()
                top.shapes(ly.layer(m, 5)).insert(db.Text(RENAME.get(pin, pin), db.Trans(p.x, p.y)))
                break
        else:
            raise SystemExit(f'{name}: no top-level wire found at pin {pin}')
    opt = db.SaveLayoutOptions()
    opt.format = 'OASIS'
    opt.oasis_compression_level = 10
    ly.write(os.path.join(HERE, '..', 'oasis', name + '.oas'), opt)
    print(name, len(pins), 'pins labelled')
