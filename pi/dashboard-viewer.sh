#!/bin/bash
# dashboard-viewer.sh — show the dashboard image fullscreen.
# Uses feh, which re-reads the file each second (--reload 1) so updates
# from the server appear instantly without restarting.
#
# Requires: feh (sudo apt install feh)
# Note on Wayland: feh is an X11 app. Under recent Pi OS (Bookworm/Trixie)
# the desktop session typically provides XWayland, so feh just works.
# If it doesn't, use the mpv-based viewer (see show-dashboard.sh).

set -eu

IMAGE="${DASHBOARD_IMAGE:-$HOME/dashboard.png}"

# Wait for the image to appear (server may push later)
while [ ! -f "$IMAGE" ]; do
    sleep 1
done

exec feh \
    --fullscreen \
    --reload 1 \
    --image-bg black \
    --auto-zoom \
    --hide-pointer \
    "$IMAGE"
