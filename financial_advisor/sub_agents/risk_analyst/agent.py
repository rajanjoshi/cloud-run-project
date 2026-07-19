

"""Risk Analysis Agent for providing the final risk evaluation"""

from google.adk import Agent
import os
from dotenv import load_dotenv
load_dotenv()
from . import prompt


risk_analyst_agent = Agent(
    model=os.environ.get("gemini_model"),
    name="risk_analyst_agent",
    instruction=prompt.RISK_ANALYST_PROMPT,
    output_key="final_risk_assessment_output",
)
