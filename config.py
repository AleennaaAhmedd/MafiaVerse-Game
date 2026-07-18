# config.py
# MafiaVerse Project Settings

# Database ka address SQLite local file mein save hogi
DATABASE_URL = "sqlite:///./database/mafia.db"

# Secret key passwords aur tokens encrypt karne ke liye
# Real project mein ye bahut lamba aur random hona chahiye
SECRET_KEY = "mafiaverse-super-secret-key-ossd-project-2026"

# Token algorithm
ALGORITHM = "HS256"

# Token kitne minutes mein expire ho — 60 minutes = 1 ghanta
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# Game settings
MIN_PLAYERS = 4      # Kam se kam 4 players chahiye game ke liye
MAX_PLAYERS = 12     # Zyada se zyada 12 players

# Roles Tuple use kar rahe hain kyunke ye FIXED hain, change nahi hote
# TUPLE ka fayda: accidentally koi role add/remove nahi ho sakta
ROLES = ("Mafia", "Doctor", "Detective", "Villager")

# Kitne Mafia honge players ke hisaab se
# Dictionary: {total_players: mafia_count}
MAFIA_COUNT = {
    4: 1,    # 4 players = 1 Mafia
    5: 1,    # 5 players = 1 Mafia
    6: 2,    # 6 players = 2 Mafia
    7: 2,    # 7 players = 2 Mafia
    8: 2,    # 8 players = 2 Mafia
    9: 3,    # 9 players = 3 Mafia
    10: 3,   # 10 players = 3 Mafia
    11: 3,   # 11 players = 3 Mafia
    12: 4,   # 12 players = 4 Mafia
}

# Game phases Tuple kyunke fixed hain
GAME_PHASES = ("waiting", "night", "day", "voting", "ended")