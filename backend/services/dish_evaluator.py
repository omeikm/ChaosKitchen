
from models.customer import CustomerRequest
from models.dish import Dish
from models.evaluation_output import (
    EvaluationOutput,
    EVALUATION_SCHEMA,
)
from models.ingredient import Ingredient
from services.groq_client import generate_completion


class DishEvaluator:

    async def evaluate(
        self,
        customer_request: CustomerRequest,
        dish: Dish,
        ingredients: list[Ingredient],
    ) -> EvaluationOutput:

        if not ingredients:
            raise ValueError("Ingredients cannot be empty")

        messages = [
            {
                "role": "system",
                "content": self._build_system_prompt(),
            },
            {
                "role": "user",
                "content": self._build_user_prompt(
                    customer_request,
                    dish,
                    ingredients,
                ),
            },
        ]

        response = await generate_completion(
            messages=messages,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "dish_evaluation",
                    "strict": True,
                    "schema": EVALUATION_SCHEMA,
                },
            },
        )

        return EvaluationOutput.model_validate_json(response)

    def _build_system_prompt(self) -> str:
        return """
You are the customer evaluator in Chaos Kitchen.

Your job is to evaluate whether the generated dish satisfies
the customer's original request.

Evaluation rules:

1. Compare the dish against the customer's natural-language request.
2. Consider the dish name, description, cooking steps, and ingredients.
3. Evaluate how well the dish fulfills the requested characteristics,
   effects, and other requirements.
4. Consider whether the required number of ingredients was respected.
5. Do not require exact wording. Interpret the request semantically.
6. Be creative and embrace the chaotic nature of the game.
7. Give a score from 0 to 100 based on overall satisfaction.
8. Decide whether the customer is satisfied independently of the score.
9. Explain your judgment clearly.
10. Write customer feedback in the customer's voice.
11. Do not invent ingredients that were not provided.

Return only the required structured output.
"""

    def _build_user_prompt(
        self,
        customer_request: CustomerRequest,
        dish: Dish,
        ingredients: list[Ingredient],
    ) -> str:

        ingredient_data = [
            {
                "name": ingredient.name,
                "description": ingredient.description,
                "tags": ingredient.tags,
            }
            for ingredient in ingredients
        ]

        dish_data = {
            "name": dish.name,
            "description": dish.description,
            "cooking_steps": dish.cooking_steps,
        }

        return f"""
Customer Request:
{customer_request.description}

Required Ingredient Count:
{customer_request.required_ingredient_count}

Selected Ingredients:
{ingredient_data}

Generated Dish:
{dish_data}

Evaluate the dish based on the customer's request.
"""
