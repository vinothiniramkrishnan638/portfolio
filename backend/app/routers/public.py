"""Public read-only portfolio endpoints, health check, and contact submission."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_database_dialect, get_db
from app.models import Certification, ContactMessage, Education, Experience, Profile, Project, Skill
from app.schemas import (
    CertificationOut,
    ContactCreate,
    ContactReceipt,
    EducationOut,
    ExperienceOut,
    HealthResponse,
    PortfolioResponse,
    ProjectOut,
    SkillOut,
)

router = APIRouter(tags=["public"])


@router.get("/health", response_model=HealthResponse)
def health_check(db: Session = Depends(get_db)) -> HealthResponse:
    """Return service health, active database dialect, and configured AI provider."""
    db_status = "ok"
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "degraded"
    return HealthResponse(
        status=db_status,
        database=get_database_dialect(db.get_bind()),
        ai_provider=settings.AI_PROVIDER,
    )


@router.get("/api/portfolio", response_model=PortfolioResponse)
def get_portfolio(db: Session = Depends(get_db)) -> PortfolioResponse:
    """Return complete public portfolio payload in one round-trip."""
    profile = db.query(Profile).order_by(Profile.id.asc()).first()
    projects = db.query(Project).order_by(Project.display_order.asc(), Project.id.asc()).all()
    skills = db.query(Skill).order_by(Skill.display_order.asc(), Skill.id.asc()).all()
    experience = (
        db.query(Experience).order_by(Experience.display_order.asc(), Experience.id.asc()).all()
    )
    education = (
        db.query(Education).order_by(Education.display_order.asc(), Education.id.asc()).all()
    )
    certifications = (
        db.query(Certification)
        .order_by(Certification.display_order.asc(), Certification.id.asc())
        .all()
    )
    return PortfolioResponse(
        profile=profile,
        projects=projects,
        skills=skills,
        experience=experience,
        education=education,
        certifications=certifications,
    )


@router.get("/api/projects", response_model=list[ProjectOut])
def list_projects(
    category: str | None = Query(default=None, max_length=80),
    featured: bool | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[Project]:
    """List portfolio projects ordered by display_order."""
    query = db.query(Project)
    if category:
        query = query.filter(Project.category == category)
    if featured is not None:
        query = query.filter(Project.featured == featured)
    return query.order_by(Project.display_order.asc(), Project.id.asc()).all()


@router.get("/api/projects/{project_id}", response_model=ProjectOut)
def get_project(project_id: int, db: Session = Depends(get_db)) -> Project:
    """Fetch a single project by numeric ID."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found.",
        )
    return project


@router.get("/api/skills", response_model=list[SkillOut])
def list_skills(
    category: str | None = Query(default=None, max_length=80),
    db: Session = Depends(get_db),
) -> list[Skill]:
    """List technical skills ordered by display_order."""
    query = db.query(Skill)
    if category:
        query = query.filter(Skill.category == category)
    return query.order_by(Skill.display_order.asc(), Skill.id.asc()).all()


@router.get("/api/experience", response_model=list[ExperienceOut])
def list_experience(db: Session = Depends(get_db)) -> list[Experience]:
    """List career experience items ordered by display_order."""
    return db.query(Experience).order_by(Experience.display_order.asc(), Experience.id.asc()).all()


@router.get("/api/education", response_model=list[EducationOut])
def list_education(db: Session = Depends(get_db)) -> list[Education]:
    """List academic education items ordered by display_order."""
    return db.query(Education).order_by(Education.display_order.asc(), Education.id.asc()).all()


@router.get("/api/certifications", response_model=list[CertificationOut])
def list_certifications(db: Session = Depends(get_db)) -> list[Certification]:
    """List certifications ordered by display_order."""
    return (
        db.query(Certification)
        .order_by(Certification.display_order.asc(), Certification.id.asc())
        .all()
    )


@router.post("/api/contact", response_model=ContactReceipt, status_code=status.HTTP_201_CREATED)
def submit_contact(payload: ContactCreate, db: Session = Depends(get_db)) -> ContactReceipt:
    """Store a visitor contact form message."""
    entry = ContactMessage(
        name=payload.name,
        email=payload.email,
        subject=payload.subject,
        message=payload.message,
        is_read=False,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return ContactReceipt(id=entry.id, status="received", created_at=entry.created_at)
