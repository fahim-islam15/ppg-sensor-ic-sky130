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
C {sky130_fd_pr/cap_mim_m3_1.sym} 570 -20 1 0 {name=CIN model=cap_mim_m3_1 W=10 L=10 MF=20 spiceprefix=X}
T {4p} 550 -60 0 0 0.22 0.22 {layer=7}
N 600 -20 720 -20 {}
N 540 -20 500 -20 {}
C {lab_pin.sym} 500 -20 0 0 {name=l6 sig_type=std_logic lab=in}
N 1000 -20 1060 -20 {}
N 1060 -20 1180 -20 {}
C {lab_pin.sym} 1180 -20 0 1 {name=l7 sig_type=std_logic lab=out}
N 1120 -20 1120 10 {}
C {sky130_fd_pr/cap_mim_m3_1.sym} 1120 40 0 0 {name=CL model=cap_mim_m3_1 W=10 L=10 MF=10 spiceprefix=X}
T {2p} 1064 34 0 0 0.22 0.22 {layer=7}
N 1120 70 1120 90 {}
C {lab_pin.sym} 1120 90 1 0 {name=l8 lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 750 -240 1 0 {name=CF0 model=cap_mim_m3_1 W=10 L=10 MF=10 spiceprefix=X}
T {2p} 730 -280 0 0 0.22 0.22 {layer=7}
N 780 -240 820 -240 {}
C {lab_pin.sym} 820 -240 0 1 {name=l9 sig_type=std_logic lab=y0}
C {tg.sym} 1150 -230 0 0 {name=XT0}
N 1100 -280 1100 -300 {}
C {lab_pin.sym} 1100 -300 0 1 {name=l10 sig_type=std_logic lab=g0}
N 1160 -280 1160 -300 {}
C {lab_pin.sym} 1160 -300 0 1 {name=l11 sig_type=std_logic lab=g0b}
N 1100 -180 1100 -160 {}
C {lab_pin.sym} 1100 -160 0 1 {name=l12 sig_type=std_logic lab=vdd}
N 1160 -180 1160 -160 {}
C {lab_pin.sym} 1160 -160 0 1 {name=l13 sig_type=std_logic lab=vss}
N 820 -240 1040 -240 {}
N 1260 -240 1060 -240 {}
C {sky130_fd_pr/nfet_01v8.sym} 880 -150 0 0 {name=Z0 L=0.15 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {0.42/0.15} 926 -128 0 0 0.22 0.22 {layer=7}
N 900 -180 900 -200 {}
C {lab_pin.sym} 900 -200 0 1 {name=l14 sig_type=std_logic lab=y0}
N 900 -120 900 -100 {}
C {lab_pin.sym} 900 -100 0 1 {name=l15 sig_type=std_logic lab=vss}
N 860 -150 840 -150 {}
C {lab_pin.sym} 840 -150 0 0 {name=l16 sig_type=std_logic lab=g0b}
N 900 -150 920 -150 {}
C {lab_pin.sym} 920 -150 0 1 {name=l17 sig_type=std_logic lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 750 -490 1 0 {name=CF1 model=cap_mim_m3_1 W=10 L=10 MF=4 spiceprefix=X}
T {800f} 730 -530 0 0 0.22 0.22 {layer=7}
N 780 -490 820 -490 {}
C {lab_pin.sym} 820 -490 0 1 {name=l18 sig_type=std_logic lab=y1}
C {tg.sym} 1150 -480 0 0 {name=XT1}
N 1100 -530 1100 -550 {}
C {lab_pin.sym} 1100 -550 0 1 {name=l19 sig_type=std_logic lab=g1}
N 1160 -530 1160 -550 {}
C {lab_pin.sym} 1160 -550 0 1 {name=l20 sig_type=std_logic lab=g1b}
N 1100 -430 1100 -410 {}
C {lab_pin.sym} 1100 -410 0 1 {name=l21 sig_type=std_logic lab=vdd}
N 1160 -430 1160 -410 {}
C {lab_pin.sym} 1160 -410 0 1 {name=l22 sig_type=std_logic lab=vss}
N 820 -490 1040 -490 {}
N 1260 -490 1060 -490 {}
C {sky130_fd_pr/nfet_01v8.sym} 880 -400 0 0 {name=Z1 L=0.15 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {0.42/0.15} 926 -378 0 0 0.22 0.22 {layer=7}
N 900 -430 900 -450 {}
C {lab_pin.sym} 900 -450 0 1 {name=l23 sig_type=std_logic lab=y1}
N 900 -370 900 -350 {}
C {lab_pin.sym} 900 -350 0 1 {name=l24 sig_type=std_logic lab=vss}
N 860 -400 840 -400 {}
C {lab_pin.sym} 840 -400 0 0 {name=l25 sig_type=std_logic lab=g1b}
N 900 -400 920 -400 {}
C {lab_pin.sym} 920 -400 0 1 {name=l26 sig_type=std_logic lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 750 -740 1 0 {name=CF2 model=cap_mim_m3_1 W=10 L=10 MF=2 spiceprefix=X}
T {400f} 730 -780 0 0 0.22 0.22 {layer=7}
N 780 -740 820 -740 {}
C {lab_pin.sym} 820 -740 0 1 {name=l27 sig_type=std_logic lab=y2}
C {tg.sym} 1150 -730 0 0 {name=XT2}
N 1100 -780 1100 -800 {}
C {lab_pin.sym} 1100 -800 0 1 {name=l28 sig_type=std_logic lab=g2}
N 1160 -780 1160 -800 {}
C {lab_pin.sym} 1160 -800 0 1 {name=l29 sig_type=std_logic lab=g2b}
N 1100 -680 1100 -660 {}
C {lab_pin.sym} 1100 -660 0 1 {name=l30 sig_type=std_logic lab=vdd}
N 1160 -680 1160 -660 {}
C {lab_pin.sym} 1160 -660 0 1 {name=l31 sig_type=std_logic lab=vss}
N 820 -740 1040 -740 {}
N 1260 -740 1060 -740 {}
C {sky130_fd_pr/nfet_01v8.sym} 880 -650 0 0 {name=Z2 L=0.15 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {0.42/0.15} 926 -628 0 0 0.22 0.22 {layer=7}
N 900 -680 900 -700 {}
C {lab_pin.sym} 900 -700 0 1 {name=l32 sig_type=std_logic lab=y2}
N 900 -620 900 -600 {}
C {lab_pin.sym} 900 -600 0 1 {name=l33 sig_type=std_logic lab=vss}
N 860 -650 840 -650 {}
C {lab_pin.sym} 840 -650 0 0 {name=l34 sig_type=std_logic lab=g2b}
N 900 -650 920 -650 {}
C {lab_pin.sym} 920 -650 0 1 {name=l35 sig_type=std_logic lab=vss}
C {sky130_fd_pr/cap_mim_m3_1.sym} 750 -990 1 0 {name=CF3 model=cap_mim_m3_1 W=10 L=10 MF=1 spiceprefix=X}
T {200f} 730 -1030 0 0 0.22 0.22 {layer=7}
N 780 -990 820 -990 {}
C {lab_pin.sym} 820 -990 0 1 {name=l36 sig_type=std_logic lab=y3}
C {tg.sym} 1150 -980 0 0 {name=XT3}
N 1100 -1030 1100 -1050 {}
C {lab_pin.sym} 1100 -1050 0 1 {name=l37 sig_type=std_logic lab=g3}
N 1160 -1030 1160 -1050 {}
C {lab_pin.sym} 1160 -1050 0 1 {name=l38 sig_type=std_logic lab=g3b}
N 1100 -930 1100 -910 {}
C {lab_pin.sym} 1100 -910 0 1 {name=l39 sig_type=std_logic lab=vdd}
N 1160 -930 1160 -910 {}
C {lab_pin.sym} 1160 -910 0 1 {name=l40 sig_type=std_logic lab=vss}
N 820 -990 1040 -990 {}
N 1260 -990 1060 -990 {}
C {sky130_fd_pr/nfet_01v8.sym} 880 -900 0 0 {name=Z3 L=0.15 W=0.42 nf=1 mult=1 ad=0.1218 as=0.1218 pd=1.42 ps=1.42 nrd=0.6905 nrs=0.6905 sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
T {0.42/0.15} 926 -878 0 0 0.22 0.22 {layer=7}
N 900 -930 900 -950 {}
C {lab_pin.sym} 900 -950 0 1 {name=l41 sig_type=std_logic lab=y3}
N 900 -870 900 -850 {}
C {lab_pin.sym} 900 -850 0 1 {name=l42 sig_type=std_logic lab=vss}
N 860 -900 840 -900 {}
C {lab_pin.sym} 840 -900 0 0 {name=l43 sig_type=std_logic lab=g3b}
N 900 -900 920 -900 {}
C {lab_pin.sym} 920 -900 0 1 {name=l44 sig_type=std_logic lab=vss}
C {pres.sym} 890 -1240 0 0 {name=XPR}
N 840 -1290 840 -1310 {}
C {lab_pin.sym} 840 -1310 0 1 {name=l45 sig_type=std_logic lab=vgp}
N 900 -1290 900 -1310 {}
C {lab_pin.sym} 900 -1310 0 1 {name=l46 sig_type=std_logic lab=vgn}
N 780 -1250 720 -1250 {}
N 1000 -1250 1060 -1250 {}
N 720 -20 720 -1250 {}
N 1060 -20 1060 -1250 {}
C {iopin.sym} 300 180 0 0 {name=p47 lab=in}
C {iopin.sym} 300 210 0 0 {name=p48 lab=out}
C {iopin.sym} 300 240 0 0 {name=p49 lab=vq}
C {iopin.sym} 300 270 0 0 {name=p50 lab=vdd}
C {iopin.sym} 300 300 0 0 {name=p51 lab=vss}
C {iopin.sym} 300 330 0 0 {name=p52 lab=ib}
C {iopin.sym} 300 360 0 0 {name=p53 lab=g0}
C {iopin.sym} 300 390 0 0 {name=p54 lab=g1}
C {iopin.sym} 300 420 0 0 {name=p55 lab=g2}
C {iopin.sym} 300 450 0 0 {name=p56 lab=g3}
C {iopin.sym} 300 480 0 0 {name=p57 lab=g0b}
C {iopin.sym} 300 510 0 0 {name=p58 lab=g1b}
C {iopin.sym} 300 540 0 0 {name=p59 lab=g2b}
C {iopin.sym} 300 570 0 0 {name=p60 lab=g3b}
C {iopin.sym} 300 600 0 0 {name=p61 lab=vgp}
C {iopin.sym} 300 630 0 0 {name=p62 lab=vgn}
T {stage2 - PGA, Cin2 = 4 pF, switched Cf bank 2p/800f/400f/200f -> 2/5/10/20x} 260 -1370 0 0 0.45 0.45 {}
T {sky130A | caps = cap_mim_m3_1 10x10 um units (MF), ~0.2 pF each} 260 -1325 0 0 0.25 0.25 {layer=7}
