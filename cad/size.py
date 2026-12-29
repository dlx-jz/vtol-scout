from params import *; import numpy as np, json, os
rho=1.225; ETA=.50
def perf(mt,S,AR,Wh,V,cd0,av,pd=PROP_D):
    W=mt/1000*9.81; A=np.pi*(pd/2000)**2; Ph=W**1.5/(2*rho*3*A)**.5/.5
    CL=W/(.5*rho*V*V*S); D=(cd0+CL**2/(np.pi*AR*.75))/CL*W; P=D*V/ETA+av
    return Ph,CL,D,P,(Wh*.8-Ph*3/60)/P*60
base=sum(a for a,_ in MASS.values()); mt=base+BATT
bx=(CG*mt-sum(a*b for a,b in MASS.values()))/BATT
S=(CR+CT)/2*SPAN/1e6; AR=(SPAN/1000)**2/S; mac=2/3*CR*(1+CT/CR+(CT/CR)**2)/(1+CT/CR); W=mt*.00981
print('battery/span sweep, expected min (cruise at 1.25 x stall)')
for sp in(1.8,2.1,2.4,2.7,3.0):
    r=[]
    for p in(2,3,4,5,6,8):
        m=base-1050+1050*(sp/2.4)**1.7+435*p*(1); s=sp*.24; vs=(2*m*.00981/(rho*s*1.2))**.5
        r.append((round(perf(m,s,sp/.24,108*p,1.25*vs,.045,38)[4]),round(m/1000,1),round(1.25*vs,1)))
    print(sp,'m',{f'{p}P':x for p,x in zip((2,3,4,5,6,8),r)})
out=dict(mass_kg=mt/1000,batt_x=bx,S=S,AR=AR,mac=mac,wing_loading=mt/1000/S,stall=(2*W/(rho*S*1.2))**.5)
Vc=float(os.environ.get('VC','17'))
for l,c,av in(('good',.036,28),('expected',.045,38),('poor',.060,50)):
    Ph,CL,D,P,t=perf(mt,S,AR,648,Vc,c,av); q=dict(hover_W=Ph,CL=CL,LD=W/D,P=P,min=t,km=t*60*Vc/1000)
    v=np.linspace(14,60,4601); d=.5*rho*v*v*S*c+W*W/(.5*rho*v*v*S*np.pi*AR*.75)
    q.update(vmax2=float(v[d*v<=700*ETA].max()),vmax4=float(v[d*v<=1400*ETA].max())); out[l]={k:round(float(x),2) for k,x in q.items()}
out['lift_motor_kgf_for_TW2']=2*mt/3000
json.dump(out,open('size.json','w'),default=float); print(json.dumps(out,indent=1,default=float))
import aerosandbox as asb
s=.001; wx=lambda c:(SPAR_X-SPARF*c)*s
w=asb.Wing(symmetric=True,xsecs=[asb.WingXSec([wx(c),y,WING_Z*s],c*s,INC,asb.Airfoil('naca4412')) for c,y in((CR,0),(CT,SPAN/2*s))])
c,n=np.cos(np.radians(T_DIH)),np.sin(np.radians(T_DIH))
for TI in(TAIL_INC,TAIL_INC+1):
    t=asb.Wing(symmetric=True,xsecs=[asb.WingXSec([T_X*s,0,BOOM_Z*s],T_CR*s,TI,asb.Airfoil('naca0010')),asb.WingXSec([(T_X+55)*s,T_L*c*s,(BOOM_Z+T_L*n)*s],T_CT*s,TI,asb.Airfoil('naca0010'))])
    ap=asb.Airplane(xyz_ref=[CG*s,0,WING_Z*s],wings=[w,t],s_ref=S,c_ref=mac*s,b_ref=SPAN*s)
    r=lambda a,b=0:asb.VortexLatticeMethod(ap,asb.OperatingPoint(velocity=Vc,alpha=a,beta=b),spanwise_resolution=8,chordwise_resolution=6).run()
    a,b,d,e=r(0),r(4),r(1,3),r(1); cla=(b['CL']-a['CL'])/4; al=(out['expected']['CL']-a['CL'])/cla
    print('tail inc',TI,'static margin %',100*(a['Cm']-b['Cm'])/(b['CL']-a['CL']),'fuselage alpha at cruise',al,'Cm',a['Cm']+(b['Cm']-a['Cm'])/4*al,'Cn_beta',(d['Cn']-e['Cn'])/3)
