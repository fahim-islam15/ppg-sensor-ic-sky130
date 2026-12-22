#!/bin/bash
# full flow: generate -> build .mag -> DRC -> flat extract -> LVS
set -e
cd "$(dirname "$0")"
TOP=${1:-ppg_top}
python3 build_all.py $TOP
rm -f ../mag/*.mag ../mag/*.ext
./run_magic.sh ../gen/build.tcl > ../lvs/build.log 2>&1
CELLS="$TOP" ./run_magic.sh ../gen/drc_cells.tcl 2>&1 | grep -E "^DRC|^   " | tee ../lvs/drc_$TOP.log
TOP=$TOP ./run_magic.sh ../gen/extract.tcl > ../lvs/extract.log 2>&1
python3 lvs.py ../lvs/$TOP.spice ../../sim/ppg_top.spice $TOP | tee ../lvs/lvs_$TOP.log | grep -vE "^  [a-z]" 
