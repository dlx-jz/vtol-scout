# VTOL Scout rev G: twin booms, 4 lift + pusher, more battery, ducted cooling. Units mm, g. x aft, z up.
import os
TAIL_INC=-0.5
CG=520.; SPAN=3260.; YB=1000.; CR=320.; CT=200.; SPAR_X=520.; WING_Z=73.; INC=3.0; SPARF=.30; DIH=3.
FY=390.; PIV_X=206.; STAND=132.; NZ=59.; PROP_D=457.
REAR_X=1102.; BOOM_Z=32.; BOOM_D=30.; BOOM_X0=750.; BOOM_L=1000.
T_X=1500.; T_CR=270.; T_CT=190.; T_L=520.; T_DIH=46.
GROUND=-235.
XF=75.; XR=1005.; BZ_=42.; TB0=40.; TB1=1540.; PUSH_X=905.; PUSH_D=356.; PUSH_Z=12.; HT_X=1350.; HT_C=210.; FN_H=250.; FN_L=105.
WL_H=170.; WL_CR=195.; WL_CT=150.; WL_CANT=75.; WL_SW=60.
N_HORIZ=40; N_WL=2; P_CELL=3.34
NPACK=int(os.environ.get('NPACK',4))
MASS={
'wing skins, light infill, spars, joiners':(1880,545),'winglets (2)':(100,600),
'solar cells, film, wiring (42 cells)':(420,565),'solar charge controller':(120,650),
'fuselage + hatch + decks + ducts':(1080,350),'cooling fans (2)':(40,262),'RLC-520A camera + damped mount + fairing':(630,-30),
'twin booms, 1.5 m tubes (2)':(620,825),'boom clamps + fairings':(300,560),'horizontal tail + fins':(440,1500),
'wing, tail + rudder servos (5)':(125,1080),'lift motors, props, ESCs (4)':(1320,535),'motor mounts (4)':(160,535),
'pusher motor, prop, ESC':(330,875),'landing legs (4)':(290,555),
'Pi 5 + cooler + dual M.2 + NVMe + AI module + tray':(170,160),'Jetson Orin Nano class board + cooler':(200,170),
'5 V and 12 V regulators':(130,220),'cellular modem + 2 antennas':(110,420),'Wi-Fi adapter + 2 antennas':(55,650),
'900 MHz radio + antenna':(45,600),'ADS-B receiver':(20,640),'airspeed probe + optical flow + rangefinder':(50,600),
'flight controller, dual GPS, power module':(150,500),'Remote ID module':(20,690),'wiring + fasteners':(380,520),'battery straps, fuses, bus bar':(120,470),'growth allowance':(450,520)}
BATT=1305.*NPACK; WH=324.*NPACK
