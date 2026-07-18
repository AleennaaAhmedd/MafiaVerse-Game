# crud/room_crud.py
# MafiaVerse Room Database Operations

from sqlalchemy.orm import Session
from fastapi import HTTPException, status
import models
import schemas
from utils.helpers import generate_room_code, log_game_event
from config import MIN_PLAYERS, MAX_PLAYERS

def create_room(
    db: Session,
    room_data: schemas.RoomCreate,
    host_id: int
) -> models.Room:

    # Unique room code generate karo
    # Pehle check karo ye code exist to nahi karta
    while True:
        code = generate_room_code()
        existing = db.query(models.Room).filter(
            models.Room.room_code == code
        ).first()
        if not existing:
            break   # Unique code mil gaya

    # Make new room
    new_room = models.Room(
        room_code=code,
        room_name=room_data.room_name,
        host_id=host_id,
        max_players=room_data.max_players,
        current_players=1,  # Host already in room
        is_private=room_data.is_private,
        status="waiting"
    )

    db.add(new_room)
    db.commit()
    db.refresh(new_room)

    log_game_event(
        f"Room created: '{new_room.room_name}' "
        f"(Code: {code}) by user_id={host_id}"
    )

    return new_room

def join_room(
    db: Session,
    room_code: str,
    user_id: int
) -> models.Room:

    # Room dhoondho
    room = db.query(models.Room).filter(
        models.Room.room_code == room_code
    ).first()

    # Room exist karta hai?
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Room with code '{room_code}' not found!"
        )

    # Room ka status check karo
    if room.status != "waiting":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Game already started! Cannot join now."
        )

    # Room full to nahi?
    if room.current_players >= room.max_players:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Room is full! ({room.current_players}/{room.max_players})"
        )

    # Players count update karo
    room.current_players += 1
    db.commit()
    db.refresh(room)

    log_game_event(
        f"User {user_id} joined room '{room.room_name}' "
        f"({room.current_players}/{room.max_players})"
    )

    return room

def get_room_by_code(db: Session, room_code: str) -> models.Room:
    room = db.query(models.Room).filter(
        models.Room.room_code == room_code
    ).first()
    return room

def get_available_rooms(db: Session) -> list:
    rooms = db.query(models.Room).filter(
        models.Room.status == "waiting",
        models.Room.is_private == False
    ).all()
    return rooms

def update_room_status(
    db: Session,
    room_id: int,
    new_status: str
) -> models.Room:
    room = db.query(models.Room).filter(
        models.Room.id == room_id
    ).first()

    if room:
        room.status = new_status
        db.commit()
        db.refresh(room)

    return room