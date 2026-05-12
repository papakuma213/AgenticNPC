
from fastapi import APIRouter

from app.schema.chat import ChatRequest, ChatResponse
from app.api.dependencies import chat_service


router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    response = await chat_service.chat(req)
    return response

