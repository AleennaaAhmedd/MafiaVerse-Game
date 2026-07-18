# routers/game.py
# MafiaVerse Game APIs

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database import get_db
import models
from auth.auth import get_current_user
from services.game_engine import (
    start_game,
    get_player_role,
    get_game_status
)
from crud.room_crud import get_room_by_code
from crud.game_crud import get_active_game_by_room

router = APIRouter(prefix="/game", tags=["🎮 Game"])

# API 1: START GAME
# Method: POST
# URL: /game/start/{room_code}
# Auth: Token required (sirf host start kar sakta hai)
@router.post(
    "/start/{room_code}",
    status_code=status.HTTP_201_CREATED
)
def start_game_api(
    room_code: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    from fastapi import HTTPException

    # Room dhundho
    room = get_room_by_code(db, room_code)
    if not room:
        raise HTTPException(404, f"Room '{room_code}' not found!")

    # Sirf host game start kar sakta hai
    if room.host_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sirf room ka host game start kar sakta hai!"
        )

    # Room mein enough players hain?
    if room.current_players < 4:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Kam se kam 4 players chahiye! "
                f"Abhi {room.current_players} hain."
            )
        )

    # Room status update karo
    from crud.room_crud import update_room_status
    update_room_status(db, room.id, "playing")

    # Is room ke players ki IDs nikalo
    # (Simplified: room mein current players ki IDs chahiye)
    # Real mein yahan room-player join table hoti
    # Abhi hum dummy player IDs use kar rahe hain
    player_ids = [current_user.id]

    # Database se room ke players lo
    all_players_in_room = db.query(models.User).limit(
        room.current_players
    ).all()
    player_ids = [p.id for p in all_players_in_room]

    # Game start karo
    result = start_game(db, room.id, player_ids)
    return result

# API 2: GAME STATUS
# Method: GET
# URL: /game/{game_id}/status
# Auth: Token required
@router.get("/{game_id}/status")
def game_status_api(
    game_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return get_game_status(db, game_id)

# API 3: MY SECRET ROLE
# Method: GET
# URL: /game/{game_id}/my-role
# Auth: Token required
@router.get("/{game_id}/my-role")
def my_role_api(
    game_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return get_player_role(db, game_id, current_user.id)