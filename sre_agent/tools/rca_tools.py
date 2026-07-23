"""Root Cause Analysis tools."""

import os
from google.cloud import storage


def read_log_file():
    client = storage.Client()

    bucket = client.bucket(os.environ["LOG_BUCKET"])
    blob = bucket.blob("logs/log.txt")

    return blob.download_as_text().splitlines()


def identify_root_cause(errors: list = None, stacktraces: list = None):
    """
    Identify the most likely root cause.
    """

    logs = read_log_file()

    if errors is None:
        errors = [log for log in logs if "ERROR" in log]

    if stacktraces is None:
        stacktraces = [
            log for log in logs
            if "Exception" in log or "at " in log
        ]

    if not errors:
        return {
            "root_cause": "No errors detected.",
            "confidence": "Low",
        }

    if stacktraces:
        return {
            "root_cause": "Application exception detected from stack trace.",
            "confidence": "High",
        }

    return {
        "root_cause": "Potential application failure detected.",
        "confidence": "Medium",
    }


def recommend_fix(root_cause: str):
    """
    Recommend remediation steps.
    """

    recommendations = {
        "Application exception detected from stack trace.": [
            "Inspect the Java stack trace.",
            "Identify the failing class and method.",
            "Check recent deployments.",
            "Verify configuration and environment variables.",
            "Review Cloud Run logs.",
        ],
        "Potential application failure detected.": [
            "Review Cloud Run logs.",
            "Verify environment variables.",
            "Check recent deployments.",
            "Inspect application exceptions.",
        ],
    }

    return {
        "recommendations": recommendations.get(
            root_cause,
            ["No recommendation available."]
        )
    }