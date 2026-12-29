c=open('cad.py').read()
c=c.replace("box(134,292,-36,36,-62.7,-60.2)","box(139,287,-30.5,30.5,-62.7,-60.2)").replace("V(0,0,-.25)","V(0,0,-.5)").replace("-33,33,-57,9","-32.6,32.6,-56.5,9")
open('cad.py','w').write(c)
s=open('export.py').read()
s=s.replace("m=m.copy(); m.apply_translation(-m.bounds[0]); f=f'out/parts/{k}.stl'; m.export(f); r=trimesh.load(f);","""m=m.copy(); m.apply_translation(-m.bounds[0]); f=f'out/parts/{k}.stl'
    for tol in(0,.01,.02,.03,.05):
        q=TT(M(m).as_original().simplify(tol)) if tol else m
        q.export(f); r=trimesh.load(f)
        if r.is_watertight: break
   """)
open('export.py','w').write(s)
