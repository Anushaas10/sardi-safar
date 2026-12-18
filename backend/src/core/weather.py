"""Get hourly weather from Open-Meteo: live forecasts, or past ones for replay."""

import json
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

URLS = {
    "live": "https://api.open-meteo.com/v1/forecast",
    "replay": "https://historical-forecast-api.open-meteo.com/v1/forecast",
}
VARIABLES = ["visibility", "temperature_2m", "dew_point_2m", "wind_speed_10m", "snowfall", "precipitation"]
IST = timezone(timedelta(hours=5, minutes=30))
LAST_LIVE_DAY = 15  # live forecasts cover today plus 15 more days


def date_range(start_date, days, mode, today=None):
    """Work out which days of weather a trip needs.

    In: first departure date, number of days, "live" or "replay", and
        optionally today's date (tests use this).
    Out: (first date, last date).
    Why: a late departure arrives the next day, so we need one extra day. Live
         forecasts also stop 15 days ahead, and asking for more is an error.
    """
    last = start_date + timedelta(days=days)
    if mode == "live":
        today = today or datetime.now(IST).date()
        limit = today + timedelta(days=LAST_LIVE_DAY)
        if start_date > limit:
            raise ValueError(f"The forecast only reaches {limit.isoformat()}")
        last = min(last, limit)
    return start_date, last


def build_url(points, first, last, mode):
    """Write the web address for one weather request.

    In: points with lat and lon, first and last date, "live" or "replay".
    Out: the full address as text.
    Why: one request can ask about many places at once, which is faster.
    """
    query = urllib.parse.urlencode({
        "latitude": ",".join(str(point["lat"]) for point in points),
        "longitude": ",".join(str(point["lon"]) for point in points),
        "hourly": ",".join(VARIABLES),
        "timezone": "Asia/Kolkata",
        "start_date": first.isoformat(),
        "end_date": last.isoformat(),
    })
    return f"{URLS[mode]}?{query}"


def fetch_forecasts(points, first, last, mode):
    """Get the weather for several points in one request.

    In: points with lat and lon, first and last date, "live" or "replay".
    Out: one {"elevation", "hourly"} dictionary per point, in the same order.
    Why: this is the only place in the app that talks to Open-Meteo.
    """
    try:
        with urllib.request.urlopen(build_url(points, first, last, mode), timeout=20) as response:
            answer = json.load(response)
    except urllib.error.HTTPError as error:
        # Open-Meteo explains the problem in the reply, so keep that text.
        reason = error.read().decode("utf-8", "replace")[:200]
        raise RuntimeError(f"Open-Meteo error {error.code}: {reason}") from error

    # One place comes back as a dictionary, several as a list.
    places = answer if isinstance(answer, list) else [answer]
    if len(places) != len(points):
        raise RuntimeError(f"Asked for {len(points)} places but got {len(places)}")
    return [{"elevation": place["elevation"], "hourly": place["hourly"]} for place in places]
