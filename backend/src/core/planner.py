"""The planner: score every departure time and pick the least risky one.

All times are Indian time (IST), kept as plain datetimes without a timezone.
A forecast is what Open-Meteo returns for one place:
{"elevation": 218.0, "hourly": {"time": ["2026-12-29T00:00", ...], "visibility": [...], ...}}
"""

from datetime import datetime, time, timedelta

from core.checklist import build_checklist
from core.geo import STEP_KM
from core.risk import point_risk

DEPARTURE_HOURS = range(4, 23, 2)  # 04:00, 06:00, ... 22:00
NIGHT_START = time(22, 0)
NIGHT_END = time(5, 0)
WEIGHT = [0, 1, 3, 10]  # penalty for risk levels 0, 1, 2, 3
MAX_WORST_STRETCHES = 3


def departure_options(start_date, days):
    """List every departure time we will compare.

    In: the first date and how many days.
    Out: datetimes, every 2 hours from 04:00 to 22:00 on each day.
    Why: these are the choices the traveller can pick from.
    """
    return [
        datetime.combine(start_date + timedelta(days=day), time(hour))
        for day in range(days)
        for hour in DEPARTURE_HOURS
    ]


def drives_at_night(depart, arrive):
    """Check whether any part of the drive falls between 22:00 and 05:00.

    In: departure and arrival datetimes.
    Out: True or False.
    Why: the "avoid night driving" switch drops these options.
    """
    # Start one day early, because last night may still be going on at 04:00.
    day = depart.date() - timedelta(days=1)
    while day <= arrive.date():
        night_start = datetime.combine(day, NIGHT_START)
        night_end = datetime.combine(day + timedelta(days=1), NIGHT_END)
        if depart < night_end and arrive > night_start:
            return True
        day += timedelta(days=1)
    return False


def arrival_hour(depart, km, total_km, duration_h):
    """Work out when the traveller reaches a point, to the nearest hour.

    In: departure time, distance so far, total distance (km), total duration (hours).
    Out: a datetime on a whole hour.
    Why: forecasts are hourly, so we need to know which hour to look at.
    """
    share = km / total_km if total_km else 0
    exact = depart + timedelta(hours=share * duration_h)
    return (exact + timedelta(minutes=30)).replace(minute=0, second=0, microsecond=0)


def weather_by_hour(forecast):
    """Rearrange one forecast so we can look up any hour directly.

    In: one forecast in the Open-Meteo shape.
    Out: {"2026-12-29T06:00": {"visibility": 400, ...}, ...}.
    Why: Open-Meteo gives separate long lists; we need all values for one hour.
    """
    hourly = forecast["hourly"]
    names = [name for name in hourly if name != "time"]
    return {hour: {name: hourly[name][i] for name in names} for i, hour in enumerate(hourly["time"])}


LABEL_ORDER = ["Safe", "Careful", "Avoid"]  # safest first


def label_for(levels):
    """Turn risk levels into one word.

    In: a list of levels (0 to 3).
    Out: "Avoid", "Careful" or "Safe".
    Why: a word is easier to act on than a score.
    """
    worst = max(levels)
    if worst == 3:
        return "Avoid"
    if worst == 2:
        return "Careful"
    return "Safe"


def score_option(depart, points, elevations, hours, duration_h):
    """Score one departure time over the whole route.

    In: departure time, sample points, and for each point its elevation and
        hour-by-hour weather, plus the total duration in hours.
    Out: a dictionary with score, label, km at risk and details of every stop,
         or None if the forecast does not cover the whole drive.
    Why: this number is what lets us compare departure times fairly.
    """
    total_km = points[-1]["km"]
    stops = []
    for point, elevation, by_hour in zip(points, elevations, hours):
        eta = arrival_hour(depart, point["km"], total_km, duration_h)
        weather = by_hour.get(eta.strftime("%Y-%m-%dT%H:%M"))
        # No temperature means no forecast for that hour. Never call that "Safe".
        if weather is None or weather.get("temperature_2m") is None:
            return None
        risk = point_risk(weather, elevation, eta.hour)
        stops.append({**point, **risk, "eta": eta, "temperature": weather["temperature_2m"]})

    levels = [stop["level"] for stop in stops]
    return {
        "depart": depart,
        "score": sum(WEIGHT[level] * STEP_KM for level in levels),
        "label": label_for(levels),
        "high_km": levels.count(3) * STEP_KM,
        "medium_km": levels.count(2) * STEP_KM,
        "stops": stops,
    }


def best_option(options):
    """Pick the winner: the safest label, then the lowest score, then the earliest.

    In: a list of scored options.
    Out: the best one, or None if the list is empty.
    Why: this is the app's main answer. By score alone, 20 km of dense fog (200)
         would beat 80 km of moderate fog (240), so the label is compared first.
    """
    return min(
        options,
        key=lambda option: (LABEL_ORDER.index(option["label"]), option["score"], option["depart"]),
        default=None,
    )


def build_grid(options):
    """Group the scored options by day for the best-day grid.

    In: scored options in time order.
    Out: [{"date": "2026-12-29", "slots": [{"hour": 6, "label": "Safe", "score": 0}]}].
    Why: the page shows one row per day. Dropped options simply do not appear.
    """
    days = {}
    for option in options:
        slot = {"hour": option["depart"].hour, "label": option["label"], "score": option["score"]}
        days.setdefault(option["depart"].date().isoformat(), []).append(slot)
    return [{"date": date, "slots": slots} for date, slots in days.items()]


def build_strip(option):
    """List the risk at each point of one trip for the route strip.

    In: one scored option.
    Out: one small dictionary per point. "place" is filled in later with AWS.
    Why: the page draws this as a coloured bar, and as tappable dots on the map.
    """
    return [
        {
            "km": s["km"], "lat": s["lat"], "lon": s["lon"],
            "level": s["level"], "kind": s["kind"], "temp": round(s["temperature"]),
            "eta": s["eta"].strftime("%H:%M"), "place": None,
        }
        for s in option["stops"]
    ]


def format_hours(first, last):
    """Write a range of hours the way people say it.

    In: two hours from 0 to 23.
    Out: text such as "5–8 AM", "11 AM–2 PM" or "6 AM".
    Why: travellers read this, so it should not look like computer output.
    """
    def parts(hour):
        return str(hour % 12 or 12), "AM" if hour < 12 else "PM"

    (first_number, first_half), (last_number, last_half) = parts(first), parts(last)
    if first == last:
        return f"{first_number} {first_half}"
    if first_half == last_half and first != 0:  # "12 AM–10 AM" is clearer than "12–10 AM"
        return f"{first_number}–{last_number} {last_half}"
    return f"{first_number} {first_half}–{last_number} {last_half}"


def worst_stretches(options, limit=MAX_WORST_STRETCHES):
    """Find the most dangerous parts of the road across all departure times.

    In: scored options and how many stretches to return.
    Out: stretches with kind, level, date, hours and km range, worst first.
    Why: it explains what the recommended time helps the traveller avoid.
    """
    # Step 1: for each day and danger, note which points are risky, how much and when.
    risky = {}
    for option in options:
        for index, stop in enumerate(option["stops"]):
            if stop["level"] >= 2:
                group = risky.setdefault((stop["eta"].date(), stop["kind"]), {})
                group.setdefault(index, []).append(stop)

    # Step 2: join neighbouring points into one stretch.
    stretches = []
    for (date, kind), by_index in risky.items():
        run = []
        for index in sorted(by_index):
            if run and index != run[-1] + 1:
                stretches.append(describe_stretch(date, kind, [by_index[i] for i in run]))
                run = []
            run.append(index)
        stretches.append(describe_stretch(date, kind, [by_index[i] for i in run]))

    # Step 3: worst first, skipping the same piece of road on another day.
    stretches.sort(key=lambda s: (-s["level"], s["km_from"] - s["km_to"], s["date"], s["km_from"]))
    chosen = []
    for stretch in stretches:
        repeated = any(
            stretch["kind"] == other["kind"]
            and stretch["km_from"] <= other["km_to"]
            and other["km_from"] <= stretch["km_to"]
            for other in chosen
        )
        if not repeated:
            chosen.append(stretch)
    return chosen[:limit]


def hours_around(hour, risky_hours):
    """Find the one spell of bad hours that includes a given hour.

    In: the hour to start from, and all the risky hours that day.
    Out: the first and last hour of that spell.
    Why: fog at 6 AM and again at 11 PM is two spells, not one all-day fog.
         Departures are 2 hours apart, so a gap of 2 hours is the same spell.
    """
    first = last = hour
    for other in sorted(risky_hours):
        if last < other <= last + 2:
            last = other
    for other in sorted(risky_hours, reverse=True):
        if first - 2 <= other < first:
            first = other
    return first, last


def describe_stretch(date, kind, stops_per_point):
    """Summarise one risky stretch of road.

    In: the date, the danger, and for each neighbouring point its risky stops.
    Out: one dictionary. lat and lon mark the worst point, so AWS can name it later.
    Why: keeps worst_stretches() short enough to read.
    """
    stops = [stop for stops in stops_per_point for stop in stops]
    worst = max(stops, key=lambda stop: stop["level"])
    first, last = hours_around(worst["eta"].hour, {s["eta"].hour for s in stops if s["level"] == worst["level"]})
    return {
        "place": None,
        "kind": kind,
        "level": worst["level"],
        "date": date.isoformat(),
        "hours": format_hours(first, last),
        "hour_from": first,
        "hour_to": last,
        "km_from": stops[0]["km"],
        "km_to": stops[-1]["km"],
        "lat": worst["lat"],
        "lon": worst["lon"],
    }


def plan_trip(points, forecasts, duration_h, start_date, days, avoid_night, not_before=None):
    """Run the whole brain: compare every departure and build the result.

    In: sample points, one forecast per point in the same order, drive time in
        hours, first date, number of days, the night switch, and optionally the
        current time, so we never suggest leaving in the past.
    Out: {"best", "grid", "strip", "worst", "checklist"}. "best" is None when no
         departure time fits.
    Why: the ScoreTrip Lambda only needs to call this one function.
    """
    if len(points) != len(forecasts):
        raise ValueError("Each point needs exactly one forecast")

    elevations = [forecast.get("elevation") for forecast in forecasts]
    hours = [weather_by_hour(forecast) for forecast in forecasts]

    options = []
    for depart in departure_options(start_date, days):
        if not_before and depart < not_before:
            continue
        if avoid_night and drives_at_night(depart, depart + timedelta(hours=duration_h)):
            continue
        option = score_option(depart, points, elevations, hours, duration_h)
        if option:
            options.append(option)

    best = best_option(options)
    if best is None:
        return {"best": None, "grid": [], "strip": [], "worst": [], "checklist": []}

    return {
        "best": {
            "depart": best["depart"].strftime("%Y-%m-%dT%H:%M") + "+05:30",
            "label": best["label"],
            "score": best["score"],
            "high_km": best["high_km"],
            "medium_km": best["medium_km"],
        },
        "grid": build_grid(options),
        "strip": build_strip(best),
        "worst": worst_stretches(options),
        "checklist": build_checklist(
            min(stop["temperature"] for stop in best["stops"]),
            max(stop["fog"] for stop in best["stops"]),
            max(stop["snow"] for stop in best["stops"]),
        ),
    }
