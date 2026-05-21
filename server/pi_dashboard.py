#!/usr/bin/env python3
"""
maclock-dashboard — render a 640x480 PNG with stats and push to a Pi
that displays it on a 2.8" screen inside a tiny Mac-shaped clock case.

This is the "server" half of the project. Run it on any always-on Linux
host. Configure widgets in widgets.yaml. Push to a Raspberry Pi (or any
device) over SSH/SCP.

Usage:
    pi_dashboard.py                       # build image, push to Pi
    pi_dashboard.py --output preview.png  # save locally instead
    pi_dashboard.py --no-push             # render only, don't push
"""

import argparse
import importlib
import io
import json
import os
import subprocess
import sys
from datetime import datetime

import yaml
from PIL import Image, ImageDraw, ImageFont


# --- colour palette (override via config) ---
COL_BG = (0, 0, 0)
COL_OK = (0, 255, 0)
COL_WARN = (255, 200, 0)
COL_BAD = (255, 0, 0)
COL_DIM = (140, 140, 140)
COL_LINE = (60, 60, 60)
COL_INFO = (0, 170, 255)


def _load_first_available_font(candidates, size):
    """Try fonts in order, return the first that loads."""
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


FONT_BOLD_CANDIDATES = [
    "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
FONT_REGULAR_CANDIDATES = [
    "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def load_config(path):
    """Load widget configuration from YAML."""
    with open(path, "r") as f:
        return yaml.safe_load(f)


def load_widget(name):
    """Dynamically import widgets.<name> and return its module.
    Each widget module must expose a `fetch(config) -> dict` function."""
    return importlib.import_module(f"widgets.{name}")


def render_widget_block(draw, x, y, w, h, widget_data, fonts):
    """Render a single widget block at (x, y) with size (w, h).

    widget_data shape:
        {
            "label": "ADSTERRA SPEND",    # small grey label on top
            "value": "$42.18",            # main big text
            "value_color": (0, 255, 0),   # colour for the main text
            "subtitle": "today",          # optional second line of meta info
        }
    """
    f_label = fonts["small"]
    f_value = fonts["huge"]
    f_meta = fonts["tiny"]

    label = widget_data.get("label", "")
    value = widget_data.get("value", "—")
    value_color = widget_data.get("value_color", COL_OK)
    subtitle = widget_data.get("subtitle")

    if label:
        draw.text((x, y), label, fill=COL_DIM, font=f_label)
    draw.text((x, y + 30), str(value), fill=value_color, font=f_value)
    if subtitle:
        draw.text((x, y + h - 22), subtitle, fill=COL_DIM, font=f_meta)


def build_dashboard(config, fonts):
    """Render all configured widgets into a single 640x480 image."""
    W, H = 640, 480
    img = Image.new("RGB", (W, H), color=COL_BG)
    draw = ImageDraw.Draw(img)

    # header time
    now = datetime.now().strftime("%H:%M")
    bbox = draw.textbbox((0, 0), now, font=fonts["tiny"])
    draw.text((W - bbox[2] - 20, 14), now, fill=COL_DIM, font=fonts["tiny"])

    # Render widgets stacked vertically. Each widget gets equal slice
    # of available height, minus the header band reserved for the clock.
    widgets = config.get("widgets", [])
    if not widgets:
        draw.text((20, 220), "No widgets configured", fill=COL_DIM,
                  font=fonts["med"])
        return img

    top_padding = 0
    block_height = (H - top_padding) // len(widgets)

    for idx, w_config in enumerate(widgets):
        name = w_config.get("type")
        if not name:
            print(f"[warn] widget #{idx} has no 'type', skipping",
                  file=sys.stderr)
            continue

        try:
            module = load_widget(name)
            data = module.fetch(w_config.get("config", {}))
        except Exception as e:
            print(f"[warn] widget '{name}' failed: {type(e).__name__}: {e}",
                  file=sys.stderr)
            data = {
                "label": w_config.get("label", name.upper()),
                "value": "ERROR",
                "value_color": COL_BAD,
                "subtitle": str(e)[:40],
            }

        # allow widget config to override label
        if "label" in w_config and "label" not in data:
            data["label"] = w_config["label"]

        block_y = top_padding + idx * block_height
        render_widget_block(
            draw, 20, block_y, W - 40, block_height, data, fonts,
        )
        if idx < len(widgets) - 1:
            sep_y = top_padding + (idx + 1) * block_height - 5
            draw.line((20, sep_y, W - 20, sep_y), fill=COL_LINE, width=2)

    return img


def push_to_pi(image_path, pi_host, remote_tmp, remote_final, ssh_key=None):
    """Upload image to Pi via scp, then atomically rename via ssh mv."""
    scp_target = f"{pi_host}:{remote_tmp}"
    ssh_cmd_prefix = ["ssh"]
    scp_cmd_prefix = ["scp"]
    if ssh_key:
        ssh_cmd_prefix += ["-i", ssh_key]
        scp_cmd_prefix += ["-i", ssh_key]

    try:
        subprocess.run(
            scp_cmd_prefix + ["-q", image_path, scp_target],
            check=True, timeout=20,
        )
        subprocess.run(
            ssh_cmd_prefix + [pi_host, f"mv {remote_tmp} {remote_final}"],
            check=True, timeout=10,
        )
        return True
    except subprocess.CalledProcessError as e:
        print(f"[push] failed: {e}", file=sys.stderr)
    except subprocess.TimeoutExpired:
        print(f"[push] timeout", file=sys.stderr)
    return False


def main():
    parser = argparse.ArgumentParser(
        description="Build a 640x480 dashboard image and push to a Pi"
    )
    parser.add_argument(
        "--config", "-c",
        default=os.environ.get("MACLOCK_DASHBOARD_CONFIG", "config.yaml"),
        help="path to YAML config (default: config.yaml)",
    )
    parser.add_argument(
        "--output", "-o",
        help="save image locally to this path (in addition to push)",
    )
    parser.add_argument(
        "--no-push", action="store_true",
        help="render image but don't push to Pi",
    )
    args = parser.parse_args()

    if not os.path.exists(args.config):
        print(f"error: config file not found: {args.config}", file=sys.stderr)
        print(f"copy config.example.yaml to config.yaml and edit it",
              file=sys.stderr)
        sys.exit(1)

    config = load_config(args.config)

    fonts = {
        "huge": _load_first_available_font(FONT_BOLD_CANDIDATES, 96),
        "large": _load_first_available_font(FONT_BOLD_CANDIDATES, 64),
        "med": _load_first_available_font(FONT_BOLD_CANDIDATES, 36),
        "small": _load_first_available_font(FONT_BOLD_CANDIDATES, 22),
        "tiny": _load_first_available_font(FONT_REGULAR_CANDIDATES, 16),
    }

    img = build_dashboard(config, fonts)

    # always save somewhere temporarily so push can use the file
    local_path = args.output or "/tmp/maclock_dashboard.png"
    img.save(local_path)
    if args.output:
        print(f"[ok] saved to {args.output}")

    if not args.no_push:
        push_cfg = config.get("push", {})
        if not push_cfg.get("pi_host"):
            print("[push] not configured (push.pi_host missing) — skipping",
                  file=sys.stderr)
        else:
            ok = push_to_pi(
                local_path,
                push_cfg["pi_host"],
                push_cfg.get("remote_tmp", "/home/pi/.dashboard.png.tmp"),
                push_cfg.get("remote_final", "/home/pi/dashboard.png"),
                ssh_key=push_cfg.get("ssh_key"),
            )
            print(f"[{datetime.now():%H:%M:%S}] pushed={ok}")


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main()
