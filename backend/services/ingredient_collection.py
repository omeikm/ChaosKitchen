
import random

from models.ingredient import Ingredient


class IngredientCollection:
    MAX_SIZE = 20
    INITIAL_SIZE = 5

    def __init__(self):
        self.ingredients: list[Ingredient] = []

    def initialize(self, ingredients: list[Ingredient]) -> None:
        """Initialize the player's collection."""
        if len(ingredients) != self.INITIAL_SIZE:
            raise ValueError(
                f"Initial collection must contain "
                f"{self.INITIAL_SIZE} ingredients"
            )

        self._validate_unique_ids(ingredients)
        self.ingredients = ingredients.copy()

    def get_random(self) -> Ingredient:
        """Get a random ingredient without removing it."""
        if not self.ingredients:
            raise RuntimeError("Ingredient collection is empty")

        return random.choice(self.ingredients)

    def update(
        self,
        add_ingredients: list[Ingredient],
        remove_ids: list[str],
    ) -> None:
        """Update the collection after a game session."""
        current_ids = {
            ingredient.id for ingredient in self.ingredients
        }

        remove_ids = set(remove_ids)

        if not remove_ids.issubset(current_ids):
            raise ValueError("Cannot remove unknown ingredients")

        remaining = [
            ingredient
            for ingredient in self.ingredients
            if ingredient.id not in remove_ids
        ]

        remaining_ids = {
            ingredient.id for ingredient in remaining
        }

        add_ids = [ingredient.id for ingredient in add_ingredients]

        if len(add_ids) != len(set(add_ids)):
            raise ValueError("Duplicate ingredients in additions")

        if any(ingredient_id in remaining_ids for ingredient_id in add_ids):
            raise ValueError("Ingredient already exists in collection")

        updated = remaining + add_ingredients

        if len(updated) > self.MAX_SIZE:
            raise ValueError(
                f"Collection cannot exceed {self.MAX_SIZE} ingredients"
            )

        self.ingredients = updated

    def _validate_unique_ids(
        self,
        ingredients: list[Ingredient],
    ) -> None:
        ids = [ingredient.id for ingredient in ingredients]

        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate ingredient IDs")
