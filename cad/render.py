import vtk, pickle, numpy as np
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
D=pickle.load(open('mesh.pkl','rb')); C=D['common'];T=D['tilt'];I=D['internal']
def act(m,c,o=1,sh=(0,0,0)):
    pd=vtk.vtkPolyData();p=vtk.vtkPoints();p.SetData(numpy_to_vtk(np.asarray(m.vertices)+sh,deep=1));pd.SetPoints(p)
    f=np.hstack([np.full((len(m.faces),1),3),m.faces]).astype(np.int64).ravel();ca=vtk.vtkCellArray();ca.SetCells(len(m.faces),numpy_to_vtkIdTypeArray(f,deep=1));pd.SetPolys(ca)
    n=vtk.vtkPolyDataNormals();n.SetInputData(pd);n.SetFeatureAngle(35);n.SplittingOn()
    M=vtk.vtkPolyDataMapper();M.SetInputConnection(n.GetOutputPort());a=vtk.vtkActor();a.SetMapper(M);q=a.GetProperty();q.SetColor(*c);q.SetOpacity(o);q.SetSpecular(.25);q.SetSpecularPower(25);q.SetAmbient(.18);q.SetDiffuse(.8);return a
def col(k):
    if 'prop' in k: return(.12,.12,.13)
    if 'motor' in k: return(.75,.2,.12)
    if 'boom' in k or 'leg' in k or 'spar' in k: return(.2,.2,.22)
    if 'gimbal' in k or 'antenna' in k or 'gps' in k or 'foot' in k: return(.15,.17,.2)
    if 'nacelle' in k or 'head' in k or 'mount' in k or 'pod' in k or 'block' in k: return(.35,.4,.46)
    if 'hatch' in k: return(.9,.5,.12)
    return(.86,.88,.9)
def shot(fn,items,pos,foc,up=(0,0,1),par=None,size=(1600,1000)):
    r=vtk.vtkRenderer();r.SetBackground(.56,.65,.74);[r.AddActor(a) for a in items]
    w=vtk.vtkRenderWindow();w.SetOffScreenRendering(1);w.SetMultiSamples(0);w.SetAlphaBitPlanes(1);r.SetMaximumNumberOfPeels(60);r.UseFXAAOn();w.SetSize(*size);w.AddRenderer(r);r.SetUseDepthPeeling(1)
    c=r.GetActiveCamera();c.SetPosition(*pos);c.SetFocalPoint(*foc);c.SetViewUp(*up)
    if par: c.ParallelProjectionOn();c.SetParallelScale(par)
    else: c.SetViewAngle(27)
    r.ResetCameraClippingRange();w.Render();g=vtk.vtkWindowToImageFilter();g.SetInput(w);g.ReadFrontBufferOff();x=vtk.vtkPNGWriter();x.SetFileName(fn);x.SetInputConnection(g.GetOutputPort());x.Write()
def full(t): return [act(m,col(k)) for k,m in C.items()]+[act(m,col(k)) for (a,k),m in T.items() if a==t]
f=(560,0,0)
shot('out/view-hover.png',full(0),(-2150,-2620,1700),(760,0,10))
shot('out/view-cruise.png',full(90),(-2150,-2620,1700),(760,0,10))
shot('out/view-top.png',full(0),(780,0,5000),(780,0,0),up=(-1,0,0),par=830)
shot('out/view-side.png',full(0),(780,-5000,40),(780,0,40),par=520)
gh=[act(m,col(k),.22) for k,m in C.items() if k.startswith(('fuse','hatch','wing_centre'))]+[act(m,col(k)) for k,m in C.items() if k in('gimbal','gimbal_mount','boom','gps','pi_tray') or 'antenna' in k]
pal=[(.95,.7,.1),(.15,.6,.3),(.1,.5,.85),(.6,.25,.75),(.85,.25,.2),(.1,.7,.7),(.95,.5,.7),(.5,.8,.2),(.95,.55,.15)]
shot('out/view-bays.png',gh+[act(m,c) for m,c in zip(I.values(),pal)],(400,-2600,60),(415,0,-20),par=285)
