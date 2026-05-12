from typing import Union, Literal

from pydantic import BaseModel, Field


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