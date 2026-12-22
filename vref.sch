v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} 0 0 0 0 {name=R1 L=157.5 model=res_xhigh_po_0p35 spiceprefix=X mult=1}
N -20 0 -40 0 {}
C {lab_pin.sym} -40 0 0 0 {name=l1 sig_type=std_logic lab=vss}
T {900k (L=157.5)} 14 -6 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} 0 130 0 0 {name=R2 L=17.5 model=res_xhigh_po_0p35 spiceprefix=X mult=1}
N -20 130 -40 130 {}
C {lab_pin.sym} -40 130 0 0 {name=l2 sig_type=std_logic lab=vss}
T {100k (L=17.5)} 14 124 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} 0 260 0 0 {name=R3 L=17.5 model=res_xhigh_po_0p35 spiceprefix=X mult=1}
N -20 260 -40 260 {}
C {lab_pin.sym} -40 260 0 0 {name=l3 sig_type=std_logic lab=vss}
T {100k (L=17.5)} 14 254 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} 0 390 0 0 {name=R4A L=99.172 model=res_xhigh_po_0p35 spiceprefix=X mult=1}
N -20 390 -40 390 {}
C {lab_pin.sym} -40 390 0 0 {name=l4 sig_type=std_logic lab=vss}
T {566.7k (L=99.172)} 14 384 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} 0 520 0 0 {name=R4B L=58.328 model=res_xhigh_po_0p35 spiceprefix=X mult=1}
N -20 520 -40 520 {}
C {lab_pin.sym} -40 520 0 0 {name=l5 sig_type=std_logic lab=vss}
T {333.3k (L=58.328)} 14 514 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} 240 0 0 1 {name=PRa L=4 W=1 nf=1 mult=1 ad=0.29 as=0.29 pd=2.58 ps=2.58 nrd=0.29 nrs=0.29 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {1/4  off} 122 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} 240 130 2 0 {name=PRb L=4 W=1 nf=1 mult=1 ad=0.29 as=0.29 pd=2.58 ps=2.58 nrd=0.29 nrs=0.29 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {1/4  off} 122 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8_lvt.sym} 420 0 0 0 {name=RV L=0.35 W=1 nf=1 mult=1 ad=0.29 as=0.29 pd=2.58 ps=2.58 nrd=0.29 nrs=0.29 sa=0 sb=0 sd=0 model=pfet_01v8_lvt spiceprefix=X}
T {1/0.35  off} 466 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 640 130 0 0 {name=CV L=20 W=20 nf=1 mult=1 ad=5.8 as=5.8 pd=40.58 ps=40.58 nrd=0.0145 nrs=0.0145 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {20/20  off} 686 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/cap_mim_m3_1.sym} 880 0 0 0 {name=CVH model=cap_mim_m3_1 W=10 L=10 MF=5 spiceprefix=X}
T {1p} 894 -6 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1100 0 0 0 {name=CVL model=cap_mim_m3_1 W=10 L=10 MF=5 spiceprefix=X}
T {1p} 1114 -6 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1320 0 0 0 {name=CV3 model=cap_mim_m3_1 W=10 L=10 MF=5 spiceprefix=X}
T {1p} 1334 -6 0 0 0.22 0.22 {layer=7}
N 0 30 0 60 {}
N 0 60 0 100 {}
C {lab_pin.sym} 0 60 0 1 {name=l6 sig_type=std_logic lab=vh}
N 0 160 0 200 {}
N 0 200 0 230 {}
C {lab_pin.sym} 0 200 0 1 {name=l7 sig_type=std_logic lab=vm}
N 0 290 0 320 {}
N 0 320 0 360 {}
C {lab_pin.sym} 0 320 0 1 {name=l8 sig_type=std_logic lab=vl}
N 0 420 0 460 {}
N 0 460 0 490 {}
C {lab_pin.sym} 0 460 0 1 {name=l9 sig_type=std_logic lab=v3}
N 0 -30 0 -50 {}
C {lab_pin.sym} 0 -50 3 0 {name=l10 lab=vdd}
N 0 550 0 570 {}
C {lab_pin.sym} 0 570 1 0 {name=l11 lab=vss}
N 220 30 220 60 {}
N 220 60 220 100 {}
C {lab_pin.sym} 220 60 0 0 {name=l12 sig_type=std_logic lab=pm}
N 220 -30 220 -60 {}
C {lab_pin.sym} 220 -60 0 1 {name=l13 sig_type=std_logic lab=vm}
N 220 160 220 190 {}
C {lab_pin.sym} 220 190 0 1 {name=l14 sig_type=std_logic lab=vf}
N 440 -30 440 -60 {}
C {lab_pin.sym} 440 -60 0 1 {name=l15 sig_type=std_logic lab=vm}
N 440 30 440 60 {}
C {lab_pin.sym} 440 60 0 1 {name=l16 sig_type=std_logic lab=vf}
N 660 100 660 70 {}
C {lab_pin.sym} 660 70 0 1 {name=l17 sig_type=std_logic lab=vss}
N 660 160 660 180 {}
C {lab_pin.sym} 660 180 1 0 {name=l18 lab=vss}
N 880 -30 880 -60 {}
C {lab_pin.sym} 880 -60 0 1 {name=l19 sig_type=std_logic lab=vh}
N 880 30 880 50 {}
C {lab_pin.sym} 880 50 1 0 {name=l20 lab=vss}
N 1100 -30 1100 -60 {}
C {lab_pin.sym} 1100 -60 0 1 {name=l21 sig_type=std_logic lab=vl}
N 1100 30 1100 50 {}
C {lab_pin.sym} 1100 50 1 0 {name=l22 lab=vss}
N 1320 -30 1320 -60 {}
C {lab_pin.sym} 1320 -60 0 1 {name=l23 sig_type=std_logic lab=v3}
N 1320 30 1320 50 {}
C {lab_pin.sym} 1320 50 1 0 {name=l24 lab=vss}
N 260 0 260 60 {}
N 260 60 220 60 {}
N 260 130 260 60 {}
N 260 60 220 60 {}
N 260 0 260 60 {}
N 260 60 260 130 {}
C {lab_pin.sym} 260 60 0 1 {name=l25 sig_type=std_logic lab=pm}
N 220 0 200 0 {}
C {lab_pin.sym} 200 0 0 0 {name=l26 sig_type=std_logic lab=vm}
N 220 130 200 130 {}
C {lab_pin.sym} 200 130 0 0 {name=l27 sig_type=std_logic lab=vm}
N 400 0 380 0 {}
C {lab_pin.sym} 380 0 0 0 {name=l28 sig_type=std_logic lab=rstb}
N 440 0 460 0 {}
C {lab_pin.sym} 460 0 0 1 {name=l29 sig_type=std_logic lab=vm}
N 620 130 600 130 {}
C {lab_pin.sym} 600 130 0 0 {name=l30 sig_type=std_logic lab=vf}
N 660 130 680 130 {}
C {lab_pin.sym} 680 130 0 1 {name=l31 sig_type=std_logic lab=vss}
C {iopin.sym} -260 -140 0 0 {name=p32 lab=vdd}
C {iopin.sym} -260 -110 0 0 {name=p33 lab=vss}
C {iopin.sym} -260 -80 0 0 {name=p34 lab=vh}
C {iopin.sym} -260 -50 0 0 {name=p35 lab=vl}
C {iopin.sym} -260 -20 0 0 {name=p36 lab=vf}
C {iopin.sym} -260 10 0 0 {name=p37 lab=v3}
C {iopin.sym} -260 40 0 0 {name=p38 lab=rstb}
C {iopin.sym} -260 70 0 0 {name=p39 lab=vm}
T {vref - reference ladder (vh/vm/vl/v3) and filtered VCM vf} -300 -260 0 0 0.45 0.45 {}
T {sky130A | W/L in um, x = multiplier, current = simulated ID at tt 27 C} -300 -215 0 0 0.25 0.25 {layer=7}
