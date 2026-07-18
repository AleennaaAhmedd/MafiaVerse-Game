# reports/pandas_reports.py
# MafiaVerse Pandas Reports, CSV export aur visual charts 

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Server pe charts save karne ke liye
import os
from sqlalchemy.orm import Session
import models
from utils.helpers import calculate_win_rate, log_game_event

# Exports folder confirm karo
os.makedirs("exports", exist_ok=True)
os.makedirs("exports/charts", exist_ok=True)

def export_match_history(db: Session) -> str:

    # Database se match history lo
    history = db.query(models.MatchHistory).all()

    if not history:
        return "No match history found!"

    # List of dicts banao Pandas ke liye
    records = []
    for h in history:
        # User dhundho
        user = db.query(models.User).filter(
            models.User.id == h.user_id
        ).first()

        records.append({
            "Match ID": h.game_id,
            "Username": user.username if user else "Unknown",
            "Role Played": h.role_played,
            "Result": h.result,
            "Rounds Survived": h.rounds_survived,
            "Date": h.recorded_at.strftime("%Y-%m-%d %H:%M")
        })

    # Pandas DataFrame banao
    df = pd.DataFrame(records)

    # CSV save karo
    filepath = "exports/match_history.csv"
    df.to_csv(filepath, index=False)

    log_game_event(f"Match history exported: {len(records)} records")

    return filepath

def export_leaderboard(db: Session) -> str:

    # Players lo wins ke hisaab se sort karo
    players = db.query(models.User).filter(
        models.User.total_matches > 0
    ).order_by(
        models.User.total_wins.desc()
    ).all()

    if not players:
        return "No players found!"

    records = []
    for i, player in enumerate(players, 1):
        win_rate = calculate_win_rate(
            player.total_wins,
            player.total_matches
        )
        records.append({
            "Rank": i,
            "Username": player.username,
            "Total Wins": player.total_wins,
            "Total Losses": player.total_losses,
            "Total Matches": player.total_matches,
            "Win Rate %": win_rate
        })

    df = pd.DataFrame(records)

    filepath = "exports/leaderboard.csv"
    df.to_csv(filepath, index=False)

    log_game_event(f"Leaderboard exported: {len(records)} players")

    return filepath

def get_role_statistics(db: Session) -> dict:

    history = db.query(models.MatchHistory).all()

    if not history:
        return {"message": "No data available!"}

    # Role wise data collect karo
    role_data = {}

    for h in history:
        role = h.role_played
        result = h.result

        if role not in role_data:
            role_data[role] = {"wins": 0, "losses": 0, "total": 0}

        role_data[role]["total"] += 1
        if result == "Won":
            role_data[role]["wins"] += 1
        else:
            role_data[role]["losses"] += 1

    # Win rates calculate karo
    stats = {}
    for role, data in role_data.items():
        win_rate = calculate_win_rate(data["wins"], data["total"])
        stats[role] = {
            "total_games": data["total"],
            "wins": data["wins"],
            "losses": data["losses"],
            "win_rate": f"{win_rate}%"
        }

    return stats

def generate_top_players_chart(db: Session) -> str:

    players = db.query(models.User).filter(
        models.User.total_matches > 0
    ).order_by(
        models.User.total_wins.desc()
    ).limit(10).all()

    if not players:
        return "No data for chart!"

    # Data prepare karo
    names = [p.username for p in players]
    wins = [p.total_wins for p in players]

    # Bar Chart banao
    plt.figure(figsize=(12, 6))
    bars = plt.bar(names, wins, color="darkred", edgecolor="black")

    # Har bar pe number dikhao
    for bar, win in zip(bars, wins):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.1,
            str(win),
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold"
        )

    plt.title(
        "🏆 MafiaVerse — Top 10 Players by Wins",
        fontsize=16,
        fontweight="bold",
        pad=20
    )
    plt.xlabel("Players", fontsize=12)
    plt.ylabel("Total Wins", fontsize=12)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    # Save karo
    filepath = "exports/charts/top_players.png"
    plt.savefig(filepath, dpi=150, bbox_inches="tight")
    plt.close()

    log_game_event("Top players chart generated!")
    return filepath

def generate_role_wins_chart(db: Session) -> str:

    history = db.query(models.MatchHistory).filter(
        models.MatchHistory.result == "Won"
    ).all()

    if not history:
        return "No wins data!"

    # Role wins count karo
    role_wins = {}
    for h in history:
        role = h.role_played
        role_wins[role] = role_wins.get(role, 0) + 1

    # Colors
    colors = {
        "Mafia": "#8B0000",      # Dark red
        "Doctor": "#006400",      # Dark green
        "Detective": "#00008B",   # Dark blue
        "Villager": "#8B8000"     # Dark yellow
    }

    labels = list(role_wins.keys())
    sizes = list(role_wins.values())
    chart_colors = [
        colors.get(role, "#808080")
        for role in labels
    ]

    # Pie Chart
    plt.figure(figsize=(9, 9))
    wedges, texts, autotexts = plt.pie(
        sizes,
        labels=labels,
        colors=chart_colors,
        autopct="%1.1f%%",
        startangle=140,
        textprops={"fontsize": 13}
    )

    # Text styling
    for text in texts:
        text.set_fontsize(14)
        text.set_fontweight("bold")
    for autotext in autotexts:
        autotext.set_fontsize(12)
        autotext.set_color("white")
        autotext.set_fontweight("bold")

    plt.title(
        "🎭 MafiaVerse — Wins by Role",
        fontsize=18,
        fontweight="bold",
        pad=20
    )

    # Legend add karo
    plt.legend(
        wedges,
        [f"{l}: {s} wins" for l, s in zip(labels, sizes)],
        loc="lower right",
        fontsize=11
    )

    plt.tight_layout()

    filepath = "exports/charts/role_wins.png"
    plt.savefig(filepath, dpi=150, bbox_inches="tight")
    plt.close()

    log_game_event("Role wins chart generated!")
    return filepath

def generate_win_rate_chart(db: Session) -> str:

    stats = get_role_statistics(db)

    if "message" in stats:
        return "No data!"

    roles = list(stats.keys())
    win_rates = [
        float(stats[r]["win_rate"].replace("%", ""))
        for r in roles
    ]

    colors = ["#8B0000", "#006400", "#00008B", "#8B8000"]

    plt.figure(figsize=(10, 6))
    bars = plt.bar(
        roles,
        win_rates,
        color=colors[:len(roles)],
        edgecolor="black",
        width=0.5
    )

    for bar, rate in zip(bars, win_rates):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.5,
            f"{rate}%",
            ha="center",
            va="bottom",
            fontsize=12,
            fontweight="bold"
        )

    plt.title(
        "📊 MafiaVerse — Win Rate by Role",
        fontsize=16,
        fontweight="bold",
        pad=20
    )
    plt.xlabel("Role", fontsize=13)
    plt.ylabel("Win Rate (%)", fontsize=13)
    plt.ylim(0, 110)
    plt.tight_layout()

    filepath = "exports/charts/win_rate_by_role.png"
    plt.savefig(filepath, dpi=150, bbox_inches="tight")
    plt.close()

    log_game_event("Win rate chart generated!")
    return filepath

def generate_rounds_histogram(db: Session) -> str:

    games = db.query(models.Game).filter(
        models.Game.winner != None
    ).all()

    if not games:
        return "No completed games!"

    round_numbers = [g.round_number for g in games]

    plt.figure(figsize=(10, 6))
    plt.hist(
        round_numbers,
        bins=max(round_numbers) if round_numbers else 5,
        color="darkred",
        edgecolor="black",
        alpha=0.8
    )

    plt.title(
        "🎮 MafiaVerse — Game Length Distribution",
        fontsize=16,
        fontweight="bold",
        pad=20
    )
    plt.xlabel("Number of Rounds", fontsize=13)
    plt.ylabel("Number of Games", fontsize=13)
    plt.tight_layout()

    filepath = "exports/charts/rounds_distribution.png"
    plt.savefig(filepath, dpi=150, bbox_inches="tight")
    plt.close()

    return filepath