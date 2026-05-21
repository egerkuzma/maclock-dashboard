"""
clock widget — show current time as the main value.

Config:
    type: clock
    config:
        format: "%H:%M"          # main value strftime (default: "%H:%M")
        subtitle_format: "%A, %d %B"  # subtitle strftime (default: "%A, %d %B")
"""

from datetime import datetime


def fetch(config):
    main_fmt = config.get("format", "%H:%M")
    sub_fmt = config.get("subtitle_format", "%A, %d %B")
    now = datetime.now()
    return {
        "value": now.strftime(main_fmt),
        "value_color": (0, 255, 0),
        "subtitle": now.strftime(sub_fmt),
    }
