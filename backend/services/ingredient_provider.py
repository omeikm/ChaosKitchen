
import random

from models.ingredient_offer import (
    IngredientOffer,
    IngredientSource,
)
from services.ingredient_collection import IngredientCollection
from services.ingredient_database import IngredientDatabase


class IngredientProvider:
    def __init__(
        self,
        collection: IngredientCollection,
        database: IngredientDatabase | None = None,
        generator=None,
    ):
        self.collection = collection
        self.database = database
        self._legacy_generator = generator
        self.generator = None

    async def provide(
        self,
        exclude_ids: set[str] | None = None,
    ) -> IngredientOffer:
        """Provide one ingredient from Pool or the global database."""
        excluded = exclude_ids or set()
        pool_available = [
            ingredient
            for ingredient in self.collection.ingredients
            if ingredient.id not in excluded
        ]

        use_collection = (
            bool(pool_available)
            and random.random() < 0.5
        )

        if use_collection:
            ingredient = random.choice(pool_available)
            return IngredientOffer(
                ingredient=ingredient,
                source=IngredientSource.COLLECTION,
            )

        # Compatibility fallback only for callers that did not provide a
        # database. Gameplay always provides IngredientDatabase.
        generator = getattr(self, "_legacy_generator", None)
        if self.database is None and generator is not None:
            ingredients = await generator.generate(count=1)
            if ingredients:
                from models.ingredient import Ingredient
                ingredient = ingredients[0]
                return IngredientOffer(
                    ingredient=ingredient,
                    source=IngredientSource.AI,
                )

        if self.database is not None:
            try:
                ingredient = self.database.get_random_one(excluded)
                return IngredientOffer(
                    ingredient=ingredient,
                    source=IngredientSource.DATABASE,
                )
            except RuntimeError:
                pass

        if pool_available:
            return IngredientOffer(
                ingredient=random.choice(pool_available),
                source=IngredientSource.COLLECTION,
            )

        raise RuntimeError("No ingredients are available")

