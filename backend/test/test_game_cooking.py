
import unittest
from unittest.mock import AsyncMock

from models.customer import CustomerRequest
from models.dish import Dish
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


class TestGameCooking(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.service = GameService()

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
        self.service.dish_image_generator.generate = AsyncMock(
            return_value="/assets/dishes/test-dish.png"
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

    async def test_cook(self):
        session = await self.service.cook(self.session.id)

        self.assertIsNotNone(session.dish)
        self.assertEqual(session.dish.name, "Chaos Soup")
        self.assertEqual(
            session.dish.image_path,
            "/assets/dishes/test-dish.png",
        )
        self.assertEqual(session.phase, GamePhase.EVALUATION)

        self.service.dish_generator.generate.assert_awaited_once()
        self.service.dish_image_generator.generate.assert_awaited_once_with(
            dish=session.dish,
            ingredients=[
                offer.ingredient
                for offer in session.selected_ingredients
            ],
        )

    async def test_cook_finishes_when_image_is_unavailable(self):
        self.service.dish_image_generator.generate.return_value = None

        session = await self.service.cook(self.session.id)

        self.assertIsNotNone(session.dish)
        self.assertIsNone(session.dish.image_path)
        self.assertEqual(session.phase, GamePhase.EVALUATION)

    async def test_cannot_cook_before_cooking_phase(self):
        self.session.phase = GamePhase.DRAFT

        with self.assertRaises(ValueError):
            await self.service.cook(self.session.id)

        self.service.dish_generator.generate.assert_not_awaited()

    async def test_cannot_cook_twice(self):
        await self.service.cook(self.session.id)

        with self.assertRaises(ValueError):
            await self.service.cook(self.session.id)

    async def test_generation_failure_keeps_cooking_phase(self):
        self.service.dish_generator.generate.side_effect = RuntimeError(
            "LLM request failed"
        )

        with self.assertRaises(RuntimeError):
            await self.service.cook(self.session.id)

        self.assertEqual(self.session.phase, GamePhase.COOKING)
        self.assertIsNone(self.session.dish)


if __name__ == "__main__":
    unittest.main()
