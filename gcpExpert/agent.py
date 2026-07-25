import logging
import os
from pathlib import Path

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

dotenv_path = Path(__file__).resolve().parents[1] / ".env"
if dotenv_path.exists():
    load_dotenv(dotenv_path=dotenv_path)
    logger.info("Loaded environment variables from %s", dotenv_path)
else:
    logger.warning(".env file not found at %s", dotenv_path)


def getenv_env(name: str, default: str | None = None):
    return (
        os.environ.get(name)
        or os.environ.get(name.upper())
        or os.environ.get(name.lower())
        or default
    )


MODEL = getenv_env("gemini_model", "gemini-3-flash-preview")
a2ui_enabled = getenv_env("a2ui_enabled", "false").lower() == "true"

logger.info("Using Gemini model: %s", MODEL)
logger.info("A2UI enabled: %s", a2ui_enabled)

from google.adk.agents import LlmAgent
from google.adk.tools import google_search

instruction = os.getenv("GCP_EXPERT_PROMPT")

logger.info("Creating gcp_expert_agent agent")

gcp_expert_agent = LlmAgent(
    name="gcp_expert_agent",
    model=MODEL,
    description=(
        "Enterprise-grade GCP Principal Cloud Architect assistant designed to diagnose complex infrastructure issues, "
        "optimize networking topologies, audit IAM permissions, and "
        "provide production-ready gcloud and Terraform configurations."
    ),
    instruction=instruction,
    tools=[google_search],
)

logger.info("gcp_expert_agent agent initialized successfully.")

root_agent = gcp_expert_agent