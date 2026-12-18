
from pwdlib import PasswordHash

from app.repositories.user_repository import (
    get_user_by_email,
    create_user
)
from app.services.token_service import create_access_token


password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Convert a plain password into a secure hash."""
    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    """Verify a plain password against its stored hash."""
    return password_hash.verify(plain_password, hashed_password)


def register_user(db, email: str, password: str):
    """Register a new user."""

    existing_user = get_user_by_email(db, email)

    if existing_user:
        return None

    hashed_password = hash_password(password)

    new_user = create_user(
        db=db,
        email=email,
        hashed_password=hashed_password
    )

    return new_user


def authenticate_user(db, email: str, password: str):
    """Authenticate user credentials and generate access token."""

    user = get_user_by_email(db, email)

    if not user:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
