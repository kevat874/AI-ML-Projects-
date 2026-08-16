from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, EmailStr, Field


# ---------- Auth ----------
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: str
    email: EmailStr
    full_name: Optional[str]
    role: str
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Documents ----------
class DocumentOut(BaseModel):
    id: str
    filename: str
    source_type: str
    title: Optional[str]
    authors: Optional[str]
    num_pages: Optional[int]
    num_chunks: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentIngestFromUrl(BaseModel):
    url: str
    title: Optional[str] = None


# ---------- Chat / Agents ----------
class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    message: str
    document_ids: Optional[list[str]] = None  # restrict RAG to these docs; None = all user docs


class Citation(BaseModel):
    doc_id: str
    chunk_id: str
    title: Optional[str] = None
    snippet: str
    source: Optional[str] = None  # filename or URL
    page: Optional[int] = None


class ChatResponse(BaseModel):
    conversation_id: str
    message_id: str
    answer: str
    citations: list[Citation] = []
    agent_trace: list[str] = []


class ConversationOut(BaseModel):
    id: str
    title: str
    created_at: datetime

    class Config:
        from_attributes = True


class MessageOut(BaseModel):
    id: str
    role: str
    content: str
    citations: Optional[Any] = None
    agent_trace: Optional[Any] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Reports ----------
class ReportRequest(BaseModel):
    conversation_id: Optional[str] = None
    document_ids: Optional[list[str]] = None
    topic: str
    report_type: str = "summary"  # summary | comparison | literature_review


class ReportOut(BaseModel):
    id: str
    title: str
    content_markdown: str
    citations: Optional[Any]
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Comparison ----------
class CompareRequest(BaseModel):
    document_ids: list[str] = Field(min_length=2)
    aspects: Optional[list[str]] = None  # e.g. ["methodology", "results", "limitations"]


# ---------- Admin ----------
class AdminStats(BaseModel):
    total_users: int
    total_documents: int
    total_conversations: int
    total_messages: int
    documents_by_status: dict[str, int]
    avg_response_latency_ms: Optional[float] = None
