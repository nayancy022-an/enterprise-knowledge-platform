from fastapi import APIRouter

from app.core.config import settings
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    RAGChatRequest,
    RAGChatResponse
)
from app.services.llm_service import generate_response
from app.services.rag_service import generate_rag_answer


router = APIRouter(
    tags=["Chat"]
)


@router.post(
    "/ai-test",
    response_model=ChatResponse,
    summary="Test local AI model",
    description="Send a prompt to the locally running Ollama model."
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
    summary="Ask questions about uploaded documents",
    description="Generate answers using retrieved document context and local LLM."
)
async def rag_chat(request: RAGChatRequest):

    result = await generate_rag_answer(
        question=request.question,
        top_k=request.top_k
    )

    return result