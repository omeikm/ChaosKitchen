from pydantic import BaseModel, ConfigDict

from api.schemas.game import IngredientResponse


class PoolResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    ingredients: list[IngredientResponse]
    count: int
    capacity: int
