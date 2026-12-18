"""Small helper shared by the functions that answer web requests."""

import json


def json_reply(status, body):
    """Build a web reply in the shape API Gateway expects.

    In: an HTTP status code (200 = OK, 400 = bad request...) and a dictionary.
    Out: the reply.
    Why: every web function answers in the same way.
    """
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body, ensure_ascii=False),
    }
