"""gcp_expert_agent for Google Cloud architecture recommendations."""

import logging
import os

from google.adk.agents import LlmAgent
from google.adk.tools import google_search

from . import prompt

# Configure logger for this module
logger = logging.getLogger(__name__)


def load_prompt() -> str:
    """Load prompt from environment variable, otherwise from prompt.py."""
    logger.info("Attempting to load GCP Expert prompt.")

    env_prompt = os.getenv("GCP_EXPERT_PROMPT")
    if env_prompt:
        logger.info(
            "Successfully loaded prompt from environment variable "
            "'GCP_EXPERT_PROMPT'."
        )
        return env_prompt

    logger.info(
        "Environment variable empty. Falling back to local prompt.py definition."
    )
    return prompt.GCP_EXPERT_PROMPT


# Determine model with fallback strategy
model_name = (
    os.environ.get("gemini_model")
    or os.environ.get("GEMINI_MODEL")
    or "gemini-3-flash-preview"
)

logger.info("Initializing gcp_expert_agent using model: %s", model_name)

try:
    gcp_expert_agent = LlmAgent(
        name="gcp_expert_agent",
        model=model_name,
        description=(
            "Provides Google Cloud architecture, migration, "
            "cost optimization, security, scalability, and "
            "performance recommendations."
        ),
        instruction=load_prompt(),
        tools=[
            google_search,
        ],
    )

    logger.info(
        "Successfully initialized gcp_expert_agent with google_search tool."
    )

except Exception as ex:
    logger.error(
        "Failed to initialize gcp_expert_agent: %s",
        str(ex),
        exc_info=True,
    )
    raise