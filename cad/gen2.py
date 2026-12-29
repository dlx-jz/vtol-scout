import re
p=open('params.py').read()
p=p.replace("'Jetson-class compute + carrier + cooling':(200,200)","'Pi 5 + cooler + dual M.2 board + NVMe + AI module + tray':(170,183),'5 V regulator':(40,255)")
p=p.replace("'cellular modem + 2 antennas':(65,350)","'cellular modem + 2 antennas':(110,420)").replace("'Wi-Fi radio + 2 antennas':(45,400)","'Wi-Fi adapter + 2 antennas':(55,560),'900 MHz radio + antenna':(45,600),'ADS-B receiver':(20,455),'airspeed probe + optical flow':(40,560)")
open('params.py','w').write(p)
s=open('size.py').read().replace(".036,30",".036,28").replace(".045,35)",".045,38)").replace(".060,40",".060,50"); open('size.py','w').write(s)
c=open('cad.py').read()
c=c.replace("box(215,265,s*70-14","box(150,200,s*66-14").replace("19.6,500","19.9,500")
c=c.replace("for s in(-1,1): gim_mount=gim_mount.cut(cyl((GX+s*18,0,-110),(0,0,1),1.7,80))","for s in(-1,1): gim_mount=gim_mount.cut(cyl((GX+s*18,0,-110),(0,0,1),1.7,80))\ngim_mount=gim_mount.translate(V(0,0,-.25))")
c=c.replace("fus=fus.cut(box(GX-12","""fus=fus.cut(cyl((682,0,-80),(0,0,1),8,75))       # optical-flow window
for s in(-1,1):                                  # antenna bulkhead holes (6.5 mm SMA)
    fus=fus.cut(cyl((745,s*4,-6),(0,s*.75,-.66),3.25,60))
fus=fus.cut(box(GX-12""",1)
a=c.index("ant=["); b=c.index("spar=cyl"); c=c[:a]+"""ant=[cyl((690,s*30,-6),(0,s*.6,-1),3.5,95).cut(F_out) for s in(-1,1)]+[cyl((745,s*4,-6),(0,s*.75,-.66),3.2,80).cut(F_out) for s in(-1,1)]+[cyl((1180,0,BOOM_Z-19.6),(0,0,-1),3.5,85)]
# Raspberry Pi 5 tray: 58 x 49 mm hole pattern, M2.5; modem + regulator deck behind it
PX,PY=143.5,-24.5
pi_tray=box(134,292,-36,36,-62.7,-60.2)
for x0,x1 in((155,196),(238,282)): pi_tray=pi_tray.cut(box(x0,x1,-17,17,-70,-50))
sp=[(PX+i*58,PY+j*49) for i in(0,1) for j in(0,1)]
md=[(238+i*44,-24+j*48) for i in(0,1) for j in(0,1)]
for x,y in sp+md: pi_tray=pi_tray.fuse(cyl((x,y,-61),(0,0,1),3.2,6))
for x,y in sp+md: pi_tray=pi_tray.cut(cyl((x,y,-64),(0,0,1),1.05,20))
# airspeed probe, ahead of the wing and outside every propeller disc
PTY=985.; pitot=cyl((375,PTY,WING_Z),(1,0,0),3,125)
W['wing_5']=W['wing_5'].cut(cyl((370,PTY,WING_Z),(1,0,0),3.1,130))
"""+c[b:]
a=c.index("INT={"); c=c[:a]+"""INT={'battery pack A 6S3P':box(BX-146,BX-1,-33,33,-57,9),'battery pack B 6S3P':box(BX+1,BX+146,-33,33,-57,9),
 'Raspberry Pi 5 + cooler + NVMe/AI board':box(140,225,-28,28,-55,-8),
 'cellular modem':box(230,290,-28,28,-55,-37),'5 V regulator':box(230,285,-22,22,-34,-16),
 'flight controller':box(300,354,-22,22,12,29),'900 MHz radio':box(360,418,-16,16,12,24),
 'ADS-B receiver':box(424,470,-15,15,12,22),'Wi-Fi adapter':box(596,612,-28,28,-30,10)}
"""
open('cad.py','w').write(c)
b=open('build.py').read()
b=b.replace("add('antenna_1',ant[0]); add('antenna_2',ant[1])","[add(f'antenna_{i}',q) for i,q in enumerate(ant)]; add('pi_tray',pi_tray); add('pitot',pitot)")
open('build.py','w').write(b)
s=open('../export.py').read().replace('rev-C','rev-D')
a=s.index("keep=["); e=s.index("P={k:C[k]")
s=s[:a]+"keep=['fuselage_1_nose','fuselage_2_bay','fuselage_3_wing','fuselage_4_tail','hatch','pi_tray','wing_centre']+[f'wing_{i}' for i in range(1,7)]+['nacelle_front','nacelle_aft','speed_pod','boom_fairing_1','boom_fairing_2','boom_fairing_3','rear_mount','tail_block','gimbal_mount','leg_sleeve_front','leg_sleeve_rear','foot_front','foot_rear','tail_panel']\n"+s[e:]
s=s.replace("k!='foot_front'","k not in('foot_front','leg_sleeve_front')").replace("(0,165),outer=(165,400)","(0,195),outer=(195,480)").replace("cube([600,","cube([700,").replace("translate([800,","translate([1200,")
s=s.replace("for r in rows: print(r, '' if max(r[2])<=256 else 'OVER BED')","""import itertools
def fits(e,B=250):
    for w,d,h in itertools.permutations(e):
        if h<=B and any(w*np.cos(a)+d*np.sin(a)<=B and w*np.sin(a)+d*np.cos(a)<=B for a in np.linspace(0,np.pi/2,91)): return True
    return False
for r in rows: print(r,'' if max(r[2])<=250 else ('diagonal fit' if fits(r[2]) else 'TOO BIG'))""")
open('export.py','w').write(s)
s=open('../render.py').read().replace("(-1500,-1830,1190),(587,0,10)","(-2150,-2620,1700),(760,0,10)").replace("(587,0,4000),(587,0,0),up=(-1,0,0),par=640","(780,0,5000),(780,0,0),up=(-1,0,0),par=830").replace("(587,-4000,20),(587,0,20),par=420","(780,-5000,40),(780,0,40),par=520").replace("(300,-2600,60),(320,0,-10),par=230","(400,-2600,60),(415,0,-20),par=285").replace("(.1,.7,.7)]","(.1,.7,.7),(.95,.5,.7),(.5,.8,.2),(.95,.55,.15)]").replace("in('gimbal','gimbal_mount','boom','gps')","in('gimbal','gimbal_mount','boom','gps','pi_tray') or 'antenna' in k")
open('render.py','w').write(s)
