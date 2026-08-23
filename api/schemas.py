from pydantic import BaseModel, Field
from typing import Any
import uuid


# ── Request schemas ───────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000, description="Tin nhắn của người dùng")
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="ID phiên hội thoại")
    stream: bool = Field(default=False, description="Bật streaming response")


class AgentRunRequest(BaseModel):
    task: str = Field(..., min_length=1, max_length=4000, description="Task cần agent xử lý")
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    context: str = Field(default="", description="Context bổ sung cho agent")


class RAGQueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000)
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    top_k: int = Field(default=5, ge=1, le=20)


class IngestRequest(BaseModel):
    source: str = Field(..., description="URL hoặc file path của tài liệu")
    collection_name: str = Field(default="ai_agent_docs")
    metadata: dict = Field(default_factory=dict)


# ── Response schemas ──────────────────────────────────────────────────────────

class UsageInfo(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class ChatResponse(BaseModel):
    response: str
    session_id: str
    sources: list[dict] = Field(default_factory=list)
    run_id: str = Field(default="")
    usage: UsageInfo = Field(default_factory=UsageInfo)
    latency_ms: int = 0


class AgentRunResponse(BaseModel):
    result: str
    session_id: str
    steps: list[dict] = Field(default_factory=list)
    run_id: str = Field(default="")
    latency_ms: int = 0


class ErrorDetail(BaseModel):
    code: str
    message: str
    retry_after: int | None = None


class ErrorResponse(BaseModel):
    error: ErrorDetail


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str = "0.1.0"
    environment: str = "development"
