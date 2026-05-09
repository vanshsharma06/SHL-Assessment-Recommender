"""
Pydantic models for the SHL Assessment Recommender API.
"""
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from enum import Enum


class MessageRole(str, Enum):
    """Message role enum."""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class Message(BaseModel):
    """Chat message model."""
    role: MessageRole
    content: str

    @field_validator("content")
    @classmethod
    def content_not_empty(cls, v: str) -> str:
        """Validate content is not empty."""
        if not v or not v.strip():
            raise ValueError("Message content cannot be empty")
        return v.strip()


class Recommendation(BaseModel):
    """Assessment recommendation model."""
    name: str = Field(..., description="Name of the SHL assessment")
    url: str = Field(..., description="URL to the SHL assessment page")
    test_type: str = Field(..., description="Type of the test")
    description: str = Field(default="", description="Description of the assessment")
    relevance_score: float = Field(default=0.0, description="Relevance score from retrieval")

    @field_validator("url")
    @classmethod
    def validate_shl_url(cls, v: str) -> str:
        """Validate URL is from SHL domain."""
        if not v.startswith("https://www.shl.com/"):
            raise ValueError("URL must be from SHL domain (https://www.shl.com/)")
        return v


class ChatRequest(BaseModel):
    """Chat request model."""
    message: str = Field(..., description="The user's message")
    conversation_id: Optional[str] = Field(default=None, description="Optional conversation ID")
    history: List[Message] = Field(default_factory=list, description="Conversation history")

    @field_validator("message")
    @classmethod
    def message_not_empty(cls, v: str) -> str:
        """Validate message is not empty."""
        if not v or not v.strip():
            raise ValueError("Message cannot be empty")
        return v.strip()


class ChatResponse(BaseModel):
    """Chat response model."""
    message: str = Field(..., description="Agent's response to the user")
    recommendations: List[Recommendation] = Field(
        default_factory=list,
        description="List of recommended SHL assessments"
    )
    conversation_id: str = Field(..., description="Conversation ID")
    intent: str = Field(default="", description="Detected intent of the user's message")


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str = Field(default="ok", description="Service status")
