#!/bin/bash
# show-dashboard.sh — interrupt video for N seconds to show the dashboard,
# then resume video playback. Called from cron at the desired cadence.
#
# Layered swap: start the new player BEFORE killing the old one, so the
# screen is never blank between transitions.
#
# Requires: mpv

set -eu

IMAGE="${DASHBOARD_IMAGE:-$HOME/dashboard.png}"
SHOW_SECONDS="${SHOW_SECONDS:-60}"
PLAY_VIDEO_SH="${PLAY_VIDEO_SH:-/usr/local/bin/play-video.sh}"

if [ ! -f "$IMAGE" ]; then
    echo "no dashboard image at $IMAGE" >&2
    exit 1
fi

OLD_MPVS=$(pgrep -x mpv || true)

# show the still image via mpv (works on Wayland without an X server)
mpv \
    --image-display-duration=inf \
    --loop=inf \
    --keep-open=yes \
    --fullscreen \
    --no-osc \
    --no-osd-bar \
    --no-input-default-bindings \
    --really-quiet \
    --hwdec=no \
    "$IMAGE" &

DASH_PID=$!
sleep 1

# kill the video mpv now that the dashboard one is on top
for pid in $OLD_MPVS; do
    kill -9 "$pid" 2>/dev/null || true
done

sleep "$SHOW_SECONDS"

# start the video again, then close the dashboard
nohup "$PLAY_VIDEO_SH" > /dev/null 2>&1 &
disown
sleep 1
kill -9 "$DASH_PID" 2>/dev/null || true
