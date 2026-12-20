
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock

from models.customer import CustomerRequest
from models.dish import Dish
from models.evaluation_output import EvaluationOutput
from models.game import GamePhase
from models.ingredient import Ingredient
from models.ingredient_offer import IngredientOffer, IngredientSource
from services.game_service import GameService
from services.gai_log import GAILog


def make_ingredient(index: int) -> Ingredient:
    return Ingredient(
        id=f"ingredient_{index}",
        name=f"Ingredient {index}",
        description=f"Test ingredient {index}",
        tags=["origin_vegetable"],
        is_rare=False,
    )


def make_offer(index: int) -> IngredientOffer:
    return IngredientOffer(
        ingredient=make_ingredient(index),
        source=IngredientSource.AI,
    )


class TestFullGameFlow(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.service = GameService()
        self.log_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.log_directory.cleanup)
        self.log_path = Path(self.log_directory.name) / "gai.log"
        self.service.gai_log = GAILog(self.log_path)

        # Mock initial collection generation
        self.service.generator.generate = AsyncMock(
            return_value=[
                make_ingredient(i)
                for i in range(100, 105)
            ]
        )

        self.request = CustomerRequest(
            description="A calming soup.",
            required_ingredient_count=3,
        )
        self.service.customer_request_generator.generate = AsyncMock(
            return_value=self.request
        )

        self.session = await self.service.create_session()

        # Prepare 10 draft offers and 5 exchange offers
        all_offers = [
            make_offer(i)
            for i in range(15)
        ]

        self.service.providers[self.session.id].provide = AsyncMock(
            side_effect=all_offers
        )

        # Mock Cooking
        self.expected_dish = Dish(
            name="Midnight Chaos Soup",
            description="A black soup that induces deep sleep.",
            cooking_steps=[
                "Prepare all ingredients.",
                "Cook everything into a dark soup.",
            ],
        )

        self.service.dish_generator.generate = AsyncMock(
            return_value=self.expected_dish
        )
        self.service.dish_image_generator.generate = AsyncMock(
            return_value="/assets/dishes/full-game.png"
        )

        # Mock Evaluation
        self.expected_evaluation = EvaluationOutput(
            satisfied=True,
            score=95,
            reason="The dish fulfills the customer's request.",
            feedback="Wonderful! Exactly what I wanted!",
        )

        self.service.dish_evaluator.evaluate = AsyncMock(
            return_value=self.expected_evaluation
        )

    async def test_complete_game_flow(self):

        # 1. Start Draft
        session = await self.service.start_draft(self.session.id)

        self.assertEqual(session.phase, GamePhase.DRAFT)

        # 2. Select 3 ingredients
        for _ in range(3):
            session = await self.service.take_offer(self.session.id)

        self.assertEqual(len(session.selected_ingredients), 3)
        self.assertEqual(session.phase, GamePhase.EXCHANGE)

        original_ingredients = [
            offer.ingredient
            for offer in session.selected_ingredients
        ]

        # 3. Start Exchange
        session = await self.service.start_exchange(self.session.id)

        self.assertEqual(len(session.exchange_offers), 5)

        # Exchange the first selected ingredient
        session = self.service.exchange_ingredient(
            self.session.id,
            0,
            1,
        )

        self.assertEqual(session.phase, GamePhase.COOKING)
        self.assertTrue(session.exchange_used)

        # Verify the exchange changed the selected ingredients
        final_ingredients = [
            offer.ingredient
            for offer in session.selected_ingredients
        ]

        self.assertEqual(len(final_ingredients), 3)
        self.assertNotEqual(
            final_ingredients[1].id,
            original_ingredients[1].id,
        )

        # 4. Cooking
        session = await self.service.cook(self.session.id)

        self.assertEqual(session.phase, GamePhase.EVALUATION)
        self.assertEqual(session.dish, self.expected_dish)
        self.assertEqual(
            session.dish.image_path,
            "/assets/dishes/full-game.png",
        )

        self.service.dish_generator.generate.assert_awaited_once_with(
            customer_request=self.request,
            ingredients=final_ingredients,
        )

        # 5. Evaluation
        session = await self.service.evaluate(self.session.id)

        self.assertEqual(session.phase, GamePhase.FINISHED)
        self.assertEqual(
            session.evaluation,
            self.expected_evaluation,
        )

        self.service.dish_evaluator.evaluate.assert_awaited_once_with(
            customer_request=self.request,
            dish=self.expected_dish,
            ingredients=final_ingredients,
        )

        # 6. Final state verification
        self.assertEqual(len(session.selected_ingredients), 3)
        self.assertIsNotNone(session.dish)
        self.assertIsNotNone(session.evaluation)

        # Three Draft offers were consumed; Exchange uses the database
        # directly and produces five candidates.
        self.assertEqual(
            self.service.providers[self.session.id].provide.await_count,
            3,
        )
        self.assertEqual(
            self.log_path.read_text(encoding="utf-8").splitlines(),
            [
                "[顧客需求] A calming soup.",
                "[料理方法] Prepare all ingredients.",
                "[料理方法] Cook everything into a dark soup.",
                "[評分理由] The dish fulfills the customer's request.",
                "[顧客回饋] Wonderful! Exactly what I wanted!",
            ],
        )


if __name__ == "__main__":
    unittest.main()
