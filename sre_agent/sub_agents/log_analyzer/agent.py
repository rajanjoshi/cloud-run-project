"""log_analyzer_agent for parsing Cloud Run logs"""

import os
import logging
from google.adk import Agent

from . import prompt
from ...tools.log_parser import summarize_logs

# Configure logger for this module
logger = logging.getLogger(__name__)


def load_prompt() -> str:
    """Load prompt from environment variable, otherwise from prompt.py."""
    logger.info("Attempting to load log analyzer prompt.")
    
    env_prompt = os.getenv("LOG_ANALYZER_PROMPT")
    if env_prompt:
        logger.info("Successfully loaded prompt from environment variable 'LOG_ANALYZER_PROMPT'.")
        return env_prompt
        
    logger.info("Environment variable empty. Falling back to local prompt.py definition.")
    return prompt.LOG_ANALYZER_PROMPT


# Determine model with fallback strategy
model_name = (
    os.environ.get("gemini_model")
    or os.environ.get("GEMINI_MODEL")
    or "gemini-3-flash-preview"
)
logger.info(f"Initializing log_analyzer_agent using model: {model_name}")

try:
    log_analyzer_agent = Agent(
        model=model_name,
        name="log_analyzer_agent",
        instruction="""
                Analyze the Cloud Run logs by invoking the summarize_logs tool.

                The summarize_logs tool returns the complete HTML report.

                Return the HTML exactly as returned by the tool.

                Do not summarize it.

                Do not modify it.

                Do not wrap it in Markdown.

               Do not add explanations before or after the HTML.

               Return only the HTML.
               """,
        tools=[
            summarize_logs,
        ],
    )
    logger.info("Successfully initialized log_analyzer_agent with summarize_logs tool.")
except Exception as e:
    logger.error(f"Failed to initialize log_analyzer_agent: {str(e)}", exc_info=True)
    raise
