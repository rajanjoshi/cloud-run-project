

"""Test cases for the Financial Advisors"""

import json
import textwrap

import dotenv
import pytest
from google.adk.runners import InMemoryRunner
from google.genai import types
from google.genai.types import Part, UserContent
from google.adk.models.llm_response import LlmResponse

from financial_advisor.agent import root_agent
from financial_advisor.a2ui_utils import a2ui_callback

pytest_plugins = ("pytest_asyncio",)


@pytest.fixture(scope="session", autouse=True)
def load_env():
    dotenv.load_dotenv()


@pytest.mark.asyncio
async def test_happy_path():
    """Runs the agent on a simple input and expects a normal response."""
    user_input = textwrap.dedent(
        """
        Double check this:
        Question: who are you
        Answer: financial advisory!.
    """
    ).strip()

    runner = InMemoryRunner(agent=root_agent)
    session = await runner.session_service.create_session(
        app_name=runner.app_name, user_id="test_user"
    )
    content = UserContent(parts=[Part(text=user_input)])
    response_text = ""
    validated_a2ui = None
    saw_a2ui_call = False

    async for event in runner.run_async(
        user_id=session.user_id,
        session_id=session.id,
        new_message=content,
    ):
        print(event)
        if not event.content or not event.content.parts:
            continue

        part = event.content.parts[0]
        if part.text:
            response_text += part.text

        if getattr(part, "function_call", None) is not None:
            if part.function_call.name == "send_a2ui_json_to_client":
                saw_a2ui_call = True

        if getattr(part, "function_response", None) is not None:
            response_data = part.function_response.response
            if isinstance(response_data, dict):
                validated_a2ui = response_data.get("validated_a2ui_json")

    assert response_text or validated_a2ui is not None
    if response_text:
        assert "financial" in response_text.lower()
    else:
        assert saw_a2ui_call
        assert isinstance(validated_a2ui, list)
        flattened = []

        def collect_strings(item):
            if isinstance(item, str):
                flattened.append(item.lower())
            elif isinstance(item, dict):
                for value in item.values():
                    collect_strings(value)
            elif isinstance(item, list):
                for value in item:
                    collect_strings(value)

        collect_strings(validated_a2ui)
        assert any("financial" in value for value in flattened)


def test_a2ui_callback_wraps_json() -> None:
    llm_response = LlmResponse(
        content=types.Content(
            parts=[
                Part(
                    text=json.dumps(
                        {
                            "beginRendering": {"surfaceId": "main"},
                            "dataModelUpdate": {
                                "properties": {
                                    "foo": {"valueString": "bar"}
                                }
                            },
                        }
                    )
                )
            ]
        )
    )

    output = a2ui_callback(object(), llm_response)

    assert output is not None
    assert output.content is not None
    assert output.content.parts
    assert output.content.parts[0].text is not None
    assert output.content.parts[0].text.startswith("<a2ui-json>")
    assert output.content.parts[0].text.endswith("</a2ui-json>")
