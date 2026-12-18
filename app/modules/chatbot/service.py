from app.core.config import settings

from app.modules.chatbot.client import LLMClient

from app.modules.chatbot.schemas import (
    ChatRequest,
    ChatResponse,
    ChatbotHealthResponse
)


SYSTEM_PROMPT = """
You are SmartLogi's customer support assistant.

Help customers with parcel tracking, delivery,
delivery addresses and general support questions.

Provide clear, concise and professional answers.

Do not invent tracking information, delivery dates,
prices or company policies.

You do not have access to live parcel information.

For live tracking, ask customers to use their
tracking number in SmartLogi's tracking feature.

If you do not know the answer, say so.
"""


class ChatbotService:

    def __init__(self):
        self.client = LLMClient()

    async def chat(self, request: ChatRequest):

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        for message in request.history:
            messages.append(message.model_dump())

        messages.append({
            "role": "user",
            "content": request.message
        })

        reply = await self.client.generate(messages)

        return ChatResponse(
            reply=reply,
            model=settings.LLM_MODEL_NAME
        )

    async def health(self):

        await self.client.health()

        return ChatbotHealthResponse(
            status="healthy",
            model=settings.LLM_MODEL_NAME
        )