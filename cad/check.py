import pickle, trimesh, numpy as np, itertools, json
from params import *
D=pickle.load(open('mesh.pkl','rb')); C=D['common'];T=D['tilt'];I=D['internal']
bad=[k for g in(C,T,I) for k,m in g.items() if not m.is_watertight]; print('not watertight:',bad)
import manifold3d as mf
M=lambda m: mf.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
CM={k:M(m) for k,m in C.items()}; TM={k:M(m) for k,m in T.items()}; IM={k:M(m) for k,m in I.items()}
print('manifold errors',[k for g in(CM,TM,IM) for k,m in g.items() if m.status()!=mf.Error.NoError])
def ov(a,b,A,B):
    v=(A^B).volume()
    if v>5: print(f'  OVERLAP {a} / {b}: {v:.0f} mm3')
print('hover part-to-part');S={**CM,**{k:m for (t,k),m in TM.items() if t==0}}
for a,b in itertools.combinations(S,2): ov(a,b,S[a],S[b])
print('internal fit')
for a in IM:
    for b in CM: ov(a,b,IM[a],CM[b])
for a,b in itertools.combinations(IM,2): ov(a,b,IM[a],IM[b])
print('swept prop clearance to nearest static part (mm)')
fixed=trimesh.util.concatenate([m for k,m in C.items() if 'prop' not in k and 'motor' not in k and 'mount' not in k])
def disc(c,n,r=PROP_D/2):
    n=np.array(n)/np.linalg.norm(n);u=np.cross(n,[0,1,0]);u/=np.linalg.norm(u);v=np.cross(n,u)
    return np.array([c+rr*(np.cos(a)*u+np.sin(a)*v) for rr in np.linspace(22,r,22) for a in np.linspace(0,2*np.pi,90)])
from scipy.spatial import cKDTree
def cl(name,P,mesh):
    s=mesh.sample(400000,seed=1); d,i=cKDTree(s).query(P); j=d.argmin(); inside=0; print(f'  {name}: {d.min():.1f} at {np.round(s[i[j]])}')
for t in(-15,0,45,90):
    a=np.radians(t); n=np.array([-np.sin(a),0,np.cos(a)]); cl(f'front tilt {t}',disc(np.array([PIV_X,FY,WING_Z])+STAND*n,n),fixed)
no=trimesh.util.concatenate([m for k,m in C.items() if not k.startswith(('rear',))])
cl('speed motor',disc(np.array([SPX,SY,WING_Z]),[1,0,0.001],SP_D/2),trimesh.util.concatenate([m for k,m in C.items() if 'prop' not in k and 'motor' not in k]))
for t in(-15,0,45,90):
    a=np.radians(t); n=np.array([-np.sin(a),0,np.cos(a)]); d,_=cKDTree(disc(np.array([PIV_X,FY,WING_Z])+STAND*n,n)).query(disc(np.array([SPX,SY,WING_Z]),[1,0,0.001],SP_D/2)); print('  tilt disc to speed disc at',t,round(d.min(),1))
print('  speed prop ground gap',WING_Z-SP_D/2-GROUND)
cl('rear',disc(np.array([REAR_X,0,BOOM_Z+78.]),[0,0,1.]),no)
print('tilt head/motor collisions with nacelle')
for (t,k),m in TM.items():
    if not k.endswith('_L'):
        for b in('nacelle_front','nacelle_aft','wing_2','wing_1','wing_3','leg_front'):
            v=(m^CM[b]).volume()
            if v>5: print('  ',t,k,b,round(v))
f=np.vstack([m.vertices for m in C.values()]); print('extent',np.round(f.min(0)),np.round(f.max(0)))
print('volumes',{k:round(v) for k,v in D['vol'].items()})
print('gimbal bottom z',C['gimbal'].bounds[0,2],'ground',GROUND)

print('parts over 250 mm bed:',{k:np.round(m.extents) for k,m in {**C,**{q[1]:w for q,w in T.items()}}.items() if max(m.extents)>250})
