"""Check what the web page sends before we start any work."""

from datetime import date, timedelta

from core.cities import find_city
from core.weather import LAST_LIVE_DAY

FIRST_REPLAY_DAY = date(2025, 11, 1)  # older visibility data is a placeholder (docs/day1-checks.md)
MAX_DAYS = 5


def read_date(text, name):
    """Turn "2026-12-29" into a date.

    In: the text and the field's name.
    Out: a date. A clear ValueError if the text is not a date.
    Why: the same check is needed for two fields.
    """
    try:
        return date.fromisoformat(text)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a date like 2026-12-29") from None


def check_trip(body, today):
    """Check a trip request and fill in the defaults.

    In: the JSON body as a dictionary, and today's date in India.
    Out: a clean dictionary for the workflow. For a replay, start_date is the past day.
    Why: anyone can call a public API, so we never trust the input. Each
         ValueError message is written for the traveller to read.
    """
    if not isinstance(body, dict):
        raise ValueError("Send the trip as JSON")

    origin, destination = body.get("origin"), body.get("destination")
    for city in (origin, destination):
        if not isinstance(city, str) or find_city(city) is None:
            raise ValueError("Choose both cities from the list")
    if origin == destination:
        raise ValueError("Choose two different cities")

    days = body.get("days", 1)
    if type(days) is not int or not 1 <= days <= MAX_DAYS:
        raise ValueError(f"days must be a whole number from 1 to {MAX_DAYS}")
    avoid_night = body.get("avoid_night", True)
    if type(avoid_night) is not bool:
        raise ValueError("avoid_night must be true or false")
    lang, mode = body.get("lang", "en"), body.get("mode", "live")
    if lang not in ("en", "hi"):
        raise ValueError("lang must be en or hi")

    if mode == "live":
        start = read_date(body.get("start_date"), "start_date")
        last = today + timedelta(days=LAST_LIVE_DAY)
        if not today <= start <= last:
            raise ValueError(f"Choose a start date from {today} to {last}")
    elif mode == "replay":
        start = read_date(body.get("replay_date"), "replay_date")
        last = today - timedelta(days=days + 1)  # the whole trip must be in the past
        if not FIRST_REPLAY_DAY <= start <= last:
            raise ValueError(f"Choose a replay date from {FIRST_REPLAY_DAY} to {last}")
    else:
        raise ValueError("mode must be live or replay")

    return {
        "origin": origin,
        "destination": destination,
        "start_date": start.isoformat(),
        "days": days,
        "avoid_night": avoid_night,
        "lang": lang,
        "mode": mode,
    }
