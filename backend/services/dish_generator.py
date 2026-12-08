
import json

from models.customer import CustomerRequest
from models.dish import Dish
from models.dish_output import DishOutput, DISH_SCHEMA
from models.ingredient import Ingredient
from services.groq_client import generate_completion


class DishGenerator:

    async def generate(
        self,
        customer_request: CustomerRequest,
        ingredients: list[Ingredient],
    ) -> Dish:

        if not ingredients:
            raise ValueError("At least one ingredient is required")

        ingredient_data = [
            {
                "name": ingredient.name,
                "description": ingredient.description,
                "tags": ingredient.tags,
                "is_fantasy": ingredient.is_fantasy,
            }
            for ingredient in ingredients
        ]

        messages = [
            {
                "role": "system",
                "content": self._build_system_prompt(),
            },
            {
                "role": "user",
                "content": self._build_user_prompt(
                    customer_request,
                    ingredient_data,
                ),
            },
        ]

        response = await generate_completion(
            messages=messages,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "dish_output",
                    "strict": True,
                    "schema": DISH_SCHEMA,
                },
            },
        )

        output = DishOutput.model_validate_json(response)

        return Dish(
            name=output.name,
            description=output.description,
            cooking_steps=output.cooking_steps,
        )

    def _build_system_prompt(self) -> str:
        return """
You are the creative chef of Chaos Kitchen.

Your task is to invent a dish using the ingredients
provided by the player.

Rules:
1. You must use every provided ingredient.
2. Do not replace or ignore any provided ingredient.
3. You may use ordinary cooking methods and basic seasonings.
4. Be creative, unusual, and sometimes absurd.
5. Respect the properties and effects described for each ingredient.
6. Fantastical ingredients and effects are allowed.
7. The dish should feel like a coherent creation,
   even if its concept is bizarre.
8. Provide clear and practical cooking steps
   within the fictional world.
9. Do not evaluate whether the customer will like the dish.
   Your job is only to create the dish.
10. Do not invent additional primary ingredients.
    Only use the provided ingredients as the main components.
11. Basic seasonings and cooking ingredients such as
    water, salt, oil, and butter are allowed.

Return the dish name, description, and 2-6 cooking steps.
"""

    def _build_user_prompt(
        self,
        customer_request: CustomerRequest,
        ingredients: list[dict],
    ) -> str:
        return f"""
Customer's request:
{customer_request.description}

Required ingredient count:
{customer_request.required_ingredient_count}

Player's selected ingredients:
{json.dumps(ingredients, ensure_ascii=False, indent=2)}

Create one dish using all selected ingredients.

Return only the required structured output.
"""
