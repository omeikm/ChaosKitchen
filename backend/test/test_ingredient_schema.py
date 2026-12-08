
import asyncio
import json

from services.groq_client import generate_completion
from models.ingredient_output import (
    IngredientBatchOutput,
    INGREDIENT_SCHEMA,
)


async def main():
    response = await generate_completion(
        messages=[
            {
                "role": "system",
                "content": (
                    "Generate creative edible ingredients "
                    "for a chaotic cooking game. "
                    "Each ingredient must have 1-2 tags."
                )
            },
            {
                "role": "user",
                "content": "Generate 5 unusual ingredients."
            }
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "ingredient_batch",
                "strict": True,
                "schema": INGREDIENT_SCHEMA
            }
        }
    )

    data = IngredientBatchOutput.model_validate_json(response)

    for ingredient in data.ingredients:
        print(ingredient.model_dump())


if __name__ == "__main__":
    asyncio.run(main())
