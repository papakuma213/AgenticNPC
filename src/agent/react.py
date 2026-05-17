import json

from src.client.llm import LLMClient
from src.client.tool import tool_manager
from src.model.config import AgentConfig
from src.model.state import AgentState
from src.model.tool import ToolRuntime, ToolResult
from src.memory.memory_system import MemorySystem
from src.model.memory import ToolTrace, InteractionEpisode
from src.log.logging_config import setup_logger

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

    def handleUserInput(self, request: AgentRequest) -> dict:
        message = request.message
        self.current_interaction.user_message = message
        return {"role": "user", "content": message}
    
    def handleToolResult(self, request: AgentRequest) -> dict:
        tool_use_id = request.tool_use_id
        tool_result = json.dumps(request.tool_result, ensure_ascii=False)

        self.current_interaction.tool_traces[-1].result = tool_result

        result = [{"type": "tool_result", "tool_use_id": tool_use_id, "content": tool_result}]
        
        return {"role": "user", "content": result}
    
    async def update_memory_system(self):
        if self.current_interaction is None:
            return
        await self.memory_system.update_memory_system(self.current_interaction)
        self.current_interaction = InteractionEpisode(tool_traces=[])


    async def run(self, request: AgentRequest, session: Session) -> AgentResponse:
        messages = session.messages
        request_id = request.request_id
        if request.type == "user_input":
            messages.append(self.handleUserInput(request))
        elif request.type == "tool_result":
            messages.append(self.handleToolResult(request))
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

                    final_answer = "\n".join(texts)
                    logger.info(f"生成最终回答: {final_answer}")

                    self.current_interaction.assistant_response = final_answer
                    await self.update_memory_system()

                    return AgentResponse(
                        type="final_answer",
                        session_id=session.id,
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
                        logger.info(f"调用工具：{block.name}")
                        tool_name = block.name
                        tool_use_id = block.id
                        args = block.input

                        self.current_interaction.tool_traces.append(ToolTrace(tool_name=tool_name, args=args))

                reply = "\n".join(texts)

                tool = tool_manager.get(tool_name)

                if tool.runtime == ToolRuntime.UNITY:
                    return AgentResponse(
                        type="tool_use",
                        session_id=session.id,
                        request_id=request_id,
                        reply=reply,
                        tool_use_id=tool_use_id,
                        tool_name=tool_name,
                        args=args
                    )
                else:
                    tool_result: ToolResult = tool(**args)

                    self.current_interaction.tool_traces[-1].result = tool_result.output

                    result = [{"type": "tool_result", "tool_use_id": tool_use_id, "content": tool_result.model_dump_json(ensure_ascii=False)}]
                    messages.append({"role": "user", "content": result})
                    continue

        except Exception as e:
            logger.error(f"Agent运行失败: {e}")

    
