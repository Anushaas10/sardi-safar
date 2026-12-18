"""Spike: can Amazon Polly read a Hindi sentence aloud with the voice Kajal?

Run from the project folder:  python spikes/check_polly.py
Saves the audio to spikes/test.mp3 (Git ignores this file).
"""

from pathlib import Path

import boto3
from botocore.config import Config

REGION = "ap-south-1"
OUTPUT = Path(__file__).resolve().parent / "test.mp3"
SENTENCE = "कल सुबह अंबाला के पास घना कोहरा हो सकता है। कृपया सावधानी से गाड़ी चलाएँ।"
FAST_FAIL = Config(connect_timeout=5, read_timeout=30, retries={"total_max_attempts": 2})


def main():
    """List the voices that speak Hindi, then save one spoken sentence."""
    client = boto3.client("polly", region_name=REGION, config=FAST_FAIL)

    # Some voices have another main language and speak Hindi as an extra one.
    voices = client.describe_voices(LanguageCode="hi-IN", IncludeAdditionalLanguageCodes=True)["Voices"]
    for voice in voices:
        print("Voice:", voice["Id"], voice["LanguageCode"], voice["SupportedEngines"])

    response = client.synthesize_speech(
        Text=SENTENCE,
        VoiceId="Kajal",
        Engine="neural",
        LanguageCode="hi-IN",
        OutputFormat="mp3",
    )
    OUTPUT.write_bytes(response["AudioStream"].read())
    print("Saved", OUTPUT.stat().st_size, "bytes to", OUTPUT.name)


if __name__ == "__main__":
    main()
