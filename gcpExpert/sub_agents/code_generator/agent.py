"""code_generator_agent for generating Google Cloud implementation examples using Google Search"""

import os

from google.adk import Agent
from google.adk.tools import google_search

from . import prompt


code_generator_agent = Agent(
    model=(
        os.environ.get("gemini_model")
        or os.environ.get("GEMINI_MODEL")
        or "gemini-3-flash-preview"
    ),
    name="code_generator_agent",
    instruction=prompt.CODE_GENERATOR_PROMPT,
    output_key="generated_code_output",
    tools=[google_search],
)