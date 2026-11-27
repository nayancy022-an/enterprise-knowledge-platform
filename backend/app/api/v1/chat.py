from fastapi import APIRouter

from app.core.config import settings
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.llm_service import generate_response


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