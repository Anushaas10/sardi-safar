"""Tests for the speak Lambda, with Polly replaced by a fake."""

import base64
import io
import json

import pytest
from botocore.exceptions import ClientError

from handlers import speak


class FakePolly:
    def __init__(self, error=None):
        self.calls, self.error = [], error

    def synthesize_speech(self, **request):
        self.calls.append(request)
        if self.error:
            raise self.error
        return {"AudioStream": io.BytesIO(b"mp3 bytes")}


def ask(monkeypatch, item, polly):
    monkeypatch.setattr(speak, "load_trip", lambda trip_id: item)
    monkeypatch.setattr(speak, "polly_client", polly)
    # The body must be ignored: visitors may not choose the text.
    reply = speak.handler({"pathParameters": {"id": "t_1"}, "body": '{"text": "free speech"}'}, None)
    return reply["statusCode"], json.loads(reply["body"])


def test_reads_the_saved_hindi_summary(monkeypatch):
    polly = FakePolly()
    status, body = ask(monkeypatch, {"status": "DONE", "summary": {"en": "Hi", "hi": "नमस्ते"}}, polly)
    assert status == 200 and body["format"] == "mp3"
    assert base64.b64decode(body["audio_base64"]) == b"mp3 bytes"
    assert (polly.calls[0]["Text"], polly.calls[0]["LanguageCode"]) == ("नमस्ते", "hi-IN")


@pytest.mark.parametrize("item, expected", [(None, 404), ({"status": "RUNNING"}, 409), ({"status": "FAILED"}, 409)])
def test_nothing_is_spoken_without_a_finished_trip(monkeypatch, item, expected):
    polly = FakePolly()
    assert ask(monkeypatch, item, polly)[0] == expected
    assert polly.calls == []


def test_very_long_text_is_cut(monkeypatch):
    polly = FakePolly()
    ask(monkeypatch, {"status": "DONE", "summary": {"hi": "क" * 5000}}, polly)
    assert len(polly.calls[0]["Text"]) == speak.MAX_CHARACTERS


def test_polly_error_is_friendly_and_private(monkeypatch):
    error = ClientError({"Error": {"Code": "Denied", "Message": "secret detail"}}, "SynthesizeSpeech")
    status, body = ask(monkeypatch, {"status": "DONE", "summary": {"hi": "क"}}, FakePolly(error))
    assert status == 502 and "secret" not in body["error"]
