

"""Execution_analyst_agent for finding the ideal execution strategy"""

from google.adk import Agent
import os
from . import prompt


trading_analyst_agent = Agent(
    model=(os.environ.get("gemini_model") or os.environ.get("GEMINI_MODEL") or "gemini-3-flash-preview"),
    name="trading_analyst_agent",
    instruction=prompt.TRADING_ANALYST_PROMPT,
    output_key="proposed_trading_strategies_output",
)
