# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.

"""SRE Coordinator: Analyze Cloud Run logs and identify root causes."""

import os
from pathlib import Path

from dotenv import load_dotenv

dotenv_path = Path(__file__).resolve().parents[1] / ".env"

if dotenv_path.exists():
    load_dotenv(dotenv_path=dotenv_path)


def getenv_env(name: str, default: str | None = None) -> str | None:
    return (
        os.environ.get(name)
        or os.environ.get(name.upper())
        or os.environ.get(name.lower())
        or default
    )


MODEL = getenv_env("gemini_model", "gemini-3-flash-preview")

a2ui_enabled = getenv_env("a2ui_enabled", "false").lower() == "true"

from google.adk.agents import LlmAgent
from google.adk.tools.agent_tool import AgentTool

from a2ui.adk.send_a2ui_to_client_toolset import SendA2uiToClientToolset
from a2ui.schema.manager import A2uiSchemaManager
from a2ui.basic_catalog.provider import BasicCatalog

from .sub_agents.cloudrun_analyst import cloudrun_analyst_agent
from .sub_agents.log_analyzer import log_analyzer_agent
from .sub_agents.rca import rca_agent

from .a2ui_utils import a2ui_callback, get_instruction

schema_manager = A2uiSchemaManager(
    version="0.8",
    catalogs=[BasicCatalog.get_config("0.8")],
)

a2ui_catalog = schema_manager.get_selected_catalog()

a2ui_toolset = SendA2uiToClientToolset(
    a2ui_enabled=True,
    a2ui_catalog=a2ui_catalog,
    a2ui_examples=schema_manager.load_examples(a2ui_catalog),
)

instruction = get_instruction(a2ui_enabled, schema_manager)

sre_coordinator = LlmAgent(
    name="sre_coordinator",
    model=MODEL,
    description=(
        "Coordinates Cloud Run log analysis by orchestrating specialist "
        "agents to retrieve execution logs, analyze failures, perform "
        "root cause analysis, and generate remediation recommendations."
    ),
    instruction=instruction,
    output_key="sre_coordinator_output",
    tools=[
        AgentTool(agent=cloudrun_analyst_agent),
        AgentTool(agent=log_analyzer_agent),
        AgentTool(agent=rca_agent),
        a2ui_toolset,
    ],   # <-- THIS COMMA IS REQUIRED
    after_model_callback=a2ui_callback if a2ui_enabled else None,
)

root_agent = sre_coordinator