
import json
from uuid import uuid4

from data.tags import TAGS
from models.ingredient import Ingredient
from models.ingredient_output import (
    IngredientBatchOutput,
    INGREDIENT_SCHEMA,
)
from services.groq_client import generate_completion


class IngredientGenerator:

    def __init__(self):
        self.tag_reference = [
            {
                "id": tag.id,
                "name": tag.name,
                "category": tag.category,
                "description": tag.description,
            }
            for tag in TAGS
        ]

    async def generate(
        self,
        count: int,
        existing_ingredients: list[Ingredient] | None = None,
    ) -> list[Ingredient]:

        if count <= 0:
            raise ValueError("Count must be greater than zero")

        existing_ingredients = existing_ingredients or []

        existing_names = {
            ingredient.name.strip().casefold()
            for ingredient in existing_ingredients
        }

        messages = [
            {
                "role": "system",
                "content": self._build_system_prompt(),
            },
            {
                "role": "user",
                "content": self._build_user_prompt(
                    count,
                    existing_names,
                ),
            },
        ]

        response = await generate_completion(
            messages=messages,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "ingredient_batch",
                    "strict": True,
                    "schema": INGREDIENT_SCHEMA,
                },
            },
        )

        batch = IngredientBatchOutput.model_validate_json(
            response
        )

        if len(batch.ingredients) != count:
            raise ValueError(
                f"Expected {count} ingredients, "
                f"got {len(batch.ingredients)}"
            )

        results = []
        generated_names = set(existing_names)

        for item in batch.ingredients:
            normalized_name = item.name.casefold()

            if normalized_name in generated_names:
                raise ValueError(
                    f"Duplicate ingredient name: {item.name}"
                )

            generated_names.add(normalized_name)

            ingredient = Ingredient(
                id=f"ingredient_{uuid4().hex}",
                name=item.name,
                description=item.description,
                tags=item.tags,
                is_fantasy="origin_fantasy" in item.tags,
            )

            results.append(ingredient)

        return results

    def _build_system_prompt(self) -> str:
        return f"""
You are the ingredient designer for Chaos Kitchen,
a chaotic cooking game.

Your task is to invent interesting, unusual,
and sometimes absurd ingredients.

Rules:

1. Every ingredient must be edible in the game's fictional world.
2. Ingredients can be realistic, fictional, or fantastical.
3. Be creative. Do not limit yourself to ordinary food.
4. Each ingredient must have 1-2 tags.
5. Only use the provided tag IDs.
6. Ingredient names and descriptions should be unique.
7. Do not create duplicates.

Available tags:

{json.dumps(self.tag_reference, ensure_ascii=False, indent=2)}
"""

    def _build_user_prompt(
        self,
        count: int,
        existing_names: set[str],
    ) -> str:

        return f"""
Generate exactly {count} new ingredients.

Avoid generating ingredients with these existing names:

{json.dumps(sorted(existing_names), ensure_ascii=False)}

Make the ingredients diverse in origin, appearance,
flavor, texture, and effects.

Return only the required structured output.
"""
