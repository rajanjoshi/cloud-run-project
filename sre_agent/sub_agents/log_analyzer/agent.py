"""log_analyzer_agent for parsing Cloud Run logs"""

import os
from pathlib import Path

from google.adk import Agent

from ...tools.log_parser import summarize_logs


def load_prompt() -> str:
    """Load prompt from environment variable, otherwise from prompt file."""

    prompt = os.getenv("LOG_ANALYZER_PROMPT")

    if prompt:
        return prompt

    prompt_file = (
        Path(__file__).resolve().parent
        / "log_analyzer_prompt.txt"
    )

    return prompt_file.read_text(encoding="utf-8")


log_analyzer_agent = Agent(
    model=(
        os.environ.get("gemini_model")
        or os.environ.get("GEMINI_MODEL")
        or "gemini-3-flash-preview"
    ),
    name="log_analyzer_agent",
    instruction=load_prompt(),
    output_key="log_analysis_output",
    tools=[
        summarize_logs,
    ],
)