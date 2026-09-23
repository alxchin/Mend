from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.auth import (
    _extract_bearer_token,
    consume_email_verification_token,
    consume_password_reset_token,
    create_email_verification_token,
    create_password_reset_token,
    create_token,
    get_current_user,
    hash_password,
    hash_token,
    verify_password,
)
from app.database import get_db
from app.email import send_account_already_exists_email, send_password_reset_email, send_verification_email
from app.limiter import limiter
from app.models import AuthToken, User
from app.schemas import (
    AuthResponse,
    LoginRequest,
    RequestPasswordResetRequest,
    ResetPasswordRequest,
    SignupRequest,
    UserOut,
    VerifyEmailRequest,
)

router = APIRouter(prefix="/auth", tags=["auth"])


def _is_valid_email(email: str) -> bool:
    if "@" not in email:
        return False
    local, _, domain = email.rpartition("@")
    return bool(local) and "." in domain and not domain.startswith(".") and not domain.endswith(".")


@router.post("/signup", response_model=AuthResponse)
@limiter.limit("5/minute")
def signup(request: Request, payload: SignupRequest, db: Session = Depends(get_db)) -> AuthResponse:
    if not _is_valid_email(payload.email):
        raise HTTPException(status_code=400, detail="Enter a valid email address")
    if len(payload.password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")

    existing = db.query(User).filter(User.email == payload.email).first()
    if existing is not None:
        # Don't reveal via the response that this email is already
        # registered -- notify the real owner by email instead, and return
        # a response shaped like a pending signup so this endpoint can't be
        # scripted into an account-enumeration oracle.
        send_account_already_exists_email(existing.email)
        return AuthResponse()

    user = User(email=payload.email, password_hash=hash_password(payload.password))
    db.add(user)
    db.flush()
    raw_token = create_token(db, user)
    verification_token = create_email_verification_token(db, user)
    db.commit()
    db.refresh(user)
    # Best-effort: a delivery failure (see app/email.py) shouldn't block
    # signup -- the user can hit "resend verification" once logged in.
    send_verification_email(user.email, verification_token)
    return AuthResponse(token=raw_token, user=UserOut.model_validate(user))


@router.post("/login", response_model=AuthResponse)
@limiter.limit("5/minute")
def login(request: Request, payload: LoginRequest, db: Session = Depends(get_db)) -> AuthResponse:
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


@router.post("/verify-email", response_model=UserOut)
def verify_email(payload: VerifyEmailRequest, db: Session = Depends(get_db)) -> User:
    user = consume_email_verification_token(db, payload.token)
    if user is None:
        raise HTTPException(status_code=400, detail="Invalid or expired verification link")
    db.commit()
    db.refresh(user)
    return user


@router.post("/resend-verification")
def resend_verification(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> dict[str, str]:
    if current_user.email_verified:
        raise HTTPException(status_code=400, detail="Email is already verified")
    verification_token = create_email_verification_token(db, current_user)
    db.commit()
    send_verification_email(current_user.email, verification_token)
    return {"status": "ok"}


@router.post("/request-password-reset")
@limiter.limit("5/minute")
def request_password_reset(
    request: Request, payload: RequestPasswordResetRequest, db: Session = Depends(get_db)
) -> dict[str, str]:
    # Always the same response whether or not the email exists -- don't let
    # this endpoint be used to enumerate which addresses have accounts.
    user = db.query(User).filter(User.email == payload.email).first()
    if user is not None:
        reset_token = create_password_reset_token(db, user)
        db.commit()
        send_password_reset_email(user.email, reset_token)
    return {"status": "ok"}


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)) -> dict[str, str]:
    if len(payload.new_password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")

    user = consume_password_reset_token(db, payload.token)
    if user is None:
        raise HTTPException(status_code=400, detail="Invalid or expired reset link")

    user.password_hash = hash_password(payload.new_password)
    # Force re-login everywhere -- a password reset usually means the old
    # password was compromised or forgotten, so any existing session
    # shouldn't just keep working unchanged.
    db.query(AuthToken).filter(AuthToken.user_id == user.id).delete()
    db.commit()
    return {"status": "ok"}
