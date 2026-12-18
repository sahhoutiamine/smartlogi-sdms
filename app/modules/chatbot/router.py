from fastapi import APIRouter

from app.modules.chatbot.service import ChatbotService

from app.modules.chatbot.schemas import (
    ChatRequest,
    ChatResponse,
    ChatbotHealthResponse
)


router = APIRouter(
    prefix="/chatbot",
    tags=["Chatbot"]
)

service = ChatbotService()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):

    return await service.chat(request)


@router.get("/health", response_model=ChatbotHealthResponse)
async def health():

    return await service.health()