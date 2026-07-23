import os
import logging

from google import genai
from google.cloud import storage

from ..sub_agents.log_analyzer import prompt

# Configure logger for this module
logger = logging.getLogger(__name__)

PROMPT_ENV = "LOG_ANALYZER_PROMPT"
PROJECT_ID = os.environ["PROJECT_ID"]
LOG_BUCKET = os.environ["LOG_BUCKET"]
LOCATION = "global"
GEMINI_MODEL = os.environ["GEMINI_MODEL"]

LOG_FILE = "logs/log.txt"
REPORT_FILE = "reports/log_analysis_report.html"

logger.info(f"Initializing storage client for project: {PROJECT_ID}")
storage_client = storage.Client(project=PROJECT_ID)


def load_prompt_template() -> str:
    """
    Load prompt from environment variable first.
    If not present, load from prompt.py.
    """
    logger.debug("Attempting to load prompt template.")
    env_prompt = os.getenv(PROMPT_ENV)
    if env_prompt:
        logger.info(f"Loaded prompt template from environment variable '{PROMPT_ENV}'.")
        return env_prompt
        
    logger.info("Environment variable empty. Falling back to local prompt.py.")
    return prompt.LOG_ANALYZER_PROMPT


def get_bucket():
    """
    Return the configured GCS bucket.
    """
    logger.debug(f"Accessing bucket: {LOG_BUCKET}")
    return storage_client.bucket(LOG_BUCKET)


def read_log_file(file: str = LOG_FILE) -> str:
    """
    Read the log file from Cloud Storage.
    """
    logger.info(f"Downloading log file from GCS path: gs://{LOG_BUCKET}/{file}")
    try:
        blob = get_bucket().blob(file)
        log_content = blob.download_as_text()
        logger.info(f"Successfully downloaded log file. Total character length: {len(log_content)}")
        return log_content
    except Exception as e:
        logger.error(f"Failed to read log file gs://{LOG_BUCKET}/{file}: {str(e)}", exc_info=True)
        raise

def read_report_file(file: str = REPORT_FILE) -> str:
    """
    Read the report file from Cloud Storage.
    """
    logger.info(f"Downloading report file from GCS path: gs://{LOG_BUCKET}/{file}")
    try:
        blob = get_bucket().blob(file)
        report_content = blob.download_as_text()
        logger.info(f"Successfully downloaded report file. Total character length: {len(report_content)}")
        return report_content
    except Exception as e:
        logger.error(f"Failed to read report file gs://{LOG_BUCKET}/{file}: {str(e)}", exc_info=True)
        raise

def upload_html_report(response: str) -> dict:
    """
    Upload the generated HTML report to Cloud Storage.
    """
    # Clickable Google Cloud Console URL for the specific file
    gcs_link = f"https://storage.cloud.google.com/{PROJECT_ID}/{REPORT_FILE}?authuser=2"
    
    logger.info(f"Uploading generated HTML report. View target: {gcs_link}")
    
    try:
        blob = get_bucket().blob(REPORT_FILE)
        blob.upload_from_string(
            response,
            content_type="text/html",
        )
        logger.info("HTML report successfully uploaded to GCS.")
        return {
            "status": "SUCCESS",
            "report_name": REPORT_FILE,
            "report_url": gcs_link,
        }
    except Exception as e:
        logger.error(f"Failed to upload HTML report to GCS bucket {LOG_BUCKET}: {str(e)}", exc_info=True)
        raise



def get_genai_client() -> genai.Client:
    """
    Create a Vertex AI Gemini client.
    """
    logger.debug(f"Initializing genai.Client with Vertex AI config (Project: {PROJECT_ID}, Location: {LOCATION})")
    return genai.Client(
        vertexai=True,
        project=PROJECT_ID,
        location=LOCATION,
    )


def analyze_log_with_gemini() -> str:
    """
    Analyze Cloud Run logs using Gemini and upload the HTML report.
    """
    logger.info("Starting Cloud Run log analysis pipeline via Gemini.")

    try:
        # Step 1: Read and format prompt
        log_data = read_log_file(LOG_FILE)
        prompt_text = load_prompt_template().format(log_txt=log_data)

        logger.info("Sending analysis request to Gemini model: %s", GEMINI_MODEL)

        client = get_genai_client()

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt_text,
        )

        logger.info("Received successful generation response from Gemini.")

        # Upload for persistence
        upload_result = upload_html_report(response.text)

        logger.info("Returning generated HTML to agent.")

        return {
            "status": "SUCCESS",
            "report_name": upload_result["report_name"],
            "report_url": upload_result["report_url"],
            "html_content": response.text,

        }

    except Exception as e:
        logger.critical(
            "Log analysis pipeline failed: %s",
            str(e),
            exc_info=True,
        )
        raise