# maclock-dashboard

A take on the same Mac-shaped AliExpress alarm clock used by
[wr/macintosh-mini](https://github.com/wr/macintosh-mini) and
[ThisDoesNotCompute/wondermac](https://github.com/ThisDoesNotCompute/wondermac).
But instead of emulating a classic Macintosh, the Pi shows a
network-pushed **info dashboard** — weather, ping, time, anything you
can script.

The dashboard lives as a 640×480 PNG generated on an always-on server
with Python widgets. Every minute the server pushes it to the Pi over
SCP. The Pi just displays the latest PNG fullscreen.

![Maclock running video](docs/video-demo.gif)

## How it works

```
┌──────────────────────┐                    ┌────────────────────────┐
│  always-on server    │                    │   Pi Zero 2W in case   │
│                      │   scp every min    │                        │
│  pi_dashboard.py     │ ────────────────▶ │   ~/dashboard.png      │
│   ├─ widget: weather │                    │           │            │
│   ├─ widget: ping    │                    │           ▼            │
│   ├─ widget: clock   │                    │   feh / mpv viewer     │
│   └─ widget: ...     │                    │   2.8" 640×480 screen  │
└──────────────────────┘                    └────────────────────────┘
```

The server does all the heavy work — fetching APIs, rendering with
Pillow, choosing layout. The Pi is dumb: it displays whatever PNG is
at `~/dashboard.png` and auto-reloads when the file changes.

This split lets you have a powerful, easy-to-edit Python codebase on
a real server (write widgets in any IDE, deploy with git pull), while
the Pi stays a sealed appliance that "just works".

## Hardware

| Part | Notes | Approx. price |
|---|---|---|
| **Maclock alarm clock** | Mac-shaped case from AliExpress; search "Maclock Retro Pixel Alarm Clock" | $20-30 |
| **Raspberry Pi Zero 2 W** | Get the **2 W** (not the original Zero or Zero W) — needed for video and smooth feh refresh | $15 |
| **Waveshare 2.8" DPI LCD** | [Product page](https://www.waveshare.com/2.8inch-dpi-lcd.htm). **640×480** through Pi's 40-pin DPI interface. The touch version works too but isn't needed for this build | $25 |
| **microSD card** | 32 GB recommended (16 GB is enough but tight) | $5-10 |
| **3D-printed screen bracket** | Optional but recommended. Wells Riley's design fits the Maclock case: [maclock-build STL](https://github.com/wr/macintosh-mini/tree/main/maclock-build) | print yourself or order via PCBWay |
| **USB-C cable + 5 V power** | For powering the Pi through the case | from your drawer |

The clock case, Pi, screen and bracket are all the same as
[wr/macintosh-mini](https://github.com/wr/macintosh-mini) — that's a
great hardware-assembly guide. Follow it for the physical build, then
come back here for the software side.

## Physical assembly

This project doesn't try to be a full maker guide. Two excellent
builds you can follow:

- **[wr/macintosh-mini](https://github.com/wr/macintosh-mini)** by Wells
  Riley — case opening, screen mounting, button/dial harness, 3D
  bracket. Originally for SheepShaver but everything up to "install
  the OS" is identical.
- **[This Does Not Compute "WonderMac"](https://www.youtube.com/results?search_query=this+does+not+compute+wondermac)**
  by Colin — same case, video walkthrough.

Buy the kit, follow either of those guides for the physical assembly,
then skip the SheepShaver/vMac step and use this project instead.

## Setting up the Pi and screen

The Waveshare 2.8" DPI LCD needs configuration before it'll work, and
the Pi itself needs some basic setup. Two excellent guides cover this
in detail — use either one, then come back here for the dashboard
software:

- **[ThisDoesNotCompute/wondermac — prerequisites.md](https://github.com/ThisDoesNotCompute/wondermac/blob/main/prerequisites.md)** —
  start-to-finish: imaging the SD card with Raspberry Pi Imager,
  Waveshare overlays, enabling VNC, rotating the display, disabling
  the on-screen keyboard. Recommended for first-time builders.
- **[wr/macintosh-mini — maclock-build](https://github.com/wr/macintosh-mini/tree/main/maclock-build)** —
  Wells Riley's variant, includes a custom DTBO that frees GPIO pins
  if you wired up the original Maclock buttons / dial.

### Summary

If you've done this before and just need the cheat sheet:

1. Flash **Raspberry Pi OS Trixie** (Desktop, 32-bit) using Raspberry
   Pi Imager. Set hostname, user, WiFi and enable SSH from the imager.

2. After flashing, add to `config.txt` on the SD card:

   ```ini
   dtoverlay=vc4-kms-v3d
   dtoverlay=waveshare-28dpi-3b-4b
   dtoverlay=waveshare-28dpi-3b
   dtoverlay=waveshare-28dpi-4b
   dtoverlay=waveshare-touch-28dpi
   dtoverlay=vc4-kms-dpi-2inch8
   ```

3. Download the **DTBO files** from the
   [Waveshare 2.8" DPI LCD wiki](https://www.waveshare.com/wiki/2.8inch_DPI_LCD)
   and copy them into `/overlays/` on the SD card.

4. Boot the Pi. SSH in.

5. **Rotate the display** to landscape: open
   `Preferences → Control Centre → Screen Configuration`, set
   `DPI-1 → Orientation` to `Right`, apply.

6. **Turn off the on-screen keyboard** under
   `Preferences → Control Centre → Display`. It pops up otherwise and
   ruins the dashboard look.

7. (Optional but handy) Enable VNC via `sudo raspi-config →
   Interface Options → VNC`. Lets you control the tiny screen from
   your laptop while building.

## Quickstart

### On the server

```bash
git clone https://github.com/egerkuzma/maclock-dashboard.git
cd maclock-dashboard/server
pip install -r requirements.txt

cp config.example.yaml config.yaml
nano config.yaml          # set push.pi_host and edit widgets

# preview without pushing
python3 pi_dashboard.py --output preview.png --no-push

# push to the Pi
python3 pi_dashboard.py
```

Set up passwordless SSH first:

```bash
ssh-keygen -t ed25519           # if you don't have a key yet
ssh-copy-id pi@<your_pi_ip>
ssh pi@<your_pi_ip> 'echo ok'   # should print "ok" without password
```

Then schedule with cron — every minute is fine:

```cron
* * * * * /path/to/venv/bin/python3 /path/to/maclock-dashboard/server/pi_dashboard.py >> /tmp/maclock-dashboard.log 2>&1
```

### On the Pi

See [pi/README.md](pi/README.md) for the full setup. The short
version:

```bash
sudo apt install -y feh
sudo install -m755 dashboard-viewer.sh /usr/local/bin/
mkdir -p ~/.config/autostart
cp autostart/dashboard.desktop ~/.config/autostart/
sudo reboot
```

After reboot the Pi auto-launches a fullscreen viewer that re-reads
the image file every second. New PNGs from the server appear
instantly.

## Widgets

The dashboard is composed of widgets — small Python modules that
fetch data and return what to display. Bundled:

- **`clock`** — current time and date
- **`weather`** — temperature via [open-meteo.com](https://open-meteo.com)
  (free, no API key)
- **`ping`** — ICMP latency to a host with colour thresholds
- **`http_json`** — universal: fetch any JSON, extract one field by
  dot-path (crypto prices, your own APIs, etc)

Configure them in `config.yaml`:

```yaml
widgets:
  - type: clock
  - type: weather
    label: WEATHER
    config:
      latitude: 52.5170
      longitude: 13.3889
      location_name: Berlin
  - type: ping
    label: VPN PING
    config:
      host: 1.1.1.1
```

**Writing your own widget** is a few lines of Python — see
[server/widgets/README.md](server/widgets/README.md).

## Project layout

```
maclock-dashboard/
├── server/
│   ├── pi_dashboard.py        # main renderer
│   ├── config.example.yaml    # config template
│   ├── widgets/               # built-in widgets + README
│   └── requirements.txt
├── pi/
│   ├── dashboard-viewer.sh    # feh-based viewer
│   ├── play-video.sh          # mpv-based video loop
│   ├── show-dashboard.sh      # video ↔ dashboard switcher
│   ├── autostart/             # .desktop files
│   └── README.md
├── docs/                      # photos
├── README.md
└── LICENSE
```

## Credits

- Hardware build inspired by
  [wr/macintosh-mini](https://github.com/wr/macintosh-mini) by Wells
  Riley — same case, same Pi, same screen, used differently
- Screen overlay details from the
  [Waveshare 2.8" DPI LCD wiki](https://www.waveshare.com/wiki/2.8inch_DPI_LCD)
- The clock case sold on AliExpress as "Maclock"

## License

MIT — see [LICENSE](LICENSE).
