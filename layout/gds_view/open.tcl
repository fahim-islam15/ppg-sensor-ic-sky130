gds readonly true
gds rescale false
gds read ../gds/ppg_chip.gds
load ppg_chip
select top cell
view
box values {*}[box values]
expand
select clear
see *
