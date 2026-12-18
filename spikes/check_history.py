"""Spike: can we get past forecasts, so the app can replay a real foggy day?

Run from the project folder:  python spikes/check_history.py
Compares Amritsar on 25 December in two winters, because visibility for the
older winter turned out to be a fixed placeholder number, not real data.
"""

import json
import urllib.parse
import urllib.request
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
URL = "https://historical-forecast-api.open-meteo.com/v1/forecast"
DAYS = ["2023-12-25", "2025-12-25"]


def fetch_day(city, day):
    """Get one past day of hourly forecasts for one city.

    In: a city dictionary and a date as YYYY-MM-DD.
    Out: the "hourly" part of the Open-Meteo answer.
    Why: replay mode will use this same service.
    """
    query = urllib.parse.urlencode({
        "latitude": city["lat"],
        "longitude": city["lon"],
        "hourly": "visibility,temperature_2m,dew_point_2m,wind_speed_10m",
        "timezone": "Asia/Kolkata",
        "start_date": day,
        "end_date": day,
    })
    with urllib.request.urlopen(f"{URL}?{query}", timeout=30) as response:
        return json.load(response)["hourly"]


def main():
    """Print every hour from midnight to noon; 08:00 is the hour we care about."""
    cities = json.loads((PROJECT / "backend/src/core/cities.json").read_text(encoding="utf-8"))
    amritsar = next(city for city in cities if city["id"] == "amritsar")

    for day in DAYS:
        hourly = fetch_day(amritsar, day)
        print("\nAmritsar,", day)
        print("hour   visibility_m  temp_minus_dew_C  wind_kmh")
        for hour in range(0, 13):
            gap = round(hourly["temperature_2m"][hour] - hourly["dew_point_2m"][hour], 1)
            mark = "  <- 08:00" if hour == 8 else ""
            print(f"{hour:02d}:00  {hourly['visibility'][hour]!s:<13} {gap:<17} {hourly['wind_speed_10m'][hour]}{mark}")
        if len(set(hourly["visibility"])) == 1:
            print("WARNING: visibility never changes, so it is not real data for this day.")


if __name__ == "__main__":
    main()
