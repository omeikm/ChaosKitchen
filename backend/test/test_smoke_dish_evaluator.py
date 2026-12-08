
import asyncio

from models.customer import CustomerRequest
from models.dish import Dish
from models.ingredient import Ingredient
from services.dish_evaluator import DishEvaluator


async def main():
    evaluator = DishEvaluator()

    request = CustomerRequest(
        description=(
            "A black seafood dish that makes the eater "
            "sleep until tomorrow noon."
        ),
        required_ingredient_count=3,
    )

    ingredients = [
        Ingredient(
            id="ingredient_1",
            name="Glowing Cinderfish",
            description=(
                "A small fish whose flesh emits a soft amber glow, "
                "tasting of briny sea with a faint smoky aftertaste."
            ),
            tags=["origin_seafood", "appearance_glowing"],
            is_fantasy=False,
        ),
        Ingredient(
            id="ingredient_2",
            name="Midnight Inkroot",
            description=(
                "A dark root vegetable with a rich earthy flavor."
            ),
            tags=["appearance_black", "origin_vegetable"],
            is_fantasy=False,
        ),
        Ingredient(
            id="ingredient_3",
            name="Drowsy Moon Jelly",
            description=(
                "A translucent jelly that induces deep sleep "
                "until the following noon."
            ),
            tags=["effect_sleep_inducing", "texture_gelatinous"],
            is_fantasy=True,
        ),
    ]

    dish = Dish(
        name="Midnight Slumber Cinder Soup",
        description=(
            "A velvety black broth crafted from glowing cinderfish, "
            "midnight inkroot, and drowsy moon jelly. "
            "The soup's ebony hue and faint smoky aroma lull "
            "the diner into a deep sleep that lasts until "
            "the next day's noon."
        ),
        cooking_steps=[
            "Clean and fillet the Glowing Cinderfish.",
            "Peel and dice the Midnight Inkroot.",
            "Simmer the ingredients together into a dark broth.",
        ],
    )

    result = await evaluator.evaluate(
        customer_request=request,
        dish=dish,
        ingredients=ingredients,
    )

    print("=" * 50)
    print("EVALUATION RESULT")
    print("=" * 50)
    print(f"Satisfied: {result.satisfied}")
    print(f"Score: {result.score}/100")
    print(f"Reason: {result.reason}")
    print(f"Customer Feedback: {result.feedback}")


if __name__ == "__main__":
    asyncio.run(main())
