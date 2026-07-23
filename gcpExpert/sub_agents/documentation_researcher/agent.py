"""documentation_researcher_agent for finding Google Cloud documentation using Google Search"""

import os

from google.adk import Agent
from google.adk.tools import google_search

from . import prompt


documentation_researcher_agent = Agent(
    model=(
        os.environ.get("gemini_model")
        or os.environ.get("GEMINI_MODEL")
        or "gemini-3-flash-preview"
    ),
    name="documentation_researcher_agent",
    instruction=prompt.DOCUMENTATION_RESEARCHER_PROMPT,
    output_key="documentation_research_output",
    tools=[google_search],
)