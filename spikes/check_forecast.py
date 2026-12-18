"""Spike: does Open-Meteo's live forecast have the values our risk rules need?

Run from the project folder:  python spikes/check_forecast.py
Also proves that one request can carry several places.
"""

import json
import urllib.parse
import urllib.request
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
URL = "https://api.open-meteo.com/v1/forecast"
VARIABLES = ["visibility", "temperature_2m", "dew_point_2m", "wind_speed_10m", "snowfall", "precipitation"]
WANTED = ["delhi", "ambala", "manali"]


def fetch(cities, days):
    """Get the hourly forecast for several cities in one request.

    In: a list of city dictionaries and the number of days.
    Out: a list with one forecast per city, in the same order.
    Why: fewer requests means a faster app and less load on a free service.
    """
    query = urllib.parse.urlencode({
        "latitude": ",".join(str(city["lat"]) for city in cities),
        "longitude": ",".join(str(city["lon"]) for city in cities),
        "hourly": ",".join(VARIABLES),
        "timezone": "Asia/Kolkata",
        "forecast_days": days,
    })
    with urllib.request.urlopen(f"{URL}?{query}", timeout=30) as response:
        return json.load(response)


def main():
    """Print, for each city, how many hours have data and the range of values."""
    all_cities = json.loads((PROJECT / "backend/src/core/cities.json").read_text(encoding="utf-8"))
    cities = [city for city in all_cities if city["id"] in WANTED]
    forecasts = fetch(cities, days=16)
    print("Cities asked for:", len(cities), " Forecasts returned:", len(forecasts))

    for city, forecast in zip(cities, forecasts):
        hourly = forecast["hourly"]
        print(f"\n{city['name']} (elevation {forecast['elevation']} m, {len(hourly['time'])} hours)")
        for variable in VARIABLES:
            filled = [(t, v) for t, v in zip(hourly["time"], hourly[variable]) if v is not None]
            if not filled:
                print(f"  {variable:<15} NO DATA")
                continue
            values = [value for _, value in filled]
            print(f"  {variable:<15} {len(filled)} hours, min {min(values)}, max {max(values)}, last hour {filled[-1][0]}")


if __name__ == "__main__":
    main()
