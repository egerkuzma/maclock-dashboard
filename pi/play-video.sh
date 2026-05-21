#!/bin/bash
# play-video.sh — fullscreen video playback in a random-order endless loop.
# Picks all *.mp4 from ~/videos/ and plays them via mpv.
#
# Requires: mpv (sudo apt install mpv)
# Tip: convert to H.264 480p — Pi Zero 2W decodes that in hardware.
#      Higher resolutions or H.265/VP9 fall back to software and may stutter.

set -eu

VIDEO_DIR="${VIDEO_DIR:-$HOME/videos}"

if [ ! -d "$VIDEO_DIR" ] || [ -z "$(ls -A "$VIDEO_DIR"/*.mp4 2>/dev/null)" ]; then
    echo "no videos in $VIDEO_DIR" >&2
    exit 1
fi

# kill any previously running player to avoid two stacked mpvs
pkill -x mpv 2>/dev/null || true
pkill -x feh 2>/dev/null || true
sleep 0.3

# `shuf` gives a fresh random order each launch — mpv's --shuffle uses
# a fixed seed and tends to start with the same file every time.
mapfile -t VIDEOS < <(find "$VIDEO_DIR" -maxdepth 1 -name '*.mp4' | shuf)

exec mpv \
    --loop-playlist=inf \
    --fullscreen \
    --no-osc \
    --no-osd-bar \
    --no-input-default-bindings \
    --really-quiet \
    --hwdec=auto-safe \
    --vo=gpu \
    "${VIDEOS[@]}"
