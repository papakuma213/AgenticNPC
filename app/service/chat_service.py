from uuid import uuid4

from src.agent.react import ReActAgent

from app.session.session_store import SessionStore
from app.schema.chat import AgentRequest, AgentResponse


class ChatService:
    def __init__(self, store: SessionStore):
        self.store = store
        self.agent = ReActAgent()

    async def chat(self, req: AgentRequest) -> AgentResponse:
        """
        session_id = req.session_id

        if session_id is None:
            session_id = str(uuid4())
        """

        session = self.store.get(req.agent_id)
        if session is None:
            session = self.store.create(req.agent_id)

        response: AgentResponse = await self.agent.run(
            session=session,
            request=req
        )

        return response