
from dataclasses import dataclass
from enum import Enum

from models.ingredient import Ingredient


class IngredientSource(str, Enum):
    COLLECTION = "collection"
    DATABASE = "database"
    AI = "ai"


@dataclass
class IngredientOffer:
    ingredient: Ingredient
    source: IngredientSource
