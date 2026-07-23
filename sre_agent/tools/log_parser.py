"""Log parsing tools."""

import os
from datetime import datetime
from google.cloud import storage


def read_log_file():
    """
    Read Cloud Run logs from GCS.
    """
    client = storage.Client()

    bucket = client.bucket(os.environ["LOG_BUCKET"])
    blob = bucket.blob("logs/log.txt")

    return blob.download_as_text().splitlines()


def upload_html_report(html: str) -> str:
    """
    Upload generated HTML report to GCS.
    """
    client = storage.Client()

    bucket = client.bucket(os.environ["LOG_BUCKET"])

    report_name = (
        f"reports/log_report_"
        f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    )

    blob = bucket.blob(report_name)

    blob.upload_from_string(
        html,
        content_type="text/html"
    )

    return report_name


def summarize_logs(logs=None):
    """
    Generate summary and HTML report.
    """

    if logs is None:
        logs = read_log_file()

    info = 0
    warning = 0
    error = 0

    for line in logs:

        text = str(line)

        if "INFO" in text:
            info += 1

        elif "WARNING" in text:
            warning += 1

        elif "ERROR" in text:
            error += 1

    generated_time = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

    html = f"""
<!DOCTYPE html>
<html>

<head>

<title>Cloud Run Log Report</title>

<style>

body {{
    font-family: Arial, sans-serif;
    margin: 40px;
}}

table {{
    border-collapse: collapse;
    width: 60%;
}}

th, td {{
    border: 1px solid #ccc;
    padding: 10px;
}}

th {{
    background: #0b57d0;
    color: white;
}}

pre {{
    background: #f5f5f5;
    padding: 20px;
    overflow-x: auto;
}}

</style>

</head>

<body>

<h1>Cloud Run Log Report</h1>

<p><b>Generated:</b> {generated_time}</p>

<p><b>Bucket:</b> {os.environ["LOG_BUCKET"]}</p>

<h2>Summary</h2>

<table>

<tr>
<th>Total Logs</th>
<td>{len(logs)}</td>
</tr>

<tr>
<th>INFO</th>
<td>{info}</td>
</tr>

<tr>
<th>WARNING</th>
<td>{warning}</td>
</tr>

<tr>
<th>ERROR</th>
<td>{error}</td>
</tr>

</table>

<h2>Complete Logs</h2>

<pre>
{"\n".join(logs)}
</pre>

</body>

</html>
"""

    try:
        report = upload_html_report(html)

        return {
            "status": "SUCCESS",
            "report_name": report,
            "gcs_uri": f"gs://{os.environ['LOG_BUCKET']}/{report}",
            "total_logs": len(logs),
            "info": info,
            "warning": warning,
            "error": error,
        }

    except Exception as ex:
        return {
            "status": "FAILED",
            "reason": str(ex),
        }


def extract_errors(logs=None):
    """
    Extract ERROR log entries.
    """

    if logs is None:
        logs = read_log_file()

    errors = [
        log for log in logs
        if "ERROR" in str(log)
    ]

    return {
        "error_count": len(errors),
        "errors": errors,
    }


def extract_stacktraces(logs=None):
    """
    Extract Java stack traces.
    """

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