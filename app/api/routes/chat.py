
from fastapi import APIRouter

from app.schema.chat import AgentRequest, AgentResponse
from app.api.dependencies import chat_service


router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("", response_model=AgentResponse)
async def chat(req: AgentRequest) -> AgentResponse:
    response = await chat_service.chat(req)
    return response

