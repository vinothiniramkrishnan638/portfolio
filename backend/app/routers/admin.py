"""JWT-protected admin CRUD endpoints for portfolio content, messages, and AI logs."""

from __future__ import annotations

import logging
import re
import smtplib
from email.message import EmailMessage

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import (
    AIChatLog,
    AIToolLog,
    AdminUser,
    Certification,
    ContactMessage,
    Education,
    Experience,
    Profile,
    Project,
    Skill,
    utc_now,
)
from app.schemas import (
    AdminStatsOut,
    AILogsResponse,
    CertificationCreate,
    CertificationOut,
    CertificationUpdate,
    ContactMessageOut,
    ContactReadUpdate,
    ContactReplyRequest,
    ContactReplyResponse,
    DeleteResponse,
    EducationCreate,
    EducationOut,
    EducationUpdate,
    ExperienceCreate,
    ExperienceOut,
    ExperienceUpdate,
    ProfileOut,
    ProfileUpdate,
    ProjectCreate,
    ProjectOut,
    ProjectUpdate,
    SkillCreate,
    SkillOut,
    SkillUpdate,
)
from app.security import get_current_admin

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/admin",
    tags=["admin"],
    dependencies=[Depends(get_current_admin)],
)


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-")
    return slug[:200] or "project"


def _ensure_unique_slug(
    db: Session,
    candidate_source: str,
    exclude_project_id: int | None = None,
) -> str:
    base_slug = _slugify(candidate_source)
    slug = base_slug
    counter = 2
    while True:
        query = db.query(Project.id).filter(Project.slug == slug)
        if exclude_project_id is not None:
            query = query.filter(Project.id != exclude_project_id)
        if query.first() is None:
            return slug
        suffix = f"-{counter}"
        slug = f"{base_slug[: 220 - len(suffix)]}{suffix}"
        counter += 1


@router.get("/stats", response_model=AdminStatsOut)
def get_stats(
    _admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
) -> AdminStatsOut:
    """Return aggregate counts for the admin dashboard."""
    return AdminStatsOut(
        projects=db.query(func.count(Project.id)).scalar() or 0,
        skills=db.query(func.count(Skill.id)).scalar() or 0,
        experience=db.query(func.count(Experience.id)).scalar() or 0,
        education=db.query(func.count(Education.id)).scalar() or 0,
        certifications=db.query(func.count(Certification.id)).scalar() or 0,
        messages=db.query(func.count(ContactMessage.id)).scalar() or 0,
        unread_messages=(
            db.query(func.count(ContactMessage.id))
            .filter(ContactMessage.is_read.is_(False))
            .scalar()
            or 0
        ),
        ai_chats=db.query(func.count(AIChatLog.id)).scalar() or 0,
        ai_tools=db.query(func.count(AIToolLog.id)).scalar() or 0,
        smtp_configured=settings.smtp_configured,
    )


@router.put("/profile", response_model=ProfileOut)
def update_profile(payload: ProfileUpdate, db: Session = Depends(get_db)) -> Profile:
    """Update the primary portfolio profile (creates one if none exists yet)."""
    updates = payload.model_dump(exclude_unset=True)
    profile = db.query(Profile).order_by(Profile.id.asc()).first()
    if profile is None:
        required_fields = ("full_name", "headline", "subheadline", "bio", "location", "email")
        missing = [field for field in required_fields if not updates.get(field)]
        if missing:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Missing required profile fields for initial creation: {', '.join(missing)}",
            )
        profile = Profile(**updates)
        db.add(profile)
    else:
        for key, value in updates.items():
            if value is not None:
                setattr(profile, key, value)
    db.commit()
    db.refresh(profile)
    return profile


# --- Projects CRUD ---


@router.post("/projects", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)) -> Project:
    """Create a new portfolio project with automatic unique slug generation."""
    slug_source = payload.slug if payload.slug and payload.slug.strip() else payload.title
    unique_slug = _ensure_unique_slug(db, slug_source)
    project = Project(
        title=payload.title,
        slug=unique_slug,
        summary=payload.summary,
        description=payload.description,
        category=payload.category,
        tech_stack=payload.tech_stack,
        highlights=payload.highlights,
        github_url=payload.github_url,
        live_url=payload.live_url,
        accent_color=payload.accent_color,
        featured=payload.featured,
        display_order=payload.display_order,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.put("/projects/{project_id}", response_model=ProjectOut)
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    db: Session = Depends(get_db),
) -> Project:
    """Update an existing project and keep its slug unique."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found.",
        )

    updates = payload.model_dump(exclude_unset=True)
    if "slug" in updates:
        raw_slug = updates.pop("slug")
        source = raw_slug if raw_slug and raw_slug.strip() else updates.get("title", project.title)
        project.slug = _ensure_unique_slug(db, source, exclude_project_id=project.id)

    for key, value in updates.items():
        if value is not None:
            setattr(project, key, value)

    db.commit()
    db.refresh(project)
    return project


@router.delete("/projects/{project_id}", response_model=DeleteResponse)
def delete_project(project_id: int, db: Session = Depends(get_db)) -> DeleteResponse:
    """Delete a project by ID."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found.",
        )
    db.delete(project)
    db.commit()
    return DeleteResponse(id=project_id)


# --- Skills CRUD ---


@router.post("/skills", response_model=SkillOut, status_code=status.HTTP_201_CREATED)
def create_skill(payload: SkillCreate, db: Session = Depends(get_db)) -> Skill:
    """Create a new skill entry."""
    skill = Skill(**payload.model_dump())
    db.add(skill)
    db.commit()
    db.refresh(skill)
    return skill


@router.put("/skills/{skill_id}", response_model=SkillOut)
def update_skill(
    skill_id: int,
    payload: SkillUpdate,
    db: Session = Depends(get_db),
) -> Skill:
    """Update an existing skill entry."""
    skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if skill is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Skill {skill_id} not found.",
        )
    for key, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(skill, key, value)
    db.commit()
    db.refresh(skill)
    return skill


@router.delete("/skills/{skill_id}", response_model=DeleteResponse)
def delete_skill(skill_id: int, db: Session = Depends(get_db)) -> DeleteResponse:
    """Delete a skill entry by ID."""
    skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if skill is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Skill {skill_id} not found.",
        )
    db.delete(skill)
    db.commit()
    return DeleteResponse(id=skill_id)


# --- Experience CRUD ---


@router.post("/experience", response_model=ExperienceOut, status_code=status.HTTP_201_CREATED)
def create_experience(payload: ExperienceCreate, db: Session = Depends(get_db)) -> Experience:
    """Create a new experience timeline entry."""
    item = Experience(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/experience/{experience_id}", response_model=ExperienceOut)
def update_experience(
    experience_id: int,
    payload: ExperienceUpdate,
    db: Session = Depends(get_db),
) -> Experience:
    """Update an existing experience entry."""
    item = db.query(Experience).filter(Experience.id == experience_id).first()
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Experience {experience_id} not found.",
        )
    for key, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/experience/{experience_id}", response_model=DeleteResponse)
def delete_experience(experience_id: int, db: Session = Depends(get_db)) -> DeleteResponse:
    """Delete an experience entry by ID."""
    item = db.query(Experience).filter(Experience.id == experience_id).first()
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Experience {experience_id} not found.",
        )
    db.delete(item)
    db.commit()
    return DeleteResponse(id=experience_id)


# --- Education CRUD ---


@router.post("/education", response_model=EducationOut, status_code=status.HTTP_201_CREATED)
def create_education(payload: EducationCreate, db: Session = Depends(get_db)) -> Education:
    """Create a new education entry."""
    item = Education(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/education/{education_id}", response_model=EducationOut)
def update_education(
    education_id: int,
    payload: EducationUpdate,
    db: Session = Depends(get_db),
) -> Education:
    """Update an existing education entry."""
    item = db.query(Education).filter(Education.id == education_id).first()
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Education {education_id} not found.",
        )
    for key, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/education/{education_id}", response_model=DeleteResponse)
def delete_education(education_id: int, db: Session = Depends(get_db)) -> DeleteResponse:
    """Delete an education entry by ID."""
    item = db.query(Education).filter(Education.id == education_id).first()
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Education {education_id} not found.",
        )
    db.delete(item)
    db.commit()
    return DeleteResponse(id=education_id)


# --- Certifications CRUD ---


@router.post("/certifications", response_model=CertificationOut, status_code=status.HTTP_201_CREATED)
def create_certification(
    payload: CertificationCreate,
    db: Session = Depends(get_db),
) -> Certification:
    """Create a new certification entry."""
    item = Certification(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/certifications/{certification_id}", response_model=CertificationOut)
def update_certification(
    certification_id: int,
    payload: CertificationUpdate,
    db: Session = Depends(get_db),
) -> Certification:
    """Update an existing certification entry."""
    item = db.query(Certification).filter(Certification.id == certification_id).first()
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Certification {certification_id} not found.",
        )
    for key, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/certifications/{certification_id}", response_model=DeleteResponse)
def delete_certification(
    certification_id: int,
    db: Session = Depends(get_db),
) -> DeleteResponse:
    """Delete a certification entry by ID."""
    item = db.query(Certification).filter(Certification.id == certification_id).first()
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Certification {certification_id} not found.",
        )
    db.delete(item)
    db.commit()
    return DeleteResponse(id=certification_id)


# --- Contact Messages ---


@router.get("/messages", response_model=list[ContactMessageOut])
def list_messages(db: Session = Depends(get_db)) -> list[ContactMessage]:
    """List contact messages newest first."""
    return (
        db.query(ContactMessage)
        .order_by(ContactMessage.created_at.desc(), ContactMessage.id.desc())
        .all()
    )


@router.patch("/messages/{message_id}", response_model=ContactMessageOut)
def mark_message_read(
    message_id: int,
    payload: ContactReadUpdate,
    db: Session = Depends(get_db),
) -> ContactMessage:
    """Toggle the read status of a contact message."""
    msg = db.query(ContactMessage).filter(ContactMessage.id == message_id).first()
    if msg is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Message {message_id} not found.",
        )
    msg.is_read = payload.is_read
    db.commit()
    db.refresh(msg)
    return msg


def _send_reply_email(to_email: str, subject: str, body: str) -> None:
    """Send a plaintext reply via stdlib smtplib using configured SMTP_* env vars."""
    host = settings.SMTP_HOST.strip()
    port = int(settings.SMTP_PORT)
    user = settings.SMTP_USER.strip()
    password = settings.SMTP_PASSWORD
    from_email = settings.SMTP_FROM_EMAIL.strip() or user

    safe_subject = re.sub(r"[\r\n]+", " ", subject).strip()
    safe_to = re.sub(r"[\r\n]+", "", to_email).strip()

    email_msg = EmailMessage()
    email_msg["From"] = from_email
    email_msg["To"] = safe_to
    email_msg["Reply-To"] = from_email
    email_msg["Subject"] = safe_subject
    email_msg.set_content(body)

    if port == 465:
        with smtplib.SMTP_SSL(host, port, timeout=15) as server:
            if user and password:
                server.login(user, password)
            server.send_message(email_msg)
    else:
        with smtplib.SMTP(host, port, timeout=15) as server:
            if settings.SMTP_USE_TLS:
                server.starttls()
            if user and password:
                server.login(user, password)
            server.send_message(email_msg)


@router.post("/messages/{message_id}/reply", response_model=ContactReplyResponse)
def reply_to_message(
    message_id: int,
    payload: ContactReplyRequest,
    db: Session = Depends(get_db),
) -> ContactReplyResponse:
    """Save an admin reply to a contact message and optionally send it via SMTP."""
    msg = db.query(ContactMessage).filter(ContactMessage.id == message_id).first()
    if msg is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Message {message_id} not found.",
        )

    email_sent = False
    delivery = "saved"
    notice = "Reply saved to your inbox."

    if payload.send_email:
        if settings.smtp_configured:
            try:
                _send_reply_email(msg.email, payload.subject, payload.body)
                email_sent = True
                delivery = "smtp"
                notice = "Reply emailed and saved to inbox."
            except Exception as exc:
                logger.warning("SMTP reply delivery failed for message %s: %s", message_id, type(exc).__name__)
                notice = (
                    "SMTP delivery failed; reply was saved to your inbox so nothing was lost. "
                    "Use Copy Reply or Open in Gmail to send it."
                )
        else:
            notice = (
                "SMTP is not configured; reply saved to your inbox. "
                "Use Copy Reply or Open in Gmail to send it."
            )

    msg.reply_subject = payload.subject
    msg.reply_body = payload.body
    msg.replied_at = utc_now()
    msg.reply_delivery = delivery
    msg.is_read = True
    db.commit()
    db.refresh(msg)

    return ContactReplyResponse(
        message=ContactMessageOut.model_validate(msg),
        delivery=delivery,
        email_sent=email_sent,
        notice=notice,
    )


@router.delete("/messages/{message_id}", response_model=DeleteResponse)
def delete_message(message_id: int, db: Session = Depends(get_db)) -> DeleteResponse:
    """Delete a contact message by ID."""
    msg = db.query(ContactMessage).filter(ContactMessage.id == message_id).first()
    if msg is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Message {message_id} not found.",
        )
    db.delete(msg)
    db.commit()
    return DeleteResponse(id=message_id)


# --- AI Audit Logs ---


@router.get("/ai-logs", response_model=AILogsResponse)
def get_ai_logs(
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> AILogsResponse:
    """Return recent AI chat and tool invocation logs."""
    chat_logs = (
        db.query(AIChatLog)
        .order_by(AIChatLog.created_at.desc(), AIChatLog.id.desc())
        .limit(limit)
        .all()
    )
    tool_logs = (
        db.query(AIToolLog)
        .order_by(AIToolLog.created_at.desc(), AIToolLog.id.desc())
        .limit(limit)
        .all()
    )
    return AILogsResponse(chat_logs=chat_logs, tool_logs=tool_logs)
