# Export DEF + LEF from Magic for make_floorplan_xlsx.py
#
#   cd layout/mag
#   magic -dnull -noconsole -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc ../gen/export_def.tcl
#
# Writes into layout/def/:
#   ppg_chip.def   top level (pads + ppg_top_0)
#   ppg_top.def    the core, one level down (bias, vref, fcota, ...), used with --expand
#   *.lef          one abstract per subcell (gives each instance its SIZE)
# Nothing in layout/mag is modified or saved.

set outdir [file normalize [file join [pwd] .. def]]
file mkdir $outdir

load ppg_chip
select top cell
set here [pwd]
cd $outdir
def write ppg_chip.def
cd $here

# LEF abstract for every cell below ppg_chip (pads, ppg_top and its blocks)
# (a cell's children are only listed once it has been loaded)
proc descendants {c} {
    set out {}
    load $c
    foreach k [cellname list children $c] {
        lappend out $k
        foreach d [descendants $k] { lappend out $d }
    }
    return [lsort -unique $out]
}
foreach c [descendants ppg_chip] {
    load $c
    select top cell
    lef write [file join $outdir $c.lef] -hide
}

load ppg_top
select top cell
cd $outdir
def write ppg_top.def
cd $here

quit -noprompt
