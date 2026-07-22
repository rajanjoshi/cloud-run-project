"""Log parsing tools."""


def summarize_logs(logs: list):
    """
    Generate a summary of the retrieved logs.
    """

    return {
        "total_logs": len(logs),
        "summary": "Log summary generated successfully.",
    }


def extract_errors(logs: list):
    """
    Extract ERROR log entries.
    """

    errors = []

    for log in logs:
        if "ERROR" in str(log):
            errors.append(log)

    return {
        "error_count": len(errors),
        "errors": errors,
    }


def extract_stacktraces(logs: list):
    """
    Extract Java stack traces.
    """

    stacktraces = []

    for log in logs:
        text = str(log)

        if "Exception" in text or "at " in text:
            stacktraces.append(text)

    return {
        "stacktrace_count": len(stacktraces),
        "stacktraces": stacktraces,
    }