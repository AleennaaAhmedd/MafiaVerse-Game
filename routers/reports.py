# routers/reports.py
# MafiaVerse Reports & Statistics APIs

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
import models
from auth.auth import get_current_user
from reports import pandas_reports, numpy_reports, scraper

router = APIRouter(prefix="/reports", tags=["📊 Reports"])

# API 1: GAME STATISTICS (NumPy)
@router.get("/game-stats")
def game_statistics(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    stats = numpy_reports.calculate_game_statistics(db)
    return {
        "title": "📈 MafiaVerse Game Statistics",
        "data": stats
    }

# API 2: COMMUNITY COMPARISON (NumPy)
@router.get("/community-stats")
def community_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return numpy_reports.compare_all_players(db)

# API 3: MY PERFORMANCE ANALYSIS (NumPy)
@router.get("/my-performance")
def my_performance(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return numpy_reports.analyze_player_performance(
        db, current_user.id
    )

# API 4: ROLE STATISTICS (Pandas)
@router.get("/role-stats")
def role_statistics(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    stats = pandas_reports.get_role_statistics(db)
    return {
        "title": "🎭 Role Performance Statistics",
        "stats": stats
    }

# API 5: EXPORT MATCH HISTORY CSV (Pandas)
@router.post("/export-matches")
def export_matches(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    filepath = pandas_reports.export_match_history(db)
    return {
        "message": "✅ Match history exported!",
        "file": filepath
    }

# API 6: EXPORT LEADERBOARD CSV (Pandas)
@router.post("/export-leaderboard")
def export_leaderboard(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    filepath = pandas_reports.export_leaderboard(db)
    return {
        "message": "✅ Leaderboard exported!",
        "file": filepath
    }

# API 7: GENERATE CHARTS (Matplotlib)
@router.post("/generate-charts")
def generate_all_charts(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    charts = []

    # Chart 1: Top Players Bar Chart
    c1 = pandas_reports.generate_top_players_chart(db)
    charts.append(c1)

    # Chart 2: Role Wins Pie Chart
    c2 = pandas_reports.generate_role_wins_chart(db)
    charts.append(c2)

    # Chart 3: Win Rate Bar Chart
    c3 = pandas_reports.generate_win_rate_chart(db)
    charts.append(c3)

    # Chart 4: Rounds Histogram
    c4 = pandas_reports.generate_rounds_histogram(db)
    charts.append(c4)

    return {
        "message": "✅ All charts generated!",
        "charts": charts,
        "location": "exports/charts/ folder mein dekho"
    }

# API 8: LATEST TECH NEWS (BeautifulSoup)
@router.get("/tech-news")
def latest_tech_news(
    current_user: models.User = Depends(get_current_user)
):
    news = scraper.scrape_tech_news()
    return {
        "title": "🌐 Latest Tech News",
        "source": "Hacker News",
        "count": len(news),
        "news": news
    }

# API 9: SAVE NEWS TO CSV
@router.post("/save-news")
def save_news(
    current_user: models.User = Depends(get_current_user)
):
    filepath = scraper.save_news_to_csv()
    return {
        "message": "✅ News saved!",
        "file": filepath
    }