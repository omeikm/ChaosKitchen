from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from api.schemas.pool import PoolResponse
from api.routes.game import game_service


router = APIRouter(prefix="/api/pool", tags=["Player Pool"])


class AddPoolRequest(BaseModel):
    ingredient_id: str


@router.get("", response_model=PoolResponse)
def get_pool():
    pool = game_service.player.pool
    return PoolResponse(
        ingredients=pool.get_all(),
        count=len(pool.get_all()),
        capacity=pool.MAX_CAPACITY,
    )


@router.post("", response_model=PoolResponse)
def add_to_pool(request: AddPoolRequest):
    try:
        game_service.player.add_to_pool(request.ingredient_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    pool = game_service.player.pool
    return PoolResponse(
        ingredients=pool.get_all(),
        count=len(pool.get_all()),
        capacity=pool.MAX_CAPACITY,
    )


@router.delete("/{ingredient_id}", response_model=PoolResponse)
def remove_from_pool(ingredient_id: str):
    try:
        game_service.player.remove_from_pool(ingredient_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    pool = game_service.player.pool
    return PoolResponse(
        ingredients=pool.get_all(),
        count=len(pool.get_all()),
        capacity=pool.MAX_CAPACITY,
    )
