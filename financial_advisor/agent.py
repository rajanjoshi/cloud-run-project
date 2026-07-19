# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Financial coordinator: provide reasonable investment strategies."""

import os
from pathlib import Path
from dotenv import load_dotenv
dotenv_path = Path(__file__).resolve().parents[1] / ".env"
if dotenv_path.exists():
    load_dotenv(dotenv_path=dotenv_path)

def getenv_env(name: str, default: str | None = None) -> str | None:
    return os.environ.get(name) or os.environ.get(name.upper()) or os.environ.get(name.lower()) or default

MODEL = getenv_env("gemini_model", "gemini-3-flash-preview")
a2ui_enabled = getenv_env("a2ui_enabled", "false").lower() == "true"
from google.adk.agents import LlmAgent
from google.adk.tools.agent_tool import AgentTool
from a2ui.adk.send_a2ui_to_client_toolset import SendA2uiToClientToolset
from a2ui.schema.manager import A2uiSchemaManager
from a2ui.basic_catalog.provider import BasicCatalog
from .sub_agents.data_analyst import data_analyst_agent
from .sub_agents.execution_analyst import execution_analyst_agent
from .sub_agents.risk_analyst import risk_analyst_agent
from .sub_agents.trading_analyst import trading_analyst_agent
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

financial_coordinator = LlmAgent(
    name="financial_coordinator",
    model=MODEL,
    description=(
        "guide users through a structured process to receive financial "
        "advice by orchestrating a series of expert subagents. help them "
        "analyze a market ticker, develop trading strategies, define "
        "execution plans, and evaluate the overall risk."
    ),
    instruction=instruction,
    output_key="financial_coordinator_output",
    tools=[
        AgentTool(agent=data_analyst_agent),
        AgentTool(agent=trading_analyst_agent),
        AgentTool(agent=execution_analyst_agent),
        AgentTool(agent=risk_analyst_agent),
        a2ui_toolset,
    ],
    after_model_callback=a2ui_callback if a2ui_enabled else None,
)

root_agent = financial_coordinator
