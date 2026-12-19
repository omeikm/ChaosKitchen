from fastapi import APIRouter, HTTPException

from api.schemas.pedia import PediaEntryResponse, PediaResponse
from api.routes.game import game_service


router = APIRouter(prefix="/api/pedia", tags=["Pedia"])


@router.get("", response_model=PediaResponse)
def get_pedia():
    entries = []
    for entry in game_service.player.pedia.get_all_discovered():
        ingredient = game_service.database.get_by_id(entry.ingredient_id)
        if ingredient is not None:
            entries.append(
                PediaEntryResponse(
                    ingredient=ingredient,
                    discovered_at=entry.discovered_at.isoformat(),
                    in_pool=game_service.player.pool.contains(
                        ingredient.id
                    ),
                )
            )
    return PediaResponse(
        entries=entries,
        total_count=len(game_service.database.get_all()),
    )


@router.delete("", response_model=PediaResponse)
def reset_pedia():
    game_service.player.reset_pedia()
    return PediaResponse(
        entries=[],
        total_count=len(game_service.database.get_all()),
    )


@router.get("/{ingredient_id}", response_model=PediaEntryResponse)
def get_pedia_entry(ingredient_id: str):
    pedia = game_service.player.pedia
    if not pedia.is_discovered(ingredient_id):
        raise HTTPException(status_code=404, detail="Ingredient is undiscovered")

    ingredient = game_service.database.get_by_id(ingredient_id)
    if ingredient is None:
        raise HTTPException(status_code=404, detail="Ingredient not found")

    entry = pedia.entries[ingredient_id]
    return PediaEntryResponse(
        ingredient=ingredient,
        discovered_at=entry.discovered_at.isoformat(),
        in_pool=game_service.player.pool.contains(ingredient_id),
    )
