v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {sky130_fd_pr/pfet_01v8.sym} 20 0 0 1 {name=B3 L=1 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {4/1  467.76nA} -98 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} -20 130 0 0 {name=B1 L=1 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {4/1  467.76nA} 26 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} -20 260 0 0 {name=BT L=8 W=4 nf=1 mult=20 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {4/8 x20  934.66nA} 26 282 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} 200 0 0 0 {name=B4 L=1 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {4/1  466.90nA} 246 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 240 130 0 1 {name=B2 L=1 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {4/1  466.90nA} 122 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} 420 0 0 0 {name=B5 L=0.5 W=16 nf=1 mult=1 ad=4.64 as=4.64 pd=32.58 ps=32.58 nrd=0.0181 nrs=0.0181 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {16/0.5  1.97uA} 466 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 420 130 0 0 {name=B6 L=8 W=4 nf=1 mult=40 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {4/8 x40  1.97uA} 466 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/cap_mim_m3_1.sym} 660 0 0 0 {name=CC model=cap_mim_m3_1 W=10 L=10 MF=50 spiceprefix=X}
T {10p} 674 -6 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} 660 130 0 0 {name=RZ L=8.75 model=res_xhigh_po_0p35 spiceprefix=X mult=1}
N 640 130 620 130 {}
C {lab_pin.sym} 620 130 0 0 {name=l1 sig_type=std_logic lab=vss}
T {50k (L=8.75)} 674 124 0 0 0.22 0.22 {layer=7}
N 0 30 0 60 {}
N 0 60 0 100 {}
C {lab_pin.sym} 0 60 0 0 {name=l2 sig_type=std_logic lab=b1}
N 0 160 0 200 {}
N 0 200 0 230 {}
C {lab_pin.sym} 0 200 0 1 {name=l3 sig_type=std_logic lab=bt}
N 0 -30 0 -50 {}
C {lab_pin.sym} 0 -50 3 0 {name=l4 lab=vdd}
N 0 290 0 310 {}
C {lab_pin.sym} 0 310 1 0 {name=l5 lab=vss}
N 220 30 220 60 {}
N 220 60 220 100 {}
C {lab_pin.sym} 220 60 0 1 {name=l6 sig_type=std_logic lab=b2}
N 220 -30 220 -50 {}
C {lab_pin.sym} 220 -50 3 0 {name=l7 lab=vdd}
N 220 160 220 190 {}
C {lab_pin.sym} 220 190 0 1 {name=l8 sig_type=std_logic lab=bt}
N 440 30 440 60 {}
N 440 60 440 100 {}
C {lab_pin.sym} 440 60 0 1 {name=l9 sig_type=std_logic lab=out}
N 440 -30 440 -50 {}
C {lab_pin.sym} 440 -50 3 0 {name=l10 lab=vdd}
N 440 160 440 180 {}
C {lab_pin.sym} 440 180 1 0 {name=l11 lab=vss}
N 660 30 660 60 {}
N 660 60 660 100 {}
C {lab_pin.sym} 660 60 0 1 {name=l12 sig_type=std_logic lab=cz}
N 660 -30 660 -60 {}
C {lab_pin.sym} 660 -60 0 1 {name=l13 sig_type=std_logic lab=b2}
N 660 160 660 190 {}
C {lab_pin.sym} 660 190 0 1 {name=l14 sig_type=std_logic lab=out}
N 40 0 40 60 {}
N 40 60 0 60 {}
N 40 0 110 0 {}
N 110 0 180 0 {}
C {lab_pin.sym} 110 0 0 1 {name=l15 sig_type=std_logic lab=b1}
N 0 0 -20 0 {}
C {lab_pin.sym} -20 0 0 0 {name=l16 sig_type=std_logic lab=vdd}
N -40 130 -60 130 {}
C {lab_pin.sym} -60 130 0 0 {name=l17 sig_type=std_logic lab=out}
N 0 130 20 130 {}
C {lab_pin.sym} 20 130 0 1 {name=l18 sig_type=std_logic lab=vss}
N -40 260 -60 260 {}
C {lab_pin.sym} -60 260 0 0 {name=l19 sig_type=std_logic lab=n1}
N 0 260 20 260 {}
C {lab_pin.sym} 20 260 0 1 {name=l20 sig_type=std_logic lab=vss}
N 220 0 240 0 {}
C {lab_pin.sym} 240 0 0 1 {name=l21 sig_type=std_logic lab=vdd}
N 260 130 280 130 {}
C {lab_pin.sym} 280 130 0 1 {name=l22 sig_type=std_logic lab=in}
N 220 130 200 130 {}
C {lab_pin.sym} 200 130 0 0 {name=l23 sig_type=std_logic lab=vss}
N 400 0 380 0 {}
C {lab_pin.sym} 380 0 0 0 {name=l24 sig_type=std_logic lab=b2}
N 440 0 460 0 {}
C {lab_pin.sym} 460 0 0 1 {name=l25 sig_type=std_logic lab=vdd}
N 400 130 380 130 {}
C {lab_pin.sym} 380 130 0 0 {name=l26 sig_type=std_logic lab=n1}
N 440 130 460 130 {}
C {lab_pin.sym} 460 130 0 1 {name=l27 sig_type=std_logic lab=vss}
C {iopin.sym} -260 -140 0 0 {name=p28 lab=in}
C {iopin.sym} -260 -110 0 0 {name=p29 lab=out}
C {iopin.sym} -260 -80 0 0 {name=p30 lab=vdd}
C {iopin.sym} -260 -50 0 0 {name=p31 lab=vss}
C {iopin.sym} -260 -20 0 0 {name=p32 lab=n1}
T {ppgbuf - PPG_OUT buffer, two-stage Miller op-amp (unity gain)} -300 -260 0 0 0.45 0.45 {}
T {sky130A | W/L in um, x = multiplier, current = simulated ID at tt 27 C} -300 -215 0 0 0.25 0.25 {layer=7}
