#!/bin/bash
# chip flow: generate core + pad ring -> .mag -> DRC -> flat extract -> LVS
set -e
cd "$(dirname "$0")"
python3 build_chip.py
find ../magic \( -name "*.mag" -o -name "*.ext" \) -delete
./run_magic.sh ../scripts/build.tcl > ../verification/logs/build.log 2>&1
python3 organize_cells.py
CELLS="ppg_top ppg_chip" ./run_magic.sh ../scripts/drc_cells.tcl 2>&1 | grep -E "^DRC|^   " | tee ../verification/logs/drc.log
TOP=ppg_top ./run_magic.sh ../scripts/extract.tcl > ../verification/logs/extract_top.log 2>&1
python3 lvs.py ../verification/netlists/ppg_top.spice ../../simulation/ppg_top.spice ppg_top > ../verification/logs/lvs_ppg_top.log; tail -1 ../verification/logs/lvs_ppg_top.log
TOP=ppg_chip ./run_magic.sh ../scripts/extract.tcl > ../verification/logs/extract_chip.log 2>&1
python3 lvs.py ../verification/netlists/ppg_chip.spice ../verification/netlists/ppg_chip_ref.spice ppg_chip > ../verification/logs/lvs_ppg_chip.log; grep -vE "^  [a-z]" ../verification/logs/lvs_ppg_chip.log
