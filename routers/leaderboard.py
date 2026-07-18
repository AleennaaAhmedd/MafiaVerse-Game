# routers/leaderboard.py
# MafiaVerse Leaderboard APIs

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
import models
from auth.auth import get_current_user
from crud.user_crud import get_top_players
from utils.helpers import calculate_win_rate

router = APIRouter(prefix="/leaderboard", tags=["🏆 Leaderboard"])

# API 1: TOP PLAYERS
# Method: GET
# URL: /leaderboard/top
@router.get("/top")
def top_players(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    players = get_top_players(db, limit=10)

    leaderboard = []
    for i, player in enumerate(players, 1):
        win_rate = calculate_win_rate(
            player.total_wins,
            player.total_matches
        )
        leaderboard.append({
            "rank": i,
            "username": player.username,
            "avatar": player.avatar,
            "total_wins": player.total_wins,
            "total_matches": player.total_matches,
            "win_rate": f"{win_rate}%"
        })

    return {
        "title": "🏆 MafiaVerse Top Players",
        "leaderboard": leaderboard
    }