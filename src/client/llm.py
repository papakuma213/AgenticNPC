from typing import List, Dict

from anthropic import AsyncAnthropic

from src.model.config import (
    LLMConfig,
)


class LLMClient:
    def __init__(self):
        config = LLMConfig()
        self.client = AsyncAnthropic(api_key=config.api_key, base_url=config.base_url)
