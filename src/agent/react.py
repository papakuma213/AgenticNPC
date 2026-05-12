

from src.client.llm import LLMClient
from src.client.tool import tool_manager
from src.model.config import AgentConfig
from src.model.state import AgentState
from src.model.tool import ToolRuntime, ToolResult
from src.log.logging_config import setup_logger

from app.session.session import Session
from app.schema.chat import ChatRequest, ToolResultRequest, AgentRequest, FinalResponse, ToolUseResponse, AgentResponse


logger = setup_logger("agent")

class ReActAgent:
    def __init__(self):
        self.llm = LLMClient()

        config = AgentConfig()   
        self.model = config.model_name
        self.system_prompt = config.system_prompt
        self.max_tokens = config.max_tokens
        self.tools = []

        self.state: AgentState = AgentState.IDLE

    def handleChat(self, request: ChatRequest) -> dict:
        message = request.message
        return {"role": "user", "content": message}
    
    def handleToolResult(self, request: ToolResultRequest) -> dict:
        tool_use_id = request.tool_use_id
        tool_result = request.tool_result

        result = [{"type": "tool_result", "tool_use_id": tool_use_id, "content": tool_result}]
        
        return {"role": "user", "content": result}


    async def run(self, request: AgentRequest, session: Session) -> AgentResponse:
        messages = session.messages
        if request.type == "chat":
            messages.append(self.handleChat(request))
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
                    tools=self.tools,
                    tool_choice={
                        "type": "auto",
                        "disable_parallel_tool_use": True
                    },
                    messages=messages
                )
                
                texts = []

                if response.stop_reason != "tool_use":
                    for block in response.content:
                        if block.type == "text":
                            texts.append(block.text)

                    final_anwser = "\n".join(texts)
                    logger.info(f"生成最终回答: {final_anwser}")
                    return FinalResponse(
                        session_id=session.id,
                        reply=final_anwser
                    )

                tool_name = None
                tool_use_id = None
                input_schema = None

                for block in response.content:
                    if block.type == "text":
                        texts.append(block.text)
                    elif block.type == "tool_use":
                        logger.info(f"调用工具：{block.name}")
                        tool_name = block.name
                        tool_use_id = block.id
                        input_schema = block.input

                reply = "\n".join(texts)

                tool = tool_manager.get(tool_name)

                if tool.runtime == ToolRuntime.UNITY:
                    return ToolUseResponse(
                        session_id=session.id,
                        reply=reply,
                        tool_use_id=tool_use_id,
                        tool_name=tool_name,
                        input_schema=input_schema
                    )
                else:
                    tool_result: ToolResult = tool(**input_schema)
                    result = [{"type": "tool_result", "tool_use_id": tool_use_id, "content": tool_result}]
                    messages.append({"role": "user", "content": result})
                    continue

        except Exception as e:
            logger.error(f"Agent运行失败: {e}")
