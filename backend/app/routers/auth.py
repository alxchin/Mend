from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.auth import (
    _extract_bearer_token,
    create_token,
    get_current_user,
    hash_password,
    hash_token,
    verify_password,
)
from app.database import get_db
from app.models import AuthToken, User
from app.schemas import AuthResponse, LoginRequest, SignupRequest, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


def _is_valid_email(email: str) -> bool:
    if "@" not in email:
        return False
    local, _, domain = email.rpartition("@")
    return bool(local) and "." in domain and not domain.startswith(".") and not domain.endswith(".")


@router.post("/signup", response_model=AuthResponse)
def signup(payload: SignupRequest, db: Session = Depends(get_db)) -> AuthResponse:
    if not _is_valid_email(payload.email):
        raise HTTPException(status_code=400, detail="Enter a valid email address")
    if len(payload.password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")

    existing = db.query(User).filter(User.email == payload.email).first()
    if existing is not None:
        raise HTTPException(status_code=400, detail="An account with this email already exists")

    user = User(email=payload.email, password_hash=hash_password(payload.password))
    db.add(user)
    db.flush()
    raw_token = create_token(db, user)
    db.commit()
    db.refresh(user)
    return AuthResponse(token=raw_token, user=UserOut.model_validate(user))


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> AuthResponse:
    invalid = HTTPException(status_code=401, detail="Invalid email or password")

    user = db.query(User).filter(User.email == payload.email).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise invalid

    raw_token = create_token(db, user)
    db.commit()
    return AuthResponse(token=raw_token, user=UserOut.model_validate(user))


@router.post("/logout")
def logout(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    raw_token = _extract_bearer_token(request)
    token_hash = hash_token(raw_token) if raw_token else None
    db.query(AuthToken).filter(
        AuthToken.token_hash == token_hash, AuthToken.user_id == current_user.id
    ).delete()
    db.commit()
    return {"status": "ok"}


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user
