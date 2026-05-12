

from pydantic import BaseModel, Field


class Session(BaseModel):
    id: str = Field(...)
    messages:list = Field(default_factory=list)