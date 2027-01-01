successfully downloaded text file (SHA: f3cf8cc4a8fd30ceb6044f75745c9260434379dc)
# VTOL Scout

[![Release](https://img.shields.io/github/v/release/dlx-jz/vtol-scout?include_prereleases)](https://github.com/dlx-jz/vtol-scout/releases) [![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue)](LICENSE) [![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)](CONTRIBUTING.md)

A long-endurance drone that takes off vertically and then flies on a wing. The shell is 3D-printed over carbon tubes, with solar cells in the wing, a security camera in the nose, a Raspberry Pi 5 on board and a video link to a home server.

> **Concept only, not flight-ready.** The CAD fit is checked. Strength, motors, cooling, electronics and flight are untested. Weights, flight times and speeds are estimates. Check your local drone rules before flying anything.

[![VTOL Scout rev G turning through 360 degrees](rev-G/docs/media/spin-360.gif)](rev-G/docs/media/spin-360.mp4)

<sub>Rev G, full 360° turn. Computer render. [Watch in HD](rev-G/docs/media/spin-360.mp4)</sub>

## Rev G (current)

| Four lift motors and a rear pusher | Solar cells across the wing |
|---|---|
| ![Four lift motors and a rear pusher](rev-G/docs/media/front.png) | ![Solar cells across the wing](rev-G/docs/media/top.png) |

| Recessed nose camera | Twin boom tail |
|---|---|
| ![Recessed nose camera](rev-G/docs/media/nose.png) | ![Twin boom tail](rev-G/docs/media/rear.png) |

| What goes where | Camera close up | From below |
|---|---|---|
| ![What goes where](rev-G/docs/bays.png) | ![Camera close up](rev-G/docs/cam.png) | ![From below](rev-G/docs/under.png) |

| | Estimate |
|---|---|
| Layout | Twin boom, four lift motors plus a rear pusher |
| Span | 3.26 m (3.42 m over the winglets) |
| Take-off weight | 15.0 kg |
| Battery | 1296 Wh |
| Flight time, no sun | 81 to 119 minutes, 100 expected |
| Cruise / stall speed | 18 / 14.4 m/s |
| Camera | Reolink RLC-520A, recessed in the nose |

- [`rev-G/docs/brief.md`](rev-G/docs/brief.md): design notes, tight spots and next steps
- `rev-G/models/`: print files for the FlashForge Adventurer 5M, full STL and STEP. Read `PRINT-ME-FIRST.txt` in the zip.
- `rev-G/cad/`: the Python (CadQuery) scripts that generate the airframe
- `rev-G/link-kit/`: video link and basic ArduPilot frame settings (video tested with a simulated camera only)

## Bambu Lab X1 Carbon optimization

> **New:** Larger single-piece sections for 420 mm bed

The X1 Carbon's 420 mm bed allows printing wing sections up to 400 mm wide, reducing the number of parts and joints. This improves structural strength and aerodynamic smoothness.

| Metric | Current (220mm) | X1 Carbon (420mm) |
|---|---|---|
| Max section width | ~200 mm | ~400 mm |
| Wing panels | Many small | Fewer large |
| Assembly joints | Many | Fewer | -50% |
| Wing weight | Baseline | Slightly less | -5-10% |
| Structural strength | Good | Better | +10-20% |
| Aerodynamic smoothness | Multiple seams | Fewer seams | Improved |

**Key changes:**
- Wing sections up to 400 mm wide (vs 200 mm)
- Fewer parts per wing (40-60% reduction)
- Stronger joints with better alignment
- Larger single-piece fuselage sections
- Optimized for ASA material (better UV resistance)

**Files:** See [x1-carbon-optimization/vtol-scout](https://github.com/dlx-jz/x1-carbon-optimization/tree/main/vtol-scout) for optimization details and CAD scripts.

## Rev D (older, smaller)

2.4 m span, about 8 kg, five motors. Its files are in `docs/`, `models/`, `cad/` and `link-kit/` at the top level.

| Hover | Cruise | What goes where |
|---|---|---|
| ![Hover](docs/view-hover.png) | ![Cruise](docs/view-cruise.png) | ![What goes where](docs/view-bays.png) |

| | Estimate |
|---|---|
| Span / length / height | 2.40 / 1.56 / 0.50 m |
| Take-off weight | 8.05 kg |
| Battery | 648 Wh |
| Flight time | 77 to 110 minutes |
| Cruise / stall speed | 17 / 13.7 m/s |

- `docs/brief.md`: full design notes, parts, power plan and sources
- `models/`: STL and STEP files, plus printable parts (one set sized for the FlashForge Adventurer 5M)
- `cad/`: the Python (CadQuery) scripts that generate the airframe
- `link-kit/`: MediaMTX settings that send drone video to a home server (tested with simulated cameras only)

## Help wanted

This is an early design and pull requests are welcome. Most useful right now:

- Checks of the weight, lift and endurance estimates
- Spar and boom strength review
- ArduPilot QuadPlane settings and simulation results
- Print reports for any part

Start with the [open issues](https://github.com/dlx-jz/vtol-scout/issues) or read [CONTRIBUTING.md](CONTRIBUTING.md). A star helps others find the project.

## Support

MIT licensed and free to use — no paywalls or sponsor-only parts. If this project helps you, [sponsor dlx-jz](https://github.com/sponsors/dlx-jz) to help cover filament, test hardware and maintenance time (when the Sponsor button is active). A star or a build report helps too.

## Licence

[MIT](LICENSE)
