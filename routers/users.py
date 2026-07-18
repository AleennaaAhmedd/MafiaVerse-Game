# routers/users.py
# MafiaVerse — User APIs, Signup, Login, Profile endpoints

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database import get_db
import schemas
from crud import user_crud
from auth.security import create_access_token
from auth.auth import get_current_user
from utils.helpers import calculate_win_rate
import models

# Router banao ye main.py mein include hoga
router = APIRouter(prefix="/users", tags=["👤 Users"])

# API 1: SIGNUP Naya Account Banao
# Method: POST
# URL: /users/signup
# Body: username, email, password, avatar
@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(
    user_data: schemas.UserSignup,
    db: Session = Depends(get_db)
):
    # User banao (crud function call karo)
    new_user = user_crud.create_user(db, user_data)

    return {
        "message": f"✅ Welcome to MafiaVerse, {new_user.username}!",
        "user_id": new_user.id,
        "username": new_user.username
    }

# API 2: LOGIN Token Lo
# Method: POST
# URL: /users/login
# Body: username, password
@router.post("/login")
def login(
    login_data: schemas.UserLogin,
    db: Session = Depends(get_db)
):
    # User verify karo
    user = user_crud.authenticate_user(
        db,
        login_data.username,
        login_data.password
    )

    # Token banao
    token = create_access_token(data={"sub": user.username})

    return {
        "message": f"🎭 Welcome back, {user.username}!",
        "access_token": token,
        "token_type": "bearer",
        "username": user.username,
        "instruction": "Copy this token. /docs mein 'Authorize' button pe paste karo!"
    }

# API 3: MY PROFILE Apna Profile Dekho
# Method: GET
# URL: /users/profile
# Auth: Token required
@router.get("/profile")
def my_profile(
    current_user: models.User = Depends(get_current_user)
):
    win_rate = calculate_win_rate(
        current_user.total_wins,
        current_user.total_matches
    )

    return {
        "username": current_user.username,
        "email": current_user.email,
        "avatar": current_user.avatar,
        "stats": {
            "total_matches": current_user.total_matches,
            "total_wins": current_user.total_wins,
            "total_losses": current_user.total_losses,
            "win_rate": f"{win_rate}%"
        }
    }

# API 4: GET ANY USER PROFILE
# Method: GET
# URL: /users/{username}
@router.get("/{username}")
def get_user_profile(
    username: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    user = user_crud.get_user_by_username(db, username)

    if not user:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=404,
            detail=f"User '{username}' not found!"
        )

    win_rate = calculate_win_rate(user.total_wins, user.total_matches)

    return {
        "username": user.username,
        "avatar": user.avatar,
        "total_matches": user.total_matches,
        "total_wins": user.total_wins,
        "win_rate": f"{win_rate}%"
    }