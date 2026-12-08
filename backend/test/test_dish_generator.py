
import unittest
from unittest.mock import AsyncMock, patch

from models.customer import CustomerRequest
from models.dish import Dish
from models.ingredient import Ingredient
from services.dish_generator import DishGenerator


class TestDishGenerator(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.generator = DishGenerator()

        self.request = CustomerRequest(
            description="A black seafood dish",
            required_ingredient_count=2,
        )

        self.ingredients = [
            Ingredient(
                id="ingredient_1",
                name="Glowing Cinderfish",
                description="A glowing fish with a smoky flavor.",
                tags=["origin_seafood", "appearance_glowing"],
                is_fantasy=False,
            ),
            Ingredient(
                id="ingredient_2",
                name="Midnight Inkroot",
                description="A black root vegetable.",
                tags=["origin_vegetable", "appearance_black"],
                is_fantasy=False,
            ),
        ]

        self.valid_response = """
        {
            "name": "Midnight Seafood Soup",
            "description": "A mysterious black seafood soup.",
            "cooking_steps": [
                "Prepare the ingredients.",
                "Cook everything into a soup."
            ]
        }
        """

    @patch(
        "services.dish_generator.generate_completion",
        new_callable=AsyncMock,
    )
    async def test_generate_dish(self, mock_generate):
        mock_generate.return_value = self.valid_response

        dish = await self.generator.generate(
            self.request,
            self.ingredients,
        )

        self.assertIsInstance(dish, Dish)
        self.assertEqual(dish.name, "Midnight Seafood Soup")
        self.assertEqual(len(dish.cooking_steps), 2)

        mock_generate.assert_awaited_once()

    @patch(
        "services.dish_generator.generate_completion",
        new_callable=AsyncMock,
    )
    async def test_generate_with_empty_ingredients(self, mock_generate):
        with self.assertRaises(ValueError):
            await self.generator.generate(
                self.request,
                [],
            )

        mock_generate.assert_not_awaited()

    @patch(
        "services.dish_generator.generate_completion",
        new_callable=AsyncMock,
    )
    async def test_invalid_structured_output(self, mock_generate):
        mock_generate.return_value = """
        {
            "name": "",
            "description": "A mysterious dish.",
            "cooking_steps": ["Prepare ingredients."]
        }
        """

        with self.assertRaises(ValueError):
            await self.generator.generate(
                self.request,
                self.ingredients,
            )

    @patch(
        "services.dish_generator.generate_completion",
        new_callable=AsyncMock,
    )
    async def test_generator_preserves_input_ingredients(
        self,
        mock_generate,
    ):
        mock_generate.return_value = self.valid_response

        original_ingredients = [
            ingredient.__dict__.copy()
            for ingredient in self.ingredients
        ]

        await self.generator.generate(
            self.request,
            self.ingredients,
        )

        current_ingredients = [
            ingredient.__dict__
            for ingredient in self.ingredients
        ]

        self.assertEqual(
            current_ingredients,
            original_ingredients,
        )


if __name__ == "__main__":
    unittest.main()
