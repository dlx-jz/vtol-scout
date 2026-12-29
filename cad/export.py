import pickle, trimesh, numpy as np, manifold3d as mf, os, zipfile, json, sys
from params import *
D=pickle.load(open('mesh.pkl','rb')); C=D['common'];T=D['tilt']
def M(m): return mf.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
def TT(x):
    q=x.to_mesh(); m=trimesh.Trimesh(np.asarray(q.vert_properties)[:,:3],q.tri_verts,process=False); return m
os.makedirs('out/parts',exist_ok=True)
for lab,t in(('hover',0),('cruise',90)):
    u0=mf.Manifold.batch_boolean([M(m) for m in C.values()]+[M(m) for (a,k),m in T.items() if a==t],mf.OpType.Add).as_original()
    f=f'out/vtol-scout-rev-D-{lab}.stl'
    for tol in(.005,.01,.02,.03,.04,.05):
        m=TT(u0.simplify(tol)); m.export(f)
        if trimesh.load(f).is_watertight: print('simplify tolerance mm',tol); break
    r=trimesh.load(f); print(lab,'watertight on reload',r.is_watertight,'winding',r.is_winding_consistent,'faces',len(r.faces),'bodies',r.body_count,'extents mm',np.round(r.extents,1))
Ry=trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0])
keep=['fuselage_1_nose','fuselage_2_bay','fuselage_3_wing','fuselage_4_tail','hatch','pi_tray','wing_centre']+[f'wing_{i}' for i in range(1,7)]+['nacelle_front','nacelle_aft','speed_pod','boom_fairing_1','boom_fairing_2','boom_fairing_3','rear_mount','tail_block','gimbal_mount','leg_sleeve_front','leg_sleeve_rear','foot_front','foot_rear','tail_panel']
P={k:C[k] for k in keep}; P.update({k+'_L':C[k+'_L'] for k in keep if k+'_L' in C and k not in('foot_front','leg_sleeve_front')}); P['tilt_head']=T[(0,'tilt_head')]
rows=[]
def out(k,m):
    m=m.copy(); m.apply_translation(-m.bounds[0]); f=f'out/parts/{k}.stl'
    for tol in(0,.01,.02,.03,.05):
        q=TT(M(m).as_original().simplify(tol)) if tol else m
        q.export(f); r=trimesh.load(f)
        if r.is_watertight: break
    rows.append((k,r.is_watertight,np.round(r.extents).tolist()))
for k,m in P.items():
    if k.startswith('tail_panel'):
        s=-1 if k.endswith('_L') else 1
        m=m.copy(); m.apply_translation([0,0,-BOOM_Z]); m.apply_transform(trimesh.transformations.rotation_matrix(-s*np.radians(T_DIH),[1,0,0]))
        a=M(m)
        for n,(lo,hi) in dict(inner=(0,195),outer=(195,480)).items():
            y=(lo,hi) if s>0 else (-hi,-lo)
            q=a^mf.Manifold.cube([700,hi-lo,200]).translate([1200,y[0],-100]); q=TT(q); q.apply_transform(Ry); out(f'{k}_{n}',q)
    else:
        m=TT(M(m))
        if k.startswith('wing'): m.apply_transform(Ry)
        out(k,m)
import itertools
def fits(e,B=250):
    for w,d,h in itertools.permutations(e):
        if h<=B and any(w*np.cos(a)+d*np.sin(a)<=B and w*np.sin(a)+d*np.cos(a)<=B for a in np.linspace(0,np.pi/2,91)): return True
    return False
for r in rows: print(r,'' if max(r[2])<=250 else ('diagonal fit' if fits(r[2]) else 'TOO BIG'))
print(len(rows),'parts, all watertight:',all(r[1] for r in rows))
