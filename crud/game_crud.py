# crud/game_crud.py
# MafiaVerse Game Database Operations

from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime
import models
from utils.helpers import log_game_event

def create_game(db: Session, room_id: int) -> models.Game:

    new_game = models.Game(
        room_id=room_id,
        phase="night",       # Game raat se shuru hogi
        round_number=1,      # Pehla round
        winner=None          # Abhi koi winner nahi
    )

    db.add(new_game)
    db.commit()
    db.refresh(new_game)

    log_game_event(
        f"New game created for room_id={room_id}",
        new_game.id
    )

    return new_game

def add_player_to_game(
    db: Session,
    game_id: int,
    user_id: int
) -> models.PlayerInGame:

    # Pehle check karo player already add to nahi hai
    existing = db.query(models.PlayerInGame).filter(
        models.PlayerInGame.game_id == game_id,
        models.PlayerInGame.user_id == user_id
    ).first()

    if existing:
        return existing

    player_in_game = models.PlayerInGame(
        user_id=user_id,
        game_id=game_id,
        is_alive=True
    )

    db.add(player_in_game)
    db.commit()
    db.refresh(player_in_game)

    return player_in_game

def get_game_by_id(db: Session, game_id: int) -> models.Game:
    game = db.query(models.Game).filter(
        models.Game.id == game_id
    ).first()
    return game

def get_active_game_by_room(
    db: Session,
    room_id: int
) -> models.Game:
    game = db.query(models.Game).filter(
        models.Game.room_id == room_id,
        models.Game.winner == None
    ).first()
    return game

# night → day → voting → night (loop)
def update_game_phase(
    db: Session,
    game_id: int,
    new_phase: str
) -> models.Game:

    game = get_game_by_id(db, game_id)

    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found!"
        )

    game.phase = new_phase

    # Agar naya round shuru ho raha hai
    if new_phase == "night":
        game.round_number += 1

    db.commit()
    db.refresh(game)

    log_game_event(
        f"Phase changed to: {new_phase} "
        f"(Round {game.round_number})",
        game_id
    )

    return game

def end_game(
    db: Session,
    game_id: int,
    winner: str
) -> models.Game:

    game = get_game_by_id(db, game_id)

    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found!"
        )

    game.winner = winner
    game.phase = "ended"
    game.ended_at = datetime.utcnow()

    db.commit()
    db.refresh(game)

    log_game_event(
        f"Game ended! Winner: {winner} "
        f"after {game.round_number} rounds",
        game_id
    )

    return game

def get_alive_players(
    db: Session,
    game_id: int
) -> list:

    alive = db.query(models.PlayerInGame).filter(
        models.PlayerInGame.game_id == game_id,
        models.PlayerInGame.is_alive == True
    ).all()

    return alive

def eliminate_player(
    db: Session,
    game_id: int,
    user_id: int
) -> models.PlayerInGame:

    player = db.query(models.PlayerInGame).filter(
        models.PlayerInGame.game_id == game_id,
        models.PlayerInGame.user_id == user_id
    ).first()

    if player:
        player.is_alive = False
        db.commit()
        db.refresh(player)

        log_game_event(
            f"Player user_id={user_id} eliminated!",
            game_id
        )

    return player

def save_night_action(
    db: Session,
    game_id: int,
    round_number: int,
    mafia_target_id: int = None,
    doctor_save_id: int = None,
    detective_check_id: int = None,
    detective_result: str = None
) -> models.NightAction:

    # Pehle check karo is round ka action exist karta hai
    existing = db.query(models.NightAction).filter(
        models.NightAction.game_id == game_id,
        models.NightAction.round_number == round_number
    ).first()

    if existing:
        # Update karo
        if mafia_target_id:
            existing.mafia_target_id = mafia_target_id
        if doctor_save_id:
            existing.doctor_save_id = doctor_save_id
        if detective_check_id:
            existing.detective_check_id = detective_check_id
        if detective_result:
            existing.detective_result = detective_result

        # Doctor ne save kiya?
        if (existing.mafia_target_id and
                existing.doctor_save_id and
                existing.mafia_target_id == existing.doctor_save_id):
            existing.was_saved = True

        db.commit()
        db.refresh(existing)
        return existing

    else:
        # New banao
        was_saved = False
        if mafia_target_id and doctor_save_id:
            was_saved = (mafia_target_id == doctor_save_id)

        night_action = models.NightAction(
            game_id=game_id,
            round_number=round_number,
            mafia_target_id=mafia_target_id,
            doctor_save_id=doctor_save_id,
            detective_check_id=detective_check_id,
            detective_result=detective_result,
            was_saved=was_saved
        )

        db.add(night_action)
        db.commit()
        db.refresh(night_action)
        return night_action
    
def get_night_action(
    db: Session,
    game_id: int,
    round_number: int
) -> models.NightAction:

    action = db.query(models.NightAction).filter(
        models.NightAction.game_id == game_id,
        models.NightAction.round_number == round_number
    ).first()

    return action

def save_match_history(
    db: Session,
    game_id: int,
    players_data: list,
    winner: str
):
    for player_data in players_data:
        user_id = player_data["user_id"]
        role = player_data["role"]
        rounds_survived = player_data.get("rounds_survived", 0)

        # Ye player jeeta ya haara?
        if winner == "Mafia" and role == "Mafia":
            result = "Won"
        elif winner == "Villagers" and role != "Mafia":
            result = "Won"
        else:
            result = "Lost"

        history = models.MatchHistory(
            user_id=user_id,
            game_id=game_id,
            role_played=role,
            result=result,
            rounds_survived=rounds_survived
        )

        db.add(history)

    db.commit()
    log_game_event(
        f"Match history saved for {len(players_data)} players",
        game_id
    )