v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} 0 0 0 0 {name=RESD L=1.0 model=res_xhigh_po_0p35 spiceprefix=X mult=1}
N -20 0 -40 0 {}
C {lab_pin.sym} -40 0 0 0 {name=l1 sig_type=std_logic lab=vss}
T {~5.7k (L=1.0)} 14 -6 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} 220 0 0 0 {name=RL0 L=1.75 model=res_xhigh_po_0p35 spiceprefix=X mult=1}
N 200 0 180 0 {}
C {lab_pin.sym} 180 0 0 0 {name=l2 sig_type=std_logic lab=vss}
T {10k (L=1.75)} 234 -6 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 200 130 0 0 {name=S0 L=0.15 W=10 nf=1 mult=1 ad=2.9 as=2.9 pd=20.58 ps=20.58 nrd=0.029 nrs=0.029 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {10/0.15  off} 246 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} 440 0 0 0 {name=RL1 L=3.85 model=res_xhigh_po_0p35 spiceprefix=X mult=1}
N 420 0 400 0 {}
C {lab_pin.sym} 400 0 0 0 {name=l3 sig_type=std_logic lab=vss}
T {22k (L=3.85)} 454 -6 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 420 130 0 0 {name=S1 L=0.15 W=10 nf=1 mult=1 ad=2.9 as=2.9 pd=20.58 ps=20.58 nrd=0.029 nrs=0.029 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {10/0.15  off} 466 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} 660 0 0 0 {name=RL2 L=8.225 model=res_xhigh_po_0p35 spiceprefix=X mult=1}
N 640 0 620 0 {}
C {lab_pin.sym} 620 0 0 0 {name=l4 sig_type=std_logic lab=vss}
T {47k (L=8.225)} 674 -6 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 640 130 0 0 {name=S2 L=0.15 W=10 nf=1 mult=1 ad=2.9 as=2.9 pd=20.58 ps=20.58 nrd=0.029 nrs=0.029 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {10/0.15  10.00uA} 686 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} 880 0 0 0 {name=RL3 L=17.5 model=res_xhigh_po_0p35 spiceprefix=X mult=1}
N 860 0 840 0 {}
C {lab_pin.sym} 840 0 0 0 {name=l5 sig_type=std_logic lab=vss}
T {100k (L=17.5)} 894 -6 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 860 130 0 0 {name=S3 L=0.15 W=10 nf=1 mult=1 ad=2.9 as=2.9 pd=20.58 ps=20.58 nrd=0.029 nrs=0.029 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {10/0.15  off} 906 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1100 0 0 0 {name=CH model=cap_mim_m3_1 W=10 L=10 MF=10 spiceprefix=X}
T {2p} 1114 -6 0 0 0.22 0.22 {layer=7}
N 0 -30 0 -60 {}
C {lab_pin.sym} 0 -60 0 1 {name=l6 sig_type=std_logic lab=pt_e}
N 0 30 0 60 {}
C {lab_pin.sym} 0 60 0 1 {name=l7 sig_type=std_logic lab=pti}
N 220 30 220 60 {}
N 220 60 220 100 {}
C {lab_pin.sym} 220 60 0 1 {name=l8 sig_type=std_logic lab=r0}
N 220 -30 220 -60 {}
C {lab_pin.sym} 220 -60 0 1 {name=l9 sig_type=std_logic lab=pti}
N 220 160 220 180 {}
C {lab_pin.sym} 220 180 1 0 {name=l10 lab=vss}
N 440 30 440 60 {}
N 440 60 440 100 {}
C {lab_pin.sym} 440 60 0 1 {name=l11 sig_type=std_logic lab=r1}
N 440 -30 440 -60 {}
C {lab_pin.sym} 440 -60 0 1 {name=l12 sig_type=std_logic lab=pti}
N 440 160 440 180 {}
C {lab_pin.sym} 440 180 1 0 {name=l13 lab=vss}
N 660 30 660 60 {}
N 660 60 660 100 {}
C {lab_pin.sym} 660 60 0 1 {name=l14 sig_type=std_logic lab=r2}
N 660 -30 660 -60 {}
C {lab_pin.sym} 660 -60 0 1 {name=l15 sig_type=std_logic lab=pti}
N 660 160 660 180 {}
C {lab_pin.sym} 660 180 1 0 {name=l16 lab=vss}
N 880 30 880 60 {}
N 880 60 880 100 {}
C {lab_pin.sym} 880 60 0 1 {name=l17 sig_type=std_logic lab=r3}
N 880 -30 880 -60 {}
C {lab_pin.sym} 880 -60 0 1 {name=l18 sig_type=std_logic lab=pti}
N 880 160 880 180 {}
C {lab_pin.sym} 880 180 1 0 {name=l19 lab=vss}
N 1100 -30 1100 -60 {}
C {lab_pin.sym} 1100 -60 0 1 {name=l20 sig_type=std_logic lab=pts}
N 1100 30 1100 50 {}
C {lab_pin.sym} 1100 50 1 0 {name=l21 lab=vss}
N 180 130 160 130 {}
C {lab_pin.sym} 160 130 0 0 {name=l22 sig_type=std_logic lab=rl0}
N 220 130 240 130 {}
C {lab_pin.sym} 240 130 0 1 {name=l23 sig_type=std_logic lab=vss}
N 400 130 380 130 {}
C {lab_pin.sym} 380 130 0 0 {name=l24 sig_type=std_logic lab=rl1}
N 440 130 460 130 {}
C {lab_pin.sym} 460 130 0 1 {name=l25 sig_type=std_logic lab=vss}
N 620 130 600 130 {}
C {lab_pin.sym} 600 130 0 0 {name=l26 sig_type=std_logic lab=rl2}
N 660 130 680 130 {}
C {lab_pin.sym} 680 130 0 1 {name=l27 sig_type=std_logic lab=vss}
N 840 130 820 130 {}
C {lab_pin.sym} 820 130 0 0 {name=l28 sig_type=std_logic lab=rl3}
N 880 130 900 130 {}
C {lab_pin.sym} 900 130 0 1 {name=l29 sig_type=std_logic lab=vss}
C {tg.sym} 1500 0 0 0 {name=XSH}
N 1390 -10 1370 -10 {}
C {lab_pin.sym} 1370 -10 0 0 {name=l30 sig_type=std_logic lab=pti}
N 1610 -10 1630 -10 {}
C {lab_pin.sym} 1630 -10 0 1 {name=l31 sig_type=std_logic lab=pts}
N 1450 -50 1450 -70 {}
C {lab_pin.sym} 1450 -70 0 1 {name=l32 sig_type=std_logic lab=pulse}
N 1510 -50 1510 -70 {}
C {lab_pin.sym} 1510 -70 0 1 {name=l33 sig_type=std_logic lab=pulseb}
N 1450 50 1450 70 {}
C {lab_pin.sym} 1450 70 0 1 {name=l34 sig_type=std_logic lab=vdd}
N 1510 50 1510 70 {}
C {lab_pin.sym} 1510 70 0 1 {name=l35 sig_type=std_logic lab=vss}
C {iopin.sym} -260 -140 0 0 {name=p36 lab=pt_e}
C {iopin.sym} -260 -110 0 0 {name=p37 lab=pts}
C {iopin.sym} -260 -80 0 0 {name=p38 lab=vdd}
C {iopin.sym} -260 -50 0 0 {name=p39 lab=vss}
C {iopin.sym} -260 -20 0 0 {name=p40 lab=rl0}
C {iopin.sym} -260 10 0 0 {name=p41 lab=rl1}
C {iopin.sym} -260 40 0 0 {name=p42 lab=rl2}
C {iopin.sym} -260 70 0 0 {name=p43 lab=rl3}
C {iopin.sym} -260 100 0 0 {name=p44 lab=pulse}
C {iopin.sym} -260 130 0 0 {name=p45 lab=pulseb}
T {photo - phototransistor input: ESD resistor, RL bank 10k/22k/47k/100k, S/H gate + 2 pF} -300 -260 0 0 0.45 0.45 {}
T {sky130A | W/L in um, x = multiplier, current = simulated ID at tt 27 C} -300 -215 0 0 0.25 0.25 {layer=7}
