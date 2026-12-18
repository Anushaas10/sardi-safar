"""Workflow step 4: write the short English and Hindi summary."""

from core.fallback import fallback_summary


def handler(event, context):
    """Write the summary. For now this always uses the pre-written text.

    In: {"facts": {...}} from ScoreTrip.
    Out: {"en", "hi", "source"}.
    Why: Step 9 adds Amazon Bedrock here and keeps this text as the backup.
    """
    return fallback_summary(event["facts"])
