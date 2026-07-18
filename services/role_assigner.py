# services/role_assigner.py
# MafiaVerse — Role Assignment Service Players ko randomly roles assign 

import random
from sqlalchemy.orm import Session
import models
from utils.helpers import get_mafia_count, log_game_event
from config import ROLES

def assign_roles(
    db: Session,
    game_id: int,
    player_ids: list
) -> dict:

    total_players = len(player_ids)

    # Kitni Mafia hongi?
    mafia_count = get_mafia_count(total_players)

    # Roles ki list banao
    # Tuple se list banate hain kyunke shuffle karna hai
    roles_list = []

    # Mafia add karo
    roles_list.extend(["Mafia"] * mafia_count)

    # Doctor  hamesha 1 hoga
    roles_list.append("Doctor")

    # Detective  hamesha 1 hoga
    roles_list.append("Detective")

    # Baaki sab Villager
    villager_count = total_players - mafia_count - 2
    roles_list.extend(["Villager"] * villager_count)

    # Shuffle karo  randomly mix karo
    random.shuffle(roles_list)

    # Ab har player ko role assign karo
    role_assignment = {}  # {player_id: role}

    for i, player_id in enumerate(player_ids):
        assigned_role = roles_list[i]

        # Database mein update karo
        player_in_game = db.query(models.PlayerInGame).filter(
            models.PlayerInGame.user_id == player_id,
            models.PlayerInGame.game_id == game_id
        ).first()

        if player_in_game:
            player_in_game.role = assigned_role
            role_assignment[player_id] = assigned_role

    db.commit()

    # Log karo (roles secret hain, sirf count log karo)
    log_game_event(
        f"Roles assigned — Mafia: {mafia_count}, "
        f"Doctor: 1, Detective: 1, "
        f"Villagers: {villager_count}",
        game_id
    )

    return role_assignment