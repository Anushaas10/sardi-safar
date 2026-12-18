"""Backtest: would our risk rules have warned about real past fog and snow?

Run from the project folder:  python backtest/run_backtest.py

Only rows of candidates.csv that a person checked against the source
(checked_by_me = yes) are used. The scoring rules below were written before the
first run and must not be changed to make the result look better.
"""

import csv
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend" / "src"))  # so we test the app's own rules

from core.risk import point_risk  # noqa: E402
from core.weather import fetch_forecasts  # noqa: E402

CANDIDATES = ROOT / "backtest" / "candidates.csv"
EVENTS = ROOT / "backtest" / "events.csv"
RESULT = ROOT / "frontend" / "backtest.json"
COLUMNS = ["date", "hour", "place", "lat", "lon", "type", "observed", "source_url", "is_control"]
HIGH, MEDIUM = 3, 2


def checked_rows(path):
    """Read the rows a person has checked.

    In: the candidates file. Out: a list of dictionaries.
    Why: we never score a row nobody has compared with its source.
    """
    with open(path, encoding="utf-8-sig", newline="") as file:
        return [row for row in csv.DictReader(file) if row["checked_by_me"].strip().lower() == "yes"]


def report_window(row):
    """Work out which hours the source is talking about.

    In: one row. Out: (first hour, last hour) as datetimes.
    Why: IMD's daily reports cover the 24 hours up to 08:30 (hour = 8). Other
         sources only name the day (hour is empty), so we use the whole day.
    """
    day = datetime.combine(date.fromisoformat(row["date"]), datetime.min.time())
    if row["hour"]:
        last = day + timedelta(hours=int(row["hour"]))
        return last - timedelta(hours=23), last
    return day, day + timedelta(hours=23)


def highest_level(forecast, row):
    """Find the worst fog (or snow) level our rules give in the window.

    In: one place's forecast, and the row. Out: a level from 0 to 3.
    Why: the source says the danger happened, but not in which hour.
    """
    first, last = report_window(row)
    hourly, levels = forecast["hourly"], []
    for index, text in enumerate(hourly["time"]):
        moment = datetime.fromisoformat(text)
        if first <= moment <= last:
            weather = {name: values[index] for name, values in hourly.items() if name != "time"}
            levels.append(point_risk(weather, forecast["elevation"], moment.hour)[row["type"]])
    if not levels:
        raise ValueError(f"No forecast hours for {row['place']} on {row['date']}")
    return max(levels)


def score_day(rows):
    """Get the past forecast for every row of one date and grade it.

    In: rows that share a date. Out: [(row, level), ...].
    Why: one request can cover many places, so this is quick and polite.
    """
    day = date.fromisoformat(rows[0]["date"])
    points = [{"lat": row["lat"], "lon": row["lon"]} for row in rows]
    forecasts = fetch_forecasts(points, day - timedelta(days=1), day, "replay")
    return [(row, highest_level(forecast, row)) for row, forecast in zip(rows, forecasts)]


def summarise(scored):
    """Count the hits and the false alarms.

    In: [(row, level), ...]. Out: the numbers shown on the page.
    Why: a hit rate means little without the false alarms next to it.
    """
    events = [level for row, level in scored if row["is_control"] != "yes"]
    clear = [level for row, level in scored if row["is_control"] == "yes"]
    return {
        "events": len(events),
        "events_high": sum(level >= HIGH for level in events),      # "Avoid"
        "events_warned": sum(level >= MEDIUM for level in events),  # "Avoid" or "Careful"
        "clear_days": len(clear),
        "clear_high": sum(level >= HIGH for level in clear),
        "clear_warned": sum(level >= MEDIUM for level in clear),
        "rows": [{"date": row["date"], "place": row["place"], "type": row["type"], "observed": row["observed"],
                  "source_url": row["source_url"], "is_control": row["is_control"] == "yes", "level": level}
                 for row, level in scored],
    }


def main():
    """Score every checked row, save the files and print the result."""
    rows = checked_rows(CANDIDATES)
    if not rows:
        print("No checked rows yet. Write yes in the last column of backtest/candidates.csv first.")
        return 1

    days = {}
    for row in rows:
        days.setdefault(row["date"], []).append(row)
    with ThreadPoolExecutor(max_workers=4) as pool:
        scored = [pair for day in pool.map(score_day, days.values()) for pair in day]

    with open(EVENTS, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    result = summarise(scored)
    RESULT.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    for row, level in scored:
        print(row["date"], f"{row['place']:<12}", f"{row['type']:<5}", "clear" if row["is_control"] == "yes" else "event", level)
    print(f"Fog or snow days: {result['events']}, high risk shown on {result['events_high']}, "
          f"any warning on {result['events_warned']}")
    print(f"Clear days: {result['clear_days']}, high risk shown on {result['clear_high']}, "
          f"any warning on {result['clear_warned']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
