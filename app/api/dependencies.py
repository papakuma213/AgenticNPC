

from app.service.chat_service import ChatService
from app.session.session_store import SessionStore


store = SessionStore()

chat_service = ChatService(store)