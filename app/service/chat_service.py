from uuid import uuid4

from src.agent.chat import ChatAgent

from app.session.session import Session
from app.session.session_store import SessionStore
from app.schema.chat import ChatRequest, ChatResponse


class ChatService:
    def __init__(self, store: SessionStore):
        self.store = store
        self.agent = ChatAgent()

    async def chat(self, req: ChatRequest) -> ChatResponse:
        session_id = req.session_id

        if session_id is None:
            session_id = str(uuid4())

        session = self.store.get(session_id)
        if session is None:
            session = self.store.create(session_id)

        reply = await self.agent.chat(
            session=session,
            message=req.message
        )

        return {
            "session_id": session.id,
            "reply": reply
        }