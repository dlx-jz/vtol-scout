# VTOL Scout rev G: twin-boom solar camera aircraft (29 Dec 2026)

**Bottom line:** 3.26 m wing (3.42 m across the winglets), about 15 kg, four lift motors plus a rear pusher. The RLC-520A now sits inside the nose with about 35 mm showing. Estimated flight time is about 100 min without sun. **Concept only, not flight-ready.** Fit is checked on the computer; strength, cooling, electronics and flight are untested.

## Camera change
| | Before | Now |
|---|---|---|
| Camera showing below the hull | about 109 mm | about 35 mm |
| Flight time, no sun, expected (est.) | 93 min | 100 min |
| Ground clearance under the camera | - | 101 mm |

- A trim ring closes the gap all round, and a teardrop fairing behind the ball smooths the air.
- The lens points about 24 degrees down. The nose does not block the picture for the 4 mm lens (80 x 48 degrees) or the 2.8 mm lens (100 x 75 degrees).
- It cannot go fully flush without the nose covering part of the picture.
- The camera is fixed: no pan or tilt. It sits on four rubber mounts to reduce shake.
- **Check first:** I assumed the ball is 86 mm across because Reolink does not publish it. Print the gauge before the ring.

## Numbers (my estimates)
| | Rev G |
|---|---|
| Weight | 15.0 kg |
| Battery | 1296 Wh, four packs |
| Flight time, no sun | 81 to 119 min, 100 expected |
| Flight time, winter noon in NY | 87 to 132 min, 109 expected |
| Flight time, summer noon | 95 to 152 min, 122 expected |
| Stall / cruise | 14.4 / 18 m/s |
| Hover / cruise power | 2810 W / 540 W |
| Climb | about 1.4 m/s at 900 W |
| Lift motors | about 7.5 kgf peak each, 18 inch propellers |
| Pusher | 14 inch propeller |

## Solar
40 flat cells on the wing and roof plus 2 winglet cells. The flat cells are rated about 134 W; expect roughly 97 W at summer noon and 45 W at winter noon. Solar extends the flight but cannot carry it.

## Computers and cooling
Side scoops feed air past the Raspberry Pi 5 and a Jetson-class board, two fans push it back over the batteries, and it leaves through rear slots. A shelf above holds the modem, regulators and a spare bay. The flight controller, 900 MHz backup radio and ADS-B sit near the balance point. Airflow has not been calculated.

## Stability
The wing-and-tail calculation gives a pitch margin of about 24%; the hull will reduce it. Yaw and roll come out stable.

## Tight spots to know about
- Pusher propeller to rear lift propellers: 37 mm. Tight, so check it on the real booms before spinning anything.
- Lift propellers to the hull: 64 mm. Lift propellers to any other part: 66 mm.
- The 20 mm wing spar sees about 328 MPa in a 3 g pull-up (hand calculation). Load-test it before flight.
- Some skins touch by a hair where they meet; expect light sanding.
- Not modelled: wiring, control horns, servo mounts, hatch latch, battery straps, waterproofing.

## Rules
Part 107 normally limits you to 400 ft above ground and within sight. At 15 kg (33 lb) the aircraft is under the 55 lb Part 107 limit but needs FAA registration and Remote ID.

## Next steps
1. Print the camera gauge and check it on your camera.
2. Print the nose and test-fit the camera.
3. Bench-test the real camera, Pi and homelab video.
4. Fly the route in ArduPilot simulation, including lost-link behaviour.
5. Load-test the wing, then one motor on a secured stand, then a tethered hover.

## Sources (read 29 Dec 2026)
[Reolink RLC-520A](https://reolink.com/product/rlc-520a/), [ArduPilot QuadPlane frame setup](https://ardupilot.org/plane/docs/quadplane-frame-setup.html), [14 CFR 107.51](https://www.law.cornell.edu/cfr/text/14/107.51), [14 CFR 107.31](https://www.law.cornell.edu/cfr/text/14/107.31)

From memory, not re-checked today: the 55 lb limit, registration and Remote ID.
