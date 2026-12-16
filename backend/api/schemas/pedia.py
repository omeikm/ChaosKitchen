from pydantic import BaseModel, ConfigDict

from api.schemas.game import IngredientResponse


class PediaEntryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    ingredient: IngredientResponse
    discovered_at: str


class PediaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    entries: list[PediaEntryResponse]
    total_count: int
