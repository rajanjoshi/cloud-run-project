

"""data_analyst_agent for finding information using google search"""

import os
from google.adk import Agent
from google.adk.tools import google_search

from . import prompt


data_analyst_agent = Agent(
    model=(os.environ.get("gemini_model") or os.environ.get("GEMINI_MODEL") or "gemini-3-flash-preview"),
    name="data_analyst_agent",
    instruction=prompt.DATA_ANALYST_PROMPT,
    output_key="market_data_analysis_output",
    tools=[google_search],
)
