import pickle, trimesh, numpy as np, itertools, json
from params import *
D=pickle.load(open('mesh.pkl','rb')); C=D['common'];T=D['tilt'];I=D['internal']
bad=[k for g in(C,T,I,D['extra']) for k,m in g.items() if not m.is_watertight]; print('not watertight:',bad)
import manifold3d as mf
def M(m):
  try: return mf.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
  except Exception:
    q=m.copy(); trimesh.repair.fill_holes(q); print('repair',q.is_watertight,q.bounds.round().tolist()); return mf.Manifold(mf.Mesh(np.asarray(q.vertices,np.float32),np.asarray(q.faces,np.uint32))) if q.is_watertight else mf.Manifold()
#.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
CM={k:M(m) for k,m in C.items()}; TM={k:M(m) for k,m in T.items()}; IM={k:M(m) for k,m in I.items()}
EM={k:M(m) for k,m in D['extra'].items()}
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
for b in CM: ov('cam520',b,EM['cam520'],CM[b])
print('swept prop clearance to nearest static part (mm)')
fixed=trimesh.util.concatenate([m for k,m in C.items() if 'prop' not in k and 'motor' not in k and 'mount' not in k])
def disc(c,n,r=PROP_D/2):
    n=np.array(n)/np.linalg.norm(n);u=np.cross(n,[0,1,0]);u/=np.linalg.norm(u);v=np.cross(n,u)
    return np.array([c+rr*(np.cos(a)*u+np.sin(a)*v) for rr in np.linspace(22,r,22) for a in np.linspace(0,2*np.pi,90)])
from scipy.spatial import cKDTree
def cl(name,P,mesh):
    s=mesh.sample(400000,seed=1); d,i=cKDTree(s).query(P); j=d.argmin(); inside=0; print(f'  {name}: {d.min():.1f} at {np.round(s[i[j]])}')
for nm,x in(('front lift',XF),('rear lift',XR)): 
    no=trimesh.util.concatenate([m for k,m in C.items() if not k.startswith(('prop','motor','mount'))]); cl(nm,disc(np.array([x,FY,BZ_+84.]),[0,0,1.]),no)
no=trimesh.util.concatenate([m for k,m in C.items() if not k.startswith(('pusher','fuselage_4','fuselage_3'))]); cl('pusher vs all but hull',disc(np.array([PUSH_X,0,PUSH_Z]),[1.,0,.0001],PUSH_D/2),no)
print('camera bottom above ground',D['extra']['cam520'].bounds[0,2]-GROUND,'gap between lift discs',XR-XF-PROP_D,'inner disc edge to hull',FY-PROP_D/2-98)
f=np.vstack([m.vertices for m in C.values()]); print('extent',np.round(f.min(0)),np.round(f.max(0)))
L=disc(np.array([XR,FY,BZ_+84.]),[0,0,1.]); q=np.array([PUSH_X,0,PUSH_Z]); Pd=disc(q,[1.,0,.0001],PUSH_D/2)
print('  pusher disc to rear lift disc (full swept): %.1f'%cKDTree(L).query(Pd)[0].min())
