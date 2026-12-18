"""GET /health: a tiny reply that proves the API and Lambda are working."""

import json


def handler(event, context):
    """Answer "ok" to anyone who asks.

    In: event (the web request from API Gateway) and context (details about this
        run). Lambda always passes both; we need neither here.
    Out: a web reply with status 200 and a small JSON body.
    Why: if something breaks later, this shows whether the basics still work.
    """
    print("Health check called")  # print() goes to CloudWatch Logs
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"status": "ok", "service": "sardi-safar"}),
    }
