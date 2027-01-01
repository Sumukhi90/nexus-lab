from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.core.auth import (
    create_session,
    get_optional_user,
    hash_password,
    require_user,
    token_hash,
)
from app.core.auth import verify_password
from app.core.config import get_settings
from app.db.database import get_db
from app.db.models import User, UserSession
from app.schemas.auth import LoginRequest, RegisterRequest, UserResponse

router = APIRouter(tags=["authentication"])


@router.post("/auth/register", response_model=UserResponse)
def register(request: RegisterRequest, response: Response, db: Session = Depends(get_db)) -> dict:
    email = str(request.email).strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="An account already exists for this email.")
    user = User(
        email=email,
        display_name=request.display_name.strip(),
        password_hash=hash_password(request.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token, expires = create_session(db, user)
    settings = get_settings()
    response.set_cookie(
        "nexus_session",
        token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        max_age=settings.session_ttl_hours * 3600,
    )
    return {
        "id": user.id,
        "email": user.email,
        "display_name": user.display_name,
        "role": user.role,
    }


@router.post("/auth/login", response_model=UserResponse)
def login(request: LoginRequest, response: Response, db: Session = Depends(get_db)) -> dict:
    email = str(request.email).strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if user is None or not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    token, expires = create_session(db, user)
    settings = get_settings()
    response.set_cookie(
        "nexus_session",
        token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        max_age=settings.session_ttl_hours * 3600,
    )
    return {
        "id": user.id,
        "email": user.email,
        "display_name": user.display_name,
        "role": user.role,
    }


@router.post("/auth/logout")
def logout(request: Request, response: Response, db: Session = Depends(get_db)) -> dict:
    token = request.cookies.get("nexus_session")
    if token:
        db.query(UserSession).filter(
            UserSession.token_hash == token_hash(token)
        ).delete()
        db.commit()
    settings = get_settings()
    response.delete_cookie(
        "nexus_session",
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
    )
    return {"status": "logged_out"}


@router.get("/auth/me", response_model=UserResponse)
def current_user(user: User = Depends(require_user)) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "display_name": user.display_name,
        "role": user.role,
    }
