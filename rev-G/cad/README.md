# Rebuild rev G

Needs Python 3 with `cadquery trimesh manifold3d scipy numpy networkx`; `size.py` also needs `aerosandbox`.

```
python build.py          # makes mesh.pkl and out/vtol-scout-rev-G.step (about 1 minute)
python check.py          # overlaps and propeller clearances
python export.py parts   # one STL per printed part, checked against the Adventurer 5M bed
python export.py whole   # full model as one STL
python size.py           # weight, power and flight-time estimates
```

`build.py` prints `LEAK` twice: those are the display-only camera models, not printed parts.
