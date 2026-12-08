
import random

from models.ingredient import Ingredient
from models.ingredient_offer import (
    IngredientOffer,
    IngredientSource,
)
from services.ingredient_collection import IngredientCollection
from services.ingredient_generator import IngredientGenerator


class IngredientProvider:
    def __init__(
        self,
        collection: IngredientCollection,
        generator: IngredientGenerator | None = None,
    ):
        self.collection = collection
        self.generator = generator or IngredientGenerator()


    async def provide(self) -> IngredientOffer:
        """Provide one ingredient from either source."""

        # Empty collection: force AI generation
        if not self.collection.ingredients:
            use_collection = False
        else:
            use_collection = random.random() < 0.5

        if use_collection:
            ingredient = self.collection.get_random()

            return IngredientOffer(
                ingredient=ingredient,
                source=IngredientSource.COLLECTION,
            )

        ingredients = await self.generator.generate(count=1)
        ingredient = ingredients[0]

        return IngredientOffer(
            ingredient=ingredient,
            source=IngredientSource.AI,
        )

