from typing import List

from src.prompt.template.memory import memory_extraction_prompt_template
from src.model.memory import InteractionEpisode


class PromptManager:
    @staticmethod
    def build_memory_extraction_prompt(summary: str, recent_interactions: List[InteractionEpisode], current_interaction: InteractionEpisode) -> str:
        return memory_extraction_prompt_template.render(
            summary=summary,
            recent_interactions=recent_interactions,
            current_interaction=current_interaction
        )