load ppg_chip
select top cell
gds write ../gds/ppg_chip.gds
load ppg_top
gds write ../gds/ppg_top.gds
load ppg_chip
select top cell
expand
plot pnm ../gds/ppg_chip.pnm 1600
load ppg_top
select top cell
expand
plot pnm ../gds/ppg_top.pnm 1600
quit -noprompt
