# klayout -rm open_klayout.py   (opens ppg_chip and ppg_top in two tabs)
import os
import pya
here = os.path.dirname(os.path.abspath(__file__))
pdk = os.environ.get("PDK_ROOT") or "/usr/local/share/pdk"
lyp = os.path.join(pdk, "sky130A/libs.tech/klayout/tech/sky130A.lyp")
mw = pya.Application.instance().main_window()
for i, name in enumerate(["ppg_chip", "ppg_top"]):
    mw.load_layout(os.path.join(here, "..", "gds", name + ".gds"), "sky130A", 0 if i == 0 else 1)
    v = mw.current_view()
    v.load_layer_props(lyp)
    v.max_hier()
    v.zoom_fit()
mw.select_view(0)
