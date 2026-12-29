# VTOL Scout (rev D)

A long-endurance drone that takes off vertically and then flies on a wing: 2.4 m span, about 8 kg, five motors, a 3D-printed shell over carbon tubes and a Raspberry Pi 5 for video and detection.

> **Concept only, not flight-ready.** The CAD fit is checked. Strength, motors, electronics and flight are untested. Flight times and speeds are estimates. Check your local drone rules before flying anything.

![Hover](docs/view-hover.png)
![Cruise](docs/view-cruise.png)

| | Estimate |
|---|---|
| Span / length / height | 2.40 / 1.56 / 0.50 m |
| Take-off weight | 8.05 kg |
| Battery | 648 Wh |
| Flight time | 77 to 110 minutes |
| Cruise / stall speed | 17 / 13.7 m/s |

## What's here
- `docs/brief.md`: full design notes, parts, power plan and sources
- `models/`: STL and STEP files, plus printable parts (one set sized for the FlashForge Adventurer 5M)
- `cad/`: the Python (CadQuery) scripts that generate the airframe
- `link-kit/`: MediaMTX settings that send drone video to a home server (tested with simulated cameras only)

Rev F, with a bigger hull for more battery and cooling, is in progress.

If you build on this or spot a mistake, open an issue. A star helps others find it.

## Licence

[MIT](LICENSE)
