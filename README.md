# 🎭 MafiaVerse — Multiplayer Mafia Game

OSSD Semester Project
Section Y6

A complete multiplayer Mafia game with a FastAPI backend and a custom HTML, CSS, and JavaScript frontend.

## 👥 Group Members & Contributions

Members and their Contribution
Syed Abdullah Kazmi: Pandas Reports, NumPy Statistics, Matplotlib Charts, BeautifulSoup Web Scraping, Reports APIs, Initial Frontend Development Attempts (Flutter, Render.com, Railway.com)
Saifullah: Role Assignment System, Winner Detection Logic, Voting System, Vote CRUD Operations, Pydantic Schemas, Game Balance Testing
Aleena Ahmed: Game Engine (game_engine.py), Night Phase APIs, Game CRUD Operations, Frontend Development (HTML, CSS, JavaScript), Project Documentation, Project Management
Syeda Mursaleen Ali: Database Setup, SQLAlchemy Models, JWT Authentication System, Room Management System, Leaderboard API, User APIs

## 🎮 What is MafiaVerse?

MafiaVerse is a multiplayer social deduction game where:
Players are secretly assigned roles: Mafia, Doctor, Detective, Villager
Every night, Mafia kills someone, Doctor saves someone, Detective investigates someone
Every day, all players vote to eliminate a suspect
Game ends when all Mafia are dead (Villagers win) or Mafia count equals Villagers count (Mafia wins)

The game can be played entirely through a web browser using the custom frontend, or tested directly through the API documentation at /docs.

## 🚀 Features

User Signup/Login with JWT Authentication
Create and Join Game Rooms
Automatic Secret Role Assignment
Night Phase (Kill, Save, Investigate)
Day Phase Voting System
Automatic Winner Detection
Global Leaderboard
Match History Tracking
NumPy Statistics & Analysis
Pandas CSV Reports Export
Matplotlib Charts (Bar, Pie, Histogram)
BeautifulSoup Web Scraping (Tech News)
Auto-generated /docs Testing UI
Complete Web Frontend (HTML, CSS, JavaScript) — Signup, Login, Dashboard, Room Create/Join, Waiting Room, Gameplay, Leaderboard, Reports, Profile
Persistent Login Sessions using browser local storage
Live Game State Updates on the game page without manual reloads

## 🛠️ Technologies Used

Technology and their Purpose
FastAPI for Web API Framework
SQLAlchemy for Database ORM
SQLite for Database
Pydantic for Data Validation
Passlib + bcrypt for Password Hashing
Python-jose for JWT Tokens
NumPy for Statistics & Analysis
Pandas for Data Reports & CSV Export
Matplotlib for Charts & Graphs
BeautifulSoup for Web Scraping
Requests for HTTP Requests
HTML5 for Frontend Structure
CSS3 for Frontend Styling
JavaScript (ES6) for Frontend Logic & API Communication

## 📦 Installation & Running

### Backend Setup

### Step 1: Navigate to the project folder
bash
cd MafiaVerse

### Step 2: Install all dependencies
bash
pip install -r requirements.txt

### Step 3: Run the backend server
bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000

### Step 4: Confirm backend is running
http://127.0.0.1:8000/docs

### Frontend Setup

### Step 1: Open a new terminal and navigate to the frontend folder
bash
cd MafiaVerse/frontend

### Step 2: Start a local server for the frontend
bash
python -m http.server 3000

### Step 3: Open the browser and go to
http://127.0.0.1:3000

## 🎯 How to Play

### 1. Create Accounts
Open the Signup page and create an account for each player

### 2. Login
Open the Login page and log in — the session is saved automatically

### 3. Create a Room
Go to the Room page and create a room — share the generated room code

### 4. Other Players Join
Other players open the Room page and join using the room code, or browse available rooms

### 5. Wait for Players
All players wait in the Waiting Room until the host starts the game

### 6. Start Game (Host only)
Host clicks "Start Game" once at least 4 players have joined

### 7. Check Your Secret Role
The Game page automatically shows your secret role and description

### 8. Night Phase
Mafia selects a target to kill
Doctor selects a player to save
Detective selects a player to investigate and sees the result instantly
Night resolves and results are shown

### 9. Day Phase — Vote!
All alive players cast their vote on the Game page
Voting result is shown — eliminated player and their role revealed

### 10. Repeat Night/Day until someone wins!
Winner is announced directly on the Game page

### 11. Check Leaderboard & Reports
Visit the Leaderboard page for rankings and the Reports page for personal stats, charts, and tech news

## 📊 API Endpoints Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST| /users/signup | Create account |
| POST| /users/login | Login & get token |
| GET | /users/profile | My profile |
| GET | /users/{username} | Any user profile |
| POST| /room/create | Create game room |
| POST| /room/join | Join a room |
| GET | /room/available | See all open rooms |
| GET | /room/{room_code} | Room details |
| POST| /game/start/{code} | Start the game |
| GET | /game/{id}/my-role | See your secret role |
| GET | /game/{id}/status | Game current status |
| POST| /night/{id}/mafia-kill | Mafia kills a player |
| POST| /night/{id}/doctor-save | Doctor saves a player |
| POST| /night/{id}/detective-check | Detective investigates |
| POST| /night/{id}/resolve | Process night results |
| POST| /voting/{id}/cast | Cast your vote |
| GET | /voting/{id}/status | Current vote counts |
| POST| /voting/{id}/result | Get voting result |
| GET | /leaderboard/top | Top 10 players |
| GET | /reports/game-stats | NumPy game statistics |
| GET | /reports/community-stats | All players comparison |
| GET | /reports/my-performance | My personal analysis |
| GET | /reports/role-stats | Role performance stats |
| POST| /reports/export-matches | Export match CSV |
| POST| /reports/export-leaderboard | Export leaderboard CSV |
| POST| /reports/generate-charts | Generate all charts |
| GET | /reports/tech-news | Latest scraped tech news |
| POST| /reports/save-news | Save news to CSV |

## 🖥️ Frontend Pages Summary

| Page | Description |
|------|-------------|
| index.html | Redirects to dashboard or login depending on session |
| signup.html | Create a new player account |
| login.html | Login and receive access token |
| dashboard.html | Player stats summary and quick navigation |
| room.html | Create, join, or browse game rooms |
| waiting.html | Waiting room before game starts |
| game.html | Main gameplay — role, night actions, voting |
| leaderboard.html | Top 10 ranked players |
| reports.html | Personal stats, charts, CSV export, tech news |
| profile.html | View own or another player's profile |

## 📁 Project Structure
MafiaVerse/
├── main.py                  → Entry point
├── config.py                → Project settings
├── database.py               → Database connection
├── models.py                 → Database tables
├── schemas.py                → Pydantic validation models
├── requirements.txt          → Dependencies
├── README.md                 → This file
│
├── auth/
│   ├── auth.py               → Get current user
│   └── security.py           → Password hashing & JWT tokens
│
├── crud/
│   ├── user_crud.py          → User database operations
│   ├── room_crud.py          → Room database operations
│   ├── game_crud.py          → Game database operations
│   └── vote_crud.py          → Voting database operations
│
├── routers/
│   ├── users.py               → User APIs
│   ├── room.py                → Room APIs
│   ├── game.py                → Game APIs
│   ├── night.py                → Night phase APIs
│   ├── voting.py               → Voting APIs
│   ├── leaderboard.py          → Leaderboard APIs
│   └── reports.py              → Reports & Statistics APIs
│
├── services/
│   ├── role_assigner.py        → Random role assignment
│   ├── game_engine.py          → Main game logic
│   └── winner_checker.py       → Winner detection
│
├── reports/
│   ├── pandas_reports.py       → Pandas DataFrames & CSV export
│   ├── numpy_reports.py        → NumPy statistics & analysis
│   └── scraper.py              → BeautifulSoup web scraping
│
├── utils/
│   └── helpers.py              → Common helper functions
│
├── frontend/
│   ├── index.html              → Redirect entry page
│   ├── signup.html             → Signup page
│   ├── login.html               → Login page
│   ├── dashboard.html          → Dashboard page
│   ├── room.html                → Room create/join/browse page
│   ├── waiting.html            → Waiting room page
│   ├── game.html                → Main gameplay page
│   ├── game-find.html          → Game session redirect helper
│   ├── leaderboard.html        → Leaderboard page
│   ├── reports.html            → Reports & statistics page
│   ├── profile.html            → Profile page
│   ├── css/
│   │   └── style.css           → Global stylesheet
│   └── js/
│       └── config.js           → API config & shared helper functions
│
├── exports/                    → CSV files & charts saved here
│   └── charts/                 → Matplotlib charts saved here
│
└── logs/
    └── game_logs.txt           → Game event logs

## 🔄 Game Flow Diagram
Signup/Login (Frontend)
     ↓
Create Room / Join Room (Frontend)
     ↓
Waiting Room — Players Join
     ↓
Start Game (Host)
     ↓
Roles Assigned Secretly
     ↓
┌─── NIGHT PHASE ───┐
│  Mafia  → Kill    │
│  Doctor → Save    │
│  Detective → Check│
│  Resolve Night    │
└───────────────────┘
     ↓
┌─── DAY PHASE ─────┐
│  See who died     │
│  Everyone votes   │
│  Get vote result  │
└───────────────────┘
     ↓
Winner? → YES → Game Over Screen!
  ↓ NO
Back to Night Phase

## 📄 License
MIT, Free to use for educational purposes.

Course: Open Source Software Development
University: UMT Lahore
Section: Y6