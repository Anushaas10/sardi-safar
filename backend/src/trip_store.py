"""Save and read trips in the DynamoDB table Trips."""

import json
import os
import time

import boto3

KEEP_SECONDS = 7 * 24 * 60 * 60  # 7 days

dynamodb = boto3.resource("dynamodb", region_name=os.environ.get("AWS_REGION", "ap-south-1"))


def trips_table():
    """Get the Trips table; its real name comes from template.yaml."""
    return dynamodb.Table(os.environ["TRIPS_TABLE"])


def create_trip(trip_id, request):
    """Save a new trip with the status RUNNING.

    In: the trip's id and the checked request.
    Out: nothing.
    Why: the page can start asking about the trip straight away.
    """
    now = int(time.time())
    trips_table().put_item(Item={
        "trip_id": trip_id,
        "status": "RUNNING",
        "request": json.dumps(request),
        "created_at": now,
        "expires_at": now + KEEP_SECONDS,
    })


def save_result(trip_id, result):
    """Add the scored result to a trip.

    In: the trip's id and the result dictionary.
    Out: nothing.
    Why: the result is stored here, so the workflow only carries a few facts.
    """
    trips_table().update_item(
        Key={"trip_id": trip_id},
        UpdateExpression="SET #result = :result",
        ExpressionAttributeNames={"#result": "result"},
        ExpressionAttributeValues={":result": json.dumps(result, ensure_ascii=False)},
    )


def load_trip(trip_id):
    """Read one trip.

    In: the trip's id.
    Out: the saved item, or None if there is no such trip.
    Why: the page asks for this every 2 seconds until the trip is done.
    """
    return trips_table().get_item(Key={"trip_id": trip_id}, ConsistentRead=True).get("Item")
