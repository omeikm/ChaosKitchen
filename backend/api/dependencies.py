from uuid import UUID

from fastapi import Header


def get_player_id(
    x_player_id: UUID = Header(alias="X-Player-ID"),
) -> str:
    return str(x_player_id)
