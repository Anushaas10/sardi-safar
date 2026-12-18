"""Save and read forecasts in the DynamoDB table ForecastCache.

This file is outside core/ because it uses AWS, and core/ never does.
"""

import json
import os
import time

import boto3

KEEP_SECONDS = {"live": 60 * 60, "replay": 30 * 24 * 60 * 60}  # 1 hour, 30 days
SPARE_SECONDS = 5 * 60  # do not reuse an item that is about to expire
MAX_KEYS_PER_READ = 100  # DynamoDB's limit for BatchGetItem
MAX_TRIES = 5

dynamodb = boto3.resource("dynamodb", region_name=os.environ.get("AWS_REGION", "ap-south-1"))


def make_key(point, first, last, mode):
    """Build the label for one saved forecast.

    In: a point, first and last date, "live" or "replay".
    Out: text such as "live#30.73,76.78#2026-12-29#2027-01-01".
    Why: the same place and dates must always give the same key.
    """
    return f"{mode}#{point['lat']:.2f},{point['lon']:.2f}#{first.isoformat()}#{last.isoformat()}"


def read_forecasts(keys, only_fresh=True):
    """Read several saved forecasts in as few requests as possible.

    In: a list of keys, and whether to skip items that are about to expire.
    Out: {key: forecast} for the items found. Missing ones are left out.
    Why: BatchGetItem reads up to 100 items in one request.
    """
    table = os.environ["FORECAST_TABLE"]
    unique = list(dict.fromkeys(keys))  # DynamoDB rejects repeated keys
    items = []
    for start in range(0, len(unique), MAX_KEYS_PER_READ):
        part = unique[start:start + MAX_KEYS_PER_READ]
        # ConsistentRead makes sure we see items saved a moment ago.
        request = {table: {"Keys": [{"pk": key} for key in part], "ConsistentRead": True}}
        for attempt in range(MAX_TRIES):
            answer = dynamodb.batch_get_item(RequestItems=request)
            items.extend(answer["Responses"].get(table, []))
            request = answer.get("UnprocessedKeys")
            if not request:
                break
            time.sleep(0.1 * 2 ** attempt)  # DynamoDB was busy: wait, then ask for the rest
        else:
            raise RuntimeError("DynamoDB stayed too busy to return every forecast")

    # TTL deletion can be days late, so we check the time ourselves as well.
    still_good = time.time() + SPARE_SECONDS
    return {
        item["pk"]: json.loads(item["forecast"])
        for item in items
        if not only_fresh or item["expires_at"] > still_good
    }


def save_forecasts(forecasts, mode):
    """Save several forecasts.

    In: {key: forecast} and "live" or "replay".
    Out: nothing.
    Why: the scoring step reads them later, and other trips can reuse them.
    """
    expires_at = int(time.time()) + KEEP_SECONDS[mode]
    with dynamodb.Table(os.environ["FORECAST_TABLE"]).batch_writer() as batch:
        for key, forecast in forecasts.items():
            # Stored as JSON text, because DynamoDB does not accept Python decimals like 7.4.
            batch.put_item(Item={"pk": key, "forecast": json.dumps(forecast), "expires_at": expires_at})
