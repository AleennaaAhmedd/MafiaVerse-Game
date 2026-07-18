# schemas.py
# MafiaVerse Pydantic Models (Data Validation)
# Ye file batati hai API mein kya aayega aur kya jaayega

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# USER SCHEMAS
# Signup ke waqt user ye data bhejega
class UserSignup(BaseModel):
    username: str = Field(min_length=3, max_length=20)
    email: str = Field(min_length=5)
    password: str = Field(min_length=6)
    avatar: Optional[str] = "default_avatar"


# Login ke waqt
class UserLogin(BaseModel):
    username: str
    password: str


# Token jo login ke baad milega
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str


# User ka profile dikhane ke liye
class UserProfile(BaseModel):
    id: int
    username: str
    email: str
    avatar: str
    total_wins: int
    total_losses: int
    total_matches: int

    class Config:
        from_attributes = True

# ROOM SCHEMAS
# Room banane ke waqt
class RoomCreate(BaseModel):
    room_name: str = Field(min_length=3, max_length=30)
    max_players: int = Field(ge=4, le=12, default=8)
    is_private: bool = False


# Room join karne ke waqt
class RoomJoin(BaseModel):
    room_code: str


# Room info dikhane ke liye
class RoomInfo(BaseModel):
    id: int
    room_code: str
    room_name: str
    max_players: int
    current_players: int
    is_private: bool
    status: str

    class Config:
        from_attributes = True

# GAME SCHEMAS
# Game ka status dikhane ke liye
class GameStatus(BaseModel):
    game_id: int
    phase: str
    round_number: int
    alive_players: List[str]
    dead_players: List[str]
    winner: Optional[str] = None


# Player ka role (sirf us player ko dikhega)
class MyRole(BaseModel):
    role: str
    is_alive: bool
    description: str

# NIGHT ACTION SCHEMAS
# Mafia kill karne ke liye
class MafiaKill(BaseModel):
    target_username: str


# Doctor save karne ke liye
class DoctorSave(BaseModel):
    save_username: str


# Detective investigate karne ke liye
class DetectiveCheck(BaseModel):
    check_username: str

# VOTING SCHEMAS
# Vote dene ke waqt
class CastVote(BaseModel):
    voted_for_username: str


# Vote results
class VoteResult(BaseModel):
    eliminated_player: Optional[str]
    role_revealed: Optional[str]
    message: str

# LEADERBOARD SCHEMAS
class LeaderboardEntry(BaseModel):
    rank: int
    username: str
    total_wins: int
    total_matches: int
    win_rate: float

    class Config:
        from_attributes = True