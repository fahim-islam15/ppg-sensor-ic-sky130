v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {fcota.sym} 900 0 0 0 {name=XOTA}
N 800 0 780 0 {}
C {lab_pin.sym} 780 0 0 0 {name=l1 sig_type=std_logic lab=vq}
N 800 20 780 20 {}
C {lab_pin.sym} 780 20 0 0 {name=l2 sig_type=std_logic lab=ib}
N 860 -60 860 -80 {}
C {lab_pin.sym} 860 -80 0 1 {name=l3 sig_type=std_logic lab=vdd}
N 860 60 860 80 {}
C {lab_pin.sym} 860 80 0 1 {name=l4 sig_type=std_logic lab=vss}
N 720 -20 800 -20 {}
C {lab_pin.sym} 720 -20 0 0 {name=l5 sig_type=std_logic lab=x}
C {sky130_fd_pr/cap_mim_m3_1.sym} 570 -20 1 0 {name=CIN model=cap_mim_m3_1 W=10 L=10 MF=100 spiceprefix=X}
T {20p} 550 -60 0 0 0.22 0.22 {layer=7}
N 600 -20 720 -20 {}
N 540 -20 500 -20 {}
C {lab_pin.sym} 500 -20 0 0 {name=l6 sig_type=std_logic lab=in}
N 1000 -20 1060 -20 {}
N 1060 -20 1180 -20 {}
C {lab_pin.sym} 1180 -20 0 1 {name=l7 sig_type=std_logic lab=out}
N 1120 -20 1120 10 {}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1120 40 0 0 {name=CL model=cap_mim_m3_1 W=10 L=10 MF=50 spiceprefix=X}
T {10p} 1064 34 0 0 0.22 0.22 {layer=7}
N 1120 70 1120 90 {}
C {lab_pin.sym} 1120 90 1 0 {name=l8 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 750 -240 1 0 {name=CF model=cap_mim_m3_1 W=10 L=10 MF=1 spiceprefix=X}
T {200f} 730 -280 0 0 0.22 0.22 {layer=7}
N 780 -240 1060 -240 {}
C {pres.sym} 890 -360 0 0 {name=XPR}
N 840 -410 840 -430 {}
C {lab_pin.sym} 840 -430 0 1 {name=l9 sig_type=std_logic lab=vgp}
N 900 -410 900 -430 {}
C {lab_pin.sym} 900 -430 0 1 {name=l10 sig_type=std_logic lab=vgn}
N 780 -370 720 -370 {}
N 1000 -370 1060 -370 {}
N 720 -20 720 -370 {}
N 1060 -20 1060 -370 {}
C {iopin.sym} 300 180 0 0 {name=p11 lab=in}
C {iopin.sym} 300 210 0 0 {name=p12 lab=out}
C {iopin.sym} 300 240 0 0 {name=p13 lab=vq}
C {iopin.sym} 300 270 0 0 {name=p14 lab=vdd}
C {iopin.sym} 300 300 0 0 {name=p15 lab=vss}
C {iopin.sym} 300 330 0 0 {name=p16 lab=ib}
C {iopin.sym} 300 360 0 0 {name=p17 lab=vgp}
C {iopin.sym} 300 390 0 0 {name=p18 lab=vgn}
T {stage1 - capacitive-feedback LNA, gain -Cin/Cf = -100 (40 dB), 0.5-10 Hz} 260 -490 0 0 0.45 0.45 {}
T {sky130A | caps = cap_mim_m3_1 10x10 um units (MF), ~0.2 pF each} 260 -445 0 0 0.25 0.25 {layer=7}
