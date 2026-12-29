from params import *; import numpy as np, json
ETA=.50; g=9.81
base=sum(a for a,_ in MASS.values()); mt=base+BATT; W=mt/1000*g
bx=(CG*mt-sum(a*b for a,b in MASS.values()))/BATT
S=2*(YB*CR+(SPAN/2-YB)*(CR+CT)/2)/1e6; AR=(SPAN/1000)**2/S
y=np.linspace(0,SPAN/2,4000); c=np.where(y<YB,CR,CR+(CT-CR)*(y-YB)/(SPAN/2-YB)); mac=float((c**2).mean()/c.mean())
def rho(h): return 1.225*(1-2.25577e-5*h)**4.2559
def hover(r): return W**1.5/(2*r*4*np.pi*(PROP_D/2000)**2)**.5/.5
def cruise(V,cd0,r=1.225):
    CL=W/(.5*r*V*V*S); D=.5*r*V*V*S*(cd0+CL**2/(np.pi*AR*.78)); return CL,D
vs=(2*W/(1.225*S*1.2))**.5
out=dict(mass_kg=mt/1000,base=base,batt_x=bx,S=S,AR=AR,mac=mac,wing_loading=mt/1000/S,stall=vs,hover_W=hover(1.225),lift_motor_kgf_TW2=2*mt/4000)
Vc=round(1.25*vs,1); out['cruise']=Vc; EL=N_HORIZ*P_CELL; out['solar_STC_W']=EL
sol=dict(none=0,overcast=EL*.10,NY_winter_noon=EL*.45*.80*.93,NY_summer_noon=EL*.95*.82*.93)
out['solar_W']=sol; out['cases']={}
for l,cd,av in(('good',.037,45),('expected',.047,62),('poor',.063,80)):
    CL,D=cruise(Vc,cd); P=D*Vc/ETA+av; E=WH*.8-hover(1.225)*3/60
    out['cases'][l]=dict(CL=CL,LD=W/D,prop_W=D*Vc/ETA,total_W=P,minutes={k:E/max(P-s,1)*60 for k,s in sol.items()})
out['altitude']={}
for h in(0,500,1000,2000,3000,4000):
    r=rho(h); V=Vc*(1.225/r)**.5; CL,D=cruise(V,.047,r); out['altitude'][h]=dict(hover_W=round(hover(r)),cruise_tas=round(V,1),cruise_total_W=round(D*V/ETA+62),climb_ms_at_900W=round((900*ETA-D*V)/W,1))
n=3; M=n*W/2*.424*SPAN/2000; I=np.pi/64*(20**4-16**4); out['spar_3g_moment_Nm']=M; out['spar_3g_stress_MPa']=M*1000*10/I
json.dump(out,open('size.json','w'),default=float)
import sys
print('PACKS',NPACK,'mass %.1f bx %.0f stall %.1f cruise %.1f hover %.0f motor %.1f spar %.0f'%(mt/1000,bx,vs,Vc,hover(1.225),2*mt/4000,out['spar_3g_stress_MPa']),{k:{a:round(b) for a,b in v['minutes'].items()} for k,v in out['cases'].items()},'W',round(out['cases']['expected']['total_W']),'solar',{k:round(v) for k,v in sol.items()},'climb',{h:v['climb_ms_at_900W'] for h,v in out['altitude'].items()})
if len(sys.argv)>1: sys.exit()
import aerosandbox as asb
s=.001; t5=np.tan(np.radians(DIH)); X=lambda x,y,z,c,t,a:asb.WingXSec([x*s,y*s,z*s],c*s,twist_deg=t,airfoil=asb.Airfoil(a)); zt=WING_Z+t5*(SPAN/2-YB)
def plane(wl,dih=1,ti=TAIL_INC):
    zt=WING_Z+dih*t5*(SPAN/2-YB)
    xs=[X(SPAR_X-SPARF*CR,0,WING_Z,CR,INC,'naca4412'),X(SPAR_X-SPARF*CR,YB,WING_Z,CR,INC,'naca4412'),X(SPAR_X-SPARF*CT,SPAN/2,zt,CT,INC,'naca4412')]
    if wl:
        c,n=np.cos(np.radians(WL_CANT)),np.sin(np.radians(WL_CANT)); xs.append(X(SPAR_X-SPARF*WL_CT+WL_SW,SPAN/2+20+WL_H*c,zt+15+WL_H*n,WL_CT,0,'naca2410'))
    y=FY; lx=HT_X
    return asb.Airplane(xyz_ref=[CG*s,0,40*s],wings=[asb.Wing(symmetric=True,xsecs=xs),asb.Wing(symmetric=True,xsecs=[X(lx,0,BZ_,HT_C,ti,'naca0010'),X(lx,y,BZ_,HT_C,ti,'naca0010')]),
      asb.Wing(symmetric=True,xsecs=[X(lx-20,y,BZ_,230,0,'naca0010'),X(lx+60,y+.5,BZ_+FN_H,150,0,'naca0010')]),asb.Wing(symmetric=True,xsecs=[X(lx-20,y,BZ_,230,0,'naca0010'),X(lx+40,y+.5,BZ_-FN_L,160,0,'naca0010')])],s_ref=S,c_ref=mac*s,b_ref=SPAN*s)
for nm,a in(('rev G',(1,1)),('no winglets',(0,1)),('flat, no winglets',(0,0))):
    ap=plane(*a); r=lambda al,b=0:asb.VortexLatticeMethod(ap,asb.OperatingPoint(velocity=Vc,alpha_deg=al,beta_deg=b),spanwise_resolution=8,chordwise_resolution=6).run()
    p,q,d,e=r(0),r(4),r(1,3),r(1); cla=(q['CL']-p['CL'])/4; al=(out['cases']['expected']['CL']-p['CL'])/cla
    z=r(al); print(nm,'static margin pct %.1f'%(100*(p['Cm']-q['Cm'])/(q['CL']-p['CL'])),'alpha %.2f'%al,'Cm %.4f'%z['Cm'],'CDi %.4f e %.2f'%(z['CD'],z['CL']**2/(np.pi*AR*z['CD'])),'Cn_beta/deg %.5f Cl_beta/deg %.5f'%((d['Cn']-e['Cn'])/3,(d['Cl']-e['Cl'])/3))
