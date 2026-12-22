PPG heartbeat sensor IC - xschem schematics (sky130A)
=====================================================
Open ppg_top.sch (top level). Every block is a wired transistor-level schematic
with its own symbol (press 'e' on an instance to descend, Ctrl+e to return):

  ppg_top.sch   top level: all blocks + 10 inverters, connected by net labels
  bias.sch      PTAT beta-multiplier 50 nA, start-up, power-down, OTA bias sinks
  vref.sch      reference ladder vh/vm/vl/v3 + filtered VCM (vf)
  prrep.sch     replica bias for the feedback pseudo-resistors
  pres.sch      complementary pseudo-resistor (LVT PMOS + LVT NMOS)
  fcota.sch     folded-cascode OTA (used twice)
  stage1.sch    40 dB capacitive-feedback LNA
  stage2.sch    PGA with switched Cf bank (2/5/10/20x)
  photo.sch     phototransistor input: RL bank + S/H gate
  comp.sch      beat comparator with +/-90 mV switched-reference hysteresis
  leddrv.sch    LED current sink, 4-bit, 0.6 mA steps
  ppgbuf.sch    PPG_OUT buffer
  tg.sch, inv.sch   transmission gate, inverter

Devices are real sky130 PDK symbols (nfet_01v8, pfet_01v8, *_lvt, nfet_g5v0d10v5,
res_xhigh_po_0p35, cap_mim_m3_1). Resistor L = R x 0.35 um / 2000 ohm/sq
(model check: L=175 -> 999.6 kohm). Caps are 10x10 um units (206.6 fF each);
MF = number of units, so every gain ratio is exact.

Verified: the xschem netlist was compared device-by-device with the simulated
netlist (172 instances, every pin net, model, W, L, m: all match), and simulated
with real PDK R and C models: start-up + 72 BPM heartbeat reads 71.9 BPM.

sim/ppg_top.spice is the netlist xschem produces (top cell as .subckt;
in xschem enable Options > 'LVS netlist: Top level is a .subckt', or uncomment
the **.subckt / **.ends lines). sim/tb_heartbeat.spice runs it.

Setup: edit xschemrc (PDK_ROOT) or add this folder to XSCHEM_LIBRARY_PATH.
Simulation tips: use .options method=gear (the xhigh_po resistor model can
diverge with trapezoidal integration); hold RST high >= 10 ms after power-up;
count BEAT falling edges with a 250 ms lockout.
The grey annotation texts on each MOS (id/gm/...) fill in after you simulate
with xschem's back-annotation.
