"""cloudrun_agent for retrieving Cloud Run execution details and logs"""

import os

from google.adk import Agent


from . import prompt
from ...tools.cloudrun_tools import (
    get_cloud_run_execution,
    get_cloud_run_logs,
)

cloudrun_analyst_agent = Agent(
    model=...,
    name="cloudrun_analyst_agent",
    instruction=prompt.CLOUDRUN_PROMPT,
    output_key="cloudrun_output",
    tools=[
        get_cloud_run_execution,
        get_cloud_run_logs,
    ],
)