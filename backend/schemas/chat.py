from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    conversation_id: Optional[str] = None
    context: Optional[dict] = None

    model_config = {
        "json_schema_extra": {
            "example": {
                "message": "Cuales son las obligaciones fiscales de RESICO?",
                "conversation_id": None,
            }
        }
    }


class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    sources: List[str] = Field(default_factory=list)
    rag_chunks_used: int = 0
    latency_seconds: float
    llm_provider: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
