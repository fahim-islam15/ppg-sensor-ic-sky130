# PPG Heartbeat Sensor IC (sky130A)

Analog front end for a photoplethysmography (PPG) heartbeat sensor, designed at transistor level on the SkyWater 130 nm process. The LED and phototransistor are off-chip. The chip drives the LED, amplifies the pulse signal and outputs a digital beat.

![Chip layout](docs/images/layout/ppg_chip_layout.png)

## View the chip in your browser

Opens in the Tiny Tapeout viewers, nothing to install.

| Cell | 3D view | Explore |
|---|---|---|
| `ppg_chip` (with pads) | [3D viewer](https://gds-viewer.tinytapeout.com/?pdk=sky130A&model=https://raw.githubusercontent.com/fahim-islam15/ppg-sensor-ic-sky130/main/layout/oasis/ppg_chip.oas) | [GDS Explorer](https://gds-explorer.tinytapeout.com/viewer?file=https://raw.githubusercontent.com/fahim-islam15/ppg-sensor-ic-sky130/main/layout/oasis/ppg_chip.oas&pdk=sky130A) |
| `ppg_top` (core only) | [3D viewer](https://gds-viewer.tinytapeout.com/?pdk=sky130A&model=https://raw.githubusercontent.com/fahim-islam15/ppg-sensor-ic-sky130/main/layout/oasis/ppg_top.oas) | [GDS Explorer](https://gds-explorer.tinytapeout.com/viewer?file=https://raw.githubusercontent.com/fahim-islam15/ppg-sensor-ic-sky130/main/layout/oasis/ppg_top.oas&pdk=sky130A) |

## Status

| Check | Result |
|---|---|
| Transient simulation, 72 BPM input (pre-layout, tt) | reads 71.9 BPM |
| DRC, Magic `drc(full)` | 0 errors on `ppg_top` and `ppg_chip` |
| LVS, custom Python checker (`layout/scripts/lvs.py`) | match on `ppg_top` and `ppg_chip` |
| Core size (`ppg_top`) | about 787 x 583 um |
| Chip size with pads (`ppg_chip`) | 1240 x 1040 um |

Not tapeout-ready. Still to do:

- LVS with netgen
- KLayout sign-off DRC, including metal density, fill and antenna
- Post-layout simulation with parasitics
- Better matching for the OTA input pair and the capacitor arrays
- A power clamp between vdda and vssa

Details are in [layout/README.md](layout/README.md).

## Floorplan

![Floorplan](floorplan/ppg_chip_floorplan.png)

[ppg_chip_floorplan.xlsm](floorplan/ppg_chip_floorplan.xlsm) is the interactive Excel version: click a block to find it in the block list. It needs macros enabled. The images are drawn from that workbook by the scripts in `floorplan/`.

### Detailed view

Every block and cell, with cell names. The [SVG version](floorplan/ppg_chip_floorplan_detail.svg) stays sharp when you zoom in.

![Detailed floorplan](floorplan/ppg_chip_floorplan_detail.png)

## Top level

![Top-level schematic](docs/images/schematics/ppg_top.png)

Signal path: `photo` -> `stage1` -> `stage2` -> `comp` (BEAT) and `ppgbuf` (PPG_OUT).

| Block | Function | Schematic |
|---|---|---|
| `bias` | 50 nA PTAT beta-multiplier, start-up, power-down, OTA bias | [view](docs/images/schematics/bias.png) |
| `vref` | Reference ladder and filtered common-mode voltage | [view](docs/images/schematics/vref.png) |
| `prrep` | Replica bias for the pseudo-resistors | [view](docs/images/schematics/prrep.png) |
| `pres` | Complementary pseudo-resistor (LVT PMOS + LVT NMOS) | [view](docs/images/schematics/pres.png) |
| `photo` | Phototransistor input: load resistor bank and sample/hold gate | [view](docs/images/schematics/photo.png) |
| `fcota` | Folded-cascode OTA, used in both gain stages | [view](docs/images/schematics/fcota.png) |
| `stage1` | 40 dB capacitive-feedback LNA | [view](docs/images/schematics/stage1.png) |
| `stage2` | Programmable gain amplifier: 2x, 5x, 10x, 20x | [view](docs/images/schematics/stage2.png) |
| `comp` | Beat comparator with +/-90 mV hysteresis | [view](docs/images/schematics/comp.png) |
| `ppgbuf` | PPG_OUT buffer | [view](docs/images/schematics/ppgbuf.png) |
| `leddrv` | 4-bit LED current sink, 0.6 mA steps | [view](docs/images/schematics/leddrv.png) |
| `tg`, `inv` | Transmission gate, inverter | [tg](docs/images/schematics/tg.png), [inv](docs/images/schematics/inv.png) |

All schematics are also in [PPG_IC_schematics.pdf](docs/PPG_IC_schematics.pdf).

## Pins

| Pin | Function |
|---|---|
| `vdda`, `vssa` | 1.8 V supply, ground |
| `pt_e` | Phototransistor emitter (collector to vdda) |
| `led_k` | LED cathode (LED fed from 3.3 V) |
| `beat` | Beat output (count falling edges) |
| `ppg_out` | Buffered analog PPG output |
| `pd` | Power-down |
| `pulse` | Sample/hold gate control |
| `rst` | Reset, hold high for at least 10 ms after power-up |
| `rl0`-`rl3` | Load resistor select |
| `g0`-`g3` | Gain select |
| `en0`-`en3` | LED current select |

## Open the schematics

Needs xschem and the sky130A PDK. Point xschem at the PDK's own setup file, then open the top level:

```bash
cd schematics
xschem --rcfile $PDK_ROOT/sky130A/libs.tech/xschem/xschemrc ppg_top.sch
```

Press `e` on a block to go into it and `Ctrl+e` to go back.

## Simulate

Replace `/PATH/TO` in `simulation/tb_heartbeat.spice` with your PDK path, then:

```bash
cd simulation
ngspice tb_heartbeat.spice
```

- Keep `method=gear`. The `xhigh_po` resistor model can diverge with trapezoidal integration.
- Use a 250 ms lockout when counting beats.
- To regenerate `simulation/ppg_top.spice` from xschem, turn on Options > "LVS netlist: Top level is a .subckt".

## Layout

GDS files: [ppg_chip.gds](layout/gds/ppg_chip.gds) (with pads) and [ppg_top.gds](layout/gds/ppg_top.gds) (core only).

```bash
cd layout/magic
magic ppg_chip
```

Rebuild the layout and rerun DRC and LVS:

```bash
layout/scripts/flow_chip.sh
```

## Folders

```
schematics/            xschem schematics (.sch) and symbols (.sym)
simulation/            netlist and heartbeat testbench
layout/
  magic/               Magic cells, one folder per block (bias/, comp/, ... pads/, top/)
  gds/                 GDS files
  oasis/               same layouts as compact OASIS, used by the browser viewers
  scripts/             layout generator, DRC, extraction and LVS scripts
  verification/        logs/ and netlists/
floorplan/             floorplan images, Excel workbook, drawing scripts
docs/                  schematics PDF and images
```

`.sch` and `.sym` files stay together because xschem looks for a block's schematic next to its symbol.
