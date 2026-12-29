import trimesh,numpy as np,manifold3d as mf,os,shutil,glob
from fit import fit
def M(m): return mf.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
D='out/parts-adventurer-5m'; shutil.rmtree(D,ignore_errors=True); os.makedirs(D)
def save(n,q):
    for tol in(0,.01,.02,.04):
        r=q.as_original().simplify(tol) if tol else q; k=r.to_mesh(); m=trimesh.Trimesh(np.asarray(k.vert_properties)[:,:3],k.tri_verts,process=False); m.apply_translation(-m.bounds[0]); m.export(f'{D}/{n}.stl')
        if trimesh.load(f'{D}/{n}.stl').is_watertight: return
for f in sorted(glob.glob('out/parts/*.stl')):
    n=os.path.basename(f)[:-4]; m=trimesh.load(f)
    if n in('hatch','wing_1','wing_1_L','wing_centre'):
        a=M(m); v0=a.volume(); ax,at=dict(hatch=(0,133.),wing_centre=(0,190.)).get(n,(2,116.)); nrm=[0,0,0]; nrm[ax]=1
        if n=='wing_centre':
            for z in(25.,129.):
                s=m.section(plane_origin=[at,0,0],plane_normal=[1,0,0]).vertices; s=s[abs(s[:,2]-z)<30] if (abs(s[:,2]-z)<30).any() else s
                y=(s[:,1].min()+s[:,1].max())/2; a=a-mf.Manifold.cylinder(24,2.1,2.1,32).rotate([0,90,0]).translate([at-12,float(y),z])
        p,q=a.split_by_plane(nrm,at); print(n,'volume kept %',round(100*(p.volume()+q.volume())/v0,2)); 
        nm=dict(hatch=('rear','front'),wing_centre=('rear','front')).get(n,('b','a')); save(n+'_'+nm[0],p); save(n+'_'+nm[1],q)
    else: shutil.copy(f,D)
bad=[]; fs=sorted(glob.glob(D+'/*.stl'))
for f in fs:
    m=trimesh.load(f); b=fit(m)
    if not m.is_watertight or not b or b[0]>212: bad.append((os.path.basename(f),m.is_watertight,b))
    if any(k in f for k in('hatch','wing_1','centre')): print(os.path.basename(f),np.round(m.extents),b and round(b[0]),m.body_count)
print(len(fs),'files; problems:',bad)
