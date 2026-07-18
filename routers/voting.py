# routers/voting.py
# MafiaVerse Voting APIs (Day Phase)

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models
import schemas
from auth.auth import get_current_user
from crud import game_crud, user_crud, vote_crud
from services.game_engine import process_voting

router = APIRouter(prefix="/voting", tags=["🗳️ Voting"])

# API 1: CAST VOTE
# Method: POST
# URL: /voting/{game_id}/cast
@router.post("/{game_id}/cast")
def cast_vote_api(
    game_id: int,
    vote_data: schemas.CastVote,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    game = game_crud.get_game_by_id(db, game_id)
    if not game:
        raise HTTPException(404, "Game not found!")

    if game.phase != "day":
        raise HTTPException(
            400,
            f"Voting sirf din mein hoti hai! "
            f"Current phase: {game.phase}"
        )

    # Target dhundho
    target_user = user_crud.get_user_by_username(
        db, vote_data.voted_for_username
    )
    if not target_user:
        raise HTTPException(
            404,
            f"Player '{vote_data.voted_for_username}' not found!"
        )

    # Vote dalo
    vote_crud.cast_vote(
        db=db,
        game_id=game_id,
        voter_id=current_user.id,
        voted_for_id=target_user.id,
        round_number=game.round_number
    )

    # Voting status check
    voting_status = vote_crud.get_voting_status(
        db, game_id, game.round_number
    )

    return {
        "message": (
            f"✅ Tumhara vote '{vote_data.voted_for_username}' "
            f"ke against record ho gaya!"
        ),
        "voting_progress": (
            f"{voting_status['voted']}/{voting_status['total_alive']}"
        ),
        "all_voted": voting_status["all_voted"],
        "instruction": (
            "Jab sab vote kar lein to: "
            "POST /voting/{game_id}/result"
        )
        if not voting_status["all_voted"]
        else "Sab ne vote kar diya! POST /voting/{game_id}/result"
    }

# API 2: VOTING RESULT
# Method: POST
# URL: /voting/{game_id}/result
@router.post("/{game_id}/result")
def voting_result_api(
    game_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return process_voting(db, game_id)

# API 3: CURRENT VOTE STATUS
# Method: GET
# URL: /voting/{game_id}/status
@router.get("/{game_id}/status")
def voting_status_api(
    game_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    game = game_crud.get_game_by_id(db, game_id)
    if not game:
        raise HTTPException(404, "Game not found!")

    status = vote_crud.get_voting_status(
        db, game_id, game.round_number
    )
    votes = vote_crud.count_votes(
        db, game_id, game.round_number
    )

    return {
        "phase": game.phase,
        "round": game.round_number,
        "voting_progress": status,
        "current_votes": votes
    }