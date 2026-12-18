"""Workflow step 3: read the saved weather, score every departure and save the result."""

from datetime import date, datetime

from core.planner import plan_trip
from core.weather import IST
from forecast_cache import read_forecasts
from place_names import name_places
from trip_store import save_result


def add_place_names(result, points, origin, destination):
    """Fill in the place names on the route strip and the worst stretches.

    In: the result from plan_trip, the points, and the two city names.
    Out: nothing; it changes the result.
    Why: we name only a few points, because each lookup costs a little.
    """
    strip, worst = result["strip"], result["worst"]
    middle = []
    if strip:
        strip[0]["place"], strip[-1]["place"] = origin, destination
        if len(strip) >= 8:
            middle = [len(strip) // 4, len(strip) // 2, len(strip) * 3 // 4]

    names = name_places([points[index] for index in middle] + worst)
    for index, name in zip(middle, names):
        strip[index]["place"] = name
    for stretch, name in zip(worst, names[len(middle):]):
        stretch["place"] = name


def handler(event, context):
    """Turn the route and the saved weather into the final answer.

    In: the trip, plus "route" and "forecasts" from the earlier steps.
    Out: only the facts the summary needs. The full result goes to DynamoDB.
    Why: this is where the brain from Step 3 runs.
    """
    route = event["route"]
    points = [point for batch in route["batches"] for point in batch]
    keys = [key for batch in event["forecasts"] for key in batch["keys"]]

    saved = read_forecasts(keys, only_fresh=False)  # saved seconds ago, so age does not matter
    if any(key not in saved for key in keys):
        raise RuntimeError("Some saved forecasts are missing")

    now = datetime.now(IST)
    result = plan_trip(
        points,
        [saved[key] for key in keys],
        route["duration_h"],
        date.fromisoformat(event["start_date"]),
        event["days"],
        event["avoid_night"],
        not_before=now.replace(tzinfo=None) if event["mode"] == "live" else None,
    )
    add_place_names(result, points, route["origin_name"], route["destination_name"])

    result["trip"] = {
        "origin": route["origin_name"],
        "destination": route["destination_name"],
        "distance_km": route["distance_km"],
        "duration_h": route["duration_h"],
        "mode": event["mode"],
    }
    result["road"] = route["road"]
    result["generated_at"] = now.isoformat(timespec="minutes")
    save_result(event["trip_id"], result)

    print(event["trip_id"], "best:", result["best"])
    return {name: result[name] for name in ("trip", "best", "worst", "checklist")}
