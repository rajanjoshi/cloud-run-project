import os
from pathlib import Path

from google import genai
from google.cloud import storage


PROMPT_ENV = "LOG_ANALYZER_PROMPT"


def load_prompt_template() -> str:
    """
    Load prompt from environment variable first.
    If not present, load from prompts/log_analyzer_prompt.txt.
    """

    env_prompt = os.getenv(PROMPT_ENV)

    if env_prompt:
        return env_prompt

    prompt_file = (
        Path(__file__).resolve().parent.parent
        / "prompts"
        / "log_analyzer_prompt.txt"
    )

    if not prompt_file.exists():
        raise FileNotFoundError(
            f"Prompt file not found: {prompt_file}"
        )

    return prompt_file.read_text(encoding="utf-8")


def read_log_file() -> str:

    client = storage.Client()

    bucket = client.bucket(os.environ["LOG_BUCKET"])

    blob = bucket.blob("logs/log.txt")

    return blob.download_as_text()


def upload_html_report(html: str) -> dict:

    client = storage.Client()

    bucket = client.bucket(os.environ["LOG_BUCKET"])

    report_name = "reports/log_analysis_report.html"

    blob = bucket.blob(report_name)

    blob.upload_from_string(
        html,
        content_type="text/html",
    )

    return {
        "status": "SUCCESS",
        "report_name": report_name,
        "gcs_uri": f"gs://{bucket.name}/{report_name}",
    }


def analyze_log_with_gemini() -> dict:

    log_text = read_log_file()

    prompt_template = load_prompt_template()

    prompt = prompt_template.format(log_text=log_text)

    client = genai.Client()

    response = client.models.generate_content(
        model=os.environ["MODEL_NAME"],
        contents=prompt,
    )

    html = response.text

    result = upload_html_report(html)

    return result