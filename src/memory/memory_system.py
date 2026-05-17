from typing import List
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from src.client.llm import LLMClient
from src.client.rag import RagClient
from src.model.config import AgentConfig
from src.model.memory import MemoryMetadata, Memory, InteractionEpisode, MemoryCandidate, MemoryExtractionResult, MemoryOp, MemoryOpType
from src.prompt.template.memory import (
    memory_extraction_system_prompt, 
    memory_extraction_user_prompt,
    conversation_summary_system_prompt,
    conversation_summary_user_prompt,
    memory_operation_system_prompt,
    memory_operation_user_prompt
    )
from src.log.logging_config import setup_logger


logger = setup_logger("memory", "src/log/log/memroy.log")


extract_memory_tool = {
    "name": "extract_memory",
    "description": "提取长期记忆，并得到其重要性。",
    "input_schema": MemoryExtractionResult.model_json_schema()
}

generate_summary_tool = {
    "name": "generate_summary",
    "description": "生成新的历史对话摘要",
    "input_schema": {
        "type": "object",
        "properties": {
            "new_summary": {"type": "string", "description": "新的历史对话摘要。"}
        },
        "required": ["new_summary"]
    }
}

memory_operation_tool = {
    "name": "memory_operation",
    "description": "给候选的长期记忆选择一个合适的操作",
    "input_schema": MemoryOp.model_json_schema()
}


class MemorySystem:
    SUMMARY_FILE = Path(__file__).resolve().parent / "summary" / "summary.md"

    def __init__(self):
        self.llm = LLMClient()
        self.rag = RagClient()

        self.agent_config = AgentConfig()

        self.summary: str = self._load_summary()
        self.recent_interactions: List[InteractionEpisode] = []
        self.current_interaction: InteractionEpisode | None = None
        self.max_recent_interaction_counts: int = 10
        self.new_memories: List[Memory] = []

    def _load_summary(self) -> str:
        self.SUMMARY_FILE.parent.mkdir(parents=True, exist_ok=True)
        if not self.SUMMARY_FILE.exists():
            self.SUMMARY_FILE.write_text("", encoding="utf-8")
        return self.SUMMARY_FILE.read_text(encoding="utf-8").strip()

    def _save_summary(self, summary: str):
        self.SUMMARY_FILE.parent.mkdir(parents=True, exist_ok=True)
        self.SUMMARY_FILE.write_text(summary, encoding="utf-8")

    async def extract_memory(self) -> List[MemoryCandidate]:
        system_prompt = memory_extraction_system_prompt
        user_prompt =memory_extraction_user_prompt.render(
            summary=self.summary,
            recent_interactions=self.recent_interactions,
            current_interaction=self.current_interaction
        )

        messages = [{"role": "user", "content": user_prompt}]

        response = await self.llm.client.messages.create(
            model=self.agent_config.model_name,
            system=system_prompt,
            messages=messages,
            max_tokens=self.agent_config.max_tokens,
            tools=[extract_memory_tool],
            tool_choice={
                "type": "tool",
                "name": extract_memory_tool["name"]
            }
        )

        result: MemoryExtractionResult = None

        for block in response.content:
            if block.type == "tool_use":
                try:
                    result = MemoryExtractionResult.model_validate(block.input)
                    logger.info(f"长期记忆提取成功: {result.model_dump_json()}")
                    return result.memories
                except Exception as e:
                    logger.error(f"长期记忆提取失败: {e}")
                    return []
                
        return []
 
                
    async def generate_summary(self, new_memories: List[Memory]):
        system_prompt = conversation_summary_system_prompt
        user_prompt = conversation_summary_user_prompt.render(old_summary=self.summary, new_memories=new_memories)

        messages = [{"role": "user", "content": user_prompt}]

        response = await self.llm.client.messages.create(
            model=self.agent_config.model_name,
            system=system_prompt,
            messages=messages,
            max_tokens=self.agent_config.max_tokens,
            tools=[generate_summary_tool],
            tool_choice={
                "type": "tool",
                "name": generate_summary_tool["name"]
            }
        )

        for block in response.content:
            if block.type == "tool_use":
                logger.info(f"生成新的summary: {block.input["new_summary"]}")
                self.summary = block.input["new_summary"]
                self._save_summary(self.summary)


    async def retrieval_memories(self, query: str) -> List[Memory]:
        results = await self.rag.retrieval(query)

        logger.info(f"检索到的Memory: {results}")

        memories = []

        for id, document, metadata, distance in zip(
            results["ids"][0],
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0]
        ):
            if distance > self.rag.retrieval_threshold:
                break
            memories.append(Memory(id=id, content=document, metadata=MemoryMetadata.model_validate(metadata)))

        return memories
        

    async def memory_operation(self, candidate: MemoryCandidate):
        similar_memories = await self.retrieval_memories(candidate.content)

        system_prompt = memory_operation_system_prompt
        user_prompt = memory_operation_user_prompt.render(
            candidate=candidate,
            similar_memories=similar_memories
        )

        messages = [{"role": "user", "content": user_prompt}]

        response = await self.llm.client.messages.create(
            model=self.agent_config.model_name,
            system=system_prompt,
            messages=messages,
            max_tokens=self.agent_config.max_tokens,
            tools=[memory_operation_tool],
            tool_choice={
                "type": "tool",
                "name": memory_operation_tool["name"]
            }
        )

        for block in response.content:
            if block.type == "tool_use":
                try:
                    result = MemoryOp.model_validate(block.input)
                    logger.info(f"MemoryOp获取成功: {result.model_dump_json()}")
                    await self.handle_memory_operation(candidate=candidate, op=result)
                except Exception as e:
                    logger.error(f"MemoryOp获取失败: {e}")
                    return
                


    async def add_or_update_memory(self, memory: Memory):
        logger.info(f"新增或更新Memory: {memory.model_dump_json()}")
        self.new_memories.append(memory)

        item ={
            "id": memory.id,
            "document": memory.content,
            "metadata": memory.metadata.model_dump(mode="json")
        }   

        await self.rag.add_or_update(item)  

    async def delete_memory(self, memory: Memory):
        logger.info(f"删除Memory: {memory.model_dump_json()}") 

        await self.rag.delete(memory.id)     

    async def handle_memory_operation(self, candidate: MemoryCandidate, op: MemoryOp, character_id: str = "coco"):
        match op.type:
            case MemoryOpType.ADD:
                memory = Memory(
                    id=str(uuid4()),
                    content=candidate.content,
                    metadata=MemoryMetadata(
                        character_id=character_id,
                        importance=candidate.importance,
                        created_at=datetime.utcnow().isoformat(),
                        updated_at=datetime.utcnow().isoformat()
                    )
                )
                await self.add_or_update_memory(memory)
            case MemoryOpType.UPDATE:
                old_metadata = await self.rag.get_metadata(op.target_id)
                memory = Memory(
                    id=op.target_id,
                    content=op.new_content,
                    metadata=MemoryMetadata(
                        character_id=character_id,
                        importance=candidate.importance,
                        created_at=old_metadata["created_at"],
                        updated_at=datetime.utcnow().isoformat()
                    )
                )
                await self.add_or_update_memory(memory)
            case MemoryOpType.DELETE:
                await self.rag.delete(op.target_id)
            case MemoryOpType.NOOP:
                logger.info(f"忽视一条Memory: {candidate.content}")
                return

    
    async def memory_workflow(self):
        self.new_memories.clear()

        memory_candidates = await self.extract_memory()

        for candidate in memory_candidates:
            await self.memory_operation(candidate)

        await self.generate_summary(self.new_memories)

    async def update_memory_system(self, episode: InteractionEpisode):
        """
        用于给agent主逻辑更新memory系统
        """
        self.current_interaction = episode
        await self.memory_workflow()
        self.recent_interactions.append(episode)
        self.recent_interactions = self.recent_interactions[-self.max_recent_interaction_counts:]
                


