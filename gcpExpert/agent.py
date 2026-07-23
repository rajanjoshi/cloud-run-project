# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
#
# GCP Expert Coordinator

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

from .sub_agents.documentation_researcher import (
    documentation_researcher_agent,
)

from .sub_agents.architecture_advisor import (
    architecture_advisor_agent,
)

from .sub_agents.code_generator import (
    code_generator_agent,
)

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

instruction = get_instruction(
    a2ui_enabled,
    schema_manager,
)

gcp_expert_coordinator = LlmAgent(
    name="gcp_expert_coordinator",
    model=MODEL,
    description=(
        "Guide users through Google Cloud Platform documentation, "
        "architecture design, and implementation using specialized "
        "expert sub-agents."
    ),
    instruction=instruction,
    output_key="gcp_expert_output",
    tools=[
        AgentTool(agent=documentation_researcher_agent),
        AgentTool(agent=architecture_advisor_agent),
        AgentTool(agent=code_generator_agent),
        a2ui_toolset,
    ],
    after_model_callback=a2ui_callback if a2ui_enabled else None,
)

root_agent = gcp_expert_coordinator