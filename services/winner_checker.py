# services/winner_checker.py
# MafiaVerse Check Game Winner

from sqlalchemy.orm import Session
import models
from utils.helpers import log_game_event

def check_winner(db: Session, game_id: int) -> str | None:

    # Alive players ki list lo
    alive_players = db.query(models.PlayerInGame).filter(
        models.PlayerInGame.game_id == game_id,
        models.PlayerInGame.is_alive == True
    ).all()

    # Count karo
    total_alive = len(alive_players)
    mafia_alive = sum(
        1 for p in alive_players
        if p.role == "Mafia"
    )
    villagers_alive = total_alive - mafia_alive

    # Condition 1: Koi Mafia nahi bachi
    if mafia_alive == 0:
        log_game_event(
            "WINNER: Villagers! All Mafia eliminated!",
            game_id
        )
        return "Villagers"

    # Condition 2: Mafia >= Villagers (Mafia ne control le liya)
    if mafia_alive >= villagers_alive:
        log_game_event(
            f"WINNER: Mafia! "
            f"Mafia({mafia_alive}) >= Villagers({villagers_alive})",
            game_id
        )
        return "Mafia"

    # Game abhi chal raha hai
    return None

def get_game_stats(db: Session, game_id: int) -> dict:

    alive_players = db.query(models.PlayerInGame).filter(
        models.PlayerInGame.game_id == game_id,
        models.PlayerInGame.is_alive == True
    ).all()

    dead_players = db.query(models.PlayerInGame).filter(
        models.PlayerInGame.game_id == game_id,
        models.PlayerInGame.is_alive == False
    ).all()

    mafia_alive = sum(
        1 for p in alive_players
        if p.role == "Mafia"
    )
    villagers_alive = len(alive_players) - mafia_alive

    return {
        "total_alive": len(alive_players),
        "mafia_alive": mafia_alive,
        "villagers_alive": villagers_alive,
        "total_dead": len(dead_players)
    }