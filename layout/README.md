# ppg_top layout (magic, sky130A)

Generated layout of the PPG sensor IC from `../simulation/ppg_top.spice`.

| cell       | size            | DRC (magic drc(full)) | LVS                         |
|------------|-----------------|-----------------------|-----------------------------|
| `ppg_top`  | ~787 x 583 um   | 0 errors              | MATCH vs `simulation/ppg_top.spice` |
| `ppg_chip` | 1240 x 1040 um  | 0 errors              | MATCH vs `verification/netlists/ppg_chip_ref.spice` |

## Regenerate

    scripts/flow_chip.sh        # core + pad ring: build, DRC, extract, LVS (~1 min)
    scripts/flow.sh ppg_top     # core or any block only (e.g. scripts/flow.sh fcota)

Open: `cd magic && magic ppg_chip`. The `.magicrc` in that folder loads sky130A and finds every block folder. Set `PDK_ROOT` if the PDK is not in `/usr/local/share/pdk`.
GDS: `gds/ppg_chip.gds`, `gds/ppg_top.gds`. The `.oas` files in `oasis/` have the same geometry, compressed, plus text labels for the browser viewers (`scripts/make_oasis.py`).

## How it is built (scripts/)

- `prim.py`: device macros. These are multi-finger MOS (01v8, lvt, g5v0d10v5) with a tap ring for the latch-up rules, xhigh_po 0.35 resistor arrays (serpentine segments in series), and MIM cap arrays of 10x10 um units. Every terminal is a vertical m1 strip on the macro's top edge.
- `block.py`: places macros in rows. Each row has a channel of m2 tracks above it, one per net. Nets shared between rows, and block ports, use m3 "spines" on the right of the block. A block's ports are m3 pins on its top edge, so the blocks nest the same way (fcota inside stage1/stage2, tg, pres, inv, ...).
- `build_all.py`: builds one magic cell per schematic subckt, straight from the netlist.
- `padring.py`, `chip.py`, `build_chip.py`: the pad ring and chip-level routing.
  - Pads are 80x80 um (m3/m4/m5 stack with a glass opening).
  - Every signal pad has a p+/nwell diode to vdda and an n+/psub diode to vssa, each 24 um². led_k gets only the n-diode, because it may rise above vdda.
  - vdda and vssa run as concentric 10 um m5 rings.
  - Routing from the core to the pads keeps vertical wires on m3 and horizontal wires on m4, with one track per net.
- `lvs.py`: graph-based LVS that stands in for netgen, which isn't installed. It merges parallel MOS/caps and series resistors, matches resistor L within the 5 nm grid, and matches nets anchored on the port names. It was tested with injected wiring and parameter errors, and it caught all of them.

## Wide nets

The LED path (led_k -> XOC -> dk -> XO* -> vss) carries up to about 9 mA. Its wires are 4 um wide inside the core and 10 um from the core to the pads.

## Not done / before tapeout

- Re-run LVS with netgen (`sudo apt install netgen-lvs`, then use the sky130A netgen setup).
- Run sign-off DRC in KLayout. That includes metal density and fill (`generate_fill.py`) and the antenna check. Magic's DRC doesn't cover density.
- The analog matching is basic: no common-centroid layout for the OTA input pair or the cap arrays, and no dummies. Rows are packed for area, not for matching.
- There's no power clamp between vdda and vssa. The pads are generic bond pads, not the sky130_fd_io cells.
- Post-layout extraction and simulation with parasitics.
