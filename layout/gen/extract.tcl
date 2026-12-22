# flat LVS extraction of $::env(TOP) -> ../lvs/$TOP.spice
set top $::env(TOP)
load $top
select top cell
extract no all
extract do local
extract all
ext2spice lvs
ext2spice hierarchy off
ext2spice subcircuit top on
ext2spice -o ../lvs/$top.spice
quit -noprompt
