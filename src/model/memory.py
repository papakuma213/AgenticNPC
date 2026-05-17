from typing import Optional, List
from enum import Enum
from datetime import datetime
from uuid import uuid4

from pydantic import BaseModel, Field


class MemoryOpType(str, Enum):
    ADD = "add"
    UPDATE = "update"
    DELETE = "delete"
    NOOP = "noop"

class MemoryOp(BaseModel):
    type: MemoryOpType
    target_id: Optional[str] = None
    new_content: Optional[str] = None
    reason: str


class MemoryMetadata(BaseModel):
    character_id: str
    importance: float = Field(default=0.5, ge=0.0, le=1.0)
    created_at: datetime
    updated_at: datetime


class Memory(BaseModel):
    id: str
    content: str
    metadata: MemoryMetadata


class ToolTrace(BaseModel):
    """
    目前success和error字段不启用，仅记录成功的工具调用
    """
    tool_name: str | None = None
    args: dict | None = None
    success: bool | None = None
    result: str | None = None
    error: str | None = None


class InteractionEpisode(BaseModel):
    user_message: str | None = None
    tool_traces: List[ToolTrace] = Field(default_factory=list)
    assistant_response: str | None = None

class MemoryCandidate(BaseModel):
    content: str = Field(description="从交互信息中提取的长期记忆。")
    importance: float = Field(ge=0, le=1, description="该记忆的重要性分数。")

class MemoryExtractionResult(BaseModel):
    memories: List[MemoryCandidate]