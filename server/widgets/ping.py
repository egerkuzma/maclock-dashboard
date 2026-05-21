"""
ping widget — measure ICMP latency to a host and show colour-coded result.

Config:
    type: ping
    label: VPN PING
    config:
        host: 8.8.8.8         # required, IP or hostname
        count: 5              # ping count (default: 5)
        warn_ms: 100          # yellow above this (default: 100)
        bad_ms: 250           # red above this (default: 250)
"""

import re
import subprocess


def fetch(config):
    host = config["host"]
    count = int(config.get("count", 5))
    warn_ms = float(config.get("warn_ms", 100))
    bad_ms = float(config.get("bad_ms", 250))

    try:
        result = subprocess.run(
            ["ping", "-c", str(count), "-W", "2", host],
            capture_output=True, text=True, timeout=count * 3,
        )
        if result.returncode != 0:
            return {
                "value": "OFFLINE",
                "value_color": (255, 0, 0),
                "subtitle": f"to {host}",
            }
        # parse average from rtt min/avg/max/mdev line
        match = re.search(r"= [\d.]+/([\d.]+)/", result.stdout)
        if not match:
            return {
                "value": "?",
                "value_color": (140, 140, 140),
                "subtitle": f"to {host}",
            }
        avg = float(match.group(1))
    except (subprocess.TimeoutExpired, subprocess.CalledProcessError, Exception):
        return {
            "value": "TIMEOUT",
            "value_color": (255, 0, 0),
            "subtitle": f"to {host}",
        }

    if avg > bad_ms:
        color = (255, 0, 0)
    elif avg > warn_ms:
        color = (255, 200, 0)
    else:
        color = (0, 255, 0)

    return {
        "value": f"{int(avg)} ms",
        "value_color": color,
        "subtitle": f"to {host}",
    }
