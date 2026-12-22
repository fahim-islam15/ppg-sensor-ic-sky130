#!/usr/bin/env python3
"""Build ppg_chip = ppg_top core + pad ring, plus the chip-level reference
netlist (core + ESD diodes) for LVS."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_all                          # noqa: E402
from lay import Lib                       # noqa: E402
from chip import build_chip               # noqa: E402
from netlist import parse                 # noqa: E402

# pad slot assignment (slots counted left->right / bottom->top)
SIDES = {
    'right':  [(5, 'vdda'), (4, 'vssa'), (3, 'led_k'), (2, 'pt_e'), (1, 'beat'), (0, 'ppg_out')],
    'top':    [(1, 'pd'), (2, 'pulse'), (3, 'rst'), (4, 'rl0'), (5, 'rl1'), (6, 'rl2'), (7, 'rl3')],
    'left':   [(6, 'g0'), (5, 'g1'), (3, 'g2'), (2, 'g3')],
    'bottom': [(2, 'en0'), (4, 'en1'), (6, 'en2'), (8, 'en3')],
}
WIDTHS = {'vdda': 4000, 'vssa': 10000, 'led_k': 10000}

# ESD diode geometry (must match padring._diode): 12 x 2 um
D_AREA = 24.0
D_PERIM = 28.0


def write_reference(path, ports):
    src = open(build_all.NETLIST).read()
    sigs = [p for p in ports if p not in ('vdda', 'vssa')]
    with open(path, 'w') as f:
        f.write("* ppg_chip reference = ppg_top + pad ESD diodes\n")
        f.write(src.replace('.end\n', '').rstrip() + "\n\n")
        f.write(".subckt ppg_chip " + " ".join(ports) + "\n")
        f.write("Xcore " + " ".join(ports) + " ppg_top\n")
        for i, p in enumerate(sigs):
            # n+/psub diode: anode = substrate (vssa), cathode = pad
            f.write(f"XDN{i} vssa {p} sky130_fd_pr__diode_pw2nd_05v5 area={D_AREA} pj={D_PERIM}\n")
            if p != 'led_k':
                # p+/nwell diode: anode = pad, cathode = nwell (vdda)
                f.write(f"XDP{i} {p} vdda sky130_fd_pr__diode_pd2nw_05v5 area={D_AREA} pj={D_PERIM}\n")
        f.write(".ends\n.end\n")


def main():
    subs = parse(build_all.NETLIST)
    lib = Lib()
    built = {}
    core = build_all.build_sub('ppg_top', subs, lib, built)
    chip = build_chip('ppg_chip', core, SIDES, WIDTHS)
    lib.add(chip)
    lib.write(os.path.join(HERE, 'build.tcl'))
    write_reference(os.path.join(HERE, '..', 'verification', 'netlists', 'ppg_chip_ref.spice'), subs['ppg_top']['pins'])
    b = chip.bbox
    print(f"ppg_chip {(b[2]-b[0])/1000:.1f} x {(b[3]-b[1])/1000:.1f} um, "
          f"route conflicts: {chip.n_conflicts}")


if __name__ == '__main__':
    main()
