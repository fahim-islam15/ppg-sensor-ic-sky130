v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {sky130_fd_pr/pfet_01v8.sym} 20 0 0 1 {name=A1 L=8 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {4/8  47.67nA} -98 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 20 130 0 1 {name=A2 L=8 W=4 nf=1 mult=11 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {4/8 x11  47.67nA} -98 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} 240 0 0 1 {name=A4 L=8 W=4 nf=1 mult=11 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {4/8 x11  4.63nA} 122 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 200 130 0 0 {name=A3 L=8 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {4/8  4.63nA} 246 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} 420 0 0 0 {name=A5 L=8 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {4/8  424pA} 466 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 460 130 0 1 {name=A6 L=8 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {4/8  424pA} 342 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8_lvt.sym} 640 0 0 0 {name=REP L=100 W=0.42 nf=1 mult=4 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=pfet_01v8_lvt spiceprefix=X}
T {0.42/100 x4  452pA} 686 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 640 130 0 0 {name=A7 L=8 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {4/8  452pA} 686 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} 860 0 0 0 {name=A8 L=8 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {4/8  47.42nA} 906 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} 880 130 0 0 {name=RSH L=1435.0 model=res_xhigh_po_0p35 spiceprefix=X mult=1}
N 860 130 840 130 {}
C {lab_pin.sym} 840 130 0 0 {name=l1 sig_type=std_logic lab=vss}
T {8.2Meg (L=1435.0)} 894 124 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 860 260 0 0 {name=A9 L=8 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {4/8  49.31nA} 906 282 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} 1080 0 0 0 {name=B2 L=8 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {4/8  47.54nA} 1126 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} 1100 130 0 0 {name=RSN L=1435.0 model=res_xhigh_po_0p35 spiceprefix=X mult=1}
N 1080 130 1060 130 {}
C {lab_pin.sym} 1060 130 0 0 {name=l2 sig_type=std_logic lab=vss}
T {8.2Meg (L=1435.0)} 1114 124 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 1080 260 0 0 {name=B3 L=8 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {4/8  47.70nA} 1126 282 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} 1300 0 0 0 {name=B1 L=8 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {4/8  422pA} 1346 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8_lvt.sym} 1300 130 0 0 {name=NREP L=100 W=0.42 nf=1 mult=4 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=nfet_01v8_lvt spiceprefix=X}
T {0.42/100 x4  422pA} 1346 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8_lvt.sym} 1520 0 0 0 {name=SP L=100 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=pfet_01v8_lvt spiceprefix=X}
T {0.42/100  off} 1566 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 1740 0 0 0 {name=SN L=100 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {0.42/100  off} 1786 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 1960 0 0 0 {name=RP L=20 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {0.42/20  off} 2006 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} 2180 0 0 0 {name=RN L=20 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {0.42/20  off} 2226 22 0 0 0.22 0.22 {layer=7}
N 0 30 0 60 {}
N 0 60 0 100 {}
C {lab_pin.sym} 0 60 0 0 {name=l3 sig_type=std_logic lab=na}
N 0 -30 0 -50 {}
C {lab_pin.sym} 0 -50 3 0 {name=l4 lab=vdd}
N 0 160 0 180 {}
C {lab_pin.sym} 0 180 1 0 {name=l5 lab=vss}
N 220 30 220 60 {}
N 220 60 220 100 {}
C {lab_pin.sym} 220 60 0 0 {name=l6 sig_type=std_logic lab=pa}
N 220 -30 220 -50 {}
C {lab_pin.sym} 220 -50 3 0 {name=l7 lab=vdd}
N 220 160 220 180 {}
C {lab_pin.sym} 220 180 1 0 {name=l8 lab=vss}
N 440 30 440 60 {}
N 440 60 440 100 {}
C {lab_pin.sym} 440 60 0 1 {name=l9 sig_type=std_logic lab=ns}
N 440 -30 440 -50 {}
C {lab_pin.sym} 440 -50 3 0 {name=l10 lab=vdd}
N 440 160 440 180 {}
C {lab_pin.sym} 440 180 1 0 {name=l11 lab=vss}
N 660 30 660 60 {}
N 660 60 660 100 {}
C {lab_pin.sym} 660 60 0 1 {name=l12 sig_type=std_logic lab=vgp}
N 660 -30 660 -60 {}
C {lab_pin.sym} 660 -60 0 1 {name=l13 sig_type=std_logic lab=vrs}
N 660 160 660 180 {}
C {lab_pin.sym} 660 180 1 0 {name=l14 lab=vss}
N 880 30 880 60 {}
N 880 60 880 100 {}
C {lab_pin.sym} 880 60 0 1 {name=l15 sig_type=std_logic lab=vrs}
N 880 160 880 200 {}
N 880 200 880 230 {}
C {lab_pin.sym} 880 200 0 1 {name=l16 sig_type=std_logic lab=vm}
N 880 -30 880 -50 {}
C {lab_pin.sym} 880 -50 3 0 {name=l17 lab=vdd}
N 880 290 880 310 {}
C {lab_pin.sym} 880 310 1 0 {name=l18 lab=vss}
N 1100 30 1100 60 {}
N 1100 60 1100 100 {}
C {lab_pin.sym} 1100 60 0 1 {name=l19 sig_type=std_logic lab=vm}
N 1100 160 1100 200 {}
N 1100 200 1100 230 {}
C {lab_pin.sym} 1100 200 0 1 {name=l20 sig_type=std_logic lab=vrn}
N 1100 -30 1100 -50 {}
C {lab_pin.sym} 1100 -50 3 0 {name=l21 lab=vdd}
N 1100 290 1100 310 {}
C {lab_pin.sym} 1100 310 1 0 {name=l22 lab=vss}
N 1320 30 1320 60 {}
N 1320 60 1320 100 {}
C {lab_pin.sym} 1320 60 0 1 {name=l23 sig_type=std_logic lab=vgn}
N 1320 -30 1320 -50 {}
C {lab_pin.sym} 1320 -50 3 0 {name=l24 lab=vdd}
N 1320 160 1320 190 {}
C {lab_pin.sym} 1320 190 0 1 {name=l25 sig_type=std_logic lab=vrn}
N 1540 -30 1540 -60 {}
C {lab_pin.sym} 1540 -60 0 1 {name=l26 sig_type=std_logic lab=vgpm}
N 1540 30 1540 60 {}
C {lab_pin.sym} 1540 60 0 1 {name=l27 sig_type=std_logic lab=vgp}
N 1760 -30 1760 -60 {}
C {lab_pin.sym} 1760 -60 0 1 {name=l28 sig_type=std_logic lab=vgn}
N 1760 30 1760 60 {}
C {lab_pin.sym} 1760 60 0 1 {name=l29 sig_type=std_logic lab=vgnm}
N 1980 -30 1980 -60 {}
C {lab_pin.sym} 1980 -60 0 1 {name=l30 sig_type=std_logic lab=vgpm}
N 1980 30 1980 50 {}
C {lab_pin.sym} 1980 50 1 0 {name=l31 lab=vss}
N 2200 -30 2200 -50 {}
C {lab_pin.sym} 2200 -50 3 0 {name=l32 lab=vdd}
N 2200 30 2200 60 {}
C {lab_pin.sym} 2200 60 0 1 {name=l33 sig_type=std_logic lab=vgnm}
N 40 130 40 60 {}
N 40 60 0 60 {}
N 260 0 260 60 {}
N 260 60 220 60 {}
N 480 130 480 60 {}
N 480 60 440 60 {}
N 620 0 620 60 {}
N 620 60 660 60 {}
N 1280 130 1280 60 {}
N 1280 60 1320 60 {}
N 40 130 110 130 {}
N 110 130 180 130 {}
C {lab_pin.sym} 110 130 0 1 {name=l34 sig_type=std_logic lab=na}
N 260 0 330 0 {}
N 330 0 400 0 {}
C {lab_pin.sym} 330 0 0 1 {name=l35 sig_type=std_logic lab=pa}
N 480 130 550 130 {}
N 550 130 620 130 {}
C {lab_pin.sym} 550 130 0 1 {name=l36 sig_type=std_logic lab=ns}
N 40 0 60 0 {}
C {lab_pin.sym} 60 0 0 1 {name=l37 sig_type=std_logic lab=pb}
N 0 0 -20 0 {}
C {lab_pin.sym} -20 0 0 0 {name=l38 sig_type=std_logic lab=vdd}
N 0 130 -20 130 {}
C {lab_pin.sym} -20 130 0 0 {name=l39 sig_type=std_logic lab=vss}
N 220 0 200 0 {}
C {lab_pin.sym} 200 0 0 0 {name=l40 sig_type=std_logic lab=vdd}
N 220 130 240 130 {}
C {lab_pin.sym} 240 130 0 1 {name=l41 sig_type=std_logic lab=vss}
N 440 0 460 0 {}
C {lab_pin.sym} 460 0 0 1 {name=l42 sig_type=std_logic lab=vdd}
N 440 130 420 130 {}
C {lab_pin.sym} 420 130 0 0 {name=l43 sig_type=std_logic lab=vss}
N 660 0 680 0 {}
C {lab_pin.sym} 680 0 0 1 {name=l44 sig_type=std_logic lab=vrs}
N 660 130 680 130 {}
C {lab_pin.sym} 680 130 0 1 {name=l45 sig_type=std_logic lab=vss}
N 840 0 820 0 {}
C {lab_pin.sym} 820 0 0 0 {name=l46 sig_type=std_logic lab=pb}
N 880 0 900 0 {}
C {lab_pin.sym} 900 0 0 1 {name=l47 sig_type=std_logic lab=vdd}
N 840 260 820 260 {}
C {lab_pin.sym} 820 260 0 0 {name=l48 sig_type=std_logic lab=n1}
N 880 260 900 260 {}
C {lab_pin.sym} 900 260 0 1 {name=l49 sig_type=std_logic lab=vss}
N 1060 0 1040 0 {}
C {lab_pin.sym} 1040 0 0 0 {name=l50 sig_type=std_logic lab=pb}
N 1100 0 1120 0 {}
C {lab_pin.sym} 1120 0 0 1 {name=l51 sig_type=std_logic lab=vdd}
N 1060 260 1040 260 {}
C {lab_pin.sym} 1040 260 0 0 {name=l52 sig_type=std_logic lab=n1}
N 1100 260 1120 260 {}
C {lab_pin.sym} 1120 260 0 1 {name=l53 sig_type=std_logic lab=vss}
N 1280 0 1260 0 {}
C {lab_pin.sym} 1260 0 0 0 {name=l54 sig_type=std_logic lab=pa}
N 1320 0 1340 0 {}
C {lab_pin.sym} 1340 0 0 1 {name=l55 sig_type=std_logic lab=vdd}
N 1320 130 1340 130 {}
C {lab_pin.sym} 1340 130 0 1 {name=l56 sig_type=std_logic lab=vss}
N 1500 0 1480 0 {}
C {lab_pin.sym} 1480 0 0 0 {name=l57 sig_type=std_logic lab=rst}
N 1540 0 1560 0 {}
C {lab_pin.sym} 1560 0 0 1 {name=l58 sig_type=std_logic lab=vgp}
N 1720 0 1700 0 {}
C {lab_pin.sym} 1700 0 0 0 {name=l59 sig_type=std_logic lab=rstb}
N 1760 0 1780 0 {}
C {lab_pin.sym} 1780 0 0 1 {name=l60 sig_type=std_logic lab=vss}
N 1940 0 1920 0 {}
C {lab_pin.sym} 1920 0 0 0 {name=l61 sig_type=std_logic lab=rst}
N 1980 0 2000 0 {}
C {lab_pin.sym} 2000 0 0 1 {name=l62 sig_type=std_logic lab=vss}
N 2160 0 2140 0 {}
C {lab_pin.sym} 2140 0 0 0 {name=l63 sig_type=std_logic lab=rstb}
N 2200 0 2220 0 {}
C {lab_pin.sym} 2220 0 0 1 {name=l64 sig_type=std_logic lab=vdd}
C {iopin.sym} -260 -140 0 0 {name=p65 lab=vgpm}
C {iopin.sym} -260 -110 0 0 {name=p66 lab=vgnm}
C {iopin.sym} -260 -80 0 0 {name=p67 lab=vm}
C {iopin.sym} -260 -50 0 0 {name=p68 lab=pb}
C {iopin.sym} -260 -20 0 0 {name=p69 lab=n1}
C {iopin.sym} -260 10 0 0 {name=p70 lab=vdd}
C {iopin.sym} -260 40 0 0 {name=p71 lab=vss}
C {iopin.sym} -260 70 0 0 {name=p72 lab=rst}
C {iopin.sym} -260 100 0 0 {name=p73 lab=rstb}
T {prrep - replica bias for the feedback pseudo-resistors (gate lines vgpm / vgnm)} -300 -260 0 0 0.45 0.45 {}
T {sky130A | W/L in um, x = multiplier, current = simulated ID at tt 27 C} -300 -215 0 0 0.25 0.25 {layer=7}
