# database.py
# MafiaVerse Database Connection

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from config import DATABASE_URL

# Database folder banao agar exist nahi karta
# game_logs.txt bhi yahan banegi
os.makedirs("database", exist_ok=True)
os.makedirs("logs", exist_ok=True)
os.makedirs("exports", exist_ok=True)

# Engine = database se connection
# connect_args sirf SQLite ke liye zaroori hai
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# SessionLocal = har request ke liye alag database session
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base = saare models is se inherit karenge
Base = declarative_base()

# Ye function har API request mein database session deta hai
# Request aai then session khula then kaam hua then session band
def get_db():
    db = SessionLocal()
    try:
        yield db          # session do
    finally:
        db.close()        # kaam khatam → band karo

# Ye function saari tables banata hai database mein
# main.py mein ek baar call hoga
def create_tables():
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully!")