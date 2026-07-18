# utils/helpers.py
# MafiaVerse Common Helper Functions used in whole project

import random
import string
from datetime import datetime


# Random Room Code Generate 6 characters ka unique code banata hai
# Example: "XK9M2P"
def generate_room_code(length: int = 6) -> str:
    # Uppercase letters + numbers milao
    characters = string.ascii_uppercase + string.digits
    # Random 6 characters choose karo
    code = "".join(random.choices(characters, k=length))
    return code

# Har game event ko logs/game_logs.txt mein save karta hai
# Game mein: Har important event (kill, save, vote) yahan log hoga
def log_game_event(event: str, game_id: int = None):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if game_id:
        log_message = f"[{timestamp}] [Game #{game_id}] {event}\n"
    else:
        log_message = f"[{timestamp}] {event}\n"

    # File mein append karo (purane logs nahi jaayenge)
    with open("logs/game_logs.txt", "a") as f:
        f.write(log_message)

    # Terminal mein bhi dikhao
    print(f"📋 LOG: {log_message.strip()}")

# Har role ki description return karta hai
# Game mein: Jab player ko role milta hai to ye description bhi milti hai
def get_role_description(role: str) -> str:
    # Dictionary use kar rahe hain key=role, value=description
    descriptions = {
        "Mafia": (
            "😈 TUM MAFIA HO! "
            "Raat mein ek player ko kill karo. "
            "Villagers se apni identity chhupao. "
            "Jab Mafia >= Villagers ho to tum jeet jaoge!"
        ),
        "Doctor": (
            "💉 TUM DOCTOR HO! "
            "Raat mein ek player ko save karo (khud ko bhi). "
            "Agar Mafia ne usi ko target kiya jo tumne save kiya "
            "to wo bach jaayega!"
        ),
        "Detective": (
            "🔍 TUM DETECTIVE HO! "
            "Raat mein kisi bhi player ko investigate karo. "
            "System tumhe batayega wo Mafia hai ya Innocent. "
            "Is info se villagers ki help karo!"
        ),
        "Villager": (
            "👤 TUM VILLAGER HO! "
            "Din mein discussion karo aur suspect ko vote do. "
            "Saari Mafia ko eliminate karo to tum jeet jaoge!"
        ),
    }
    return descriptions.get(role, "Unknown role")

# Player ki win rate percentage mein calculate karta hai
# Game mein: Leaderboard aur profile mein use hoga
def calculate_win_rate(wins: int, total_matches: int) -> float:
    if total_matches == 0:
        return 0.0
    rate = (wins / total_matches) * 100
    return round(rate, 2)  # 2 decimal places

# Total players ke hisaab se kitni Mafia hongi
# Game mein: Roles assign karte waqt use hoga
def get_mafia_count(total_players: int) -> int:
    from config import MAFIA_COUNT
    # Agar exact number nahi mila to floor division use karo
    return MAFIA_COUNT.get(total_players, total_players // 4)

# Game khatam hua ya nahi check karta hai
# Returns: "Mafia", "Villagers", ya None (game chal raha hai)
def check_winner(alive_players: list) -> str | None:
    # Alive players mein se count nikalo
    mafia_count = sum(
        1 for p in alive_players if p["role"] == "Mafia"
    )
    villager_count = len(alive_players) - mafia_count

    # Agar koi Mafia nahi bachi
    if mafia_count == 0:
        return "Villagers"

    # Agar Mafia >= Villagers (Mafia jeet gayi)
    if mafia_count >= villager_count:
        return "Mafia"

    # Game abhi chal raha hai
    return None