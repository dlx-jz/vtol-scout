# Drone to homelab video link

Status: the two MediaMTX files were tested on one machine with simulated cameras. A cut link reconnected by itself. They have NOT been tested on a Pi, over Wi-Fi, over cellular or through Tailscale. Nothing is installed on your homelab.

## Path
Camera -> Raspberry Pi 5 (records to NVMe) -> Wi-Fi or cellular -> Tailscale -> homelab MediaMTX (records again) -> browser

## Setup
1. Install Tailscale on the Pi and on the homelab container. Sign in on each. Put no keys in these files.
2. Copy `drone-mediamtx.yml` to the Pi. Enter the gimbal camera's stream address. Mount the NVMe drive at `/mnt/nvme`.
3. Copy `homelab-mediamtx.yml` to the homelab and enter the drone's Tailscale name.
4. Give Wi-Fi priority over cellular on the Pi (NetworkManager; lower number wins):
   `nmcli connection modify WIFI_NAME ipv4.route-metric 100 ipv6.route-metric 100`
   `nmcli connection modify CELLULAR_NAME ipv4.route-metric 600 ipv6.route-metric 600`
5. Open `http://HOMELAB_TAILSCALE_NAME:8889/gimbal`.
6. Run `tailscale ping DRONE_TAILSCALE_NAME`. "direct" is best. "relay" works, but adds delay.

## Limits
- MediaMTX does not reduce video quality when the signal weakens. Set the camera to about 2 to 4 Mbit/s for cellular.
- Route priority switches when Wi-Fi disconnects. Weak-but-connected Wi-Fi needs a small monitoring script, still to be written and field-tested.
- Expect a short interruption on handover. The NVMe recording should cover it.
- Restrict access in Tailscale so the drone can reach only the ground station and video server. Anyone allowed onto these ports can watch the video.
- Never send the primary manual control through this link.
