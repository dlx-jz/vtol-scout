# Contributing to VTOL Scout

Pull requests, test reports and corrections are all welcome. You don't need to write code: one measurement or one photo of a printed part is useful.

## Most useful right now

- Checks of the weight, lift and endurance estimates
- Spar and boom strength review
- ArduPilot QuadPlane settings and simulation results
- Print reports for any part

## Send a change

1. Pick an [open issue](https://github.com/dlx-jz/vtol-scout/issues), or open one for bigger ideas so we can agree on the approach.
2. Fork the repo and make a branch.
3. Change the scripts in `rev-G/cad/`, then rebuild:

```
cd rev-G/cad
pip install cadquery trimesh manifold3d scipy numpy networkx
python build.py
python check.py
```

4. Open a pull request. Say what you changed and how you checked it.

Small, single-purpose pull requests are easiest to accept.

## Ground rules

- Sizes are in millimetres.
- Say clearly what is measured, estimated or untested.
- Don't add files whose licence doesn't allow it, such as makers' own CAD models.
- Contributions are shared under this repo's MIT licence.

Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).
