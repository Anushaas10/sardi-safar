"""GET /trips/{id}: tell the page whether the trip is ready, and return the result."""

import json
import time

from trip_store import load_trip
from web import json_reply

GIVE_UP_SECONDS = 180  # the workflow itself stops after 120 seconds
GENERAL_ERROR = "Something went wrong while planning this trip. Please try again."


def friendly_error(cause):
    """Choose an error message that is safe and useful to show.

    In: the error text saved by the workflow (usually JSON from Lambda), or None.
    Out: one sentence.
    Why: our own ValueError messages are written for travellers. Anything else
         may contain technical details, so it stays private.
    """
    try:
        details = json.loads(cause)
        if details["errorType"] == "ValueError":
            return details["errorMessage"]
    except (TypeError, ValueError, KeyError):
        pass
    return GENERAL_ERROR


def handler(event, context):
    """Answer with the current state of one trip.

    In: a web request with the trip id in the address.
    Out: {"status", "result", "error"}, or 404 if there is no such trip.
    Why: the page asks again every 2 seconds until the status is DONE or FAILED.
    """
    item = load_trip(event["pathParameters"]["id"])
    if item is None:
        return json_reply(404, {"error": "Trip not found"})

    status, result, error = item["status"], None, None
    if status == "DONE":
        result = {**json.loads(item["result"]), "summary": item["summary"]}
    elif status == "FAILED":
        error = friendly_error(item.get("error_cause"))
    elif time.time() - int(item["created_at"]) > GIVE_UP_SECONDS:
        status, error = "FAILED", GENERAL_ERROR
    return json_reply(200, {"status": status, "result": result, "error": error})
