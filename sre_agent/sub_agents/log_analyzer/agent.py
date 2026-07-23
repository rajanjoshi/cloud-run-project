"""log_analyzer_agent for parsing Cloud Run logs"""

import os

from google.adk import Agent

from . import prompt

from ...tools.log_parser import (
    summarize_logs,
    extract_errors,
    extract_stacktraces,
)

log_analyzer_agent = Agent(
    model=(
        os.environ.get("gemini_model")
        or os.environ.get("GEMINI_MODEL")
        or "gemini-3-flash-preview"
    ),
    name="log_analyzer_agent",
    instruction=prompt.LOG_ANALYZER_PROMPT,
    output_key="log_analysis_output",
    tools=[
        summarize_logs,
        extract_errors,
        extract_stacktraces,
    ],
)