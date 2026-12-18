"""POST /trips/{id}/speak: read the trip's Hindi summary aloud with Amazon Polly."""

import base64
import os

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from trip_store import load_trip
from web import json_reply

MAX_CHARACTERS = 1500  # our summaries are far shorter; this only limits the cost

polly_client = boto3.client(
    "polly",
    region_name=os.environ.get("AWS_REGION", "ap-south-1"),
    config=Config(connect_timeout=3, read_timeout=10, retries={"total_max_attempts": 2}),
)


def read_aloud(text):
    """Turn Hindi text into speech.

    In: the text. Out: the sound as MP3 bytes.
    Why: listening is easier than reading for many drivers.
    """
    response = polly_client.synthesize_speech(
        Text=text[:MAX_CHARACTERS],
        VoiceId="Kajal",
        Engine="neural",  # the more natural kind of voice
        LanguageCode="hi-IN",
        OutputFormat="mp3",
    )
    return response["AudioStream"].read()


def handler(event, context):
    """Answer with the spoken summary of one finished trip.

    In: a web request with the trip id in the address.
    Out: {"audio_base64", "format"}, or an error the page can show.
    Why: we only read our own saved summary. If visitors could send any text,
         strangers could use our Polly account for free.
    """
    item = load_trip(event["pathParameters"]["id"])
    if item is None:
        return json_reply(404, {"error": "Trip not found"})
    if item["status"] != "DONE":
        return json_reply(409, {"error": "This trip is not ready yet"})

    try:
        audio = read_aloud(item["summary"]["hi"])
    except (ClientError, BotoCoreError) as error:
        print("Polly failed:", error)  # kept in the logs, not shown to visitors
        return json_reply(502, {"error": "The voice is not available right now"})
    # JSON can only carry text, so the sound is written as base64 letters.
    return json_reply(200, {"audio_base64": base64.b64encode(audio).decode(), "format": "mp3"})
