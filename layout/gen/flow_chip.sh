#!/bin/bash
# chip flow: generate core + pad ring -> .mag -> DRC -> flat extract -> LVS
set -e
cd "$(dirname "$0")"
python3 build_chip.py
rm -f ../mag/*.mag ../mag/*.ext
./run_magic.sh ../gen/build.tcl > ../lvs/build.log 2>&1
CELLS="ppg_top ppg_chip" ./run_magic.sh ../gen/drc_cells.tcl 2>&1 | grep -E "^DRC|^   " | tee ../lvs/drc.log
TOP=ppg_top ./run_magic.sh ../gen/extract.tcl > ../lvs/extract_top.log 2>&1
python3 lvs.py ../lvs/ppg_top.spice ../../sim/ppg_top.spice ppg_top > ../lvs/lvs_ppg_top.log; tail -1 ../lvs/lvs_ppg_top.log
TOP=ppg_chip ./run_magic.sh ../gen/extract.tcl > ../lvs/extract_chip.log 2>&1
python3 lvs.py ../lvs/ppg_chip.spice ../lvs/ppg_chip_ref.spice ppg_chip > ../lvs/lvs_ppg_chip.log; grep -vE "^  [a-z]" ../lvs/lvs_ppg_chip.log
