
from fastapi import APIRouter, Depends

from app.core.config import settings
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    RAGChatRequest,
    RAGChatResponse
)
from app.services.llm_service import generate_response
from app.services.rag_service import generate_rag_answer

from app.api.dependencies import get_current_user
from app.models.user import User


router = APIRouter(tags=["Chat"])


@router.post(
    "/ai-test",
    response_model=ChatResponse,
    summary="Test local AI model"
)
async def ai_test(request: ChatRequest):
    answer = await generate_response(request.prompt)

    return {
        "prompt": request.prompt,
        "response": answer,
        "model": settings.ollama_model
    }


@router.post(
    "/rag-chat",
    response_model=RAGChatResponse,
    summary="Chat with your uploaded documents"
)
async def rag_chat(
    request: RAGChatRequest,
    current_user: User = Depends(get_current_user)
):
    result = await generate_rag_answer(
        question=request.question,
        user_id=current_user.id,
        top_k=request.top_k
    )

    return result
