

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
from .sub_agents.log_analyzer import log_analyzer_agent
from .tools.report_tools import read_log_file, read_report_file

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

instruction = os.getenv("LOG_ANALYZER_SYSTEM_PROMPT")

sre_coordinator = LlmAgent(
    name="sre_coordinator",
    model=MODEL,
    instruction=instruction,
    tools=[
        AgentTool(agent=log_analyzer_agent),
        read_log_file,
        read_report_file
    ],   # <-- THIS COMMA IS REQUIRED
)

root_agent = sre_coordinator