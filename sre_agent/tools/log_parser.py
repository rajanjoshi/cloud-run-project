from google.cloud import storage
import os


def read_log_file():
    client = storage.Client()

    bucket = client.bucket(os.environ["LOG_BUCKET"])
    blob = bucket.blob("logs/log.txt")

    return blob.download_as_text().splitlines()



def summarize_logs(logs: list = None):
    if logs is None:
        logs = read_log_file()

    return {
        "total_logs": len(logs),
        "summary": "Log summary generated successfully.",
    }


def extract_errors(logs: list = None):
    if logs is None:
        logs = read_log_file()

    errors = []

    for log in logs:
        if "ERROR" in str(log):
            errors.append(log)

    return {
        "error_count": len(errors),
        "errors": errors,
    }



def extract_stacktraces(logs: list = None):
    if logs is None:
        logs = read_log_file()

    stacktraces = []

    for log in logs:
        text = str(log)

        if "Exception" in text or "at " in text:
            stacktraces.append(text)

    return {
        "stacktrace_count": len(stacktraces),
        "stacktraces": stacktraces,
    }