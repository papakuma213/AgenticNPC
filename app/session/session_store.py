from typing import Dict, Optional

from app.session.session import Session

from src.log.logging_config import setup_logger


logger = setup_logger("session", "src/log/app.log")

class SessionStore:
    def __init__(self):
        self.sessions: Dict[str, Session] = {} 

    def get(self, session_id: str) -> Optional[Session]:
        return self.sessions.get(session_id)
    
    def create(self, session_id: str) -> Session:
        session = Session(id=session_id)

        self.sessions[session_id] = session

        return session
        