"""Pydantic v2 request and response schemas for the portfolio API."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

_EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _validate_email(value: str) -> str:
    cleaned = value.strip()
    if not _EMAIL_REGEX.match(cleaned):
        raise ValueError("Must be a valid email address.")
    return cleaned


def _strip_required(value: str, field_name: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} cannot be empty.")
    return cleaned


# --- Health ---


class HealthResponse(BaseModel):
    status: str
    database: str
    ai_provider: str


# --- Auth ---


class AdminOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    name: str


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1, max_length=255)

    @field_validator("email")
    @classmethod
    def check_email(cls, value: str) -> str:
        return _validate_email(value).lower()


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    admin: AdminOut


# --- Profile ---


class ProfileBase(BaseModel):
    full_name: str = Field(min_length=1, max_length=150)
    headline: str = Field(min_length=1, max_length=255)
    subheadline: str = Field(min_length=1, max_length=500)
    bio: str = Field(min_length=1, max_length=10000)
    location: str = Field(min_length=1, max_length=150)
    email: str = Field(min_length=3, max_length=255)
    github_url: str = Field(default="", max_length=500)
    linkedin_url: str = Field(default="", max_length=500)
    twitter_url: str = Field(default="", max_length=500)
    resume_url: str = Field(default="", max_length=500)
    availability_status: str = Field(default="", max_length=120)

    @field_validator("full_name", "headline", "subheadline", "bio", "location")
    @classmethod
    def strip_text(cls, value: str, info) -> str:  # type: ignore[no-untyped-def]
        return _strip_required(value, info.field_name)

    @field_validator("email")
    @classmethod
    def check_email(cls, value: str) -> str:
        return _validate_email(value)

    @field_validator("github_url", "linkedin_url", "twitter_url", "resume_url", "availability_status", mode="before")
    @classmethod
    def none_to_empty(cls, value: object) -> object:
        return "" if value is None else value


class ProfileUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=150)
    headline: str | None = Field(default=None, min_length=1, max_length=255)
    subheadline: str | None = Field(default=None, min_length=1, max_length=500)
    bio: str | None = Field(default=None, min_length=1, max_length=10000)
    location: str | None = Field(default=None, min_length=1, max_length=150)
    email: str | None = Field(default=None, min_length=3, max_length=255)
    github_url: str | None = Field(default=None, max_length=500)
    linkedin_url: str | None = Field(default=None, max_length=500)
    twitter_url: str | None = Field(default=None, max_length=500)
    resume_url: str | None = Field(default=None, max_length=500)
    availability_status: str | None = Field(default=None, max_length=120)

    @field_validator("full_name", "headline", "subheadline", "bio", "location")
    @classmethod
    def strip_optional_text(cls, value: str | None, info) -> str | None:  # type: ignore[no-untyped-def]
        if value is None:
            return None
        return _strip_required(value, info.field_name)

    @field_validator("email")
    @classmethod
    def check_email(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _validate_email(value)


class ProfileOut(ProfileBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    updated_at: datetime


# --- Projects ---


class ProjectCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    slug: str | None = Field(default=None, max_length=220)
    summary: str = Field(min_length=1, max_length=500)
    description: str = Field(min_length=1, max_length=20000)
    category: str = Field(min_length=1, max_length=80)
    tech_stack: list[str] = Field(default_factory=list)
    highlights: list[str] = Field(default_factory=list)
    github_url: str = Field(default="", max_length=500)
    live_url: str = Field(default="", max_length=500)
    accent_color: str = Field(default="#38bdf8", max_length=32)
    featured: bool = False
    display_order: int = 0

    @field_validator("title", "summary", "description", "category")
    @classmethod
    def strip_text(cls, value: str, info) -> str:  # type: ignore[no-untyped-def]
        return _strip_required(value, info.field_name)

    @field_validator("github_url", "live_url", "accent_color", mode="before")
    @classmethod
    def none_to_empty(cls, value: object, info) -> object:  # type: ignore[no-untyped-def]
        if value is None:
            return "#38bdf8" if info.field_name == "accent_color" else ""
        return value

    @field_validator("tech_stack", "highlights", mode="before")
    @classmethod
    def clean_str_list(cls, value: object) -> object:
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return value


class ProjectUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    slug: str | None = Field(default=None, max_length=220)
    summary: str | None = Field(default=None, min_length=1, max_length=500)
    description: str | None = Field(default=None, min_length=1, max_length=20000)
    category: str | None = Field(default=None, min_length=1, max_length=80)
    tech_stack: list[str] | None = None
    highlights: list[str] | None = None
    github_url: str | None = Field(default=None, max_length=500)
    live_url: str | None = Field(default=None, max_length=500)
    accent_color: str | None = Field(default=None, max_length=32)
    featured: bool | None = None
    display_order: int | None = None

    @field_validator("title", "summary", "description", "category")
    @classmethod
    def strip_optional_text(cls, value: str | None, info) -> str | None:  # type: ignore[no-untyped-def]
        if value is None:
            return None
        return _strip_required(value, info.field_name)

    @field_validator("tech_stack", "highlights", mode="before")
    @classmethod
    def clean_optional_list(cls, value: object) -> object:
        if value is None:
            return None
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return value


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    slug: str
    summary: str
    description: str
    category: str
    tech_stack: list[str]
    highlights: list[str]
    github_url: str
    live_url: str
    accent_color: str
    featured: bool
    display_order: int
    created_at: datetime
    updated_at: datetime


# --- Skills ---


class SkillCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=80)
    proficiency: int = Field(ge=1, le=100)
    icon: str = Field(default="", max_length=80)
    display_order: int = 0

    @field_validator("name", "category")
    @classmethod
    def strip_text(cls, value: str, info) -> str:  # type: ignore[no-untyped-def]
        return _strip_required(value, info.field_name)

    @field_validator("icon", mode="before")
    @classmethod
    def none_to_empty(cls, value: object) -> object:
        return "" if value is None else value


class SkillUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    category: str | None = Field(default=None, min_length=1, max_length=80)
    proficiency: int | None = Field(default=None, ge=1, le=100)
    icon: str | None = Field(default=None, max_length=80)
    display_order: int | None = None

    @field_validator("name", "category")
    @classmethod
    def strip_optional_text(cls, value: str | None, info) -> str | None:  # type: ignore[no-untyped-def]
        if value is None:
            return None
        return _strip_required(value, info.field_name)


class SkillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category: str
    proficiency: int
    icon: str
    display_order: int


# --- Experience ---


class ExperienceCreate(BaseModel):
    role: str = Field(min_length=1, max_length=180)
    company: str = Field(min_length=1, max_length=180)
    period: str = Field(min_length=1, max_length=80)
    location: str = Field(default="", max_length=150)
    description: str = Field(min_length=1, max_length=10000)
    highlights: list[str] = Field(default_factory=list)
    display_order: int = 0

    @field_validator("role", "company", "period", "description")
    @classmethod
    def strip_text(cls, value: str, info) -> str:  # type: ignore[no-untyped-def]
        return _strip_required(value, info.field_name)

    @field_validator("location", mode="before")
    @classmethod
    def none_to_empty(cls, value: object) -> object:
        return "" if value is None else value

    @field_validator("highlights", mode="before")
    @classmethod
    def clean_str_list(cls, value: object) -> object:
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return value


class ExperienceUpdate(BaseModel):
    role: str | None = Field(default=None, min_length=1, max_length=180)
    company: str | None = Field(default=None, min_length=1, max_length=180)
    period: str | None = Field(default=None, min_length=1, max_length=80)
    location: str | None = Field(default=None, max_length=150)
    description: str | None = Field(default=None, min_length=1, max_length=10000)
    highlights: list[str] | None = None
    display_order: int | None = None

    @field_validator("role", "company", "period", "description")
    @classmethod
    def strip_optional_text(cls, value: str | None, info) -> str | None:  # type: ignore[no-untyped-def]
        if value is None:
            return None
        return _strip_required(value, info.field_name)

    @field_validator("highlights", mode="before")
    @classmethod
    def clean_optional_list(cls, value: object) -> object:
        if value is None:
            return None
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return value


class ExperienceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str
    company: str
    period: str
    location: str
    description: str
    highlights: list[str]
    display_order: int


# --- Education ---


class EducationCreate(BaseModel):
    degree: str = Field(min_length=1, max_length=200)
    institution: str = Field(min_length=1, max_length=220)
    period: str = Field(min_length=1, max_length=80)
    score: str = Field(default="", max_length=80)
    highlights: list[str] = Field(default_factory=list)
    display_order: int = 0

    @field_validator("degree", "institution", "period")
    @classmethod
    def strip_text(cls, value: str, info) -> str:  # type: ignore[no-untyped-def]
        return _strip_required(value, info.field_name)

    @field_validator("score", mode="before")
    @classmethod
    def none_to_empty(cls, value: object) -> object:
        return "" if value is None else str(value).strip()

    @field_validator("highlights", mode="before")
    @classmethod
    def clean_str_list(cls, value: object) -> object:
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return value


class EducationUpdate(BaseModel):
    degree: str | None = Field(default=None, min_length=1, max_length=200)
    institution: str | None = Field(default=None, min_length=1, max_length=220)
    period: str | None = Field(default=None, min_length=1, max_length=80)
    score: str | None = Field(default=None, max_length=80)
    highlights: list[str] | None = None
    display_order: int | None = None

    @field_validator("degree", "institution", "period")
    @classmethod
    def strip_optional_text(cls, value: str | None, info) -> str | None:  # type: ignore[no-untyped-def]
        if value is None:
            return None
        return _strip_required(value, info.field_name)

    @field_validator("highlights", mode="before")
    @classmethod
    def clean_optional_list(cls, value: object) -> object:
        if value is None:
            return None
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return value


class EducationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    degree: str
    institution: str
    period: str
    score: str
    highlights: list[str]
    display_order: int


# --- Certifications ---


class CertificationCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    issuer: str = Field(min_length=1, max_length=180)
    date_label: str = Field(default="", max_length=80)
    credential_url: str = Field(default="", max_length=500)
    display_order: int = 0

    @field_validator("title", "issuer")
    @classmethod
    def strip_text(cls, value: str, info) -> str:  # type: ignore[no-untyped-def]
        return _strip_required(value, info.field_name)

    @field_validator("date_label", "credential_url", mode="before")
    @classmethod
    def none_to_empty(cls, value: object) -> object:
        return "" if value is None else str(value).strip()


class CertificationUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    issuer: str | None = Field(default=None, min_length=1, max_length=180)
    date_label: str | None = Field(default=None, max_length=80)
    credential_url: str | None = Field(default=None, max_length=500)
    display_order: int | None = None

    @field_validator("title", "issuer")
    @classmethod
    def strip_optional_text(cls, value: str | None, info) -> str | None:  # type: ignore[no-untyped-def]
        if value is None:
            return None
        return _strip_required(value, info.field_name)


class CertificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    issuer: str
    date_label: str
    credential_url: str
    display_order: int


# --- Portfolio Aggregate ---


class PortfolioResponse(BaseModel):
    profile: ProfileOut | None
    projects: list[ProjectOut]
    skills: list[SkillOut]
    experience: list[ExperienceOut]
    education: list[EducationOut]
    certifications: list[CertificationOut]


# --- Contact Messages ---


class ContactCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    email: str = Field(min_length=3, max_length=255)
    subject: str = Field(min_length=1, max_length=255)
    message: str = Field(min_length=1, max_length=5000)

    @field_validator("name", "subject", "message")
    @classmethod
    def strip_text(cls, value: str, info) -> str:  # type: ignore[no-untyped-def]
        return _strip_required(value, info.field_name)

    @field_validator("email")
    @classmethod
    def check_email(cls, value: str) -> str:
        return _validate_email(value)


class ContactReceipt(BaseModel):
    id: int
    status: str = "received"
    created_at: datetime


class ContactMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    subject: str
    message: str
    is_read: bool
    reply_subject: str | None = None
    reply_body: str | None = None
    replied_at: datetime | None = None
    reply_delivery: str | None = None
    created_at: datetime


class ContactReadUpdate(BaseModel):
    is_read: bool


class ContactReplyRequest(BaseModel):
    subject: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=1, max_length=10000)
    send_email: bool = True

    @field_validator("subject", "body")
    @classmethod
    def strip_text(cls, value: str, info) -> str:  # type: ignore[no-untyped-def]
        return _strip_required(value, info.field_name)


class ContactReplyResponse(BaseModel):
    message: ContactMessageOut
    delivery: Literal["smtp", "saved"]
    email_sent: bool
    notice: str


# --- Admin Stats & AI Logs ---


class AdminStatsOut(BaseModel):
    projects: int
    skills: int
    experience: int
    education: int
    certifications: int
    messages: int
    unread_messages: int
    ai_chats: int
    ai_tools: int
    smtp_configured: bool = False


class AIChatLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    session_id: str
    user_message: str
    assistant_reply: str
    provider: str
    model: str
    demo_mode: bool
    created_at: datetime


class AIToolLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tool_name: str
    input_preview: str
    output_preview: str
    provider: str
    model: str
    demo_mode: bool
    created_at: datetime


class AILogsResponse(BaseModel):
    chat_logs: list[AIChatLogOut]
    tool_logs: list[AIToolLogOut]


class DeleteResponse(BaseModel):
    status: str = "deleted"
    id: int
