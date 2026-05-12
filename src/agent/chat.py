

from src.client.llm import LLMClient
from src.model.config import AgentConfig
from src.log.logging_config import setup_logger

from app.session.session import Session


logger = setup_logger("chat_agent")

class ChatAgent:
    def __init__(self):
        config = AgentConfig()
        self.llm = LLMClient()
        self.model = config.model_name
        self.system_prompt = config.system_prompt
        self.max_tokens = config.max_tokens

    async def chat(self, message: str, session: Session) -> str:
        messages = session.messages
        messages.append({"role": "user", "content": message})

        try:
            response = await self.llm.client.messages.create(
                model=self.model,
                system=self.system_prompt,
                messages=messages,
                max_tokens=self.max_tokens
            )

            assistant_content = [
                block.model_dump() for block in response.content
            ]

            messages.append({
                "role": "assistant",
                "content": assistant_content
            })

            return response.content[0].text

        except Exception as e:
            logger.error(f"LLM调用失败: {e}")



if __name__ == "__main__":
    chat_agent = ChatAgent()
    response = chat_agent.chat("你好")
    print(response)