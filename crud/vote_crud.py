# crud/vote_crud.py
# MafiaVerse Voting Database Operations

from sqlalchemy.orm import Session
from fastapi import HTTPException, status
import models
from utils.helpers import log_game_event

def cast_vote(
    db: Session,
    game_id: int,
    voter_id: int,
    voted_for_id: int,
    round_number: int
) -> models.Vote:

    # Check: Kya is player ne pehle se vote diya?
    existing_vote = db.query(models.Vote).filter(
        models.Vote.game_id == game_id,
        models.Vote.voter_id == voter_id,
        models.Vote.round_number == round_number
    ).first()

    if existing_vote:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tum pehle hi vote de chuke ho is round mein!"
        )

    # Check: Voter alive hai?
    voter = db.query(models.PlayerInGame).filter(
        models.PlayerInGame.game_id == game_id,
        models.PlayerInGame.user_id == voter_id,
        models.PlayerInGame.is_alive == True
    ).first()

    if not voter:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mara hua player vote nahi de sakta!"
        )

    # Check: Jise vote de rahe ho wo alive hai?
    target = db.query(models.PlayerInGame).filter(
        models.PlayerInGame.game_id == game_id,
        models.PlayerInGame.user_id == voted_for_id,
        models.PlayerInGame.is_alive == True
    ).first()

    if not target:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ye player already eliminate ho chuka hai!"
        )

    # Vote save karo
    new_vote = models.Vote(
        game_id=game_id,
        voter_id=voter_id,
        voted_for_id=voted_for_id,
        round_number=round_number
    )

    db.add(new_vote)
    db.commit()
    db.refresh(new_vote)

    log_game_event(
        f"Vote cast: voter={voter_id} → target={voted_for_id}",
        game_id
    )

    return new_vote

def count_votes(
    db: Session,
    game_id: int,
    round_number: int
) -> dict:

    # Is round ke saare votes lo
    votes = db.query(models.Vote).filter(
        models.Vote.game_id == game_id,
        models.Vote.round_number == round_number
    ).all()

    # Dictionary mein count karo
    # {player_id: vote_count}
    vote_counts = {}

    for vote in votes:
        target = vote.voted_for_id
        if target in vote_counts:
            vote_counts[target] += 1
        else:
            vote_counts[target] = 1

    return vote_counts

def get_most_voted_player(
    db: Session,
    game_id: int,
    round_number: int
) -> int | None:

    vote_counts = count_votes(db, game_id, round_number)

    if not vote_counts:
        return None

    # Sabse zyada votes wala player
    most_voted = max(vote_counts, key=vote_counts.get)
    return most_voted

def get_voting_status(
    db: Session,
    game_id: int,
    round_number: int
) -> dict:

    # Total alive players
    alive_count = db.query(models.PlayerInGame).filter(
        models.PlayerInGame.game_id == game_id,
        models.PlayerInGame.is_alive == True
    ).count()

    # Kitno ne vote diya
    voted_count = db.query(models.Vote).filter(
        models.Vote.game_id == game_id,
        models.Vote.round_number == round_number
    ).count()

    return {
        "total_alive": alive_count,
        "voted": voted_count,
        "remaining": alive_count - voted_count,
        "all_voted": voted_count >= alive_count
    }