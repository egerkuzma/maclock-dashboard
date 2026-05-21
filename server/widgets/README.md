# Widgets

A widget is a Python module under `widgets/` that exposes a single
function:

```python
def fetch(config: dict) -> dict:
    ...
```

`config` is the `config:` sub-object from your widget entry in
`config.yaml`. The function must return a dict with these keys:

| key | type | description |
|---|---|---|
| `label` | str (optional) | small grey label shown above the value. If absent, the `label:` from the widget config is used. |
| `value` | str (required) | the big main text |
| `value_color` | tuple (R, G, B) (optional) | colour of the main text. Defaults to green. |
| `subtitle` | str (optional) | small grey line under the value |

If `fetch()` raises an exception, the dashboard will catch it and
render an `ERROR` block instead of crashing — your widget can fail
gracefully.

## Bundled widgets

- **`clock`** — current time/date
- **`ping`** — ICMP latency to a host with thresholds
- **`weather`** — temperature from open-meteo.com (no API key)
- **`http_json`** — universal JSON HTTP fetcher with dot-path field
  extraction (use for crypto, stocks, custom APIs)

## Example: writing a custom widget

Create `widgets/myapp.py`:

```python
"""
myapp widget — show user count from your private API.
"""
import requests


def fetch(config):
    url = config["url"]
    resp = requests.get(url, timeout=5)
    resp.raise_for_status()
    n = resp.json()["users"]
    return {
        "value": f"{n:,}",
        "value_color": (0, 255, 0),
        "subtitle": "registered users",
    }
```

Then reference it in `config.yaml`:

```yaml
widgets:
  - type: myapp
    label: USERS
    config:
      url: https://my.api.example.com/stats
```

## Tips

- Network calls should have a `timeout=` to avoid blocking the
  dashboard refresh.
- If your widget is slow (heavy API call, expensive computation),
  cache the result. The dashboard runs from cron and can run as
  often as once a minute.
- `value_color` is a `(R, G, B)` tuple in 0-255 range, like Pillow uses.
