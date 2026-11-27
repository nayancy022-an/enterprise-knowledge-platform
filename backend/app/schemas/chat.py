from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    prompt: str = Field(
        min_length=1,
        description="Message or question for the AI"
    )


class ChatResponse(BaseModel):
    prompt: str
    response: str
    model: str