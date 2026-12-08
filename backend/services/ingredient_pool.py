
import random

from models.ingredient import Ingredient
from services.ingredient_generator import IngredientGenerator


class IngredientPool:
    POOL_SIZE = 20
    RETAIN_SIZE = 10
    NEW_SIZE = 10

    def __init__(
        self,
        generator: IngredientGenerator | None = None,
    ):
        self.generator = generator or IngredientGenerator()
        self.ingredients: list[Ingredient] = []

    async def initialize(self) -> list[Ingredient]:
        """Generate the initial pool."""
        self.ingredients = await self.generator.generate(
            count=self.POOL_SIZE
        )
        return self.ingredients.copy()

    async def refresh(self) -> list[Ingredient]:
        """
        Retain half of the current pool and generate
        new ingredients for the other half.
        """
        if not self.ingredients:
            raise RuntimeError(
                "IngredientPool has not been initialized"
            )

        retained = random.sample(
            self.ingredients,
            self.RETAIN_SIZE,
        )

        new_ingredients = await self.generator.generate(
            count=self.NEW_SIZE,
            existing_ingredients=self.ingredients,
        )

        self.ingredients = retained + new_ingredients

        return self.ingredients.copy()

    def get_random_ingredients(
        self,
        count: int,
    ) -> list[Ingredient]:
        """Draw random ingredients without replacement."""
        if count < 0 or count > len(self.ingredients):
            raise ValueError("Invalid ingredient count")

        return random.sample(self.ingredients, count)
