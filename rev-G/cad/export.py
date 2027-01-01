# usage: python export.py whole | parts   (run build.py first)
# PRINTER=x2d python export.py parts   -> parts for a 256 x 256 x 260 mm bed; anything that fits whole is not cut
import pickle,trimesh,numpy as np,manifold3d as mf,os,zipfile,sys,shutil,glob
from params import *; from fit import fit
X2D=os.environ.get('PRINTER','').lower()=='x2d'; BED=245 if X2D else 212; OD='out/parts-x2d' if X2D else 'out/parts-adventurer-5m'
D=pickle.load(open('mesh.pkl','rb')); C,T,X=D['common'],D['tilt'],D['extra']
M=lambda m:mf.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
def TT(x): q=x.to_mesh(); return trimesh.Trimesh(np.asarray(q.vert_properties)[:,:3],q.tri_verts,process=False)
def write(f,man):
    for tol in(0,.005,.01,.02,.03,.05):
        m=TT(man.as_original().simplify(tol) if tol else man); m.export(f); r=trimesh.load(f)
        if r.is_watertight and r.is_winding_consistent: return r
    print('LEAK',f); return r
def whole():
    u=mf.Manifold.batch_boolean([M(m) for m in C.values()],mf.OpType.Add); r=write('out/vtol-scout-rev-G.stl',u); print('whole watertight',r.is_watertight,np.round(r.extents,1).tolist())
def parts():
    O=OD; shutil.rmtree(O,ignore_errors=True); os.makedirs(O); rows=[]
    def out(k,man):
        m=TT(man); man=man.translate((-m.bounds[0]).tolist()); f=f'{O}/{k}.stl'; r=write(f,man); b=fit(r,BED); rows.append((k,r.is_watertight,np.round(r.extents).astype(int).tolist(),b and round(b[0]),len([1 for q in r.split(only_watertight=False) if q.volume>300])))
    def cut(k,m,ax,at,names,pins=()):
        if X2D and (fit(m,BED) or [999])[0]<=BED: return out(k,M(m))           # fits uncut: no glue line, no dowels
        a=M(m); n=[0,0,0]; n[ax]=1
        for p in pins: a=a-p
        p,q=a.split_by_plane(n,at); assert abs(p.volume()+q.volume()-a.volume())<50
        out(f'{k}_{names[0]}',p); out(f'{k}_{names[1]}',q)
    single=['fuselage_1_bay','fuselage_2_wing','fuselage_3_rear','fuselage_4_tail','nose_front','nose_rear','cam_plate','cam_ring','pi_tray','upper_shelf','fan_wall','spar_joiner','mount_front','mount_rear','leg_socket_front','leg_socket_rear','foot_front']
    pair=['air_scoop','wing_8','htail_1','htail_2','fin_lower','boom_saddle','tail_socket']
    for k in single: out(k,M(C[k]))
    for k in pair:
        if k in('boom_saddle','tail_socket'):
            for s in('','_L'):
                m=C[k+s]; x=(m.bounds[0,0]+m.bounds[1,0])/2 if k=='boom_saddle' else None
                if x: cut(k+s,m,0,float(x),('rear','front'))
                else: out(k+s,M(m))
        else: out(k,M(C[k])); out(k+'_L',M(C[k+'_L']))
    for s in('','_L'):
        m=C['fin_upper'+s]; zz=float(m.bounds[0,2]+115); pins=[]
        for f in(.25,.55):
            q=(M(m)^mf.Manifold.cube([400,60,1]).translate([float(m.bounds[0,0])-5,float(m.bounds[0,1])-5,zz-.5])).bounding_box(); x=q[0]+f*(q[3]-q[0])
            c=(M(m)^mf.Manifold.cube([1,60,1]).translate([x-.5,float(m.bounds[0,1])-5,zz-.5])).bounding_box(); pins.append(mf.Manifold.cylinder(24,2.1,2.1,32).translate([x,(c[1]+c[4])/2,zz-12]))
        cut('fin_upper'+s,m,2,zz,('upper','lower'),pins)
    cut('hatch',C['hatch'],0,258.,('rear','front'))
    # chordwise halves with 4 mm dowel holes across the glue line
    for k in ['wing_centre']+[f'wing_{i}{s}' for i in range(1,8) for s in('','_L')]:
        m=C[k]; at=625. if '_7' not in k else 622.; y0,y1=m.bounds[0,1],m.bounds[1,1]; pins=[]
        for f in(.2,.8):
            y=y0+f*(y1-y0); b=(M(m)^mf.Manifold.cube([1,1,400]).translate([at-.5,y-.5,-100])).bounding_box(); z=(b[2]+b[5])/2; pins.append(mf.Manifold.cylinder(24,2.1,2.1,32).rotate([0,90,0]).translate([at-12,float(y),float(z)]))
        cut(k,m,0,at,('rear','front'),pins)
    for s in('','_L'):
        m=C['winglet'+s]; cut('winglet'+s,m,2,float(m.bounds[0,2]+95),('upper','lower'))
    for r in sorted(rows): print(*r,'' if r[1] and r[3] and r[3]<=BED else '<<< PROBLEM')
    print(len(rows),'files, problems:',[r[0] for r in rows if not(r[1] and r[3] and r[3]<=BED)])
def gauge():
    import cadquery as cq
    cq.exporters.export(cq.Workplane('XY').circle(52).circle(46).extrude(4),OD+'/gauge_camera_ball.stl')
if sys.argv[1]=='parts': parts(); gauge()
else: whole()
