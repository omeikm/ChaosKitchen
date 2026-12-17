import json
import random
from pathlib import Path

from data.tags import TAG_MAP
from models.ingredient import Ingredient


class IngredientDatabase:
    def __init__(self, file_path: str):
        path = Path(file_path)
        if not path.exists():
            raise RuntimeError(
                f"Ingredient database file was not found: {path}"
            )

        try:
            with path.open("r", encoding="utf-8") as file:
                records = json.load(file)
        except json.JSONDecodeError as exc:
            raise RuntimeError(
                f"Invalid JSON in ingredient database {path}: {exc}"
            ) from exc

        if not isinstance(records, list):
            raise RuntimeError(
                f"Invalid ingredient database {path}: expected a JSON array"
            )

        ingredients: list[Ingredient] = []
        ids: set[str] = set()

        for index, record in enumerate(records):
            try:
                if not isinstance(record, dict):
                    raise ValueError("record must be an object")

                allowed = {
                    "id",
                    "name",
                    "description",
                    "tags",
                    "is_rare",
                    "image_path",
                }
                if set(record) - allowed:
                    raise ValueError(
                        f"unknown fields: {sorted(set(record) - allowed)}"
                    )

                ingredient_id = record["id"]
                name = record["name"]
                description = record["description"]
                tags = record["tags"]
                is_rare = record["is_rare"]
                image_path = record.get("image_path")

                if not isinstance(ingredient_id, str) or not ingredient_id.strip():
                    raise ValueError("id must be a non-empty string")
                if ingredient_id in ids:
                    raise ValueError(f"duplicate ingredient id: {ingredient_id}")
                if not isinstance(name, str) or not name.strip():
                    raise ValueError("name must be a non-empty string")
                if not isinstance(description, str) or not description.strip():
                    raise ValueError("description must be a non-empty string")
                if not isinstance(tags, list) or not 1 <= len(tags) <= 2:
                    raise ValueError("tags must contain 1-2 tag IDs")
                if len(tags) != len(set(tags)):
                    raise ValueError("tags must not contain duplicates")
                invalid_tags = [tag for tag in tags if tag not in TAG_MAP]
                if invalid_tags:
                    raise ValueError(f"invalid tag IDs: {invalid_tags}")
                if not isinstance(is_rare, bool):
                    raise ValueError("is_rare must be a boolean")
                if image_path is not None and (
                    not isinstance(image_path, str) or not image_path.strip()
                ):
                    raise ValueError(
                        "image_path must be a non-empty string when provided"
                    )

                ingredients.append(
                    Ingredient(
                        id=ingredient_id.strip(),
                        name=name.strip(),
                        description=description.strip(),
                        tags=list(tags),
                        is_rare=is_rare,
                        image_path=image_path.strip() if image_path else None,
                    )
                )
                ids.add(ingredient_id)
            except Exception as exc:
                raise RuntimeError(
                    f"Invalid ingredient record at index {index}: {exc}"
                ) from exc

        self._ingredients = ingredients
        self._by_id = {ingredient.id: ingredient for ingredient in ingredients}

    def get_all(self) -> list[Ingredient]:
        return list(self._ingredients)

    def get_by_id(self, ingredient_id: str) -> Ingredient | None:
        return self._by_id.get(ingredient_id)

    def get_random(
        self,
        count: int,
        exclude_ids: set[str] | None = None,
    ) -> list[Ingredient]:
        if count < 0:
            raise ValueError("Count must not be negative")

        excluded = exclude_ids or set()
        available = [
            ingredient
            for ingredient in self._ingredients
            if ingredient.id not in excluded
        ]
        if count > len(available):
            raise RuntimeError(
                f"Insufficient available ingredients: requested {count}, "
                f"only {len(available)} available"
            )

        return random.sample(available, count)

    def get_random_one(
        self,
        exclude_ids: set[str] | None = None,
    ) -> Ingredient:
        ingredients = self.get_random(1, exclude_ids)
        return ingredients[0]
