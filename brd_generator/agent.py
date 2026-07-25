"""BRD Generator agent."""

import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents import LlmAgent

from .prompt import BRD_GENERATOR_PROMPT
from .tools.gcs_tools import upload_brd_to_gcs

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

logger.info("Using Gemini model: %s", MODEL)
logger.info("Creating brd_generator_agent")

brd_generator_agent = LlmAgent(
    name="brd_generator_agent",
    model=MODEL,
    description=(
        "Creates a structured Business Requirements Document (BRD) from an input "
        "document, including requirements, scope, risks, and success metrics."
    ),
    instruction=BRD_GENERATOR_PROMPT,
    output_key="brd_document_output",
    tools=[upload_brd_to_gcs],
)

logger.info("brd_generator_agent initialized successfully.")

root_agent = brd_generator_agent
