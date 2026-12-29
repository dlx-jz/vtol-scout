# VTOL Scout rev G: drone to homelab link

Tested on one machine with a simulated camera only (29 Dec 2026). Not tested with a Reolink, Pi, modem, Tailscale or flight controller. Nothing is installed on your homelab.

## How it connects
- **Video:** Reolink -> Ethernet -> Pi 5 (records full quality to NVMe) -> Wi-Fi or cellular -> Tailscale -> homelab (live view, recording, playback)
- **Flight data and commands:** ground station on the homelab <-> Tailscale <-> Pi 5 <-> flight controller
- **Backup:** 900 MHz radio straight to the flight controller, independent of the Pi and internet

## Autonomous flight paths
1. Draw the GPS route in QGroundControl or Mission Planner on the homelab: takeoff, waypoints, altitude, landing.
2. Upload it before takeoff. The route is stored on the flight controller.
3. The flight controller flies it with its own GPS. It does not need the video, Pi or internet to continue.
4. From the homelab you can pause, change the route or order a return home while the link is up.
5. Choose the lost-link action (continue the mission or return home) and prove it in simulation, then on the bench.

## Setup
1. Give the camera a fixed address and turn on RTSP in its port settings.
2. Fill in the placeholders on each device. Try `Preview_01_main` / `Preview_01_sub` if the `h264Preview` paths fail; Reolink sources list both.
3. Set the main stream to H.264. Browsers may not play H.265 over WebRTC.
4. Give Wi-Fi priority over cellular on the Pi (lower number wins):
   `nmcli connection modify WIFI_NAME ipv4.route-metric 100 ipv6.route-metric 100`
   `nmcli connection modify CELLULAR_NAME ipv4.route-metric 600 ipv6.route-metric 600`
5. Restrict access in Tailscale so only your ground station can reach the video and flight-data ports.

## Limits
- Never use the internet link for hands-on stick flying. Delay and dropouts are normal.
- Weak-but-connected Wi-Fi will not switch to cellular by itself; that needs a small monitoring script.
- Cellular may be poor or not permitted in the air. Confirm with your carrier.
