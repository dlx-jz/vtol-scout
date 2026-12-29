from cad import *
import trimesh, pickle, os, sys
def msh(s,t=.12,a=.25):
    v,f=s.tessellate(t,a); m=trimesh.Trimesh([p.toTuple() for p in v],f,process=True); m.merge_vertices(); return m
mir=lambda s:s.mirror('XZ')
common={}
def add(k,s,both=False):
    common[k]=s
    if both: common[k+'_L']=mir(s)
for k,s in FP.items(): add(k,s)
add('hatch',hatch); add('wing_centre',W['wing_centre'])
for i in range(1,7): add(f'wing_{i}',W[f'wing_{i}'],True)
add('nacelle_front',nac_fwd,True); add('nacelle_aft',nac_aft,True); add('speed_pod',pod,True); add('speed_motor',sm,True); add('speed_prop',sp_prop,True)
for k,s in bf.items(): add(k,s)
add('boom',boom); add('rear_mount',rmount); add('rear_motor',rm); add('rear_prop',rp); add('tail_panel',tail,True); add('tail_block',tblock); add('gimbal_mount',gim_mount); add('gimbal',gimbal)
add('leg_front',lf,True); add('leg_sleeve_front',sf,True); add('foot_front',ff,True); add('leg_rear',lr); add('leg_sleeve_rear',sr); add('foot_rear',fr_); add('gps',gps); [add(f'antenna_{i}',q) for i,q in enumerate(ant)]; add('pi_tray',pi_tray); add('pitot',pitot); add('spar',spar)
tilt={}
for t in(0,45,90,-15):
    for n,s in zip(('tilt_head','front_motor','front_prop'),front(t)): tilt[(t,n)]=s; tilt[(t,n+'_L')]=mir(s)
pickle.dump(dict(common={k:msh(s) for k,s in common.items()},tilt={k:msh(s) for k,s in tilt.items()},internal={k:msh(s) for k,s in INT.items()},vol={k:s.Volume()/1000 for k,s in common.items()}),open('mesh.pkl','wb'))
A=cq.Assembly(name='vtol_scout__hover')
for k,s in common.items(): A.add(cq.Workplane(obj=s),name=k)
for (t,k),s in tilt.items():
    if t==0: A.add(cq.Workplane(obj=s),name=k)
os.makedirs('out',exist_ok=True); A.export('out/vtol-scout-rev-D-hover.step')
