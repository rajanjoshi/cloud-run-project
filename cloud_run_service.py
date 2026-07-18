from __future__ import annotations

from pydantic import BaseModel, Field


class RunRequest(BaseModel):
    """Future-use request model for an HTTP wrapper around the agent.

    The runtime deployment is now based on `adk web`, but this class is kept
    here so the service contract can be reused later without deleting it.
    """

    message: str = Field(
        ...,
        min_length=1,
        description="User prompt to send to the agent",
    )
    user_id: str = Field(
        "cloud-run-user",
        description="Unique user identifier for the session",
    )
