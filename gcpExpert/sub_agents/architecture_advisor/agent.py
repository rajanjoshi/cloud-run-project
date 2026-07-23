"""architecture_advisor_agent for generating Google Cloud architecture recommendations using Google Search"""

import os

from google.adk import Agent
from google.adk.tools import google_search

from . import prompt


architecture_advisor_agent = Agent(
    model=(
        os.environ.get("gemini_model")
        or os.environ.get("GEMINI_MODEL")
        or "gemini-3-flash-preview"
    ),
    name="architecture_advisor_agent",
    instruction=prompt.ARCHITECTURE_ADVISOR_PROMPT,
    output_key="architecture_advisor_output",
    tools=[google_search],
)