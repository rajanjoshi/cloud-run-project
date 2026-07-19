

"""Execution_analyst_agent for finding the ideal execution strategy"""

from google.adk import Agent
import os
from . import prompt


execution_analyst_agent = Agent(
    model=(os.environ.get("gemini_model") or os.environ.get("GEMINI_MODEL") or "gemini-3-flash-preview"),
    name="execution_analyst_agent",
    instruction=prompt.EXECUTION_ANALYST_PROMPT,
    output_key="execution_plan_output",
)
