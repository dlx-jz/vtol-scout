import trimesh,glob,numpy as np,os,sys,itertools
from scipy.spatial import ConvexHull
def fit(m,B=212):
    # best orientation about 6 faces and in-plane rotation, using the true outline
    v=m.convex_hull.vertices; best=None
    for ax in range(3):
        h=np.ptp(v[:,ax]); 
        if h>B: continue
        p=np.delete(v,ax,1); p=p[ConvexHull(p).vertices]
        for a in np.radians(np.arange(0,90,1)):
            r=p@np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); s=np.ptp(r,axis=0).max()
            if best is None or s<best[0]-.01: best=(s,ax,np.degrees(a))
    return best
if __name__=='__main__':
    for f in sorted(glob.glob(sys.argv[1]+'/*.stl')):
        m=trimesh.load(f); b=fit(m); print(os.path.basename(f),np.round(m.extents).tolist(),'min square',None if b is None else round(b[0]),'' if b and b[0]<=212 else 'DOES NOT FIT')
