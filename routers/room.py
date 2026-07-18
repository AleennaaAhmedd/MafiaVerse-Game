# routers/room.py
# MafiaVerse Room APIs

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database import get_db
import schemas
import models
from crud import room_crud
from auth.auth import get_current_user

router = APIRouter(prefix="/room", tags=["🚪 Rooms"])

# API 1: CREATE ROOM
# Method: POST
# URL: /room/create
# Auth: Token required
@router.post("/create", status_code=status.HTTP_201_CREATED)
def create_room(
    room_data: schemas.RoomCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    new_room = room_crud.create_room(db, room_data, current_user.id)

    return {
        "message": "✅ Room created successfully!",
        "room_code": new_room.room_code,
        "room_name": new_room.room_name,
        "max_players": new_room.max_players,
        "current_players": new_room.current_players,
        "instruction": (
            f"Share this code with friends: {new_room.room_code} "
            f"| Min players needed: 4"
        )
    }

# API 2: JOIN ROOM
# Method: POST
# URL: /room/join
# Auth: Token required
@router.post("/join")
def join_room(
    join_data: schemas.RoomJoin,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    room = room_crud.join_room(db, join_data.room_code, current_user.id)

    return {
        "message": f"✅ Joined room '{room.room_name}' successfully!",
        "room_code": room.room_code,
        "players": f"{room.current_players}/{room.max_players}",
        "status": room.status,
        "instruction": "Ab host game start karega!"
    }

# API 3: ALL AVAILABLE ROOMS
# Method: GET
# URL: /room/available
# Auth: Token required
@router.get("/available")
def get_available_rooms(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    rooms = room_crud.get_available_rooms(db)

    if not rooms:
        return {
            "message": "No rooms available right now.",
            "rooms": [],
            "tip": "Create your own room!"
        }

    room_list = []
    for room in rooms:
        room_list.append({
            "room_code": room.room_code,
            "room_name": room.room_name,
            "players": f"{room.current_players}/{room.max_players}",
            "is_private": room.is_private
        })

    return {
        "total_rooms": len(room_list),
        "rooms": room_list
    }

# API 4: ROOM DETAILS
# Method: GET
# URL: /room/{room_code}
# Auth: Token required
@router.get("/{room_code}")
def get_room_details(
    room_code: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    from fastapi import HTTPException
    room = room_crud.get_room_by_code(db, room_code)

    if not room:
        raise HTTPException(
            status_code=404,
            detail=f"Room '{room_code}' not found!"
        )

    return {
        "room_code": room.room_code,
        "room_name": room.room_name,
        "host_id": room.host_id,
        "players": f"{room.current_players}/{room.max_players}",
        "is_private": room.is_private,
        "status": room.status,
        "created_at": room.created_at
    }