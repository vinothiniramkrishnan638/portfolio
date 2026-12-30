"""Admin authentication endpoints (JWT login and identity lookup)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AdminUser
from app.schemas import AdminOut, LoginRequest, LoginResponse
from app.security import create_access_token, get_current_admin, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> LoginResponse:
    """Authenticate an admin account and return a Bearer JWT."""
    admin = db.query(AdminUser).filter(AdminUser.email == payload.email).first()
    if admin is None or not verify_password(payload.password, admin.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token({"sub": str(admin.id), "email": admin.email})
    return LoginResponse(
        access_token=token,
        token_type="bearer",
        admin=AdminOut.model_validate(admin),
    )


@router.get("/me", response_model=AdminOut)
def get_me(current_admin: AdminUser = Depends(get_current_admin)) -> AdminOut:
    """Return the currently authenticated admin user profile."""
    return AdminOut.model_validate(current_admin)
