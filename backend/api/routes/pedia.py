from fastapi import APIRouter, Depends, HTTPException

from api.schemas.pedia import PediaEntryResponse, PediaResponse
from api.routes.game import game_service
from api.dependencies import get_player_id
from services.player_service import PlayerService


router = APIRouter(prefix="/api/pedia", tags=["Pedia"])


def get_pedia_player(
    player_id: str = Depends(get_player_id),
) -> PlayerService:
    return game_service.get_player_service(player_id)


@router.get("", response_model=PediaResponse)
def get_pedia(player: PlayerService = Depends(get_pedia_player)):
    entries = []
    for entry in player.get_pedia():
        ingredient = game_service.database.get_by_id(entry.ingredient_id)
        if ingredient is not None:
            entries.append(
                PediaEntryResponse(
                    ingredient=ingredient,
                    discovered_at=entry.discovered_at.isoformat(),
                    in_pool=player.is_in_pool(ingredient.id),
                )
            )
    return PediaResponse(
        entries=entries,
        total_count=len(game_service.database.get_all()),
    )


@router.delete("", response_model=PediaResponse)
def reset_pedia(player: PlayerService = Depends(get_pedia_player)):
    player.reset_pedia()
    return PediaResponse(
        entries=[],
        total_count=len(game_service.database.get_all()),
    )


@router.get("/{ingredient_id}", response_model=PediaEntryResponse)
def get_pedia_entry(
    ingredient_id: str,
    player: PlayerService = Depends(get_pedia_player),
):
    entry = player.get_pedia_entry(ingredient_id)
    if entry is None:
        raise HTTPException(status_code=404, detail="Ingredient is undiscovered")

    ingredient = game_service.database.get_by_id(ingredient_id)
    if ingredient is None:
        raise HTTPException(status_code=404, detail="Ingredient not found")

    return PediaEntryResponse(
        ingredient=ingredient,
        discovered_at=entry.discovered_at.isoformat(),
        in_pool=player.is_in_pool(ingredient_id),
    )
