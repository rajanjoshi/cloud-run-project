"""rca_agent for determining Cloud Run Root Cause"""

import os

from google.adk import Agent

from . import prompt

from ...tools.rca_tools import (
    identify_root_cause,
    recommend_fix,
)

rca_agent = Agent(
    model=(
        os.environ.get("gemini_model")
        or os.environ.get("GEMINI_MODEL")
        or "gemini-3-flash-preview"
    ),
    name="rca_agent",
    instruction=prompt.RCA_PROMPT,
    output_key="rca_output",
    tools=[
        identify_root_cause,
        recommend_fix,
    ],
)