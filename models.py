# models.py
# MafiaVerse Database Tables

from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

# Users
# Har player ka account yahan store hoga
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    avatar = Column(String, default="default_avatar")
    total_wins = Column(Integer, default=0)
    total_losses = Column(Integer, default=0)
    total_matches = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships ye batata hai ke User ka PlayerInGame se connection hai
    games = relationship("PlayerInGame", back_populates="user")
    votes_cast = relationship("Vote", back_populates="voter")

# Rooms
# Game rooms yahan store hongi
class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    room_code = Column(String, unique=True, index=True)
    room_name = Column(String, nullable=False)
    host_id = Column(Integer, ForeignKey("users.id"))
    max_players = Column(Integer, default=8)
    current_players = Column(Integer, default=0)
    is_private = Column(Boolean, default=False)
    status = Column(String, default="waiting")
    # Status options: waiting, playing, ended
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    games = relationship("Game", back_populates="room")

# Games
# Active aur past games yahan hain
class Game(Base):
    __tablename__ = "games"

    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("rooms.id"))
    phase = Column(String, default="waiting")
    # Phase: waiting, night, day, voting, ended
    round_number = Column(Integer, default=0)
    winner = Column(String, nullable=True)
    # Winner: "Villagers" ya "Mafia" ya null (game chal raha hai)
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)

    # Relationships
    room = relationship("Room", back_populates="games")
    players = relationship("PlayerInGame", back_populates="game")
    votes = relationship("Vote", back_populates="game")
    night_actions = relationship("NightAction", back_populates="game")

# PlayerInGame
# Kaun sa player kis game mein hai, kya role mila
class PlayerInGame(Base):
    __tablename__ = "players_in_game"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    game_id = Column(Integer, ForeignKey("games.id"))
    role = Column(String, nullable=True)
    # Role: Mafia, Doctor, Detective, Villager
    is_alive = Column(Boolean, default=True)
    joined_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="games")
    game = relationship("Game", back_populates="players")

# Votes
# Kisne kise vote diya
class Vote(Base):
    __tablename__ = "votes"

    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id"))
    voter_id = Column(Integer, ForeignKey("users.id"))
    voted_for_id = Column(Integer, nullable=False)
    round_number = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    game = relationship("Game", back_populates="votes")
    voter = relationship("User", back_populates="votes_cast")

# NightActions
# Raat mein kya hua kill, save, investigate
class NightAction(Base):
    __tablename__ = "night_actions"

    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id"))
    round_number = Column(Integer)
    mafia_target_id = Column(Integer, nullable=True)
    doctor_save_id = Column(Integer, nullable=True)
    detective_check_id = Column(Integer, nullable=True)
    detective_result = Column(String, nullable=True)
    # "Mafia" ya "Innocent"
    was_saved = Column(Boolean, default=False)
    # Doctor ne save kiya ya nahi

    # Relationship
    game = relationship("Game", back_populates="night_actions")

# MatchHistory
# Game khatam hone ke baad result save hota hai
class MatchHistory(Base):
    __tablename__ = "match_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    game_id = Column(Integer, ForeignKey("games.id"))
    role_played = Column(String)
    result = Column(String)
    # "Won" ya "Lost"
    rounds_survived = Column(Integer, default=0)
    recorded_at = Column(DateTime, default=datetime.utcnow)