import cadquery as cq, numpy as np, math
from params import *
V=cq.Vector
def box(x0,x1,y0,y1,z0,z1): return cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0)).val()
def cyl(p,d,r,h): return cq.Solid.makeCylinder(r,h,V(*p),V(*d))

NOSE_J=85.
MID=[(NOSE_J,190,181,-15.5,3.6,3.4),(125,196,186,-16,4,4),(622,196,186,-16,4,4),(700,172,162,-6,3.4,3.2),(780,120,120,8,2.6,2.5),(860,62,62,PUSH_Z,2,2)]
NOSE_A=[(-196,16,16,-36,2,2),(-188,46,42,-35.5,2,2),(-165,86,76,-34,2.1,2.1),(-120,130,114,-29,2.3,2.3),(-60,164,150,-22,2.7,2.6),(20,185,175,-17,3.2,3.1)]
CZ=-8.
ST=NOSE_A+MID
def sect(x,w,h,zc,nt=2.7,nb=2.7,off=0):
    a,b=max(w/2-off,1.5),max(h/2-off,1.5); P=[]
    for t in np.linspace(0,2*np.pi,32,endpoint=False):
        c,s=math.cos(t),math.sin(t); n=nt if s>=0 else nb
        P.append(V(x,a*math.copysign(abs(c)**(2/n),c),zc+b*math.copysign(abs(s)**(2/n),s)))
    return cq.Wire.assembleEdges([cq.Edge.makeSpline(P,periodic=True)])
from scipy.interpolate import PchipInterpolator
def dense(st):
    """shape-preserving stations: no bulges between control sections, dead straight where the hull is constant"""
    A=np.array(st,float); f=PchipInterpolator(A[:,0],A[:,1:]); xs=[]
    for a,b,ra,rb in zip(A[:-1,0],A[1:,0],A[:-1],A[1:]):
        n=1 if np.allclose(ra[1:],rb[1:]) else max(2,int(round((b-a)/17)))
        xs+=list(np.linspace(a,b,n,endpoint=False))
    return [(x,*f(x)) for x in xs+[A[-1,0]]]
def fuse(off=0,st=None): return cq.Solid.makeLoft([sect(*s,off=off) for s in dense(st or ST)],True)
WALL=2.0
F_out=fuse(); F_in=fuse(WALL).intersect(box(-184,856,-140,140,-140,140))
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

TD=math.tan(math.radians(DIH))
def wing_ch(y): y=abs(y); return CR if y<=YB else CR+(CT-CR)*(y-YB)/(SPAN/2-YB)
def wz(y): return WING_Z+TD*max(0,abs(y)-YB)
def wsec(y,k=1): return foil(wing_ch(y)*k,.04,.4,.12,INC,lambda X,Z:(SPAR_X+X,y,wz(y)+Z))
def wpart(y0,y1): return cq.Solid.makeLoft([wsec(y0),wsec(y1)],True)
R1=10.15; R2=7.15
_x,_u,_l,_z0=naca(1.,.04,.4,.12,200)
def top(y,X0,X1,dz,n=30):
    """points on the wing's upper surface between aircraft stations X0..X1 (chord line frame), shifted dz along local z"""
    ch=wing_ch(y); a=math.radians(INC); out=[]
    for X in np.linspace(X0,X1,n):
        f=(X-SPAR_X)/ch+SPARF; Z=(np.interp(f,_x,_u)-_z0)*ch+dz; q=X-SPAR_X
        out.append(V(SPAR_X+q*math.cos(a)+Z*math.sin(a),y,wz(y)-q*math.sin(a)+Z*math.cos(a)))
    return out
def slab(y0,y1,x0,x1,d0,d1):
    """skin-following slab: x0/x1 are (at y0, at y1) stations; d0 lower, d1 upper offset from the skin"""
    ws=[]
    for y,a,b in((y0,x0[0],x1[0]),(y1,x0[1],x1[1])):
        t=top(y,a,b,d1); l=top(y,a,b,d0)[::-1]
        ws.append(cq.Wire.makePolygon(t+l,close=True))
    return cq.Solid.makeLoft(ws,True)
CELL=125.; PIT=127.; SX0=SPAR_X-SPARF*CR+.105*CR; SX1=SX0+2*PIT        # two cell rows on the centre wing
OX0=SPAR_X-SPARF*CT+.115*CT; OY0=YB+8; OY1=OY0+4*PIT                     # one straight row on each outer wing
SP=cyl((SPAR_X,-YB+2,WING_Z),(0,1,0),R1,2*YB-4)
rod=cyl((SPAR_X+118,-300,WING_Z-6),(0,1,0),3.1,600)
osd=(0,math.cos(math.radians(DIH)),math.sin(math.radians(DIH)))
def osp(r,s0,s1): return cyl((SPAR_X,YB+s0*osd[1],WING_Z+s0*osd[2]),osd,r,s1-s0)
# spar joiner: 17 mm plug into the centre tube + angled socket for the 14 mm outer tube
joiner=cyl((SPAR_X,YB-75,WING_Z),(0,1,0),7.9,77).fuse(osp(10.,-1,62)).cut(osp(7.05,4,70))
jcut=osp(10.8,-1,64).fuse(cyl((SPAR_X,YB-9,WING_Z),(0,1,0),11.2,11))
ospar=osp(7.,5,600).cut(osp(6.,4,601))
ospcut=osp(R2,0,603)
W={'wing_centre':wpart(-100,0).fuse(wpart(0,100)).cut(SP).cut(rod)}
ribs=[(100,308),(308,472),(472,648),(648,824),(824,YB),(YB,1210),(1210,1420),(1420,1630)]
def hinge(y0,y1,ends):
    P=[SPAR_X+(.75-SPARF)*wing_ch(y) for y in(y0,y1)]
    g=[cq.Workplane('XY').polyline([(P[0],y0),(P[0]+1.5,y0),(P[1]+1.5,y1),(P[1],y1)]).close().extrude(170).translate((0,0,20)).val()]
    return g+[box(P[i],P[i]+120,y-.8,y+.8,20,190) for i,y in enumerate((y0,y1)) if i in ends]
AY0,AY1=1212.,1600.
for i,(a,b) in enumerate(ribs,1):
    s=wpart(a,b).cut(SP).cut(rod)
    if a>=YB: s=s.cut(jcut,ospcut)
    if i==5: s=s.cut(jcut)
    if i==7: s=s.cut(*hinge(AY0,1421,(0,)))
    if i==8: s=s.cut(*hinge(1419,AY1,(1,)))
    W[f'wing_{i}']=s
# flush solar: 1.0 mm deep pocket, backing film, then the cells
PX_=1.0
pk_in=slab(-(7.5*PIT+1.5),7.5*PIT+1.5,(SX0-1.5,)*2,(SX1+1.5,)*2,-PX_,3)
fl_in=slab(-(7.5*PIT+1),7.5*PIT+1,(SX0-1,)*2,(SX1+1,)*2,-PX_+.05,-.6)
pk_out=slab(OY0-1.5,OY1+1.5,(OX0-1.5,)*2,(OX0+PIT+1.5,)*2,-PX_,3)
fl_out=slab(OY0-1,OY1+1,(OX0-1,)*2,(OX0+PIT+1,)*2,-PX_+.05,-.6)
def cell(yc,x0): return slab(yc-CELL/2,yc+CELL/2,(x0+1,)*2,(x0+1+CELL,)*2,-.53,-.02)
CELLS_C=[cell(j*PIT,SX0+r*PIT) for j in range(-7,8) for r in(0,1)]
CELLS_O=[cell(OY0+(j+.5)*PIT,OX0) for j in range(4)]
for k in('wing_centre','wing_1','wing_2','wing_3','wing_4','wing_5'): W[k]=W[k].cut(pk_in)
for k in('wing_6','wing_7','wing_8'): W[k]=W[k].cut(pk_out)
# two GPS antennas, one each side, 1.7 m apart, for heading without a compass
GY=977.; gpsx=SPAR_X-40
gps_cut=cyl((gpsx,GY,WING_Z+5),(0,0,1),16.5,60); gps=cyl((gpsx,GY,WING_Z+5.3),(0,0,1),15.5,16)
W['wing_5']=W['wing_5'].cut(gps_cut)
# winglet: blended root, 75 degree cant, pocket for one cell on the inboard face
def wlsec(ch,x25,y,z,cant,m,t,inc):
    g=math.radians(cant); return foil(ch,m,.4,t,inc,lambda X,Z:(x25+X,y-Z*math.sin(g),z+Z*math.cos(g)))
tz=wz(1630); cg,sg=math.cos(math.radians(WL_CANT)),math.sin(math.radians(WL_CANT))
_ws=[(CT,0,1630.05,tz,0,.04,.12,INC),(198,2,1642,tz+3.5,28,.03,.11,2),(WL_CR,5,1652,tz+13,55,.02,.10,1),(WL_CR,9,1659,tz+28,WL_CANT,.02,.10,0)]
_ws=[(c_,SPAR_X+(SPARF*c_-SPARF*CT)+dx,y,z,ct,m,t,i) for c_,dx,y,z,ct,m,t,i in _ws]
r0=(1659,tz+28); wt=(WL_CT,_ws[-1][1]+WL_SW-SPARF*(WL_CR-WL_CT),r0[0]+WL_H*cg,r0[1]+WL_H*sg,WL_CANT,.02,.10,0)
winglet=cq.Solid.makeLoft([wlsec(*s) for s in _ws],True).fuse(cq.Solid.makeLoft([wlsec(*_ws[-1]),wlsec(*wt)],True))
winglet=winglet.cut(cyl((SPAR_X,1629,tz),(0,1,0),2.05,16)); W['wing_8']=W['wing_8'].cut(cyl((SPAR_X,1610,tz),(0,1,0),2.05,30),cyl((SPAR_X+60,1610,tz-5),(0,1,0),1.6,30)); winglet=winglet.cut(cyl((SPAR_X+60,1629,tz-5),(0,1,0),1.6,14))
_wx,_wu,_wl,_wz0=naca(1.,.02,.4,.10,200)
def wtop(r,X0,X1,dz,n=20):
    f=r/WL_H; ch=WL_CR+(WL_CT-WL_CR)*f; x25=_ws[-1][1]+(wt[1]-_ws[-1][1])*f; out=[]
    for X in np.linspace(X0,X1,n):
        Z=(np.interp((X-x25)/ch+SPARF,_wx,_wu)-_wz0)*ch+dz; out.append(V(X,r0[0]+r*cg-Z*sg,r0[1]+r*sg+Z*cg))
    return out
def wslab(ra,rb,a,b,d0,d1):
    ws=[]
    for r in(ra,rb):
        t=wtop(r,a,b,d1); l=wtop(r,a,b,d0)[::-1]
        ws.append(cq.Wire.makePolygon(t+l,close=True))
    return cq.Solid.makeLoft(ws,True)
WXL=_ws[-1][1]-SPARF*WL_CR+57
winglet=winglet.cut(wslab(10,140,WXL-1.5,WXL+126.5,-1.,3)); wl_film=wslab(10.5,139.5,WXL-1,WXL+126,-.92,-.68); wl_cell=wslab(12.5,137.5,WXL,WXL+125,-.53,-.02)
def el(x,y,ry,rz,z): return cq.Wire.makeEllipse(ry,rz,V(x,y,z),V(1,0,0),V(0,1,0))
BX=__import__('json').load(open('size.json'))['batt_x']
def blade(z,sgn,R=PROP_D/2,kt=1):
    q=R/127; ws=[]
    for r,cw,tw in((9,15,32),(40*q,25*q,24),(R*.67,20*q,14),(R,7*q,8)):
        th=max(cw*.12,1.2); a=math.radians(tw*sgn*kt)
        P=[V(X*math.cos(a)-Z*math.sin(a),r,z+X*math.sin(a)+Z*math.cos(a)) for X,Z in((-cw*.4,0),(-cw*.1,th*.55),(cw*.6,0),(-cw*.1,-th*.45))]
        ws.append(cq.Wire.makePolygon(P,close=True))
    return cq.Solid.makeLoft(ws,True)
def motor_prop(zp,sgn=1):
    m=cyl((0,0,zp-44),(0,0,1),25,36); b=blade(zp,sgn)
    return m,cyl((0,0,zp-8),(0,0,1),12,16).fuse(b,b.rotate(V(0,0,0),V(0,0,1),180))
def bolts(s,x,y,z,h,r,R=12.5):
    for a in range(4): s=s.cut(cyl((x+R*math.cos(a*math.pi/2+.785),y+R*math.sin(a*math.pi/2+.785),z),(0,0,1),r,h))
    return s
# ---- nose: two printed halves; RLC-520A hangs under it on four rubber isolators, base up (its normal ceiling position)
half=box(-220,NOSE_J,-140,140,-140,140); shell=F_out.cut(F_in)
slv=fuse(WALL+.45).cut(fuse(WALL+2.3)).intersect(box(NOSE_J-5,NOSE_J+7,-140,140,-140,140))
slv=slv.fuse(fuse(1.).cut(fuse(WALL+2.1)).intersect(box(NOSE_J-9,NOSE_J-1,-140,140,-140,140)))
jh=[cyl((NOSE_J+3.6,0,0),(0,sy*.94,sz*.34),1.7,140) for sy in(-1,1) for sz in(-1,1)]
CX=-46.; CZB=-91.; BR=43.; HR=55.                     # ball centre, ball radius, hull opening radius (whole camera passes through it)
zc=lambda r,z0=-160,h=120: cyl((CX,0,z0),(0,0,1),r,h)
DK=-14.                                                # deck above the camera, tied into the nose skin
deck=F_out.intersect(box(-110,30,-140,140,DK,DK+4)).cut(cyl((CX+22,0,-60),(0,0,1),14,80))
dbl=fuse(1.).cut(fuse(5.)).intersect(zc(67)).cut(zc(HR))      # doubler round the opening for the trim-ring screws
RS=[(CX+61*math.cos(a),61*math.sin(a)) for a in [math.pi*(2*k+1)/6 for k in range(6)]]
ISO=[(CX+a*30,b*30) for a in(-1,1) for b in(-1,1)]
SPL=-114.
nring=F_out.intersect(box(SPL-4,SPL,-140,140,-140,140)).cut(fuse(9)); nring2=F_out.intersect(box(SPL,SPL+4,-140,140,-140,140)).cut(fuse(9))
nose=shell.intersect(half).fuse(slv,deck,dbl,nring,nring2).cut(*jh).cut(zc(HR,-160,145.5))
for x,y in ISO: nose=nose.cut(cyl((x,y,DK-10),(0,0,1),2.1,30))
for x,y in RS: nose=nose.cut(cyl((x,y,-140),(0,0,1),1.05,75))
for sy in(-1,1):
    for sz in(-1,1): nose=nose.cut(cyl((SPL-10,sy*44,-29+sz*34),(1,0,0),1.7,20))
nose_f=nose.intersect(box(-220,SPL,-140,140,-140,140)); nose_r=nose.intersect(box(SPL,NOSE_J+20,-140,140,-140,140))
nose_f=max(nose_f.Solids(),key=lambda s:s.Volume()); nose_r=max(nose_r.Solids(),key=lambda s:s.Volume())
CT_=CZB+51.8; IZ=CT_+5.2                                # camera base top, plate top
iso=[cyl((x,y,IZ+.1),(0,0,1),8,DK-IZ-.2) for x,y in ISO]
cam_plate=cyl((CX,0,CT_+.1),(0,0,1),52,5).cut(cyl((CX+22,0,CT_-5),(0,0,1),14,20))
for x,y in ISO: cam_plate=cam_plate.cut(cyl((x,y,CT_-5),(0,0,1),2.1,20))
for q in range(3):
    a=2*math.pi*q/3+math.pi/3
    for r in(28,33,38): cam_plate=cam_plate.cut(cyl((CX+r*math.cos(a),r*math.sin(a),CT_-5),(0,0,1),2.6,20))
cam520=cyl((CX,0,CT_-42),(0,0,1),52.5,42).fuse(cq.Workplane('XY').sphere(BR).translate((CX,0,CZB)).val().intersect(box(-200,200,-90,90,CZB-60,CZB+10.5)))
cam520_base=cyl((CX,0,CT_-42),(0,0,1),52.4,42); cam520_ball=cq.Workplane('XY').sphere(BR).translate((CX,0,CZB)).val()
_ld=(-math.cos(.42),0,-math.sin(.42)); cam520_lens=cyl((CX+39*_ld[0],0,CZB+39*_ld[2]),_ld,15,5.5); cam520_glass=cyl((CX+44*_ld[0],0,CZB+44*_ld[2]),_ld,8,1)
# trim ring + teardrop: closes the gap to 3 mm round the ball and fills the wake behind it
ringp=fuse(-1.5).cut(F_out).intersect(zc(66,-160,95)).fuse(fuse(-.6).cut(fuse(2.2)).intersect(zc(HR-.5,-160,95)))
tear=cq.Solid.makeLoft([cq.Wire.makeEllipse(w,h,V(CX+x,0,-91),V(1,0,0),V(0,1,0)) for x,w,h in((0,45,39),(35,42,38),(75,31,30),(115,15,17),(142,4,8.5))],False).cut(F_out)
tear=tear.intersect(box(CX+12,200,-60,60,-160,0))
clr=cq.Workplane('XY').sphere(BR+3).translate((CX,0,CZB)).val()
def lenspyr(h,v,k=3,L=260):
    o=V(CX+44*_ld[0],0,CZB+44*_ld[2]); pl=cq.Plane(origin=o.toTuple(),xDir=(0,1,0),normal=_ld)
    f=lambda d:cq.Wire.makePolygon([pl.toWorldCoords((sx*(k+d*math.tan(math.radians(h/2))),sy*(k+d*math.tan(math.radians(v/2))),d)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))],close=True)
    return cq.Solid.makeLoft([f(0),f(L)],True)
view=lenspyr(100,75,4.5)     # widest lens picture plus 1.5 mm; ring stays closed round the front
cam_ring=ringp.fuse(tear).cut(clr,zc(BR+3,-88,40),view)
for x,y in RS: cam_ring=cam_ring.cut(cyl((x,y,-160),(0,0,1),1.5,95))
cam_ring=max(cam_ring.Solids(),key=lambda s:s.Volume())
inner=fuse(9)
rings=[F_out.intersect(box(x,x+4,-140,140,-140,140)).cut(inner) for x in(283,488)]
rings+=[F_out.intersect(box(694,698,-140,140,-140,140)).cut(cyl((600,0,-14),(1,0,0),30,150))]
rings=[r.cut(box(262,652,-69,69,-98,-28)) for r in rings[:2]]+rings[2:]
collar=F_out.intersect(box(855,861,-60,60,-60,100)).cut(cyl((850,0,PUSH_Z),(1,0,0),6,20))
for a in range(4): collar=collar.cut(cyl((850,12.5*math.cos(a*math.pi/2+.785),PUSH_Z+12.5*math.sin(a*math.pi/2+.785)),(1,0,0),1.65,20))
tray=F_in.intersect(box(262,645,-90,90,-101,-98))
saddle=F_in.intersect(box(SPAR_X-24,SPAR_X+24,-90,90,46,80))
wc=cq.Solid.makeLoft([wsec(-132,1.045),wsec(0,1.045)],True).fuse(cq.Solid.makeLoft([wsec(0,1.045),wsec(132,1.045)],True))
body=box(NOSE_J,880,-140,140,-140,140)
fus=shell.intersect(body).fuse(*rings).fuse(collar,tray,saddle).cut(wc).cut(cyl((SPAR_X,-130,WING_Z),(0,1,0),R1,260)).cut(*jh)
fus=fus.cut(cyl((660,0,-125),(0,0,1),11,75),cyl((683,0,-125),(0,0,1),8,75))   # rangefinder + optical-flow windows
DZ=-83.; led=fuse(WALL-.3).intersect(box(100,257,-140,140,DZ-6,DZ-3)).cut(box(90,270,-80,80,-140,140)); fus=fus.fuse(*led.Solids())   # deck ledges
def sc(k): return cq.Solid.makeLoft([cq.Wire.makeEllipse(a-k,b-k,V(x,97,-55),V(1,0,0),V(0,1,0)) for x,a,b in((98,18,29),(128,18,29),(160,11,21),(186,3,7))],False)
scoop=sc(0).cut(F_out).cut(sc(1.8).intersect(box(90,166,-200,200,-200,200))); scoop=max(scoop.Solids(),key=lambda s:s.Volume())
for s in(-1,1):
    fus=fus.cut(box(113,158,s*98-16,s*98+16,-76,-35))                     # cheek inlet, under the scoop
    for z in(12,26): fus=fus.cut(box(170,240,s*98-12,s*98+12,z,z+6))      # upper-bay vents
    for i in range(5): fus=fus.cut(box(645,689,s*88-24,s*88+24,-50+i*16,-43+i*16))     # rear exhaust louvres
# fan wall: two 40 mm fans pull air past the computers and push it over the batteries
fan_wall=fuse(WALL+.4).intersect(box(258,261,-140,140,-97,-23))
for y in(-46,46):
    fan_wall=fan_wall.cut(cyl((250,y,-55),(1,0,0),19,20))
    for a in(-16,16):
        for b in(-16,16): fan_wall=fan_wall.cut(cyl((250,y+a,-55+b),(1,0,0),1.7,20))
# roof hatch with a flush solar pocket
HX0,HX1=104.,412.; RX0=HX0+(HX1-HX0)/2-PIT
hatch=max(fus.intersect(box(HX0+.3,HX1-.3,-90,90,38,110)).Solids(),key=lambda s:s.Volume())
fus=fus.cut(box(HX0,HX1,-90,90,37.7,110))
RW=PIT/2+1.5
hatch=hatch.fuse(fuse(WALL-.2).cut(fuse(WALL+1.2)).intersect(box(RX0-6,RX0+2*PIT+6,-70,70,40,110)))
roofpk=fuse(-4).cut(fuse(1.25)).intersect(box(RX0-1.5,RX0+2*PIT+1.5,-RW,RW,40,120)); hatch=hatch.cut(roofpk)
roof_film=fuse(.75).cut(fuse(.95)).intersect(box(RX0-1,RX0+2*PIT+1,-RW+.5,RW-.5,40,120))
_rc=fuse(.05).cut(fuse(.5))
roof_cells=[_rc.intersect(box(RX0+1+i*PIT,RX0+1+i*PIT+CELL,a,b,40,120)) for i in(0,1) for a,b in((-62.5,62.5),)]
FP={k:fus.intersect(box(a,b,-140,140,-140,140)) for k,(a,b) in {'fuselage_1_bay':(NOSE_J,286.9),'fuselage_2_wing':(286.9,491.9),'fuselage_3_rear':(491.9,697.9),'fuselage_4_tail':(697.9,880)}.items()}
# ---- twin booms, saddles, lift motors, pusher, tail
nz=BZ_
def tube(x0,x1,y,r,ri): return cyl((x0,y,BZ_),(1,0,0),r,x1-x0).cut(cyl((x0-1,y,BZ_),(1,0,0),ri,x1-x0+2))
bh=cyl((40,FY,BZ_),(1,0,0),15.12,1600)
boom=tube(TB0,TB1,FY,15,13.5)
# saddle: clamps the boom under the wing and takes the wing spar through a lug
wcut=cq.Solid.makeLoft([wsec(FY-60,1.02),wsec(FY+60,1.02)],True)
sad=cq.Solid.makeLoft([el(398,FY,19,19,BZ_),el(440,FY,21,24,BZ_+3),el(520,FY,22,25,BZ_+4),el(640,FY,20,20,BZ_+1),el(716,FY,17.5,17.5,BZ_)],False).cut(wcut).cut(bh)
sad=max(sad.Solids(),key=lambda s:s.Volume())
sb=[cyl((x,FY+s*17.6,BZ_-40),(0,0,1),2.1,110) for x in(480,560) for s in(-1,1)]     # through-bolts to the wing
sad=sad.cut(*sb); W['wing_2']=W['wing_2'].cut(*sb,bh)
ZP=BZ_+84.                                                                    # lift propeller height
def mount(x):
    m=box(x-33,x+33,FY-20,FY+20,BZ_-20,BZ_+26).fuse(cyl((x,FY,BZ_+20),(0,0,1),24,ZP-44-BZ_-20.2))
    m=m.cut(bh); m=bolts(m,x,FY,ZP-60,18,1.65); return m.cut(cyl((x,FY,ZP-52),(0,0,1),5,10))
mounts=[mount(x) for x in(XF,XR)]
lift=[[s.translate(V(x,FY,ZP)) for s in motor_prop(0,1 if x==XF else -1)] for x in(XF,XR)]
_pb=blade(0,1,PUSH_D/2,1.5); pusher=[q.rotate(V(0,0,0),V(0,1,0),90).translate(V(PUSH_X,0,PUSH_Z)) for q in(cyl((0,0,-44),(0,0,1),22,36),cyl((0,0,-8),(0,0,1),12,22).fuse(_pb,_pb.rotate(V(0,0,0),V(0,0,1),180)))]
# tail: stabiliser between the booms, fin above and below each boom
def hsec(y): return foil(HT_C,0,.4,.10,TAIL_INC,lambda X,Z:(HT_X+SPARF*HT_C+X,y,BZ_+Z))
hx=HT_X+.70*HT_C
trod=cyl((HT_X+SPARF*HT_C,-FY+16,BZ_),(0,1,0),4.05,2*FY-32)
def htail(y0,y1):
    s=cq.Solid.makeLoft([hsec(y0),hsec(y1)],True).cut(trod); 
    return s.cut(box(hx,hx+1.5,y0-1,y1+1,-20,120))
HT={'htail_1':htail(0,184),'htail_2':htail(184,FY-21)}
def fsec(ch,x25,z,t=.10): return foil(ch,0,.4,t,0,lambda X,Z:(x25+X,FY+Z,z))
fx=HT_X-20+.3*230
fin_u=cq.Solid.makeLoft([fsec(230,fx,BZ_+20.5),fsec(150,fx+50,BZ_+FN_H)],True); fin_l=cq.Solid.makeLoft([fsec(230,fx,BZ_-20.5),fsec(165,fx+34,BZ_-FN_L)],True)
fin_u=fin_u.cut(box(HT_X-20+.70*230,HT_X-18.5+.70*230,FY-30,FY+30,BZ_+30,400))
tsock=box(HT_X-22,TB1+4,FY-19.5,FY+19.5,BZ_-20,BZ_+20).cut(cyl((TB0,FY,BZ_),(1,0,0),15.12,TB1-TB0+.2)).cut(trod)
frod=[cyl((fx+6,FY,BZ_+15.2),(0,0,1),3.1,90),cyl((fx+6,FY,BZ_-75),(0,0,1),3.1,59.8)]
fin_u=fin_u.cut(frod[0]); fin_l=fin_l.cut(frod[1]); tsock=tsock.cut(*frod)
# four legs below the lift motors
def leg(x):
    r=cyl((x,FY,GROUND+6),(0,0,1),6,BZ_-34.5-GROUND-6); f_=cq.Solid.makeCone(17,10,26,V(x,FY,GROUND),V(0,0,1)).cut(cyl((x,FY,GROUND+5.9),(0,0,1),6.1,60)); return r,f_
LGX=(XF+62,XR-62)
lsock=[box(x-26,x+26,FY-20,FY+20,BZ_-21,BZ_+18).fuse(cyl((x,FY,BZ_-62),(0,0,1),11,42)).cut(bh).cut(cyl((x,FY,BZ_-63),(0,0,1),6.1,28.6)) for x in LGX]
legs=[leg(x) for x in LGX]
ant=[cyl((760,s*30,-20),(0,s*.6,-1),3.5,110).cut(F_out) for s in(-1,1)]+[cyl((790,s*24,20),(0,s*1,.5),3.2,95).cut(F_out) for s in(-1,1)]
for s in(-1,1): 
    k='fuselage_4_tail'; FP[k]=FP[k].cut(cyl((760,s*30,-20),(0,s*.6,-1),3.7,110),cyl((790,s*24,20),(0,s*1,.5),3.4,95))
# lower deck: Pi 5 (58 x 49 mm M2.5) and Jetson side by side in the scoop airflow; upper shelf for modem, regulators, spare bay
PX,PY=116.5,-76.5
pi_tray=box(102,257,-84,84,DZ-3,DZ)
for a,b in((-70,-34),(2,60)): pi_tray=pi_tray.cut(box(126,164,a,b,-100,-50),box(172,206,a,b,-100,-50))
sp=[(PX+i*58,PY+j*49) for i in(0,1) for j in(0,1)]
po=[(107.2,-72),(107.2,72),(251,-72),(251,72)]
for x,y in sp: pi_tray=pi_tray.fuse(cyl((x,y,DZ-.3),(0,0,1),3.2,6.3)).cut(cyl((x,y,-90),(0,0,1),1.05,20))
for y in(-10,73):
    for x in(116,146,186): pi_tray=pi_tray.cut(box(x,x+24,y-1.7,y+1.7,-90,-70))
for x,y in po: pi_tray=pi_tray.cut(cyl((x,y,-90),(0,0,1),1.7,20))
jet_shelf=box(102.5,257,-80,80,-22.5,-20)
for x0,x1 in((116,154),(166,204),(214,246)): jet_shelf=jet_shelf.cut(box(x0,x1,-62,-34,-30,-10),box(x0,x1,-24,24,-30,-10),box(x0,x1,34,62,-30,-10))
for x,y in po: jet_shelf=jet_shelf.fuse(cyl((x,y,DZ+.1),(0,0,1),4.2,60.6)).cut(cyl((x,y,DZ),(0,0,1),1.3,14))
for y in(-70,-29,29,70):
    for x in(116,146,176,206): jet_shelf=jet_shelf.cut(box(x,x+22,y-1.7,y+1.7,-30,-10))
# airspeed probe, on the outer wing, clear of the propellers
PTY=1530.; pz=wz(PTY); pitot=cyl((SPAR_X-SPARF*wing_ch(PTY)-85,PTY,pz-2),(1,0,0),3,115)
W['wing_8']=W['wing_8'].cut(cyl((SPAR_X-SPARF*wing_ch(PTY)-85,PTY,pz-2),(1,0,0),3.1,120))
spar=cyl((SPAR_X,-YB+3,WING_Z),(0,1,0),10,2*YB-6).cut(cyl((SPAR_X,-YB+2,WING_Z),(0,1,0),8.,2*YB-4))
BZ=-96.8
def pack(x,y): return cq.Workplane('XY').box(145,65.4,65.2).edges('|X').fillet(8).translate((BX+x,y,BZ+32.6)).val()
INT={'battery 1 front left':pack(-73,-33.5),'battery 2 front right':pack(-73,33.5),'battery 3 rear left':pack(73,-33.5),'battery 4 rear right':pack(73,33.5),
 'Raspberry Pi 5 + cooler + NVMe/AI board':box(113,198,-80,-24,-77,-30),
 'Jetson Orin Nano class computer':box(113,216,-14,76.5,-82,-46),
 'fan 1':box(237.5,257.5,-66,-26,-75,-35),'fan 2':box(237.5,257.5,26,66,-75,-35),
 'cellular modem':box(106,162,-76,-16,-19.5,-1.5),'5 V + 12 V regulators':box(106,162,-8,48,-19.5,1.5),
 'spare compute bay':box(168,256,-74,74,-19.5,34),
 'flight controller':box(470,524,-22,22,-22,-3),'900 MHz radio':box(530,588,-34,-2,-22,-10),'ADS-B + Remote ID':box(530,585,4,30,-22,-10),
 'solar charge controller':box(650,678,-45,45,-22,33),'Wi-Fi adapter':box(706,720,-28,28,-20,20)}
