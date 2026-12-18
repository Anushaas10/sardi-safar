"""Test for the health check."""

import json

from handlers.health import handler


def test_health_says_ok():
    reply = handler({}, None)
    assert reply["statusCode"] == 200
    assert json.loads(reply["body"])["status"] == "ok"
