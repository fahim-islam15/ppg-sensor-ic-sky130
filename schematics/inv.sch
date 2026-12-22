v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
T {1/0.15  317pA} 26 32 0 0 0.22 0.22 {layer=7}
T {0.42/0.15  318pA} 26 152 0 0 0.22 0.22 {layer=7}
T {inv - inverter (std-cell equivalent)} -300 -260 0 0 0.45 0.45 {}
T {sky130A | W/L in um, x = multiplier, current = simulated ID at tt 27 C} -300 -215 0 0 0.25 0.25 {layer=7}
N 0 30 0 60 {lab=y}
N 0 60 0 100 {lab=y}
N 0 -50 0 -30 {lab=vdd}
N 0 160 0 180 {lab=vss}
N -40 0 -40 60 {lab=a}
N -40 60 -40 130 {lab=a}
N -60 0 -40 0 {lab=a}
N 0 0 20 0 {lab=vdd}
N 0 130 20 130 {lab=vss}
C {sky130_fd_pr/pfet_01v8.sym} -20 0 0 0 {name=P L=0.15 W=1 nf=1 mult=1 ad=0.29 as=0.29 pd=2.58 ps=2.58 nrd=0.29 nrs=0.29 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
C {sky130_fd_pr/nfet_01v8.sym} -20 130 0 0 {name=N L=0.15 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
C {lab_pin.sym} 0 60 0 1 {name=l1 sig_type=std_logic lab=y}
C {lab_pin.sym} 0 -50 3 0 {name=l2 lab=vdd}
C {lab_pin.sym} 0 180 1 0 {name=l3 lab=vss}
C {lab_pin.sym} -40 60 0 0 {name=l4 sig_type=std_logic lab=a}
C {lab_pin.sym} -60 0 0 0 {name=l5 sig_type=std_logic lab=a}
C {lab_pin.sym} 20 0 0 1 {name=l6 sig_type=std_logic lab=vdd}
C {lab_pin.sym} 20 130 0 1 {name=l7 sig_type=std_logic lab=vss}
C {iopin.sym} -260 -140 0 0 {name=p8 lab=y}
C {iopin.sym} -260 -110 0 0 {name=p9 lab=a}
C {iopin.sym} -260 -80 0 0 {name=p10 lab=vdd}
C {iopin.sym} -260 -50 0 0 {name=p11 lab=vss}
