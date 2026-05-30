import json
import asyncio

from src.client.llm import LLMClient
from src.client.tool import tool_manager
from src.model.config import AgentConfig
from src.model.state import AgentState
from src.model.tool import ToolRuntime, ToolResult
from src.memory.memory_system import MemorySystem
from src.model.memory import ToolTrace, InteractionEpisode
from src.log.logging_config import setup_logger
from src.prompt.template.character import chat_user_prompt, event_user_prompt

from app.session.session import Session
from app.schema.chat import AgentRequest, AgentResponse


logger = setup_logger("agent")

class ReActAgent:
    def __init__(self):
        self.llm = LLMClient()

        config = AgentConfig()   
        self.model = config.model_name
        self.system_prompt = config.system_prompt
        self.max_tokens = config.max_tokens
        self.tools = config.tools

        self.state: AgentState = AgentState.IDLE

        self.memory_system = MemorySystem()
        self.current_interaction = InteractionEpisode(tool_traces=[])

    async def handleUserInput(self, request: AgentRequest) -> dict:
        message = request.message
        logger.info(f"获取对话: {message}")
        self.current_interaction.user_message = message

        memories = await self.memory_system.retrieval_memories(message)

        user_prompt = chat_user_prompt.render(user_message=message, memories=memories)

        return {"role": "user", "content": user_prompt}
    
    def handleToolResult(self, request: AgentRequest) -> dict:
        tool_use_id = request.tool_use_id
        tool_result = json.dumps(request.tool_result, ensure_ascii=False)

        logger.info(f"工具调用结果: {tool_result}")

        self.current_interaction.tool_traces[-1].result = tool_result

        result = [{"type": "tool_result", "tool_use_id": tool_use_id, "content": tool_result}]
        
        return {"role": "user", "content": result}
    
    async def handleEvent(self, request: AgentRequest) -> dict:
        message = request.message
        logger.info(f"获取事件: {message}")

        memories = await self.memory_system.retrieval_memories(message)

        user_prompt = event_user_prompt.render(user_message=message, memories=memories)

        return {"role": "user", "content": user_prompt}
    
    async def update_memory_system(self):
        if self.current_interaction is None:
            return
        await self.memory_system.update_memory_system(self.current_interaction)
        self.current_interaction = InteractionEpisode(tool_traces=[])


    async def run(self, request: AgentRequest, session: Session) -> AgentResponse:
        messages = session.messages
        request_id = request.request_id
        if request.type == "user_input":
            messages.append(await self.handleUserInput(request))
        elif request.type == "tool_result":
            messages.append(self.handleToolResult(request))
        elif request.type == "event":
            messages.append(await self.handleEvent(request))
        else:
            logger.info(f"位置的请求类型: {request.type}")

        try:
            while True:
                response = await self.llm.client.messages.create(
                    model=self.model,
                    system=self.system_prompt,
                    max_tokens=self.max_tokens,
                    tools=tool_manager.to_dict(self.tools),
                    tool_choice={
                        "type": "auto",
                        "disable_parallel_tool_use": True
                    },
                    messages=messages
                )

                messages.append({"role": "assistant", "content": response.content})
                
                texts = []

                if response.stop_reason != "tool_use":
                    for block in response.content:
                        if block.type == "text":
                            texts.append(block.text)

                    final_answer = "\n".join(texts).strip()
                    logger.info(f"生成最终回答: {final_answer}")

                    self.current_interaction.assistant_response = final_answer
                    asyncio.create_task(
                        self.update_memory_system()
                    )

                    return AgentResponse(
                        type="final_answer",
                        agent_id=request.agent_id,
                        request_id=request_id,
                        reply=final_answer
                    )

                tool_name = None
                tool_use_id = None
                args = None

                for block in response.content:
                    if block.type == "text":
                        texts.append(block.text)
                    elif block.type == "tool_use":
                        logger.info(f"调用工具：{block.name} - {block.input}")
                        tool_name = block.name
                        tool_use_id = block.id
                        args = block.input

                        self.current_interaction.tool_traces.append(ToolTrace(tool_name=tool_name, args=args))

                reply = "\n".join(texts)

                logger.info(f"工具调用时的思考: {reply}")

                tool = tool_manager.get(tool_name)

                if tool.runtime == ToolRuntime.UNITY:
                    return AgentResponse(
                        type="tool_use",
                        agent_id=request.agent_id,
                        request_id=request_id,
                        tool_use_id=tool_use_id,
                        tool_name=tool_name,
                        args=args
                    )
                else:
                    tool_result: ToolResult = tool(**args)

                    logger.info(f"工具调用结果: {tool_result.model_dump_json()}")

                    self.current_interaction.tool_traces[-1].result = tool_result.output

                    result = [{"type": "tool_result", "tool_use_id": tool_use_id, "content": tool_result.model_dump_json(ensure_ascii=False)}]
                    messages.append({"role": "user", "content": result})
                    continue

        except Exception as e:
            logger.error(f"Agent运行失败: {e}")

    
