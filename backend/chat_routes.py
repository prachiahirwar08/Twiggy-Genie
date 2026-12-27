from fastapi import APIRouter
from pydantic import BaseModel
from backend.genie import genie_chat

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    user_id: int = 2


class ChatResponse(BaseModel):
    reply: str


@router.post("/chat")
async def chat(request: ChatRequest):
    response = await genie_chat(
        request.message,
        request.user_id
    )

    return {
        "reply": response
    }