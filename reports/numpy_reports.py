# reports/numpy_reports.py
# MafiaVerse NumPy Statistics Mathematical analysis

import numpy as np
from sqlalchemy.orm import Session
import models
from utils.helpers import log_game_event

def calculate_game_statistics(db: Session) -> dict:

    # Saare completed games lo
    games = db.query(models.Game).filter(
        models.Game.winner != None
    ).all()

    if not games:
        return {"message": "No completed games yet!"}

    # Rounds per game NumPy array mein
    rounds_array = np.array([g.round_number for g in games])

    # Kitne Mafia jeetay vs Villagers
    mafia_wins = sum(1 for g in games if g.winner == "Mafia")
    villager_wins = sum(1 for g in games if g.winner == "Villagers")
    total_games = len(games)

    # Win percentages
    mafia_win_pct = np.round((mafia_wins / total_games) * 100, 2)
    villager_win_pct = np.round((villager_wins / total_games) * 100, 2)

    return {
        "total_games_played": int(total_games),
        "rounds_analysis": {
            "average_rounds": float(np.round(np.mean(rounds_array), 2)),
            "min_rounds": int(np.min(rounds_array)),
            "max_rounds": int(np.max(rounds_array)),
            "median_rounds": float(np.median(rounds_array)),
            "std_deviation": float(np.round(np.std(rounds_array), 2))
        },
        "winner_analysis": {
            "mafia_wins": mafia_wins,
            "villager_wins": villager_wins,
            "mafia_win_percentage": f"{mafia_win_pct}%",
            "villager_win_percentage": f"{villager_win_pct}%"
        }
    }

def analyze_player_performance(
    db: Session,
    user_id: int
) -> dict:

    # Player ki match history
    history = db.query(models.MatchHistory).filter(
        models.MatchHistory.user_id == user_id
    ).all()

    if not history:
        return {"message": "No match history for this player!"}

    # Arrays banao
    results = np.array([1 if h.result == "Won" else 0 for h in history])
    rounds_survived = np.array([h.rounds_survived for h in history])

    # Role frequency
    roles_played = [h.role_played for h in history]
    unique_roles, role_counts = np.unique(roles_played, return_counts=True)
    role_frequency = dict(zip(unique_roles.tolist(), role_counts.tolist()))

    # Favorite role (sabse zyada khela)
    if len(role_counts) > 0:
        fav_role_idx = np.argmax(role_counts)
        favorite_role = unique_roles[fav_role_idx]
    else:
        favorite_role = "N/A"

    return {
        "total_matches": len(history),
        "performance": {
            "win_rate": f"{float(np.round(np.mean(results) * 100, 2))}%",
            "total_wins": int(np.sum(results)),
            "total_losses": int(len(results) - np.sum(results))
        },
        "survival_analysis": {
            "avg_rounds_survived": float(
                np.round(np.mean(rounds_survived), 2)
            ),
            "max_rounds_survived": int(np.max(rounds_survived)),
            "min_rounds_survived": int(np.min(rounds_survived))
        },
        "role_analysis": {
            "roles_played": role_frequency,
            "favorite_role": str(favorite_role)
        }
    }

def compare_all_players(db: Session) -> dict:

    players = db.query(models.User).filter(
        models.User.total_matches > 0
    ).all()

    if not players:
        return {"message": "No players data!"}

    # Win rates array
    win_rates = np.array([
        (p.total_wins / p.total_matches) * 100
        if p.total_matches > 0 else 0
        for p in players
    ])

    total_matches = np.array([p.total_matches for p in players])

    # Best player
    best_idx = int(np.argmax(win_rates))
    best_player = players[best_idx]

    # Most active player
    most_active_idx = int(np.argmax(total_matches))
    most_active = players[most_active_idx]

    return {
        "total_players": len(players),
        "community_stats": {
            "average_win_rate": f"{float(np.round(np.mean(win_rates), 2))}%",
            "highest_win_rate": f"{float(np.round(np.max(win_rates), 2))}%",
            "lowest_win_rate": f"{float(np.round(np.min(win_rates), 2))}%",
            "std_deviation_win_rates": float(
                np.round(np.std(win_rates), 2)
            )
        },
        "best_player": {
            "username": best_player.username,
            "win_rate": f"{float(np.round(win_rates[best_idx], 2))}%",
            "total_wins": best_player.total_wins
        },
        "most_active_player": {
            "username": most_active.username,
            "total_matches": int(total_matches[most_active_idx])
        }
    }