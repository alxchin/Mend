import datetime
import hashlib
import secrets

import bcrypt
from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuthToken, User

TOKEN_TTL = datetime.timedelta(days=30)


def hash_password(password: str) -> str:
    # bcrypt silently truncates input past 72 bytes -- acceptable for an
    # MVP-scale app, not worth a pre-hash step to work around.
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode()).hexdigest()


def create_token(db: Session, user: User) -> str:
    raw_token = secrets.token_hex(32)
    token = AuthToken(
        token_hash=hash_token(raw_token),
        user_id=user.id,
        expires_at=datetime.datetime.now(datetime.timezone.utc) + TOKEN_TTL,
    )
    db.add(token)
    db.flush()
    return raw_token


def _user_from_token(db: Session, raw_token: str) -> User | None:
    token_hash = hash_token(raw_token)
    token = db.query(AuthToken).filter(AuthToken.token_hash == token_hash).first()
    if token is None:
        return None
    expires_at = token.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=datetime.timezone.utc)
    if expires_at < datetime.datetime.now(datetime.timezone.utc):
        return None
    return db.get(User, token.user_id)


def _extract_bearer_token(request: Request) -> str | None:
    header = request.headers.get("Authorization")
    if not header or not header.startswith("Bearer "):
        return None
    return header.removeprefix("Bearer ").strip() or None


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    raw_token = _extract_bearer_token(request)
    if raw_token is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user = _user_from_token(db, raw_token)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    return user


def get_optional_user(request: Request, db: Session = Depends(get_db)) -> User | None:
    raw_token = _extract_bearer_token(request)
    if raw_token is None:
        return None
    user = _user_from_token(db, raw_token)
    if user is None:
        # A token WAS presented but is invalid/expired -- never silently
        # downgrade to anonymous, since that would mean a logged-in user's
        # session expiring mid-use quietly starts attributing new
        # experiments to nobody, with zero feedback.
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    return user
