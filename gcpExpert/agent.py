import logging
import os
from pathlib import Path

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

dotenv_path = Path(__file__).resolve().parents[1] / ".env"
if dotenv_path.exists():
    load_dotenv(dotenv_path=dotenv_path)
    logger.info("Loaded environment variables from %s", dotenv_path)
else:
    logger.warning(".env file not found at %s", dotenv_path)


def getenv_env(name: str, default: str | None = None):
    return (
        os.environ.get(name)
        or os.environ.get(name.upper())
        or os.environ.get(name.lower())
        or default
    )


MODEL = getenv_env("gemini_model", "gemini-3-flash-preview")
a2ui_enabled = getenv_env("a2ui_enabled", "false").lower() == "true"

logger.info("Using Gemini model: %s", MODEL)
logger.info("A2UI enabled: %s", a2ui_enabled)

from google.adk.agents import LlmAgent
from google.adk.tools.agent_tool import AgentTool

from a2ui.adk.send_a2ui_to_client_toolset import SendA2uiToClientToolset
from a2ui.schema.manager import A2uiSchemaManager
from a2ui.basic_catalog.provider import BasicCatalog

from .sub_agents.gcp_expert import gcp_expert_agent
from .a2ui_utils import a2ui_callback, get_instruction

logger.info("Initializing A2UI Schema Manager")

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

logger.info("Generating coordinator instruction")

instruction = get_instruction(a2ui_enabled, schema_manager)

logger.info("Creating GCP Coordinator agent")

gcp_coordinator = LlmAgent(
    name="gcp_coordinator",
    model=MODEL,
    description=(
        "Coordinates Google Cloud architecture, modernization, "
        "cost optimization, and best practice recommendations."
    ),
    instruction=instruction,
    tools=[
        AgentTool(agent=gcp_expert_agent),
        a2ui_toolset,
    ],
    after_model_callback=a2ui_callback if a2ui_enabled else None,
)

logger.info("GCP Coordinator agent initialized successfully.")

root_agent = gcp_coordinator