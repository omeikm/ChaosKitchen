
import unittest
from unittest.mock import AsyncMock

from models.customer import CustomerRequest
from models.dish import Dish
from models.evaluation_output import EvaluationOutput
from models.game import GamePhase
from models.ingredient import Ingredient
from services.game_service import GameService


def make_ingredients(count: int, prefix: str) -> list[Ingredient]:
    return [
        Ingredient(
            id=f"{prefix}_{i}",
            name=f"{prefix} {i}",
            description=f"Test ingredient {i}",
            tags=["origin_vegetable"],
            is_rare=False,
        )
        for i in range(count)
    ]


class TestGameEvaluation(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.service = GameService()
        self.service.dish_image_generator.generate = AsyncMock(
            return_value=None
        )

        self.service.generator.generate = AsyncMock(
            side_effect=[
                make_ingredients(5, "initial"),
                *[
                    make_ingredients(1, f"generated_{i}")
                    for i in range(10)
                ],
            ]
        )

        self.service.dish_generator.generate = AsyncMock(
            return_value=Dish(
                name="Chaos Soup",
                description="A strange experimental soup.",
                cooking_steps=[
                    "Prepare the ingredients.",
                    "Cook everything together.",
                ],
            )
        )

        self.service.dish_evaluator.evaluate = AsyncMock(
            return_value=EvaluationOutput(
                satisfied=True,
                score=95,
                reason="The dish fulfills the customer's request.",
                feedback="Absolutely wonderful!",
            )
        )

        request = CustomerRequest(
            description="A strange dish",
            required_ingredient_count=3,
        )
        self.service.customer_request_generator.generate = AsyncMock(
            return_value=request
        )

        self.session = await self.service.create_session()

        await self.service.start_draft(self.session.id)

        for _ in range(3):
            await self.service.take_offer(self.session.id)

        self.service.skip_exchange(self.session.id)

        await self.service.cook(self.session.id)

    async def test_evaluate(self):
        session = await self.service.evaluate(self.session.id)

        self.assertIsNotNone(session.evaluation)
        self.assertEqual(session.evaluation.score, 95)
        self.assertTrue(session.evaluation.satisfied)
        self.assertEqual(session.phase, GamePhase.FINISHED)

        self.service.dish_evaluator.evaluate.assert_awaited_once()

    async def test_cannot_evaluate_before_evaluation_phase(self):
        self.session.phase = GamePhase.COOKING

        with self.assertRaises(ValueError):
            await self.service.evaluate(self.session.id)

        self.service.dish_evaluator.evaluate.assert_not_awaited()

    async def test_cannot_evaluate_without_dish(self):
        self.session.dish = None

        with self.assertRaises(ValueError):
            await self.service.evaluate(self.session.id)

        self.service.dish_evaluator.evaluate.assert_not_awaited()

    async def test_cannot_evaluate_twice(self):
        await self.service.evaluate(self.session.id)

        with self.assertRaises(ValueError):
            await self.service.evaluate(self.session.id)

    async def test_evaluation_failure_keeps_phase(self):
        self.service.dish_evaluator.evaluate.side_effect = RuntimeError(
            "LLM request failed"
        )

        with self.assertRaises(RuntimeError):
            await self.service.evaluate(self.session.id)

        self.assertEqual(
            self.session.phase,
            GamePhase.EVALUATION,
        )
        self.assertIsNone(self.session.evaluation)


if __name__ == "__main__":
    unittest.main()
