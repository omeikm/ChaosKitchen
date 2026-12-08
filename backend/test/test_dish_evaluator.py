
import unittest
from unittest.mock import AsyncMock, patch

from models.customer import CustomerRequest
from models.dish import Dish
from models.evaluation_output import EvaluationOutput
from models.ingredient import Ingredient
from services.dish_evaluator import DishEvaluator


class TestDishEvaluator(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.evaluator = DishEvaluator()

        self.request = CustomerRequest(
            description="A black seafood dish that makes me sleep until tomorrow noon.",
            required_ingredient_count=3,
        )

        self.ingredients = [
            Ingredient(
                id="ingredient_1",
                name="Glowing Cinderfish",
                description="A fish with glowing amber flesh.",
                tags=["origin_seafood", "appearance_glowing"],
                is_fantasy=False,
            ),
            Ingredient(
                id="ingredient_2",
                name="Midnight Inkroot",
                description="A dark root vegetable.",
                tags=["appearance_black", "origin_vegetable"],
                is_fantasy=False,
            ),
            Ingredient(
                id="ingredient_3",
                name="Drowsy Moon Jelly",
                description="A jelly that induces deep sleep.",
                tags=["effect_sleep_inducing", "texture_gelatinous"],
                is_fantasy=True,
            ),
        ]

        self.dish = Dish(
            name="Midnight Slumber Cinder Soup",
            description="A black seafood soup that induces deep sleep.",
            cooking_steps=[
                "Clean and prepare the ingredients.",
                "Simmer everything into a dark broth.",
            ],
        )

        self.expected_output = EvaluationOutput(
            satisfied=True,
            score=95,
            reason="The dish fulfills all major customer requirements.",
            feedback="Wonderful! I will sleep soundly tonight!",
        )

    @patch("services.dish_evaluator.generate_completion")
    async def test_evaluate(self, mock_generate):
        mock_generate.return_value = self.expected_output.model_dump_json()

        result = await self.evaluator.evaluate(
            self.request,
            self.dish,
            self.ingredients,
        )

        self.assertEqual(result.score, 95)
        self.assertTrue(result.satisfied)
        mock_generate.assert_awaited_once()

    @patch("services.dish_evaluator.generate_completion")
    async def test_invalid_structured_output(self, mock_generate):
        mock_generate.return_value = '{"satisfied": true, "score": 150}'

        with self.assertRaises(Exception):
            await self.evaluator.evaluate(
                self.request,
                self.dish,
                self.ingredients,
            )

    @patch("services.dish_evaluator.generate_completion")
    async def test_empty_ingredients(self, mock_generate):
        with self.assertRaises(ValueError):
            await self.evaluator.evaluate(
                self.request,
                self.dish,
                [],
            )

        mock_generate.assert_not_awaited()

    @patch("services.dish_evaluator.generate_completion")
    async def test_evaluation_failure(self, mock_generate):
        mock_generate.side_effect = RuntimeError("LLM request failed")

        with self.assertRaises(RuntimeError):
            await self.evaluator.evaluate(
                self.request,
                self.dish,
                self.ingredients,
            )


if __name__ == "__main__":
    unittest.main()
