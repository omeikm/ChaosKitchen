from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from api.dependencies import get_player_id
from api.schemas.pool import PoolResponse
from api.routes.game import game_service
from services.player_service import PlayerService


router = APIRouter(prefix="/api/pool", tags=["Player Pool"])


class AddPoolRequest(BaseModel):
    ingredient_id: str


def get_player_service(
    player_id: str = Depends(get_player_id),
) -> PlayerService:
    return game_service.get_player_service(player_id)


@router.get("", response_model=PoolResponse)
def get_pool(player: PlayerService = Depends(get_player_service)):
    pool = player.get_pool()
    return PoolResponse(
        ingredients=pool,
        count=len(pool),
        capacity=player.pool.MAX_CAPACITY,
    )


@router.post("", response_model=PoolResponse)
def add_to_pool(
    request: AddPoolRequest,
    player: PlayerService = Depends(get_player_service),
):
    try:
        player.add_to_pool(request.ingredient_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    pool = player.get_pool()
    return PoolResponse(
        ingredients=pool,
        count=len(pool),
        capacity=player.pool.MAX_CAPACITY,
    )


@router.delete("/{ingredient_id}", response_model=PoolResponse)
def remove_from_pool(
    ingredient_id: str,
    player: PlayerService = Depends(get_player_service),
):
    try:
        player.remove_from_pool(ingredient_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    pool = player.get_pool()
    return PoolResponse(
        ingredients=pool,
        count=len(pool),
        capacity=player.pool.MAX_CAPACITY,
    )
