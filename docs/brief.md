# VTOL Scout rev D: long-endurance version (28 Dec 2026)

**Bottom line:** 2.4 m wingspan, about 8 kg, five motors and a fully 3D-printed outer shell over carbon tubes. Estimated flight time is 77 to 110 minutes. CAD fit is checked. Strength, motors, electronics and flight are untested. **Concept only, not flight-ready.**

## Main numbers
| Item | Rev C | Rev D |
|---|---|---|
| Span / length / height | 1.50 / 1.17 / 0.40 m | 2.40 / 1.56 / 0.50 m |
| Take-off weight (est.) | 4.1 kg | 8.05 kg |
| Battery | 216 Wh | 648 Wh, two 6S3P packs (30 Ah total, 21700 cells) |
| Flight time (est.) | 28 to 41 min | 77 to 110 min, 94 expected |
| Still-air distance (est.) | 30 to 44 km | 78 to 112 km |
| Cruise / stall | 18 / 12.9 m/s | 17 / 13.7 m/s |
| Top speed without / with speed motors (est.) | 30 / 38 m/s | 27 / 35 m/s |
| Hover power (est.) | 840 W | 1530 W |

Assumptions: 3 min hover, 20% reserve, 50% drive efficiency, 38 W electronics, and a 300 g growth allowance. Speeds assume 350 W per forward motor. Stability margin is 22% for wing and tail only; the fuselage will reduce it.

**Why 2.4 m:** in my sweep at this battery size, 2.4 m gave about 93 min and 3.0 m about 100 min. Tripling the battery at 2.4 m raised it from 34 to 93 min.

## Systems
| Job | Selected type | Notes |
|---|---|---|
| Flight and balance | ArduPilot flight controller with redundant motion sensors | Separate from the Pi |
| Position | GPS + compass, airspeed probe on the wing, barometer | Probe sits outside the propeller discs |
| Low-altitude hold | Downward rangefinder + optical flow | Openings modelled in the belly |
| Aircraft awareness | ADS-B receiver | Receive only; does not detect every aircraft |
| Brain | Raspberry Pi 5 | Printed tray with 58 x 49 mm holes |
| AI + storage | Dual M.2 board: Hailo-8 module + NVMe SSD | The board shares the Pi's single PCIe lane. Seeed's own test ran both together |
| Long-range data | 4G/5G modem on a USB 3 adapter | Main long-distance link; two antennas |
| Near-range data | USB Wi-Fi adapter with two antennas | Preferred near home |
| Backup control | 900 MHz radio, RFD900x class (14 g) | Independent of Pi, Wi-Fi and cellular |
| Cameras | Gimbal camera over Ethernet + fixed nose camera | |
| Legal ID | Remote ID module | |

A Compute Module 5 could replace the Pi 5, but needs a carrier board and a new tray hole pattern.

## Power plan
- Two 6S packs in parallel, each with its own fuse and reverse-current protection.
- Lift motors: at least 5.4 kgf thrust each on a 15 inch propeller. Allow 80 A speed controllers; peak draw is estimated near 70 A each.
- Speed motors: 350 W class each, with folding propellers.
- Regulator 1: 5 V, 8 A or more, for Pi, modem and Wi-Fi. Regulator 2: separate supply for the flight controller. Regulator 3: servos.
- Fit a main disconnect. Propellers off for all bench work.

## Autonomy split
- **ArduPilot:** balance, takeoff, forward transition, waypoints, geofence, return home, landing and link-loss actions.
- **Pi 5:** detection, tracking, recording, video and suggested waypoints over MAVLink.
- **Pilot:** can take over at any time through the 900 MHz radio or a dedicated RC link.
- A Pi or network failure must never stop the flight controller. This needs bench testing.
- ArduPilot source includes tilting motors plus a fixed forward motor. This exact airframe still needs simulating.

## Open source software
ArduPilot, QGroundControl or Mission Planner, Raspberry Pi OS, MAVSDK or pymavlink, MAVLink Router, OpenCV, GStreamer and MediaMTX. Not fully open: Tailscale's coordination service (Headscale is a self-hosted alternative), modem firmware and Hailo's tools and firmware.

## Printing
- 40 different or mirrored part files. **Print two tilt heads, two front leg sleeves and two front feet.**
- All fit a 250 mm cube; the hatch and larger wing parts go diagonally. Test-fit in your slicer.
- Wing and tail files are solid shapes: slice them with one or two walls and very light infill. Fuselage files already have 2 mm walls.
- LW-ASA suits the skins: rated to 96 C by colorFabb, about 0.43 g/cm3 fully foamed. It needs an enclosed printer and good ventilation. Use a strong, dense material for the tilt heads, motor mounts and nacelle fronts.
- Carbon tubes: 20 mm wing spar (2 m), 30 mm tail boom (870 mm), 10 mm legs, 6 mm tail and wing pins.

## CAD checks
- Both full-aircraft STLs and all 40 part files are watertight. Units are mm.
- All internal boxes fit. The Pi tray touches two frame rings by about 30 mm3 in total; light sanding is expected.
- Smallest propeller gap is 16 mm, with the front motors tilted 15 degrees back. Tilting and speed discs stay at least 92 mm apart at the four tilt angles tested.
- Not modelled or checked: spar joint for transport, wing-panel locks, hatch latch, wiring, control horns, tail-servo mounts, tilt gears and servo torque, strength, flutter, heat, CFD and flight simulation.

## Rules
- Long-distance flight beyond sight needs FAA approval; Part 108 had not been published as of 24 Dec 2026.
- The FCC opened 800 MHz cellular to drones, reportedly from 19 Jan 2027. Confirm that your carrier allows airborne use.
- Selling it: foreign-made critical parts face FCC authorisation limits.

## Costs seen (search listings, not live quotes)
Waveshare SIM7600G-H 4G board $110 to $112; RM520N-GL 5G board $264 to $365. A SIM data plan is an ongoing subscription. No full build cost has been calculated.

## Next steps
1. Choose exact motors, servos, camera and modem.
2. Print one nacelle and tilt head; run it at full thrust on a secured stand.
3. Bench-test Pi, modem and video on the homelab.
4. Simulate in ArduPilot, load-test the wing, then do a tethered hover.

## Sources (28 Dec 2026)
Pages or files read: [ArduPilot tilt-rotor guide](https://ardupilot.org/plane/docs/guide-tilt-rotor.html), [tiltrotor source](https://github.com/ArduPilot/ardupilot/blob/master/ArduPlane/tiltrotor.cpp), [MediaMTX v1.23.0](https://github.com/bluenviron/mediamtx), [Part 108 status](https://uashield.com/guides/part-108-bvlos-status), [FCC 26-72](https://public-inspection.federalregister.gov/2026-25770.pdf), [FCC DA 26-1181](https://docs.fcc.gov/public/attachments/DA-26-1181A1.pdf)

Search summaries only: [Seeed dual M.2 board](https://wiki.seeedstudio.com/raspberry_pi_5_uses_pcie_hat_dual_hat/), [Tailscale connection types](https://tailscale.com/docs/reference/connection-types), [Waveshare RM520N-GL](https://www.waveshare.com/rm520n-gl-5g-hat-plus.htm?sku=27336), [RFD900 in ArduPilot](https://ardupilot.org/plane/docs/common-rfd900.html), [airspeed sensors](https://ardupilot.org/plane/docs/airspeed.html), [LW-ASA](https://colorfabb.com/blog/post/TUTORIAL-unlock-LW-ASA-for-RC-Aircraft), [Pi 5 drawing](https://community.element14.com/products/raspberry-pi/b/blog/posts/raspberry-pi-5-technical-specifications-and-mechanical-drawings)
