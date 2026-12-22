v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {sky130_fd_pr/pfet_01v8_lvt.sym} -20 0 0 0 {name=MRP L=100 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=pfet_01v8_lvt spiceprefix=X}
T {0.42/100  off} 26 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8_lvt.sym} 200 0 0 0 {name=MRN L=100 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=nfet_01v8_lvt spiceprefix=X}
T {0.42/100  off} 246 22 0 0 0.22 0.22 {layer=7}
N 0 -30 0 -60 {}
C {lab_pin.sym} 0 -60 0 1 {name=l1 sig_type=std_logic lab=b}
N 0 30 0 60 {}
C {lab_pin.sym} 0 60 0 1 {name=l2 sig_type=std_logic lab=a}
N 220 -30 220 -60 {}
C {lab_pin.sym} 220 -60 0 1 {name=l3 sig_type=std_logic lab=a}
N 220 30 220 60 {}
C {lab_pin.sym} 220 60 0 1 {name=l4 sig_type=std_logic lab=b}
N -40 0 -60 0 {}
C {lab_pin.sym} -60 0 0 0 {name=l5 sig_type=std_logic lab=vgp}
N 0 0 20 0 {}
C {lab_pin.sym} 20 0 0 1 {name=l6 sig_type=std_logic lab=a}
N 180 0 160 0 {}
C {lab_pin.sym} 160 0 0 0 {name=l7 sig_type=std_logic lab=vgn}
N 220 0 240 0 {}
C {lab_pin.sym} 240 0 0 1 {name=l8 sig_type=std_logic lab=0}
C {iopin.sym} -260 -140 0 0 {name=p9 lab=a}
C {iopin.sym} -260 -110 0 0 {name=p10 lab=b}
C {iopin.sym} -260 -80 0 0 {name=p11 lab=vgp}
C {iopin.sym} -260 -50 0 0 {name=p12 lab=vgn}
T {pres - complementary replica-biased pseudo-resistor (a = input x, b = output)} -300 -260 0 0 0.45 0.45 {}
T {sky130A | W/L in um, x = multiplier, current = simulated ID at tt 27 C} -300 -215 0 0 0.25 0.25 {layer=7}
