from typing import Optional

from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    """Schema for incoming user chat messages."""

    message: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="User's question or message for the FAQ chatbot.",
    )

    @field_validator("message")
    @classmethod
    def validate_non_empty_message(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Message cannot be empty or whitespace only.")
        return stripped


class ChatResponse(BaseModel):
    """Schema for chatbot responses returned by the API."""

    answer: str
    matched_question: Optional[str] = None
    category: str
    confidence: float
    is_fallback: bool


class HealthResponse(BaseModel):
    """Schema for API health check."""

    status: str
    total_faqs: int