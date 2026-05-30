import os
from typing import List, Dict

from pydantic import BaseModel, Field
from dotenv import load_dotenv

from src.model.tool import ToolName

from src.prompt.template.character import aiko_system_prompt


load_dotenv()

api_key = os.getenv("API_KEY")
base_url = os.getenv("BASE_URL")

embedding_api_key = os.getenv("EMBEDDING_API_KEY")
embedding_base_url = os.getenv("EMBEDDING_BASE_URL")

websearch_api_key = os.getenv("WEBSEARCH_API_KEY")

class LLMConfig(BaseModel):
    api_key: str = api_key
    base_url: str = base_url


class AgentConfig(BaseModel):
    name: str = Field(default="default")
    model_name: str = Field(default="glm-5")
    system_prompt: str = aiko_system_prompt
    max_tokens: int = Field(default=8000)
    tools: List[ToolName] = [ToolName.perceive_environment, ToolName.move_to_target, ToolName.interact]


class EmbeddingConfig(BaseModel):
    api_key: str = embedding_api_key
    base_url: str = embedding_base_url
    embedding_model: str = Field(default="text-embedding-3-small")


class RagConfig(BaseModel):
    persist_directory: str = "src/memory/rag_db"
    retrieval_threshold: float = 0.3
    top_k: int = 5