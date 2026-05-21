# Pi setup

What runs on the Raspberry Pi Zero 2W inside the clock case.

> **Before any of this, the screen and Pi need basic setup.** See the
> [Setting up the Pi and screen](../README.md#setting-up-the-pi-and-screen)
> section in the root README, or follow
> [ThisDoesNotCompute's prerequisites guide](https://github.com/ThisDoesNotCompute/wondermac/blob/main/prerequisites.md)
> for a complete walkthrough.

## What's in here

- **`dashboard-viewer.sh`** — fullscreen dashboard viewer using feh.
  Auto-reloads when the image file changes (server pushes a new version
  every minute or so).
- **`play-video.sh`** — endless shuffled video playback from `~/videos/`.
  An alternative or complement to the dashboard.
- **`show-dashboard.sh`** — temporarily interrupts the video to show the
  dashboard for N seconds. Useful with cron to have the dashboard pop
  up every 30 minutes over a video background.
- **`autostart/dashboard.desktop`** — runs the dashboard viewer on
  desktop login.
- **`autostart/video-loop.desktop`** — runs the video player on desktop
  login (use one or the other).

## Two modes

### Mode A: dashboard only (recommended for a start)

The Pi shows the dashboard image fullscreen, 24/7. Server pushes
updated PNG once a minute, viewer redraws automatically.

```bash
sudo apt install -y feh
sudo install -m755 dashboard-viewer.sh /usr/local/bin/
mkdir -p ~/.config/autostart
cp autostart/dashboard.desktop ~/.config/autostart/
sudo reboot
```

### Mode B: video background, dashboard pops up

Videos loop continuously in the background. Cron interrupts every
30 minutes to show the dashboard for 60 seconds.

```bash
sudo apt install -y mpv
sudo install -m755 play-video.sh show-dashboard.sh /usr/local/bin/

mkdir -p ~/videos                # put your .mp4 files here
mkdir -p ~/.config/autostart
cp autostart/video-loop.desktop ~/.config/autostart/

# wayland-aware crontab — adjust UID and wayland socket name
# find them with: `id -u` and `ls /run/user/$(id -u)/ | grep wayland`
crontab -e
```

Add to crontab:

```cron
XDG_RUNTIME_DIR=/run/user/1000
WAYLAND_DISPLAY=wayland-0

0,30 * * * * /usr/local/bin/show-dashboard.sh >> /tmp/dash.log 2>&1
```

Then `sudo reboot`.

## Notes on Wayland (Pi OS 13 Trixie)

Recent Pi OS uses Wayland by default. Two consequences:

- **feh** is X11-only. On Trixie+desktop, XWayland is usually running
  and feh works through it. If `feh` errors with `Can't open X display`,
  fall back to mpv-based viewer.
- Cron has no idea about the running Wayland session. Set
  `XDG_RUNTIME_DIR` and `WAYLAND_DISPLAY` at the top of the crontab,
  as in the example above.

## Note on video codec

Pi Zero 2W has hardware H.264 decoding via VideoCore. Stick to
**H.264 480p 30fps** for smooth playback. H.265 / VP9 / 1080p will fall
back to software decoding and may stutter or overheat the chip.

`yt-dlp` can grab in the right format:

```bash
yt-dlp -f "best[height<=480][ext=mp4]" -o "%(title)s.mp4" "URL"
```
