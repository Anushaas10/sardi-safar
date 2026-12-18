"""Workflow step 2: make sure one batch of points has its weather saved."""

from datetime import date

from core.weather import date_range, fetch_forecasts
from forecast_cache import make_key, read_forecasts, save_forecasts


def handler(event, context):
    """Get the weather for one batch of points, using saved copies if possible.

    In: {"points": [...], "start_date": "2026-12-29", "days": 3, "mode": "live"}.
    Out: {"keys": one database key per point, in order, "from_cache": how many were reused}.
    Why: the workflow runs this for several batches at the same time. It returns
         only keys, because the workflow cannot carry all the weather data.
    """
    points, mode = event["points"], event["mode"]
    first, last = date_range(date.fromisoformat(event["start_date"]), event["days"], mode)

    keys = [make_key(point, first, last, mode) for point in points]
    saved = read_forecasts(keys)

    # Two very close points can share a key, so a dictionary keeps just one of them.
    missing = {key: point for key, point in zip(keys, points) if key not in saved}
    if missing:
        forecasts = fetch_forecasts(list(missing.values()), first, last, mode)
        save_forecasts(dict(zip(missing, forecasts)), mode)

    reused = sum(key in saved for key in keys)
    print(f"{len(keys)} points: {reused} from cache, {len(missing)} from Open-Meteo")
    return {"keys": keys, "from_cache": reused}
