"""Spike: can this AWS account call the Nova Lite model on Amazon Bedrock?

Run from the project folder:  python spikes/check_bedrock.py
"""

import time

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

REGION = "ap-south-1"
MODEL_ID = "apac.amazon.nova-lite-v1:0"

# Give up quickly instead of hanging if something is wrong.
FAST_FAIL = Config(connect_timeout=5, read_timeout=30, retries={"total_max_attempts": 2})


def ask_model(question):
    """Send one question to the model.

    In: the question as text.
    Out: the full Bedrock response (a dictionary).
    Why: one small call proves that access, quota and region all work.
    """
    client = boto3.client("bedrock-runtime", region_name=REGION, config=FAST_FAIL)
    return client.converse(
        modelId=MODEL_ID,
        messages=[{"role": "user", "content": [{"text": question}]}],
        inferenceConfig={"temperature": 0.2, "maxTokens": 200},
    )


def main():
    """Ask for one English and one Hindi sentence, then print a short result."""
    question = (
        "Write one short sentence in English, then the same sentence in Hindi: "
        "dense fog is likely near Ambala early in the morning."
    )
    started = time.time()
    try:
        response = ask_model(question)
    except (ClientError, BotoCoreError) as error:
        print("FAILED:", error)
        return 1

    print("OK: the model answered in", round(time.time() - started, 1), "seconds")
    print(response["output"]["message"]["content"][0]["text"])
    print("Tokens used:", response["usage"]["inputTokens"], "in,", response["usage"]["outputTokens"], "out")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
