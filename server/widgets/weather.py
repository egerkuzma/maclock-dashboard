"""
weather widget — current temperature via open-meteo.com (no API key needed).

Config:
    type: weather
    label: WEATHER
    config:
        latitude: 52.5170      # required
        longitude: 13.3889     # required
        units: celsius         # or fahrenheit (default: celsius)
        location_name: Berlin  # optional, shown as subtitle
"""

import requests


WEATHER_CODES = {
    0: "Clear", 1: "Clear", 2: "Cloudy", 3: "Overcast",
    45: "Fog", 48: "Fog",
    51: "Drizzle", 53: "Drizzle", 55: "Drizzle",
    61: "Rain", 63: "Rain", 65: "Heavy rain",
    71: "Snow", 73: "Snow", 75: "Heavy snow",
    80: "Showers", 81: "Showers", 82: "Heavy showers",
    95: "Storm", 96: "Storm", 99: "Storm",
}


def fetch(config):
    lat = config["latitude"]
    lon = config["longitude"]
    units = config.get("units", "celsius")
    name = config.get("location_name")

    temp_unit_param = "celsius" if units == "celsius" else "fahrenheit"
    suffix = "°C" if units == "celsius" else "°F"

    resp = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,weather_code",
            "temperature_unit": temp_unit_param,
            "timezone": "auto",
        },
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()
    cur = data["current"]
    temp = cur["temperature_2m"]
    code = cur.get("weather_code", 0)

    desc = WEATHER_CODES.get(code, "—")
    subtitle = f"{desc}"
    if name:
        subtitle = f"{name} • {desc}"

    # cool blue under freezing, green if mild, warm yellow above 25
    if (units == "celsius" and temp <= 0) or (units == "fahrenheit" and temp <= 32):
        color = (0, 170, 255)
    elif (units == "celsius" and temp >= 25) or (units == "fahrenheit" and temp >= 77):
        color = (255, 200, 0)
    else:
        color = (0, 255, 0)

    return {
        "value": f"{int(round(temp))}{suffix}",
        "value_color": color,
        "subtitle": subtitle,
    }
