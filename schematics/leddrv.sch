v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
C {sky130_fd_pr/pfet_01v8.sym} -20 0 0 0 {name=MLT L=8 W=4 nf=1 mult=2 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {4/8 x2  94.80nA} 26 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} -20 130 0 0 {name=ML1 L=2 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {4/2  46.14nA} 26 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 20 260 0 1 {name=ML3 L=4 W=2 nf=1 mult=1 ad=0.58 as=0.58 pd=4.58 ps=4.58 nrd=0.145 nrs=0.145 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {2/4  46.14nA} -98 282 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} 240 130 0 1 {name=ML2 L=2 W=4 nf=1 mult=1 ad=1.16 as=1.16 pd=8.58 ps=8.58 nrd=0.0725 nrs=0.0725 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {4/2  48.66nA} 122 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 200 260 0 0 {name=ML4 L=4 W=2 nf=1 mult=1 ad=0.58 as=0.58 pd=4.58 ps=4.58 nrd=0.145 nrs=0.145 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {2/4  48.66nA} 246 282 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} 460 0 0 1 {name=MPL1 L=1 W=20 nf=1 mult=1 ad=5.8 as=5.8 pd=40.58 ps=40.58 nrd=0.0145 nrs=0.0145 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {20/1  9.86uA} 342 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_01v8.sym} 420 130 0 0 {name=MLR L=1 W=10 nf=1 mult=1 ad=2.9 as=2.9 pd=20.58 ps=20.58 nrd=0.029 nrs=0.029 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {10/1  9.86uA} 466 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} 440 260 0 0 {name=RS L=5.25 model=res_xhigh_po_0p35 spiceprefix=X mult=1}
N 420 260 400 260 {}
C {lab_pin.sym} 400 260 0 0 {name=l1 sig_type=std_logic lab=vss}
T {30k (L=5.25)} 454 254 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/pfet_01v8.sym} 640 0 0 0 {name=MPL2 L=1 W=20 nf=1 mult=1 ad=5.8 as=5.8 pd=40.58 ps=40.58 nrd=0.0145 nrs=0.0145 sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
T {20/1  9.80uA} 686 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 680 130 0 1 {name=RC L=0.5 W=5 nf=1 mult=1 ad=1.45 as=1.45 pd=10.58 ps=10.58 nrd=0.058 nrs=0.058 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {5/0.5  9.80uA} 562 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 680 260 0 1 {name=MLD L=0.5 W=5 nf=1 mult=1 ad=1.45 as=1.45 pd=10.58 ps=10.58 nrd=0.058 nrs=0.058 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {5/0.5  9.80uA} 562 282 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/cap_mim_m3_1.sym} 880 0 0 0 {name=CLC model=cap_mim_m3_1 W=10 L=10 MF=5 spiceprefix=X}
T {1p} 894 -6 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1080 0 0 0 {name=OC L=0.5 W=5 nf=1 mult=300 ad=1.45 as=1.45 pd=10.58 ps=10.58 nrd=0.058 nrs=0.058 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {5/0.5 x300  8.70mA} 1126 22 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1080 130 0 0 {name=O3 L=0.5 W=5 nf=1 mult=480 ad=1.45 as=1.45 pd=10.58 ps=10.58 nrd=0.058 nrs=0.058 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {5/0.5 x480  4.64mA} 1126 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1300 130 0 0 {name=O2 L=0.5 W=5 nf=1 mult=240 ad=1.45 as=1.45 pd=10.58 ps=10.58 nrd=0.058 nrs=0.058 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {5/0.5 x240  2.32mA} 1346 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1520 130 0 0 {name=O1 L=0.5 W=5 nf=1 mult=120 ad=1.45 as=1.45 pd=10.58 ps=10.58 nrd=0.058 nrs=0.058 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {5/0.5 x120  1.16mA} 1566 152 0 0 0.22 0.22 {layer=7}
C {sky130_fd_pr/nfet_g5v0d10v5.sym} 1740 130 0 0 {name=O0 L=0.5 W=5 nf=1 mult=60 ad=1.45 as=1.45 pd=10.58 ps=10.58 nrd=0.058 nrs=0.058 sa=0 sb=0 sd=0 model=nfet_g5v0d10v5 spiceprefix=X}
T {5/0.5 x60  580.14uA} 1786 152 0 0 0.22 0.22 {layer=7}
N 0 30 0 60 {}
N 0 60 0 100 {}
C {lab_pin.sym} 0 60 0 1 {name=l2 sig_type=std_logic lab=lt}
N 0 160 0 200 {}
N 0 200 0 230 {}
C {lab_pin.sym} 0 200 0 1 {name=l3 sig_type=std_logic lab=la}
N 0 -30 0 -50 {}
C {lab_pin.sym} 0 -50 3 0 {name=l4 lab=vdd}
N 0 290 0 310 {}
C {lab_pin.sym} 0 310 1 0 {name=l5 lab=vss}
N 220 160 220 200 {}
N 220 200 220 230 {}
C {lab_pin.sym} 220 200 0 0 {name=l6 sig_type=std_logic lab=lb}
N 220 100 220 70 {}
C {lab_pin.sym} 220 70 0 1 {name=l7 sig_type=std_logic lab=lt}
N 220 290 220 310 {}
C {lab_pin.sym} 220 310 1 0 {name=l8 lab=vss}
N 440 30 440 60 {}
N 440 60 440 100 {}
C {lab_pin.sym} 440 60 0 0 {name=l9 sig_type=std_logic lab=ld}
N 440 160 440 200 {}
N 440 200 440 230 {}
C {lab_pin.sym} 440 200 0 1 {name=l10 sig_type=std_logic lab=ls}
N 440 -30 440 -50 {}
C {lab_pin.sym} 440 -50 3 0 {name=l11 lab=vdd}
N 440 290 440 310 {}
C {lab_pin.sym} 440 310 1 0 {name=l12 lab=vss}
N 660 30 660 60 {}
N 660 60 660 100 {}
C {lab_pin.sym} 660 60 0 1 {name=l13 sig_type=std_logic lab=lg}
N 660 160 660 200 {}
N 660 200 660 230 {}
C {lab_pin.sym} 660 200 0 0 {name=l14 sig_type=std_logic lab=dr}
N 660 -30 660 -50 {}
C {lab_pin.sym} 660 -50 3 0 {name=l15 lab=vdd}
N 660 290 660 310 {}
C {lab_pin.sym} 660 310 1 0 {name=l16 lab=vss}
N 880 -30 880 -60 {}
C {lab_pin.sym} 880 -60 0 1 {name=l17 sig_type=std_logic lab=lb}
N 880 30 880 50 {}
C {lab_pin.sym} 880 50 1 0 {name=l18 lab=vss}
N 1100 30 1100 60 {}
N 1100 60 1100 100 {}
C {lab_pin.sym} 1100 60 0 1 {name=l19 sig_type=std_logic lab=dk}
N 1100 -30 1100 -60 {}
C {lab_pin.sym} 1100 -60 0 1 {name=l20 sig_type=std_logic lab=ledk}
N 1100 160 1100 180 {}
C {lab_pin.sym} 1100 180 1 0 {name=l21 lab=vss}
N 1320 100 1320 70 {}
C {lab_pin.sym} 1320 70 0 1 {name=l22 sig_type=std_logic lab=dk}
N 1320 160 1320 180 {}
C {lab_pin.sym} 1320 180 1 0 {name=l23 lab=vss}
N 1540 100 1540 70 {}
C {lab_pin.sym} 1540 70 0 1 {name=l24 sig_type=std_logic lab=dk}
N 1540 160 1540 180 {}
C {lab_pin.sym} 1540 180 1 0 {name=l25 lab=vss}
N 1760 100 1760 70 {}
C {lab_pin.sym} 1760 70 0 1 {name=l26 sig_type=std_logic lab=dk}
N 1760 160 1760 180 {}
C {lab_pin.sym} 1760 180 1 0 {name=l27 lab=vss}
N 40 260 40 200 {}
N 40 200 0 200 {}
N 480 0 480 60 {}
N 480 60 440 60 {}
N 40 260 110 260 {}
N 110 260 180 260 {}
C {lab_pin.sym} 110 260 0 1 {name=l28 sig_type=std_logic lab=la}
N 480 0 550 0 {}
N 550 0 620 0 {}
C {lab_pin.sym} 550 0 0 1 {name=l29 sig_type=std_logic lab=ld}
N -40 0 -60 0 {}
C {lab_pin.sym} -60 0 0 0 {name=l30 sig_type=std_logic lab=pb}
N 0 0 20 0 {}
C {lab_pin.sym} 20 0 0 1 {name=l31 sig_type=std_logic lab=vdd}
N -40 130 -60 130 {}
C {lab_pin.sym} -60 130 0 0 {name=l32 sig_type=std_logic lab=v3}
N 0 130 20 130 {}
C {lab_pin.sym} 20 130 0 1 {name=l33 sig_type=std_logic lab=vdd}
N 0 260 -20 260 {}
C {lab_pin.sym} -20 260 0 0 {name=l34 sig_type=std_logic lab=vss}
N 260 130 280 130 {}
C {lab_pin.sym} 280 130 0 1 {name=l35 sig_type=std_logic lab=ls}
N 220 130 200 130 {}
C {lab_pin.sym} 200 130 0 0 {name=l36 sig_type=std_logic lab=vdd}
N 220 260 240 260 {}
C {lab_pin.sym} 240 260 0 1 {name=l37 sig_type=std_logic lab=vss}
N 440 0 420 0 {}
C {lab_pin.sym} 420 0 0 0 {name=l38 sig_type=std_logic lab=vdd}
N 400 130 380 130 {}
C {lab_pin.sym} 380 130 0 0 {name=l39 sig_type=std_logic lab=lb}
N 440 130 460 130 {}
C {lab_pin.sym} 460 130 0 1 {name=l40 sig_type=std_logic lab=vss}
N 660 0 680 0 {}
C {lab_pin.sym} 680 0 0 1 {name=l41 sig_type=std_logic lab=vdd}
N 700 130 720 130 {}
C {lab_pin.sym} 720 130 0 1 {name=l42 sig_type=std_logic lab=vdd}
N 660 130 640 130 {}
C {lab_pin.sym} 640 130 0 0 {name=l43 sig_type=std_logic lab=vss}
N 700 260 720 260 {}
C {lab_pin.sym} 720 260 0 1 {name=l44 sig_type=std_logic lab=lg}
N 660 260 640 260 {}
C {lab_pin.sym} 640 260 0 0 {name=l45 sig_type=std_logic lab=vss}
N 1060 0 1040 0 {}
C {lab_pin.sym} 1040 0 0 0 {name=l46 sig_type=std_logic lab=vdd}
N 1100 0 1120 0 {}
C {lab_pin.sym} 1120 0 0 1 {name=l47 sig_type=std_logic lab=vss}
N 1060 130 1040 130 {}
C {lab_pin.sym} 1040 130 0 0 {name=l48 sig_type=std_logic lab=g3}
N 1100 130 1120 130 {}
C {lab_pin.sym} 1120 130 0 1 {name=l49 sig_type=std_logic lab=vss}
N 1280 130 1260 130 {}
C {lab_pin.sym} 1260 130 0 0 {name=l50 sig_type=std_logic lab=g2}
N 1320 130 1340 130 {}
C {lab_pin.sym} 1340 130 0 1 {name=l51 sig_type=std_logic lab=vss}
N 1500 130 1480 130 {}
C {lab_pin.sym} 1480 130 0 0 {name=l52 sig_type=std_logic lab=g1}
N 1540 130 1560 130 {}
C {lab_pin.sym} 1560 130 0 1 {name=l53 sig_type=std_logic lab=vss}
N 1720 130 1700 130 {}
C {lab_pin.sym} 1700 130 0 0 {name=l54 sig_type=std_logic lab=g0}
N 1760 130 1780 130 {}
C {lab_pin.sym} 1780 130 0 1 {name=l55 sig_type=std_logic lab=vss}
C {tg.sym} 2700 0 0 0 {name=XG0}
N 2590 -10 2570 -10 {}
C {lab_pin.sym} 2570 -10 0 0 {name=l56 sig_type=std_logic lab=lg}
N 2810 -10 2830 -10 {}
C {lab_pin.sym} 2830 -10 0 1 {name=l57 sig_type=std_logic lab=g0}
N 2650 -50 2650 -70 {}
C {lab_pin.sym} 2650 -70 0 1 {name=l58 sig_type=std_logic lab=en0}
N 2710 -50 2710 -70 {}
C {lab_pin.sym} 2710 -70 0 1 {name=l59 sig_type=std_logic lab=en0b}
N 2650 50 2650 70 {}
C {lab_pin.sym} 2650 70 0 1 {name=l60 sig_type=std_logic lab=vdd}
N 2710 50 2710 70 {}
C {lab_pin.sym} 2710 70 0 1 {name=l61 sig_type=std_logic lab=vss}
C {sky130_fd_pr/nfet_01v8.sym} 2680 260 0 0 {name=K0 L=0.15 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {0.42/0.15  off} 2726 282 0 0 0.22 0.22 {layer=7}
N 2700 230 2700 210 {}
C {lab_pin.sym} 2700 210 0 1 {name=l62 sig_type=std_logic lab=g0}
N 2700 290 2700 310 {}
C {lab_pin.sym} 2700 310 0 1 {name=l63 sig_type=std_logic lab=vss}
N 2660 260 2640 260 {}
C {lab_pin.sym} 2640 260 0 0 {name=l64 sig_type=std_logic lab=en0b}
N 2700 260 2720 260 {}
C {lab_pin.sym} 2720 260 0 1 {name=l65 sig_type=std_logic lab=vss}
C {tg.sym} 3080 0 0 0 {name=XG1}
N 2970 -10 2950 -10 {}
C {lab_pin.sym} 2950 -10 0 0 {name=l66 sig_type=std_logic lab=lg}
N 3190 -10 3210 -10 {}
C {lab_pin.sym} 3210 -10 0 1 {name=l67 sig_type=std_logic lab=g1}
N 3030 -50 3030 -70 {}
C {lab_pin.sym} 3030 -70 0 1 {name=l68 sig_type=std_logic lab=en1}
N 3090 -50 3090 -70 {}
C {lab_pin.sym} 3090 -70 0 1 {name=l69 sig_type=std_logic lab=en1b}
N 3030 50 3030 70 {}
C {lab_pin.sym} 3030 70 0 1 {name=l70 sig_type=std_logic lab=vdd}
N 3090 50 3090 70 {}
C {lab_pin.sym} 3090 70 0 1 {name=l71 sig_type=std_logic lab=vss}
C {sky130_fd_pr/nfet_01v8.sym} 3060 260 0 0 {name=K1 L=0.15 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {0.42/0.15  off} 3106 282 0 0 0.22 0.22 {layer=7}
N 3080 230 3080 210 {}
C {lab_pin.sym} 3080 210 0 1 {name=l72 sig_type=std_logic lab=g1}
N 3080 290 3080 310 {}
C {lab_pin.sym} 3080 310 0 1 {name=l73 sig_type=std_logic lab=vss}
N 3040 260 3020 260 {}
C {lab_pin.sym} 3020 260 0 0 {name=l74 sig_type=std_logic lab=en1b}
N 3080 260 3100 260 {}
C {lab_pin.sym} 3100 260 0 1 {name=l75 sig_type=std_logic lab=vss}
C {tg.sym} 3460 0 0 0 {name=XG2}
N 3350 -10 3330 -10 {}
C {lab_pin.sym} 3330 -10 0 0 {name=l76 sig_type=std_logic lab=lg}
N 3570 -10 3590 -10 {}
C {lab_pin.sym} 3590 -10 0 1 {name=l77 sig_type=std_logic lab=g2}
N 3410 -50 3410 -70 {}
C {lab_pin.sym} 3410 -70 0 1 {name=l78 sig_type=std_logic lab=en2}
N 3470 -50 3470 -70 {}
C {lab_pin.sym} 3470 -70 0 1 {name=l79 sig_type=std_logic lab=en2b}
N 3410 50 3410 70 {}
C {lab_pin.sym} 3410 70 0 1 {name=l80 sig_type=std_logic lab=vdd}
N 3470 50 3470 70 {}
C {lab_pin.sym} 3470 70 0 1 {name=l81 sig_type=std_logic lab=vss}
C {sky130_fd_pr/nfet_01v8.sym} 3440 260 0 0 {name=K2 L=0.15 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {0.42/0.15  off} 3486 282 0 0 0.22 0.22 {layer=7}
N 3460 230 3460 210 {}
C {lab_pin.sym} 3460 210 0 1 {name=l82 sig_type=std_logic lab=g2}
N 3460 290 3460 310 {}
C {lab_pin.sym} 3460 310 0 1 {name=l83 sig_type=std_logic lab=vss}
N 3420 260 3400 260 {}
C {lab_pin.sym} 3400 260 0 0 {name=l84 sig_type=std_logic lab=en2b}
N 3460 260 3480 260 {}
C {lab_pin.sym} 3480 260 0 1 {name=l85 sig_type=std_logic lab=vss}
C {tg.sym} 3840 0 0 0 {name=XG3}
N 3730 -10 3710 -10 {}
C {lab_pin.sym} 3710 -10 0 0 {name=l86 sig_type=std_logic lab=lg}
N 3950 -10 3970 -10 {}
C {lab_pin.sym} 3970 -10 0 1 {name=l87 sig_type=std_logic lab=g3}
N 3790 -50 3790 -70 {}
C {lab_pin.sym} 3790 -70 0 1 {name=l88 sig_type=std_logic lab=en3}
N 3850 -50 3850 -70 {}
C {lab_pin.sym} 3850 -70 0 1 {name=l89 sig_type=std_logic lab=en3b}
N 3790 50 3790 70 {}
C {lab_pin.sym} 3790 70 0 1 {name=l90 sig_type=std_logic lab=vdd}
N 3850 50 3850 70 {}
C {lab_pin.sym} 3850 70 0 1 {name=l91 sig_type=std_logic lab=vss}
C {sky130_fd_pr/nfet_01v8.sym} 3820 260 0 0 {name=K3 L=0.15 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {0.42/0.15  off} 3866 282 0 0 0.22 0.22 {layer=7}
N 3840 230 3840 210 {}
C {lab_pin.sym} 3840 210 0 1 {name=l92 sig_type=std_logic lab=g3}
N 3840 290 3840 310 {}
C {lab_pin.sym} 3840 310 0 1 {name=l93 sig_type=std_logic lab=vss}
N 3800 260 3780 260 {}
C {lab_pin.sym} 3780 260 0 0 {name=l94 sig_type=std_logic lab=en3b}
N 3840 260 3860 260 {}
C {lab_pin.sym} 3860 260 0 1 {name=l95 sig_type=std_logic lab=vss}
C {iopin.sym} -260 -140 0 0 {name=p96 lab=ledk}
C {iopin.sym} -260 -110 0 0 {name=p97 lab=v3}
C {iopin.sym} -260 -80 0 0 {name=p98 lab=vdd}
C {iopin.sym} -260 -50 0 0 {name=p99 lab=vss}
C {iopin.sym} -260 -20 0 0 {name=p100 lab=pb}
C {iopin.sym} -260 10 0 0 {name=p101 lab=en0}
C {iopin.sym} -260 40 0 0 {name=p102 lab=en1}
C {iopin.sym} -260 70 0 0 {name=p103 lab=en2}
C {iopin.sym} -260 100 0 0 {name=p104 lab=en3}
C {iopin.sym} -260 130 0 0 {name=p105 lab=en0b}
C {iopin.sym} -260 160 0 0 {name=p106 lab=en1b}
C {iopin.sym} -260 190 0 0 {name=p107 lab=en2b}
C {iopin.sym} -260 220 0 0 {name=p108 lab=en3b}
T {leddrv - LED current sink: 0.3 V/30k reference, PMOS mirror, cascoded 5 V NMOS mirror, 4-bit fingers} -300 -260 0 0 0.45 0.45 {}
T {sky130A | W/L in um, x = multiplier, current = simulated ID at tt 27 C} -300 -215 0 0 0.25 0.25 {layer=7}
