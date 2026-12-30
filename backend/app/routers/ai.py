"""FastAPI router exposing portfolio AI chat, public AI tools, and admin AI draft generation."""

from __future__ import annotations

from typing import Literal, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AdminUser
from app.security import get_current_admin
from app.services import ai_service

router = APIRouter(tags=["AI"])


# ---------------------------------------------------------------------------
# Request & response schemas
# ---------------------------------------------------------------------------


class AIStatusResponse(BaseModel):
    active_provider: str
    configured_providers: list[str]
    model: str
    demo_mode: bool


class ChatHistoryItem(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=4000)

    @field_validator("content")
    @classmethod
    def _strip_non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("History message content must not be empty.")
        return cleaned


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    history: Optional[list[ChatHistoryItem]] = Field(default=None, max_length=20)
    session_id: Optional[str] = Field(default=None, max_length=128)

    @field_validator("message")
    @classmethod
    def _validate_message(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Message must not be empty.")
        return cleaned


class ChatResponse(BaseModel):
    reply: str
    provider: str
    model: str
    demo_mode: bool
    suggested_prompts: list[str]


class CodeExplainRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=20000)
    language: Optional[str] = Field(default="auto", max_length=32)
    detail_level: Optional[Literal["concise", "detailed"]] = "detailed"

    @field_validator("code")
    @classmethod
    def _validate_code(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Code snippet must not be empty.")
        return value


class CodeExplainResponse(BaseModel):
    summary: str
    breakdown: list[str]
    complexity: str
    improvements: list[str]
    provider: str
    demo_mode: bool


class ResumeMatchRequest(BaseModel):
    resume_text: str = Field(..., min_length=1, max_length=30000)
    job_description: str = Field(..., min_length=1, max_length=30000)

    @field_validator("resume_text", "job_description")
    @classmethod
    def _validate_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Text field must not be empty.")
        return cleaned


class ResumeMatchResponse(BaseModel):
    match_score: int = Field(..., ge=0, le=100)
    matching_skills: list[str]
    missing_skills: list[str]
    tailored_bullets: list[str]
    summary: str
    provider: str
    demo_mode: bool


class PromptEnhanceRequest(BaseModel):
    idea: str = Field(..., min_length=1, max_length=8000)
    target_use: Optional[str] = Field(default="coding", max_length=64)
    tone: Optional[str] = Field(default="technical", max_length=64)

    @field_validator("idea")
    @classmethod
    def _validate_idea(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Idea must not be empty.")
        return cleaned


class PromptEnhanceResponse(BaseModel):
    enhanced_prompt: str
    system_prompt: str
    key_improvements: list[str]
    variations: list[str]
    provider: str
    demo_mode: bool


class GenerateProjectRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=160)
    notes: Optional[str] = Field(default="", max_length=4000)
    tech_hint: Optional[str] = Field(default="", max_length=500)

    @field_validator("title")
    @classmethod
    def _validate_title(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Project title must not be empty.")
        return cleaned


class GenerateProjectResponse(BaseModel):
    summary: str
    description: str
    tech_stack: list[str]
    highlights: list[str]
    category: str
    provider: str
    demo_mode: bool


class DraftReplyRequest(BaseModel):
    message_id: Optional[int] = Field(default=None, ge=1)
    sender_name: str = Field(..., min_length=1, max_length=150)
    subject: Optional[str] = Field(default="", max_length=255)
    original_message: str = Field(..., min_length=1, max_length=8000)
    tone: Optional[Literal["professional", "friendly", "concise"]] = "professional"
    notes: Optional[str] = Field(default="", max_length=2000)

    @field_validator("sender_name", "original_message")
    @classmethod
    def _validate_required_reply_fields(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field must not be empty.")
        return cleaned


class DraftReplyResponse(BaseModel):
    subject: str
    body: str
    provider: str
    model: str
    demo_mode: bool


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@router.get("/api/ai/status", response_model=AIStatusResponse)
def ai_status() -> AIStatusResponse:
    """Return active AI provider metadata and demo mode status."""
    return AIStatusResponse(**ai_service.get_ai_status())


@router.post("/api/ai/chat", response_model=ChatResponse)
def ai_chat(payload: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    """Portfolio-grounded conversational assistant."""
    history_items = [item.model_dump() for item in payload.history] if payload.history else []
    result = ai_service.chat_with_portfolio(
        db,
        message=payload.message,
        history=history_items,
        session_id=payload.session_id,
    )
    return ChatResponse(**result)


@router.post("/api/ai/tools/code-explain", response_model=CodeExplainResponse)
def tool_code_explain(
    payload: CodeExplainRequest,
    db: Session = Depends(get_db),
) -> CodeExplainResponse:
    """Analyze and explain a code snippet with complexity and improvement tips."""
    result = ai_service.explain_code(
        db,
        code=payload.code,
        language=payload.language or "auto",
        detail_level=payload.detail_level or "detailed",
    )
    return CodeExplainResponse(**result)


@router.post("/api/ai/tools/resume-match", response_model=ResumeMatchResponse)
def tool_resume_match(
    payload: ResumeMatchRequest,
    db: Session = Depends(get_db),
) -> ResumeMatchResponse:
    """Compare a resume against a job description and score skill overlap."""
    result = ai_service.match_resume_to_jd(
        db,
        resume_text=payload.resume_text,
        job_description=payload.job_description,
    )
    return ResumeMatchResponse(**result)


@router.post("/api/ai/tools/prompt-enhance", response_model=PromptEnhanceResponse)
def tool_prompt_enhance(
    payload: PromptEnhanceRequest,
    db: Session = Depends(get_db),
) -> PromptEnhanceResponse:
    """Transform a rough idea into a structured, production-ready prompt."""
    result = ai_service.enhance_prompt(
        db,
        idea=payload.idea,
        target_use=payload.target_use or "coding",
        tone=payload.tone or "technical",
    )
    return PromptEnhanceResponse(**result)


@router.post("/api/admin/ai/generate-project", response_model=GenerateProjectResponse)
def admin_generate_project(
    payload: GenerateProjectRequest,
    db: Session = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin),
) -> GenerateProjectResponse:
    """Generate structured project copy for authenticated portfolio admins."""
    _ = current_admin
    result = ai_service.generate_project_draft(
        db,
        title=payload.title,
        notes=payload.notes or "",
        tech_hint=payload.tech_hint or "",
    )
    return GenerateProjectResponse(**result)


@router.post("/api/admin/ai/draft-reply", response_model=DraftReplyResponse)
def admin_draft_reply(
    payload: DraftReplyRequest,
    db: Session = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin),
) -> DraftReplyResponse:
    """Draft an email reply for an incoming contact message (admin only)."""
    _ = current_admin
    result = ai_service.draft_reply(
        db,
        sender_name=payload.sender_name,
        original_message=payload.original_message,
        subject=payload.subject or "",
        tone=payload.tone or "professional",
        notes=payload.notes or "",
        message_id=payload.message_id,
    )
    return DraftReplyResponse(**result)
