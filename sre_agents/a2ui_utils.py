import json
import re
from typing import Any

from google.genai import types
from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_response import LlmResponse

from sre_agents import prompt

A2UI_KEYS = {"beginRendering", "surfaceUpdate", "dataModelUpdate", "deleteSurface"}


def _strip_markdown_fence(text: str) -> str:
    if text.startswith("```"):
        text = text.split("\n", 1)[-1]
        if text.endswith("```"):
            text = text[:-3]
    return text.strip()


def _wrap_a2ui_text(a2ui_payload: Any) -> str:
    return "<a2ui-json>" + json.dumps(a2ui_payload, ensure_ascii=False) + "</a2ui-json>"


def a2ui_callback(
    callback_context: CallbackContext,
    llm_response: LlmResponse,
) -> LlmResponse | None:
    """Convert A2UI JSON in text output to rendered components."""
    if not llm_response.content or not llm_response.content.parts:
        return None

    for part in llm_response.content.parts:
        if not part.text:
            continue
        text = _strip_markdown_fence(part.text)
        if not text:
            continue

        prefix = ""
        suffix = ""
        has_a2ui_tags = "<a2ui-json>" in text and "</a2ui-json>" in text
        if has_a2ui_tags:
            match = re.search(r"(?s)(.*?)<a2ui-json>(.*?)</a2ui-json>(.*)", text)
            if match:
                prefix = match.group(1).strip()
                text = match.group(2).strip()
                suffix = match.group(3).strip()

        if not any(k in text for k in A2UI_KEYS):
            continue

        json_start = None
        for i, ch in enumerate(text):
            if ch in ("[", "{"):
                json_start = i
                break
        if json_start is None:
            continue

        if not has_a2ui_tags:
            prefix = text[:json_start].strip()

        json_text = text[json_start:]
        try:
            parsed, end_idx = json.JSONDecoder().raw_decode(json_text)
        except json.JSONDecodeError:
            try:
                fixed = "[" + re.sub(r"\}\s*\{", "},{", json_text) + "]"
                parsed, end_idx = json.JSONDecoder().raw_decode(fixed)
            except json.JSONDecodeError:
                continue
            suffix = ""
        else:
            if not has_a2ui_tags:
                suffix = text[json_start + end_idx :].strip()

        if not isinstance(parsed, list):
            parsed = [parsed]

        a2ui_messages = [
            msg for msg in parsed
            if isinstance(msg, dict) and any(k in msg for k in A2UI_KEYS)
        ]
        if not a2ui_messages:
            continue

        parts = []
        if prefix:
            parts.append(types.Part(text=prefix))

        parts.append(
            types.Part(
                text=_wrap_a2ui_text(a2ui_messages)
            )
        )

        if suffix:
            parts.append(types.Part(text=suffix))

        return LlmResponse(
            content=types.Content(role="model", parts=parts),
            custom_metadata={"a2a:response": "true"},
        )

    return None

def get_instruction(a2ui_enabled, schema_manager):
    if a2ui_enabled:
        instruction = schema_manager.generate_system_prompt(
            role_description=(
                prompt.SRE_COORDINATOR_PROMPT
            ),
            workflow_description=(
                "Analyze Cloud Run execution requests, retrieve logs, coordinate specialist agents, and return structured UI when appropriate."
            ),
            ui_description=(
                "Use cards for execution summaries, timelines for log events, "
                "tables for errors, icons for severity, and buttons for drill-down actions. "
                "Do NOT use markdown formatting in text values. "
                "Use the usageHint property for heading levels instead. "
                "Respond ONLY with the A2UI JSON array. "
                "Put all explanations into Text components."
            ),
            include_schema=True,
            include_examples=True,
        )
    else:
        instruction = prompt.SRE_COORDINATOR_PROMPT

    return instruction