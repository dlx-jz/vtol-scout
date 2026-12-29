import cadquery as cq, numpy as np, math
from params import *
V=cq.Vector
def box(x0,x1,y0,y1,z0,z1): return cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0)).val()
def cyl(p,d,r,h): return cq.Solid.makeCylinder(r,h,V(*p),V(*d))

K=1.25; KX=1.23
ST=[(x*KX,w*K,h*K,z*K) for x,w,h,z in [(0,18,16,-14),(25,54,52,-9),(70,88,86,-4),(130,106,112,0),(210,112,124,0),(330,112,124,0),(440,106,118,1),(530,80,86,8),(600,52,54,18),(650,38,38,BOOM_Z/K)]]
def sect(x,w,h,zc,off=0,n=2.7):
    a,b=max(w/2-off,1.5),max(h/2-off,1.5); P=[]
    for t in np.linspace(0,2*np.pi,28,endpoint=False):
        c,s=math.cos(t),math.sin(t); P.append(V(x,a*math.copysign(abs(c)**(2/n),c),zc+b*math.copysign(abs(s)**(2/n),s)))
    return cq.Wire.assembleEdges([cq.Edge.makeSpline(P,periodic=True)])
def fuse(off=0,x0=None,x1=None):
    st=[s for s in ST]
    return cq.Solid.makeLoft([sect(*s,off=off) for s in st],False)
WALL=2.0
F_out=fuse(); F_in=fuse(WALL).intersect(box(8,790,-120,120,-120,140))
def naca(c,m,p,t,n=26):
    b=np.linspace(0,np.pi,n); x=.5*(1-np.cos(b)); yt=5*t*(.2969*x**.5-.126*x-.3516*x**2+.2843*x**3-.1015*x**4)+.0032*x
    yc=np.where(x<p,m/p**2*(2*p*x-x*x),m/(1-p)**2*(1-2*p+2*p*x-x*x)) if m else 0*x
    return x*c,(yc+yt)*c,(yc-yt)*c, (m and m/p**2*(2*p*SPARF-SPARF**2) or 0)*c
def foil(c,m,p,t,inc,place):
    x,u,l,z0=naca(c,m,p,t); a=math.radians(inc)
    def q(X,Z):
        X-=SPARF*c; Z-=z0; return V(*place(X*math.cos(a)+Z*math.sin(a),-X*math.sin(a)+Z*math.cos(a)))
    up=[q(i,j) for i,j in zip(x[::-1],u[::-1])]; lo=[q(i,j) for i,j in zip(x,l)]
    lo[0]=up[-1]
    return cq.Wire.assembleEdges([cq.Edge.makeSpline(up),cq.Edge.makeSpline(lo),cq.Edge.makeLine(lo[-1],up[0])])

def wing_ch(y): return CR+(CT-CR)*abs(y)/(SPAN/2)
def wsec(y,k=1): return foil(wing_ch(y)*k,.04,.4,.12,INC,lambda X,Z:(SPAR_X+X,y,WING_Z+Z))
def wpart(y0,y1): return cq.Solid.makeLoft([wsec(y0),wsec(y1)],True)
R1=10.15
SP=cyl((SPAR_X,-1000,WING_Z),(0,1,0),R1,2000)
rod=cyl((SPAR_X+95,-250,WING_Z-5),(0,1,0),3.1,500)
W={'wing_centre':wpart(-77,0).fuse(wpart(0,77)).cut(SP).cut(rod)}
ribs=[(77,310),(310,430),(430,625),(625,815),(815,1010),(1010,1200)]
def hinge(y0,y1,ends):
    P=[SPAR_X+(.75-SPARF)*wing_ch(y) for y in(y0,y1)]
    g=[cq.Workplane('XY').polyline([(P[0],y0),(P[0]+1.5,y0),(P[1]+1.5,y1),(P[1],y1)]).close().extrude(90).translate((0,0,20)).val()]
    return g+[box(P[i],P[i]+100,y-.8,y+.8,20,110) for i,y in enumerate((y0,y1)) if i in ends]
for i,(a,b) in enumerate(ribs,1):
    s=wpart(a,b).cut(SP).cut(rod)
    if i==5: s=s.cut(*hinge(815,1011,())).cut(box(SPAR_X+(.75-SPARF)*wing_ch(815),800,814,816,20,110))
    if i==6: s=s.cut(*hinge(1009,1150,(1,)))
    W[f'wing_{i}']=s
# nacelle
nz=WING_Z; P0=PIV_X
def el(x,y,ry,rz,z): return cq.Wire.makeEllipse(ry,rz,V(x,y,z),V(1,0,0),V(0,1,0))
nac=cq.Solid.makeLoft([el(P0+33,FY,20,15,nz),el(P0+66,FY,24,20,nz),el(P0+175,FY,24,22,nz),el(P0+300,FY,22,22,nz),el(P0+415,FY,11,11,nz),el(P0+468,FY,4,4,nz)],False)
for s in(-1,1):
    nac=nac.fuse(cq.Workplane('XZ',origin=(0,FY+s*20.8+3,0)).moveTo(P0,nz+14).lineTo(P0+68,nz+15).lineTo(P0+68,nz-15).lineTo(P0,nz-14).threePointArc((P0-14,nz),(P0,nz+14)).close().extrude(6).val())
nac=nac.cut(cyl((P0,FY-40,nz),(0,1,0),4.05,80))
LX=P0+165
servo=box(P0+72,P0+113,FY-10.3,FY+10.3,nz-40,nz+8)
sock=cyl((LX,FY,nz-54),(0,0,1),11,46); sockh=cyl((LX,FY,nz-60),(0,0,1),5.1,46)
nac=nac.fuse(sock).cut(servo).cut(sockh).cut(SP)
W['wing_2']=W['wing_2'].cut(sockh,servo)
nac_free=nac.cut(cq.Solid.makeLoft([wsec(305,1.035),wsec(435,1.035)],True))
nac_fwd=nac_free.intersect(box(150,450,250,470,-50,180)); nac_aft=nac_free.intersect(box(450,800,250,470,-50,180))
def blade(z,sgn,R=PROP_D/2,kt=1):
    q=R/127; ws=[]
    for r,cw,tw in((9,15,32),(40*q,25*q,24),(R*.67,20*q,14),(R,7*q,8)):
        th=max(cw*.12,1.2); a=math.radians(tw*sgn*kt)
        P=[V(X*math.cos(a)-Z*math.sin(a),r,z+X*math.sin(a)+Z*math.cos(a)) for X,Z in((-cw*.4,0),(-cw*.1,th*.55),(cw*.6,0),(-cw*.1,-th*.45))]
        ws.append(cq.Wire.makePolygon(P,close=True))
    return cq.Solid.makeLoft(ws,True)
def motor_prop(zp,sgn=1):
    m=cyl((0,0,zp-44),(0,0,1),21,36); b=blade(zp,sgn)
    return m,cyl((0,0,zp-8),(0,0,1),12,16).fuse(b,b.rotate(V(0,0,0),V(0,0,1),180))
def bolts(s,x,y,z,h,r,R=12.5):
    for a in range(4): s=s.cut(cyl((x+R*math.cos(a*math.pi/2+.785),y+R*math.sin(a*math.pi/2+.785),z),(0,0,1),r,h))
    return s
hp=STAND-50
head=box(-15,15,-17.3,17.3,-13,hp).cut(cyl((0,-30,0),(0,1,0),4.05,60)).fuse(cyl((0,0,hp),(0,0,1),23,6)).cut(cyl((0,0,hp-8),(0,0,1),5,16))
head=bolts(head,0,0,hp-6,14,1.65)
def front(tilt,sgn=1):
    m,p=motor_prop(STAND,sgn); return [s.rotate(V(0,0,0),V(0,1,0),-tilt).translate(V(PIV_X,FY,nz)) for s in(head,m,p)]
# boom, printed fairing, rear motor
boom=cyl((690,0,BOOM_Z),(1,0,0),15,870).cut(cyl((689,0,BOOM_Z),(1,0,0),13.5,872))
boomhole=cyl((680,0,BOOM_Z),(1,0,0),15.1,900)
def cone(x0,r0,x1,r1): return cq.Solid.makeCone(r0,r1,x1-x0,V(x0,0,BOOM_Z),V(1,0,0)).cut(boomhole)
fx0=ST[-1][0]+.3; fr=lambda x: 23.75-(x-fx0)/(REAR_X-34-fx0)*4.5
xm=(fx0+REAR_X-34)/2
bf={'boom_fairing_1':cone(fx0,fr(fx0),xm,fr(xm)),'boom_fairing_2':cone(xm,fr(xm),REAR_X-34.3,fr(REAR_X-34)),'boom_fairing_3':cone(REAR_X+34.3,19.3,T_X+4.7,19.2)}
RZ=BOOM_Z+78
rm,rp=[s.translate(V(REAR_X,0,RZ)) for s in motor_prop(0)]
rmount=box(REAR_X-34,REAR_X+34,-21,21,BOOM_Z-21,BOOM_Z+28).fuse(cyl((REAR_X,0,BOOM_Z+28),(0,0,1),23,6),cyl((REAR_X,0,BOOM_Z-50),(0,0,1),11,30)).cut(boomhole)
rsk=cyl((REAR_X,0,BOOM_Z-56),(0,0,1),5.1,37)
rmount=bolts(rmount.cut(rsk),REAR_X,0,BOOM_Z+19,18,1.65)
# speed pod
pod=cq.Solid.makeLoft([el(400,SY,17,17,nz),el(424,SY,20,20,nz),el(500,SY,21,21,nz),el(575,SY,14,14,nz),el(625,SY,4,4,nz)],False).cut(SP).cut(cyl((399,SY,nz),(1,0,0),4.5,24))
for a in range(4): pod=pod.cut(cyl((399,SY+9.5*math.cos(a*math.pi/2+.785),nz+9.5*math.sin(a*math.pi/2+.785)),(1,0,0),1.25,13))
pod=pod.cut(cq.Solid.makeLoft([wsec(680,1.035),wsec(765,1.035)],True))
def spd():
    b=blade(0,-1,SP_D/2,1.35); h=cyl((0,0,-8),(0,0,1),9,15).fuse(b,b.rotate(V(0,0,0),V(0,0,1),180))
    return [q.rotate(V(0,0,0),V(0,1,0),-90).translate(V(SPX,SY,nz)) for q in(cyl((0,0,-42),(0,0,1),15,34),h)]
sm,sp_prop=spd()
# tail
d=math.radians(T_DIH); SW=55.
def tsec(r):
    f=r/T_L; c0=T_CR+(T_CT-T_CR)*f
    return foil(c0,0,.4,.10,TAIL_INC,lambda X,Z:(T_X+SW*f+SPARF*c0+X, r*math.cos(d)-Z*math.sin(d), BOOM_Z+r*math.sin(d)+Z*math.cos(d)))
tail_full=cq.Solid.makeLoft([tsec(4),tsec(T_L)],True)
trod=cq.Solid.makeCylinder(3.1,260,V(T_X+SPARF*T_CR,0,BOOM_Z),V(SW/T_L+SPARF*(T_CT-T_CR)/T_L,math.cos(d),math.sin(d)))
rot=lambda s:s.rotate(V(0,0,0),V(1,0,0),T_DIH).translate(V(0,0,BOOM_Z))
tblock=cyl((T_X+5,0,BOOM_Z),(1,0,0),19.25,230)
pl=rot(box(T_X+8,T_X+140,0,50,-5,5)); tblock=tblock.fuse(pl,pl.mirror('XZ')).cut(boomhole)
q0,q1=[(T_X+SW*f+.68*(T_CR+(T_CT-T_CR)*f)) for f in(.2,1.05)]
rg=rot(cq.Workplane('XY').polyline([(q0,.2*T_L),(q0+1.5,.2*T_L),(q1+1.5,1.05*T_L),(q1,1.05*T_L)]).close().extrude(40,both=True).val().fuse(box(q0,q0+110,.2*T_L-.8,.2*T_L+.8,-40,40)))
tail=tail_full.cut(trod).cut(rg).cut(rot(box(T_X-20,T_X+140.4,-10,50.5,-5.2,5.2))).cut(cyl((T_X-50,0,BOOM_Z),(1,0,0),19.9,500))
tail=cq.Compound.makeCompound([s for s in tail.Solids() if s.Volume()>2000])
tblock=tblock.cut(trod,trod.mirror('XZ'))
# fuselage
shell=F_out.cut(F_in); inner=fuse(9)
rings=[F_out.intersect(box(x,x+4,-120,120,-120,140)).cut(inner) for x in(205,410,615)]
rings+=[F_out.intersect(box(122,126,-120,120,-120,140)).cut(box(120,128,-30,30,-25,25)),F_out.intersect(box(705,709,-120,120,-120,140))]
collar=F_out.intersect(cyl((705,0,BOOM_Z),(1,0,0),20,100))
tray=F_in.intersect(box(126,612,-70,70,-66,-63))
saddle=F_in.intersect(box(SPAR_X-24,SPAR_X+24,-75,75,46,78))
wc=cq.Solid.makeLoft([wsec(-110,1.035),wsec(0,1.035)],True).fuse(cq.Solid.makeLoft([wsec(0,1.035),wsec(110,1.035)],True))
fus=shell.fuse(*rings).fuse(collar,tray,saddle).cut(boomhole).cut(wc).cut(cyl((SPAR_X,-110,WING_Z),(0,1,0),R1,220))
fus=fus.cut(cyl((-10,0,-16),(1,0,0),7.5,36)).cut(cyl((650,0,-80),(0,0,1),12,60))
GX=138.; belly=-70.
for s in(-1,1):
    fus=fus.cut(cyl((GX+s*18,0,-90),(0,0,1),1.7,40))
    for i in range(4):
        z=-28+i*13
        fus=fus.cut(box(150,200,s*66-14,s*70+14,z,z+5)).cut(box(632,662,s*53-16,s*53+16,z+10,z+14))
fus=fus.cut(cyl((682,0,-80),(0,0,1),8,75))       # optical-flow window
for s in(-1,1):                                  # antenna bulkhead holes (6.5 mm SMA)
    fus=fus.cut(cyl((745,s*4,-6),(0,s*.75,-.66),3.25,60))
fus=fus.cut(box(GX-12,GX+12,-6,6,-90,-60))
hatch=max(fus.intersect(box(137,403,-90,90,38,110)).Solids(),key=lambda s:s.Volume())
fus=fus.cut(box(136.7,403.3,-90,90,37.7,110))
FP={k:fus.intersect(box(a,b,-120,120,-120,140)) for k,(a,b) in {'fuselage_1_nose':(-20,204.9),'fuselage_2_bay':(204.9,409.9),'fuselage_3_wing':(409.9,614.9),'fuselage_4_tail':(614.9,820)}.items()}
gim_mount=box(GX-24,GX+24,-24,24,belly-8,belly+8).cut(F_out).cut(box(GX-12,GX+12,-6,6,-110,-40))
for s in(-1,1): gim_mount=gim_mount.cut(cyl((GX+s*18,0,-110),(0,0,1),1.7,80))
gim_mount=gim_mount.translate(V(0,0,-.5))
bz=belly-8.3
gimbal=cyl((GX,0,bz-16),(0,0,1),18,16).fuse(box(GX-17,GX+17,18,26,bz-55,bz-7),cq.Workplane('XY').box(38,34,38).edges().fillet(9).translate((GX,0,bz-43)).val(),cyl((GX-30,0,bz-43),(1,0,0),11,20),cyl((GX,15,bz-43),(0,1,0),6,8))
def leg(x,y,zt,zs):
    rod_=cyl((x,y,GROUND+5),(0,0,1),5,zt-GROUND-5)
    slv=cq.Workplane('XY',origin=(x,y,GROUND+24.3)).ellipse(15,7.2).extrude(zs-GROUND-24.6).val().cut(cyl((x,y,GROUND),(0,0,1),5.1,400))
    foot=cq.Solid.makeCone(15,9,24,V(x,y,GROUND),V(0,0,1)).cut(cyl((x,y,GROUND+5),(0,0,1),5.1,60))
    return rod_,slv,foot
lf,sf,ff=leg(LX,FY,nz-14.5,nz-54); lr,sr,fr_=leg(REAR_X,0,BOOM_Z-19.5,BOOM_Z-50)
gps=cyl((365,0,70),(0,0,1),15,18).cut(F_out)
ant=[cyl((690,s*30,-6),(0,s*.6,-1),3.5,95).cut(F_out) for s in(-1,1)]+[cyl((745,s*4,-6),(0,s*.75,-.66),3.2,80).cut(F_out) for s in(-1,1)]+[cyl((1180,0,BOOM_Z-19.6),(0,0,-1),3.5,85)]
# Raspberry Pi 5 tray: 58 x 49 mm hole pattern, M2.5; modem + regulator deck behind it
PX,PY=143.5,-24.5
pi_tray=box(139,287,-30.5,30.5,-62.7,-60.2)
for x0,x1 in((155,196),(238,282)): pi_tray=pi_tray.cut(box(x0,x1,-17,17,-70,-50))
sp=[(PX+i*58,PY+j*49) for i in(0,1) for j in(0,1)]
md=[(238+i*44,-24+j*48) for i in(0,1) for j in(0,1)]
for x,y in sp+md: pi_tray=pi_tray.fuse(cyl((x,y,-61),(0,0,1),3.2,6))
for x,y in sp+md: pi_tray=pi_tray.cut(cyl((x,y,-64),(0,0,1),1.05,20))
# airspeed probe, ahead of the wing and outside every propeller disc
PTY=985.; pitot=cyl((375,PTY,WING_Z),(1,0,0),3,125)
W['wing_5']=W['wing_5'].cut(cyl((370,PTY,WING_Z),(1,0,0),3.1,130))
spar=cyl((SPAR_X,-1000,WING_Z),(0,1,0),10,2000).cut(cyl((SPAR_X,-1001,WING_Z),(0,1,0),8.5,2002))
BX=__import__('json').load(open('size.json'))['batt_x']
INT={'battery pack A 6S3P':box(BX-146,BX-1,-32.6,32.6,-56.5,9),'battery pack B 6S3P':box(BX+1,BX+146,-32.6,32.6,-56.5,9),
 'Raspberry Pi 5 + cooler + NVMe/AI board':box(140,225,-28,28,-55,-8),
 'cellular modem':box(230,290,-28,28,-55,-37),'5 V regulator':box(230,285,-22,22,-34,-16),
 'flight controller':box(300,354,-22,22,12,29),'900 MHz radio':box(360,418,-16,16,12,24),
 'ADS-B receiver':box(424,470,-15,15,12,22),'Wi-Fi adapter':box(596,612,-28,28,-30,10)}
