# main.py
# MafiaVerse Main Entry Point

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import create_tables

app = FastAPI(
    title="🎭 MafiaVerse",
    description="""
    Multiplayer Mafia Game
    OSSD Semester Project

    Game Flow:
    1. Signup → Account banao
    2. Login → Token lo → /docs mein Authorize karo
    3. Create/Join Room → Room mein jao
    4. Start Game → Roles assign honge
    5. Night Phase → Mafia kills, Doctor saves, Detective checks
    6. Day Phase → Discussion aur Voting
    7. Winner → Villagers ya Mafia?
    8. Reports → Charts, CSV, Statistics!
    """,
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Frontend serve karne ke liye:

# Saare routers import karo
from routers import users, room, game, night, voting, leaderboard
from routers import reports

# Include karo
app.include_router(users.router)
app.include_router(room.router)
app.include_router(game.router)
app.include_router(night.router)
app.include_router(voting.router)
app.include_router(leaderboard.router)
app.include_router(reports.router)


@app.on_event("startup")
def startup_event():
    create_tables()
    print("🎭 MafiaVerse Server Started!")
    print("📖 Open: http://127.0.0.1:8000/docs")


@app.get("/", tags=["🏠 Home"])
def home():
    return {
        "game": "🎭 MafiaVerse",
        "status": "Server is running!",
        "docs": "http://127.0.0.1:8000/docs",
        "version": "1.0.0",
        "made_by": "Aleena, Saifullah, Abdullah, Mursaleen",
        "course": "OSSD SE494 — UMT Section Y6"
    }