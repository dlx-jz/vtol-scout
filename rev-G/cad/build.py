from cad import *
import trimesh, pickle, os, sys
def _m(s,t,a):
    v,f=s.tessellate(t,a); m=trimesh.Trimesh([p.toTuple() for p in v],f,process=True); m.merge_vertices(); return m
def msh(s):
    for t,a in((.12,.25),(.08,.25),(.05,.2),(.1,.2),(.15,.3),(.03,.15),(.1,.15),(.07,.2),(.2,.3),(.04,.3),(.06,.12)):
        m=_m(s.copy(),t,a)
        if m.is_watertight: return m
    print('LEAK',flush=True); return m
mir=lambda s:s.mirror('XZ')
common={}; extra={}
def add(k,s,both=False):
    common[k]=s
    if both: common[k+'_L']=mir(s)
for k,s in FP.items(): add(k,s)
add('nose_front',nose_f); add('nose_rear',nose_r); add('cam_plate',cam_plate); add('cam_ring',cam_ring); [add(f'isolator_{i}',q) for i,q in enumerate(iso)]
add('hatch',hatch); add('wing_centre',W['wing_centre'])
for i in range(1,9): add(f'wing_{i}',W[f'wing_{i}'],True)
add('winglet',winglet,True); add('spar_joiner',joiner,True); add('spar_outer',ospar,True)
add('boom',boom,True); add('boom_saddle',sad,True)
for n,m,(mo,pr),so,(lg,ft) in zip(('front','rear'),mounts,lift,lsock,legs):
    add(f'mount_{n}',m,True); add(f'motor_{n}',mo,True); add(f'prop_{n}',pr,True); add(f'leg_socket_{n}',so,True); add(f'leg_{n}',lg,True); add(f'foot_{n}',ft,True)
add('pusher_motor',pusher[0]); add('pusher_prop',pusher[1])
for k,s in HT.items(): add(k,s,True)
add('fin_upper',fin_u,True); add('fin_lower',fin_l,True); add('tail_socket',tsock,True)
add('gps',gps,True); [add(f'antenna_{i}',q) for i,q in enumerate(ant)]; add('pi_tray',pi_tray); add('upper_shelf',jet_shelf); add('fan_wall',fan_wall); add('air_scoop',scoop,True); add('pitot',pitot); add('spar',spar)
add('solar_film_centre',fl_in); add('solar_film_outer',fl_out,True); add('solar_film_roof',roof_film); add('solar_film_winglet',wl_film,True); add('solar_cell_winglet',wl_cell,True)
for i,s in enumerate(CELLS_C): add(f'solar_cell_c{i}',s)
for i,s in enumerate(CELLS_O): add(f'solar_cell_o{i}',s,True)
for i,s in enumerate(roof_cells): add(f'solar_cell_r{i}',s)
extra=dict(cam520=cam520,cam520_base=cam520_base,cam520_ball=cam520_ball,cam520_lens=cam520_lens,cam520_glass=cam520_glass)
pickle.dump(dict(common={k:msh(s) for k,s in common.items()},tilt={},internal={k:msh(s) for k,s in INT.items()},extra={k:msh(s) for k,s in extra.items()},vol={}),open('mesh.pkl.tmp','wb')); os.rename('mesh.pkl.tmp','mesh.pkl')
A=cq.Assembly(name='vtol_scout_rev_G')
for k,s in common.items(): A.add(cq.Workplane(obj=s),name=k)
os.makedirs('out',exist_ok=True); A.export('out/vtol-scout-rev-G.step')
