#!/usr/bin/env python3
"""Render gds/ppg_chip.gds to docs/images/layout/ppg_chip_layout.png (dark theme).

pip install klayout opencv-python-headless
"""
import os

import cv2
import klayout.db as db
import klayout.lay as lay
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GDS = os.path.join(HERE, '..', 'gds', 'ppg_chip.gds')
OUT = os.path.join(HERE, '..', '..', 'docs', 'images', 'layout', 'ppg_chip_layout.png')
W, MARGIN, OVER = 2000, 25, 2      # output width (px), border (um), oversampling
BG = (0x0b, 0x11, 0x18)

# (gds layer, datatype), colour, opacity, bottom to top
LAYERS = [
    ((64, 20), 0x1f3a4d, 0.55),    # nwell
    ((65, 20), 0x3ddc97, 0.75),    # diffusion
    ((66, 20), 0xff5d73, 0.80),    # poly
    ((67, 20), 0x6c7ae0, 0.50),    # local interconnect
    ((68, 20), 0x3a86ff, 0.65),    # met1
    ((69, 20), 0xb35cff, 0.60),    # met2
    ((70, 20), 0x18c5d9, 0.55),    # met3
    ((89, 44), 0x7df9e9, 0.35),    # MIM capacitor
    ((71, 20), 0xffb347, 0.75),    # met4
    ((72, 20), 0xf4c95d, 0.55),    # met5
    ((76, 20), 0xffe9a8, 0.55),    # pad opening
]

view = lay.LayoutView()
for k, v in (('background-color', '#000000'), ('grid-visible', 'false'), ('text-visible', 'false'),
             ('cell-box-visible', 'false')):
    view.set_config(k, v)
view.load_layout(GDS, True)
view.max_hier()
box = view.active_cellview().layout().top_cell().dbbox().enlarged(MARGIN, MARGIN)
H = round(W * box.height() / box.width())

img = np.empty((H, W, 3), np.float32)
img[:] = BG
for (l, d), color, alpha in LAYERS:
    view.clear_layers()
    p = lay.LayerPropertiesNode()
    p.source_layer, p.source_datatype = l, d
    p.fill_color = p.frame_color = 0xffffff
    p.dither_pattern, p.width = 0, 1
    view.insert_layer(view.end_layers(), p)
    view.zoom_box(box)
    png = view.get_pixels_with_options(W * OVER, H * OVER, 1, 1, 1, box).to_png_data()
    mask = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_GRAYSCALE)
    mask = cv2.resize(mask, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    a = (mask * alpha)[..., None]
    rgb = np.array([color >> 16, color >> 8 & 255, color & 255], np.float32)
    img = img * (1 - a) + rgb * a
cv2.imwrite(OUT, cv2.cvtColor(img.round().clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
