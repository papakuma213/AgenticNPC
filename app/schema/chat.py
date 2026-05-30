from typing import Union, Literal, Any

from pydantic import BaseModel, Field


"""
class ChatRequest(BaseModel):
    session_id: str | None = Field(default=None)
    request_id: str
    type: Literal["chat"]
    message: str

class FinalResponse(BaseModel):
    session_id: str
    request_id: str
    type: Literal["final"]
    reply: str


class ToolResultRequest(BaseModel):
    session_id: str | None = Field(default=None)
    request_id: str
    type: Literal["tool_result"]
    tool_use_id: str
    tool_result: str


class ToolUseResponse(BaseModel):
    session_id: str | None = Field(default=None)
    request_id: str
    type: Literal["tool_use"]
    
    reply: str

    tool_use_id: str
    tool_name: str
    input_schema: dict


AgentRequest = Union[
    ChatRequest,
    ToolResultRequest
]

AgentResponse = Union[
    ToolUseResponse,
    FinalResponse
]
"""


class AgentRequest(BaseModel):
    type: Literal["tool_result", "user_input", "event"]

    agent_id: str | None = None
    session_id: str | None = None
    request_id: int | None = None

    message: str | None = None

    tool_use_id: str | None = None
    tool_result: Any | None = None


class AgentResponse(BaseModel):
    type: Literal["tool_use", "final_answer"]

    agent_id: str | None = None
    session_id: str | None = None
    request_id: int | None = None

    reply: str | None = None

    tool_use_id: str | None = None
    tool_name: str | None = None
    args: dict | None = None