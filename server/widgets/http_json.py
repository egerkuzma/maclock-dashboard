"""
http_json widget — universal fetcher for any JSON HTTP endpoint.

Use it to display arbitrary numbers from REST APIs (crypto prices,
stock tickers, monitoring dashboards, your own API).

Config:
    type: http_json
    label: BTC PRICE
    config:
        url: https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd
        field: bitcoin.usd       # dot-separated path in JSON response
        prefix: $                # optional, prepended to value
        suffix: ''               # optional, appended to value
        headers:                 # optional HTTP headers
            X-Api-Key: ...
"""

import requests


def _get_field(data, path):
    """Traverse nested dict/list by 'a.b.0.c' style path."""
    parts = path.split(".")
    cur = data
    for p in parts:
        if isinstance(cur, list):
            cur = cur[int(p)]
        elif isinstance(cur, dict):
            cur = cur[p]
        else:
            raise ValueError(f"cannot navigate into {type(cur)}")
    return cur


def fetch(config):
    url = config["url"]
    field = config["field"]
    prefix = config.get("prefix", "")
    suffix = config.get("suffix", "")
    headers = config.get("headers") or {}

    resp = requests.get(url, headers=headers, timeout=10)
    resp.raise_for_status()
    value = _get_field(resp.json(), field)

    # format numbers a bit if they're floats
    if isinstance(value, float):
        if value >= 1000:
            value_str = f"{value:,.0f}"
        elif value >= 1:
            value_str = f"{value:.2f}"
        else:
            value_str = f"{value:.4f}"
    else:
        value_str = str(value)

    return {
        "value": f"{prefix}{value_str}{suffix}",
        "value_color": (0, 170, 255),
    }
