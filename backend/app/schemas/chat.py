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


class RAGChatRequest(BaseModel):
    question: str = Field(
        min_length=1,
        description="Question to ask about uploaded documents"
    )

    top_k: int = Field(
        default=3,
        gt=0,
        le=10,
        description="Number of relevant document chunks to retrieve"
    )


class SourceReference(BaseModel):
    source: str
    document_name: str
    page_number: int
    chunk_index: int


class RAGChatResponse(BaseModel):
    answer: str
    sources: list[SourceReference]
