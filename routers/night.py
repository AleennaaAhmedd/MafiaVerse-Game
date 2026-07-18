# routers/night.py
# MafiaVerse Night Phase APIs

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
import models
import schemas
from auth.auth import get_current_user
from crud import game_crud, user_crud
from services.game_engine import process_night

router = APIRouter(prefix="/night", tags=["🌙 Night Phase"])

def verify_game_and_player(
    db: Session,
    game_id: int,
    user_id: int,
    expected_role: str = None
):
    game = game_crud.get_game_by_id(db, game_id)
    if not game:
        raise HTTPException(404, "Game not found!")

    if game.phase != "night":
        raise HTTPException(
            400,
            f"Night phase nahi hai! Current: {game.phase}"
        )

    player = db.query(models.PlayerInGame).filter(
        models.PlayerInGame.game_id == game_id,
        models.PlayerInGame.user_id == user_id,
        models.PlayerInGame.is_alive == True
    ).first()

    if not player:
        raise HTTPException(
            400,
            "Tum is game mein nahi ho ya already mar gaye ho!"
        )

    if expected_role and player.role != expected_role:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            f"Ye action sirf {expected_role} kar sakta hai! "
            f"Tumhara role: {player.role}"
        )

    return game, player

# API 1: MAFIA KILL
# Method: POST
# URL: /night/{game_id}/mafia-kill
# Auth: Sirf Mafia role wala
@router.post("/{game_id}/mafia-kill")
def mafia_kill(
    game_id: int,
    kill_data: schemas.MafiaKill,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    game, player = verify_game_and_player(
        db, game_id, current_user.id, "Mafia"
    )

    # Target dhundho
    target_user = user_crud.get_user_by_username(
        db, kill_data.target_username
    )
    if not target_user:
        raise HTTPException(404, "Player not found!")

    # Target alive hai?
    target_in_game = db.query(models.PlayerInGame).filter(
        models.PlayerInGame.game_id == game_id,
        models.PlayerInGame.user_id == target_user.id,
        models.PlayerInGame.is_alive == True
    ).first()

    if not target_in_game:
        raise HTTPException(
            400,
            f"'{kill_data.target_username}' already dead hai!"
        )

    # Apne aap ko nahi maar sakte
    if target_user.id == current_user.id:
        raise HTTPException(
            400,
            "Tum khud ko kill nahi kar sakte!"
        )

    # Kill action save karo
    game_crud.save_night_action(
        db=db,
        game_id=game_id,
        round_number=game.round_number,
        mafia_target_id=target_user.id
    )

    return {
        "message": (
            f"✅ Tumne '{kill_data.target_username}' "
            f"ko target kiya hai!"
        ),
        "instruction": (
            "Ab Doctor aur Detective apne actions karein. "
            "Phir POST /night/{game_id}/resolve se "
            "raat khatam karo."
        )
    }

# API 2: DOCTOR SAVE
# Method: POST
# URL: /night/{game_id}/doctor-save
# Auth: Sirf Doctor role wala
@router.post("/{game_id}/doctor-save")
def doctor_save(
    game_id: int,
    save_data: schemas.DoctorSave,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    game, player = verify_game_and_player(
        db, game_id, current_user.id, "Doctor"
    )

    # Save target dhundho
    save_user = user_crud.get_user_by_username(
        db, save_data.save_username
    )
    if not save_user:
        raise HTTPException(404, "Player not found!")

    # Save target alive hai?
    save_in_game = db.query(models.PlayerInGame).filter(
        models.PlayerInGame.game_id == game_id,
        models.PlayerInGame.user_id == save_user.id,
        models.PlayerInGame.is_alive == True
    ).first()

    if not save_in_game:
        raise HTTPException(
            400,
            "Ye player already dead hai, save nahi kar sakte!"
        )

    # Save action save karo
    game_crud.save_night_action(
        db=db,
        game_id=game_id,
        round_number=game.round_number,
        doctor_save_id=save_user.id
    )

    return {
        "message": (
            f"💉 Tumne '{save_data.save_username}' "
            f"ko save kiya hai!"
        ),
        "secret": "⚠️ Kisi ko mat batana!"
    }

# API 3: DETECTIVE CHECK
# Method: POST
# URL: /night/{game_id}/detective-check
# Auth: Sirf Detective role wala
@router.post("/{game_id}/detective-check")
def detective_check(
    game_id: int,
    check_data: schemas.DetectiveCheck,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    game, player = verify_game_and_player(
        db, game_id, current_user.id, "Detective"
    )

    # Check target dhundho
    check_user = user_crud.get_user_by_username(
        db, check_data.check_username
    )
    if not check_user:
        raise HTTPException(404, "Player not found!")

    # Target in game?
    target_in_game = db.query(models.PlayerInGame).filter(
        models.PlayerInGame.game_id == game_id,
        models.PlayerInGame.user_id == check_user.id
    ).first()

    if not target_in_game:
        raise HTTPException(400, "Ye player is game mein nahi hai!")

    # Result check karo
    if target_in_game.role == "Mafia":
        result = "🚨 MAFIA! Ye player Mafia hai!"
    else:
        result = "✅ INNOCENT! Ye player Mafia nahi hai."

    # Save karo
    game_crud.save_night_action(
        db=db,
        game_id=game_id,
        round_number=game.round_number,
        detective_check_id=check_user.id,
        detective_result=target_in_game.role
    )

    return {
        "investigated": check_data.check_username,
        "result": result,
        "secret": "⚠️ Ye information sirf tumhare liye hai!"
    }

# API 4: NIGHT RESOLVE — Raat Khatam Karo
# Method: POST
# URL: /night/{game_id}/resolve
# Auth: Token required
@router.post("/{game_id}/resolve")
def resolve_night(
    game_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return process_night(db, game_id)