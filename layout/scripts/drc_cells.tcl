# usage: magic ... drc_cells.tcl  (env CELLS)
drc on
drc style drc(full)
foreach c $::env(CELLS) {
  load $c
  select top cell
  drc check
  drc catchup
  set r [drc listall why]
  puts "DRC $c: [drc listall count total] errors"
  foreach {w b} $r {puts "   $w : [llength $b] [lindex $b 0]"}
}
quit -noprompt
