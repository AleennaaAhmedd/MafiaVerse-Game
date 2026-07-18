# crud/user_crud.py
# MafiaVerse User Database Operations

from sqlalchemy.orm import Session
from fastapi import HTTPException, status
import models
import schemas
from auth.security import hash_password, verify_password
from utils.helpers import log_game_event

def create_user(db: Session, user_data: schemas.UserSignup) -> models.User:

    # Check karo username pehle se exist karta hai ya nahi
    existing_username = db.query(models.User).filter(
        models.User.username == user_data.username
    ).first()

    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Username '{user_data.username}' already taken!"
        )

    # Check karo email pehle se exist karta hai ya nahi
    existing_email = db.query(models.User).filter(
        models.User.email == user_data.email
    ).first()

    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered!"
        )

    # Password hash karo — plain text kabhi save nahi karte
    hashed_pw = hash_password(user_data.password)

    # Naya user object banao
    new_user = models.User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hashed_pw,
        avatar=user_data.avatar or "default_avatar"
    )

    # Database mein save karo
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Log karo
    log_game_event(f"New user registered: {new_user.username}")

    return new_user

def authenticate_user(
    db: Session,
    username: str,
    password: str
) -> models.User:

    # User dhundho
    user = db.query(models.User).filter(
        models.User.username == username
    ).first()

    # User nahi mila
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    # Password check karo
    if not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    # Account active hai?
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account is deactivated"
        )

    log_game_event(f"User logged in: {username}")
    return user

def get_user_by_username(db: Session, username: str) -> models.User:
    user = db.query(models.User).filter(
        models.User.username == username
    ).first()
    return user

def get_user_by_id(db: Session, user_id: int) -> models.User:
    user = db.query(models.User).filter(
        models.User.id == user_id
    ).first()
    return user

def update_user_stats(
    db: Session,
    user_id: int,
    won: bool
):
    user = get_user_by_id(db, user_id)
    if not user:
        return

    # Stats update karo
    user.total_matches += 1
    if won:
        user.total_wins += 1
    else:
        user.total_losses += 1

    db.commit()
    db.refresh(user)
    return user

def get_top_players(db: Session, limit: int = 10) -> list:
    # Wins ke hisaab se sort karo, top 10 lo
    players = db.query(models.User).filter(
        models.User.total_matches > 0
    ).order_by(
        models.User.total_wins.desc()
    ).limit(limit).all()

    return players