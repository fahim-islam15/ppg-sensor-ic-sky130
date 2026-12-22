# PPG Heartbeat Sensor IC (sky130A)

Analog front end for a photoplethysmography (PPG) heartbeat sensor, designed at transistor level on the SkyWater 130 nm process. The LED and phototransistor are off-chip. The chip drives the LED, amplifies the pulse signal and outputs a digital beat.

![Chip layout](png/layout_chip.png)

## Status

| Check | Result |
|---|---|
| Transient simulation, 72 BPM input (pre-layout, tt) | reads 71.9 BPM |
| DRC, Magic `drc(full)` | 0 errors on `ppg_top` and `ppg_chip` |
| LVS, custom Python checker (`layout/gen/lvs.py`) | match on `ppg_top` and `ppg_chip` |
| Core size (`ppg_top`) | about 787 x 583 um |
| Chip size with pads (`ppg_chip`) | 1240 x 1040 um |

Not tapeout-ready. Still to do:

- LVS with netgen
- KLayout sign-off DRC, including metal density, fill and antenna
- Post-layout simulation with parasitics
- Better matching for the OTA input pair and the capacitor arrays
- A power clamp between vdda and vssa

Details are in [layout/README.md](layout/README.md).

## Top level

![Top-level schematic](png/ppg_top.png)

Signal path: `photo` -> `stage1` -> `stage2` -> `comp` (BEAT) and `ppgbuf` (PPG_OUT).

| Block | Function | Schematic |
|---|---|---|
| `bias` | 50 nA PTAT beta-multiplier, start-up, power-down, OTA bias | [view](png/bias.png) |
| `vref` | Reference ladder and filtered common-mode voltage | [view](png/vref.png) |
| `prrep` | Replica bias for the pseudo-resistors | [view](png/prrep.png) |
| `pres` | Complementary pseudo-resistor (LVT PMOS + LVT NMOS) | [view](png/pres.png) |
| `photo` | Phototransistor input: load resistor bank and sample/hold gate | [view](png/photo.png) |
| `fcota` | Folded-cascode OTA, used in both gain stages | [view](png/fcota.png) |
| `stage1` | 40 dB capacitive-feedback LNA | [view](png/stage1.png) |
| `stage2` | Programmable gain amplifier: 2x, 5x, 10x, 20x | [view](png/stage2.png) |
| `comp` | Beat comparator with +/-90 mV hysteresis | [view](png/comp.png) |
| `ppgbuf` | PPG_OUT buffer | [view](png/ppgbuf.png) |
| `leddrv` | 4-bit LED current sink, 0.6 mA steps | [view](png/leddrv.png) |
| `tg`, `inv` | Transmission gate, inverter | [tg](png/tg.png), [inv](png/inv.png) |

All schematics are also in [PPG_IC_schematics.pdf](PPG_IC_schematics.pdf).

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

Needs xschem and the sky130A PDK. The default PDK location is `/usr/local/share/pdk`. Set `PDK_ROOT` if yours is elsewhere.

```bash
xschem ppg_top.sch
```

Press `e` on a block to go into it and `Ctrl+e` to go back.

## Simulate

Replace `/PATH/TO` in `sim/tb_heartbeat.spice` with your PDK path, then:

```bash
cd sim
ngspice tb_heartbeat.spice
```

- Keep `method=gear`. The `xhigh_po` resistor model can diverge with trapezoidal integration.
- Use a 250 ms lockout when counting beats.
- To regenerate `ppg_top.spice` from xschem, turn on Options > "LVS netlist: Top level is a .subckt".

## Layout

GDS files: [ppg_chip.gds](layout/gds/ppg_chip.gds) (with pads) and [ppg_top.gds](layout/gds/ppg_top.gds) (core only).

```bash
cd layout/mag
magic -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc ppg_chip
```

Rebuild the layout and rerun DRC and LVS:

```bash
layout/gen/flow_chip.sh
```

## Folders

| Path | Contents |
|---|---|
| `*.sch`, `*.sym` | xschem schematics and symbols |
| `sim/` | Netlist and heartbeat testbench |
| `png/` | Schematic and layout images |
| `layout/mag/`, `layout/gds/` | Magic cells, GDS |
| `layout/gen/` | Python layout generator |
| `layout/lvs/` | Extracted netlists, DRC and LVS logs |
