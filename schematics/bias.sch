v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {sky130_fd_pr/pfet_01v8.sym} 20 0 0 1 {name=MP2 L=8 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {4/8  47.57nA} -98 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 20 130 0 1 {name=MN2 L=8 W=4 nf=1 mult=4 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {4/8 x4  47.58nA} -98 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} 0 260 0 0 {name=RB L=175.0 model=res_xhigh_po_0p35 spiceprefix=X mult=1}
N -20 260 -40 260 {}
C {lab_pin.sym} -40 260 0 0 {name=l1 sig_type=std_logic lab=vss}
T {1Meg (L=175.0)} 14 254 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} 200 0 0 0 {name=MP1 L=8 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {4/8  47.64nA} 246 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 200 130 0 0 {name=MN1 L=8 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {4/8  47.64nA} 246 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} 420 0 0 0 {name=MS3 L=100 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {0.42/100  22.99nA} 466 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 420 130 0 0 {name=MS2 L=1 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {4/1  22.99nA} 466 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 640 130 0 0 {name=MS1 L=1 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {0.42/1  off} 686 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} 860 0 0 0 {name=MI1 L=0.15 W=1 nf=1 mult=1 ad=0.29 as=0.29 pd=2.58 ps=2.58 nrd=0.29 nrs=0.29 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {1/0.15  off} 906 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 860 130 0 0 {name=MI2 L=0.15 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {0.42/0.15  off} 906 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} 1080 0 0 0 {name=MD1 L=0.15 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {0.42/0.15  6pA} 1126 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 1300 130 0 0 {name=MD2 L=0.15 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {0.42/0.15  off} 1346 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 1520 130 0 0 {name=MD3 L=0.15 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {0.42/0.15  off} 1566 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 1780 130 0 1 {name=MO1 L=80 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {4/80  5.69nA} 1662 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 1960 130 0 0 {name=MO2 L=20 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {4/20  20.52nA} 2006 152 0 0 0.22 0.22 {layer=7}
N 0 30 0 60 {}
N 0 60 0 100 {}
C {lab_pin.sym} 0 60 0 0 {name=l2 sig_type=std_logic lab=pb}
N 0 160 0 200 {}
N 0 200 0 230 {}
C {lab_pin.sym} 0 200 0 0 {name=l3 sig_type=std_logic lab=rs}
N 0 -30 0 -50 {}
C {lab_pin.sym} 0 -50 3 0 {name=l4 lab=vdd}
N 0 290 0 310 {}
C {lab_pin.sym} 0 310 1 0 {name=l5 lab=vss}
N 220 30 220 60 {}
N 220 60 220 100 {}
C {lab_pin.sym} 220 60 0 1 {name=l6 sig_type=std_logic lab=n1}
N 220 -30 220 -50 {}
C {lab_pin.sym} 220 -50 3 0 {name=l7 lab=vdd}
N 220 160 220 180 {}
C {lab_pin.sym} 220 180 1 0 {name=l8 lab=vss}
N 440 30 440 60 {}
N 440 60 440 100 {}
C {lab_pin.sym} 440 60 0 1 {name=l9 sig_type=std_logic lab=st}
N 440 -30 440 -50 {}
C {lab_pin.sym} 440 -50 3 0 {name=l10 lab=vdd}
N 440 160 440 180 {}
C {lab_pin.sym} 440 180 1 0 {name=l11 lab=vss}
N 660 100 660 70 {}
C {lab_pin.sym} 660 70 0 1 {name=l12 sig_type=std_logic lab=pb}
N 660 160 660 190 {}
C {lab_pin.sym} 660 190 0 1 {name=l13 sig_type=std_logic lab=n1}
N 880 30 880 60 {}
N 880 60 880 100 {}
C {lab_pin.sym} 880 60 0 1 {name=l14 sig_type=std_logic lab=pdb}
N 880 -30 880 -50 {}
C {lab_pin.sym} 880 -50 3 0 {name=l15 lab=vdd}
N 880 160 880 180 {}
C {lab_pin.sym} 880 180 1 0 {name=l16 lab=vss}
N 1100 -30 1100 -50 {}
C {lab_pin.sym} 1100 -50 3 0 {name=l17 lab=vdd}
N 1100 30 1100 60 {}
C {lab_pin.sym} 1100 60 0 1 {name=l18 sig_type=std_logic lab=pb}
N 1320 100 1320 70 {}
C {lab_pin.sym} 1320 70 0 1 {name=l19 sig_type=std_logic lab=n1}
N 1320 160 1320 180 {}
C {lab_pin.sym} 1320 180 1 0 {name=l20 lab=vss}
N 1540 100 1540 70 {}
C {lab_pin.sym} 1540 70 0 1 {name=l21 sig_type=std_logic lab=st}
N 1540 160 1540 180 {}
C {lab_pin.sym} 1540 180 1 0 {name=l22 lab=vss}
N 1760 100 1760 70 {}
C {lab_pin.sym} 1760 70 0 1 {name=l23 sig_type=std_logic lab=ib1}
N 1760 160 1760 180 {}
C {lab_pin.sym} 1760 180 1 0 {name=l24 lab=vss}
N 1980 100 1980 70 {}
C {lab_pin.sym} 1980 70 0 1 {name=l25 sig_type=std_logic lab=ib2}
N 1980 160 1980 180 {}
C {lab_pin.sym} 1980 180 1 0 {name=l26 lab=vss}
N 40 0 40 60 {}
N 40 60 0 60 {}
N 180 130 180 60 {}
N 180 60 220 60 {}
N 40 0 110 0 {}
N 110 0 180 0 {}
C {lab_pin.sym} 110 0 0 1 {name=l27 sig_type=std_logic lab=pb}
N 40 130 110 130 {}
N 110 130 180 130 {}
C {lab_pin.sym} 110 130 0 1 {name=l28 sig_type=std_logic lab=n1}
N 1800 130 1870 130 {}
N 1870 130 1940 130 {}
C {lab_pin.sym} 1870 130 0 1 {name=l29 sig_type=std_logic lab=n1}
N 400 0 400 60 {}
N 400 60 400 130 {}
C {lab_pin.sym} 400 60 0 0 {name=l30 sig_type=std_logic lab=n1}
N 840 0 840 60 {}
N 840 60 840 130 {}
C {lab_pin.sym} 840 60 0 0 {name=l31 sig_type=std_logic lab=pd}
N 0 0 -20 0 {}
C {lab_pin.sym} -20 0 0 0 {name=l32 sig_type=std_logic lab=vdd}
N 0 130 -20 130 {}
C {lab_pin.sym} -20 130 0 0 {name=l33 sig_type=std_logic lab=vss}
N 220 0 240 0 {}
C {lab_pin.sym} 240 0 0 1 {name=l34 sig_type=std_logic lab=vdd}
N 220 130 240 130 {}
C {lab_pin.sym} 240 130 0 1 {name=l35 sig_type=std_logic lab=vss}
N 400 0 380 0 {}
C {lab_pin.sym} 380 0 0 0 {name=l36 sig_type=std_logic lab=n1}
N 440 0 460 0 {}
C {lab_pin.sym} 460 0 0 1 {name=l37 sig_type=std_logic lab=vdd}
N 440 130 460 130 {}
C {lab_pin.sym} 460 130 0 1 {name=l38 sig_type=std_logic lab=vss}
N 620 130 600 130 {}
C {lab_pin.sym} 600 130 0 0 {name=l39 sig_type=std_logic lab=st}
N 660 130 680 130 {}
C {lab_pin.sym} 680 130 0 1 {name=l40 sig_type=std_logic lab=vss}
N 840 0 820 0 {}
C {lab_pin.sym} 820 0 0 0 {name=l41 sig_type=std_logic lab=pd}
N 880 0 900 0 {}
C {lab_pin.sym} 900 0 0 1 {name=l42 sig_type=std_logic lab=vdd}
N 880 130 900 130 {}
C {lab_pin.sym} 900 130 0 1 {name=l43 sig_type=std_logic lab=vss}
N 1060 0 1040 0 {}
C {lab_pin.sym} 1040 0 0 0 {name=l44 sig_type=std_logic lab=pdb}
N 1100 0 1120 0 {}
C {lab_pin.sym} 1120 0 0 1 {name=l45 sig_type=std_logic lab=vdd}
N 1280 130 1260 130 {}
C {lab_pin.sym} 1260 130 0 0 {name=l46 sig_type=std_logic lab=pd}
N 1320 130 1340 130 {}
C {lab_pin.sym} 1340 130 0 1 {name=l47 sig_type=std_logic lab=vss}
N 1500 130 1480 130 {}
C {lab_pin.sym} 1480 130 0 0 {name=l48 sig_type=std_logic lab=pd}
N 1540 130 1560 130 {}
C {lab_pin.sym} 1560 130 0 1 {name=l49 sig_type=std_logic lab=vss}
N 1760 130 1740 130 {}
C {lab_pin.sym} 1740 130 0 0 {name=l50 sig_type=std_logic lab=vss}
N 1980 130 2000 130 {}
C {lab_pin.sym} 2000 130 0 1 {name=l51 sig_type=std_logic lab=vss}
C {iopin.sym} -260 -140 0 0 {name=p52 lab=vdd}
C {iopin.sym} -260 -110 0 0 {name=p53 lab=vss}
C {iopin.sym} -260 -80 0 0 {name=p54 lab=pd}
C {iopin.sym} -260 -50 0 0 {name=p55 lab=n1}
C {iopin.sym} -260 -20 0 0 {name=p56 lab=pb}
C {iopin.sym} -260 10 0 0 {name=p57 lab=ib1}
C {iopin.sym} -260 40 0 0 {name=p58 lab=ib2}
T {bias - PTAT beta-multiplier 50 nA, start-up, power-down, OTA bias sinks} -300 -260 0 0 0.45 0.45 {}
T {sky130A | W/L in um, x = multiplier, current = simulated ID at tt 27 C} -300 -215 0 0 0.25 0.25 {layer=7}
