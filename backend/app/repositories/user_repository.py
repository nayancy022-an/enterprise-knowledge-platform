
from app.models.user import User

#Check karega ki email already registered hai ya nahi
def get_user_by_email(db, email: str):
    """Find a user by email address."""

    return (
        db.query(User)
        .filter(User.email == email)
        .first()
    )

#JWT token se user identify karne mein help karega
def get_user_by_id(db, user_id: int):
    """Find a user by their ID."""

    return (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )

#New user database mein save karega
def create_user(db, email: str, hashed_password: str):
    """Create and save a new user."""

    try:
        new_user = User(
            email=email,
            hashed_password=hashed_password
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return new_user

    except Exception:
        db.rollback()
        raise
