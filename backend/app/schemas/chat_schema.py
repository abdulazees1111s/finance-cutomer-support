from pydantic import BaseModel, Field


class SourceReference(BaseModel):
    document: str
    page: int
    section: str
    category: str


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    conversation_id: str = Field(default="default_session", min_length=1, max_length=128)


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceReference]
    grounded: bool
    rewritten_question: str | None = None