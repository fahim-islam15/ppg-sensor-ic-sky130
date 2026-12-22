#!/bin/bash
# full flow: generate -> build .mag -> DRC -> flat extract -> LVS
set -e
cd "$(dirname "$0")"
TOP=${1:-ppg_top}
python3 build_all.py $TOP
find ../magic \( -name "*.mag" -o -name "*.ext" \) -delete
./run_magic.sh ../scripts/build.tcl > ../verification/logs/build.log 2>&1
python3 organize_cells.py
CELLS="$TOP" ./run_magic.sh ../scripts/drc_cells.tcl 2>&1 | grep -E "^DRC|^   " | tee ../verification/logs/drc_$TOP.log
TOP=$TOP ./run_magic.sh ../scripts/extract.tcl > ../verification/logs/extract.log 2>&1
python3 lvs.py ../verification/netlists/$TOP.spice ../../simulation/ppg_top.spice $TOP | tee ../verification/logs/lvs_$TOP.log | grep -vE "^  [a-z]" 
