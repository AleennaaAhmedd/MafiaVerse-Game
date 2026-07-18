# services/game_engine.py
# MafiaVerse — Main Game Logic (THE BRAIN)

from sqlalchemy.orm import Session
from fastapi import HTTPException, status
import models
from crud import game_crud, user_crud
from services.role_assigner import assign_roles
from services.winner_checker import check_winner, get_game_stats
from utils.helpers import log_game_event, get_role_description

def start_game(
    db: Session,
    room_id: int,
    player_ids: list
) -> dict:

    # Minimum players check
    if len(player_ids) < 4:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Game ke liye kam se kam 4 players chahiye! "
                   f"Abhi sirf {len(player_ids)} hain."
        )

    # Naya game banao
    game = game_crud.create_game(db, room_id)

    # Saare players game mein add karo
    for player_id in player_ids:
        game_crud.add_player_to_game(db, game.id, player_id)

    # Roles assign karo
    role_assignment = assign_roles(db, game.id, player_ids)

    log_game_event(
        f"Game started with {len(player_ids)} players!",
        game.id
    )

    return {
        "game_id": game.id,
        "message": "🎭 Game shuru ho gaya!",
        "total_players": len(player_ids),
        "phase": "night",
        "round": 1,
        "instruction": (
            "Raat shuru ho gayi! "
            "Apna role check karo: GET /game/{game_id}/my-role"
        )
    }

def get_player_role(
    db: Session,
    game_id: int,
    user_id: int
) -> dict:

    player = db.query(models.PlayerInGame).filter(
        models.PlayerInGame.game_id == game_id,
        models.PlayerInGame.user_id == user_id
    ).first()

    if not player:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tum is game mein nahi ho!"
        )

    if not player.role:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Game abhi shuru nahi hua!"
        )

    description = get_role_description(player.role)

    return {
        "role": player.role,
        "is_alive": player.is_alive,
        "description": description,
        "warning": "⚠️ YE SIRF TUMHARA ROLE HAI — DUSRON KO MAT BATANA!"
    }

def get_game_status(db: Session, game_id: int) -> dict:

    game = game_crud.get_game_by_id(db, game_id)

    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found!"
        )

    # Alive players
    alive = game_crud.get_alive_players(db, game_id)

    # Dead players
    dead = db.query(models.PlayerInGame).filter(
        models.PlayerInGame.game_id == game_id,
        models.PlayerInGame.is_alive == False
    ).all()

    # Player names nikalo
    alive_names = []
    for p in alive:
        user = user_crud.get_user_by_id(db, p.user_id)
        if user:
            alive_names.append(user.username)

    dead_info = []
    for p in dead:
        user = user_crud.get_user_by_id(db, p.user_id)
        if user:
            dead_info.append({
                "username": user.username,
                "role": p.role  # Dead players ka role reveal hota hai
            })

    stats = get_game_stats(db, game_id)

    return {
        "game_id": game_id,
        "phase": game.phase,
        "round": game.round_number,
        "winner": game.winner,
        "alive_players": alive_names,
        "dead_players": dead_info,
        "stats": stats
    }

def process_night(
    db: Session,
    game_id: int
) -> dict:

    game = game_crud.get_game_by_id(db, game_id)

    if not game:
        raise HTTPException(
            status_code=404,
            detail="Game not found!"
        )

    if game.phase != "night":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Abhi night phase nahi hai! Current phase: {game.phase}"
        )

    # Is round ka night action lo
    night_action = game_crud.get_night_action(
        db, game_id, game.round_number
    )

    result_message = []
    eliminated_player = None

    if night_action and night_action.mafia_target_id:

        # Doctor ne save kiya?
        if night_action.was_saved:
            result_message.append(
                "🌅 Subah ho gayi! "
                "Raat mein Mafia ne kisi ko target kiya "
                "lekin Doctor ne usse bacha liya! "
                "Koi nahi mara!"
            )
        else:
            # Player eliminate karo
            game_crud.eliminate_player(
                db, game_id, night_action.mafia_target_id
            )

            # Kaun mara?
            dead_user = user_crud.get_user_by_id(
                db, night_action.mafia_target_id
            )
            if dead_user:
                eliminated_player = dead_user.username
                result_message.append(
                    f"🌅 Subah ho gayi! "
                    f"Raat mein '{dead_user.username}' ko Mafia ne "
                    f"maar diya! 💀"
                )
    else:
        result_message.append(
            "🌅 Subah ho gayi! "
            "Raat mein koi nahi mara!"
        )

    # Winner check karo
    winner = check_winner(db, game_id)

    if winner:
        game_crud.end_game(db, game_id, winner)
        result_message.append(
            f"🏆 GAME KHATAM! {winner} jeet gaye!"
        )
    else:
        # Day phase pe jao
        game_crud.update_game_phase(db, game_id, "day")
        result_message.append(
            "☀️ Din shuru ho gaya! "
            "Discussion karo aur vote do: POST /voting/{game_id}/cast"
        )

    return {
        "messages": result_message,
        "eliminated": eliminated_player,
        "winner": winner,
        "next_phase": "ended" if winner else "day"
    }

def process_voting(db: Session, game_id: int) -> dict:

    from crud.vote_crud import (
        get_most_voted_player,
        get_voting_status,
        count_votes
    )

    game = game_crud.get_game_by_id(db, game_id)

    if not game:
        raise HTTPException(404, "Game not found!")

    # Voting status check
    voting_status = get_voting_status(db, game_id, game.round_number)

    if not voting_status["all_voted"]:
        return {
            "message": "Abhi sab ne vote nahi diya!",
            "voted": voting_status["voted"],
            "remaining": voting_status["remaining"],
            "instruction": "Baaki players ka intezaar karo."
        }

    # Sabse zyada votes wala
    most_voted_id = get_most_voted_player(
        db, game_id, game.round_number
    )

    if not most_voted_id:
        return {"message": "Koi vote nahi diya gaya!"}

    # Us player ko eliminate karo
    game_crud.eliminate_player(db, game_id, most_voted_id)

    # Kaun mara aur kya role tha?
    eliminated_user = user_crud.get_user_by_id(db, most_voted_id)
    eliminated_player_in_game = db.query(models.PlayerInGame).filter(
        models.PlayerInGame.game_id == game_id,
        models.PlayerInGame.user_id == most_voted_id
    ).first()

    eliminated_name = eliminated_user.username if eliminated_user else "Unknown"
    eliminated_role = (
        eliminated_player_in_game.role
        if eliminated_player_in_game else "Unknown"
    )

    # Vote counts
    all_votes = count_votes(db, game_id, game.round_number)

    # Winner check
    winner = check_winner(db, game_id)

    if winner:
        game_crud.end_game(db, game_id, winner)
        return {
            "message": (
                f"'{eliminated_name}' ko vote se eliminate kiya gaya! "
                f"Unka role tha: {eliminated_role}"
            ),
            "vote_counts": all_votes,
            "winner": winner,
            "game_over": True
        }
    else:
        # Agle round ki raat
        game_crud.update_game_phase(db, game_id, "night")
        return {
            "message": (
                f"'{eliminated_name}' ko vote se eliminate kiya gaya! "
                f"Unka role tha: {eliminated_role}"
            ),
            "vote_counts": all_votes,
            "winner": None,
            "next_phase": "night",
            "instruction": (
                "Raat shuru ho gayi! "
                "Night actions karo: "
                "POST /night/{game_id}/mafia-kill"
            )
        }