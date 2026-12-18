"""POST /trips: check the request, save a new trip and start the workflow."""

import json
import os
import uuid
from datetime import datetime

import boto3

from core.trip_request import check_trip
from core.weather import IST
from trip_store import create_trip
from web import json_reply

workflow_client = boto3.client("stepfunctions", region_name=os.environ.get("AWS_REGION", "ap-south-1"))


def handler(event, context):
    """Start planning a trip.

    In: a web request whose body is the trip as JSON.
    Out: 202 with the new trip_id, or 400 with a message if the request is wrong.
    Why: planning takes a few seconds, so we answer at once and work in the background.
    """
    try:
        body = json.loads(event.get("body") or "")
        trip = check_trip(body, datetime.now(IST).date())
    except json.JSONDecodeError:
        return json_reply(400, {"error": "Send the trip as JSON"})
    except ValueError as error:
        return json_reply(400, {"error": str(error)})

    trip_id = "t_" + uuid.uuid4().hex  # random, so nobody can guess another trip
    create_trip(trip_id, trip)
    workflow_client.start_execution(
        stateMachineArn=os.environ["STATE_MACHINE_ARN"],
        name=trip_id,  # the same name in the console makes a run easy to find
        input=json.dumps({"trip_id": trip_id, **trip}),
    )
    print("Started", trip_id)
    return json_reply(202, {"trip_id": trip_id})
