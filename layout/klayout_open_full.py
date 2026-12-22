import pya
lyp="/usr/local/share/pdk/sky130A/libs.tech/klayout/tech/sky130A.lyp"
mw=pya.Application.instance().main_window()
for i,f in enumerate(["/home/fahim/ppg_xschem/layout/gds/ppg_chip.gds","/home/fahim/ppg_xschem/layout/gds/ppg_top.gds"]):
    mw.load_layout(f, "sky130A", 0 if i==0 else 1)
    v=mw.current_view()
    v.load_layer_props(lyp)
    v.max_hier()
    v.zoom_fit()
mw.select_view(0)
