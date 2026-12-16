
import random

from models.ingredient import Ingredient
from services.ingredient_database import IngredientDatabase


class IngredientPool:
    MAX_CAPACITY = 20
    INITIAL_SIZE = 5
    POOL_SIZE = MAX_CAPACITY

    def __init__(self, database: IngredientDatabase):
        self.database = database
        self.ingredients: list[Ingredient] = []

    def initialize(self) -> list[Ingredient]:
        if self.ingredients:
            return self.ingredients.copy()

        selected = self.database.get_random(self.INITIAL_SIZE)
        self.ingredients = selected
        return selected.copy()

    def initialize_from_ids(self, ingredient_ids: list[str]) -> None:
        ingredients: list[Ingredient] = []
        seen: set[str] = set()
        for ingredient_id in ingredient_ids:
            if ingredient_id in seen:
                continue
            ingredient = self.database.get_by_id(ingredient_id)
            if ingredient is not None:
                ingredients.append(ingredient)
                seen.add(ingredient_id)
        if len(ingredients) > self.MAX_CAPACITY:
            raise RuntimeError("Saved Pool exceeds maximum capacity")
        self.ingredients = ingredients

    def add(self, ingredient: Ingredient) -> None:
        if len(self.ingredients) >= self.MAX_CAPACITY:
            raise ValueError("Player Pool is already at maximum capacity")
        if any(item.id == ingredient.id for item in self.ingredients):
            raise ValueError("Ingredient is already in Player Pool")
        self.ingredients.append(ingredient)

    def remove(self, ingredient_id: str) -> None:
        if not self.contains(ingredient_id):
            raise ValueError("Cannot remove unknown ingredient")
        self.ingredients = [
            ingredient
            for ingredient in self.ingredients
            if ingredient.id != ingredient_id
        ]

    def contains(self, ingredient_id: str) -> bool:
        return any(item.id == ingredient_id for item in self.ingredients)

    def get_all(self) -> list[Ingredient]:
        return list(self.ingredients)

    def get_random(self, count: int = 1) -> list[Ingredient]:
        if count < 0 or count > len(self.ingredients):
            raise ValueError("Invalid ingredient count")
        return random.sample(self.ingredients, count)

    def get_random_ingredients(self, count: int) -> list[Ingredient]:
        return self.get_random(count)
