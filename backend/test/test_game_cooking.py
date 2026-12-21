
import asyncio
import unittest
import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, patch
from uuid import uuid4

from models.customer import CustomerRequest
from models.dish import Dish
from models.game import GamePhase
from models.ingredient import Ingredient
from models.ingredient_offer import IngredientOffer, IngredientSource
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
        self.player_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.player_directory.cleanup)
        self.service = GameService(
            data_directory=Path(self.player_directory.name)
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
        self.player = self.service.get_player_service(self.session.owner_id)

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

    async def test_pedia_records_only_final_database_ingredients_after_cooking(self):
        selected = self.service.database.get_all()[:2]
        unused = self.service.database.get_all()[2]
        other_player_id = str(uuid4())
        other_player = self.service.get_player_service(other_player_id)
        session = self.session
        session.selected_ingredients = [
            IngredientOffer(
                ingredient=ingredient,
                source=IngredientSource.DATABASE,
            )
            for ingredient in selected
        ]
        session.phase = GamePhase.COOKING
        session.customer_request.required_ingredient_count = 2
        session.seen_ingredients.append(unused.id)

        await self.service.cook(session.id)

        self.assertTrue(
            all(
                self.player.pedia.is_discovered(ingredient.id)
                for ingredient in selected
            )
        )
        self.assertFalse(self.player.pedia.is_discovered(unused.id))
        self.assertTrue(
            all(
                not other_player.pedia.is_discovered(ingredient.id)
                for ingredient in selected
            )
        )

    async def test_different_players_can_cook_concurrently(self):
        other_player_id = str(uuid4())
        other_session = await self.service.create_session(other_player_id)
        other_session.phase = GamePhase.COOKING
        other_session.selected_ingredients = (
            self.session.selected_ingredients.copy()
        )

        concurrent_calls = 0
        maximum_concurrent_calls = 0

        async def generate_dish(**kwargs):
            nonlocal concurrent_calls, maximum_concurrent_calls
            concurrent_calls += 1
            maximum_concurrent_calls = max(
                maximum_concurrent_calls,
                concurrent_calls,
            )
            await asyncio.sleep(0)
            concurrent_calls -= 1
            return Dish(
                name="Parallel Dish",
                description="Generated independently.",
                cooking_steps=["Prepare.", "Cook."],
            )

        self.service.dish_generator.generate.side_effect = generate_dish
        await asyncio.gather(
            self.service.cook(self.session.id),
            self.service.cook(other_session.id),
        )

        self.assertEqual(maximum_concurrent_calls, 2)

    async def test_resetting_pedia_does_not_change_active_game_or_pool(self):
        session = self.session
        selected_before = session.selected_ingredients.copy()
        pool_before = self.player.pool.get_all()
        self.player.discover(
            self.service.database.get_all()[0].id
        )

        self.player.reset_pedia()

        self.assertIs(self.service._get_session(session.id), session)
        self.assertEqual(session.phase, GamePhase.COOKING)
        self.assertEqual(session.selected_ingredients, selected_before)
        self.assertEqual(self.player.pool.get_all(), pool_before)
        self.assertEqual(self.player.pedia.get_all_discovered(), [])

    async def test_draft_selection_does_not_unlock_pedia(self):
        session = await self.service.create_session()
        await self.service.start_draft(session.id)
        offer = session.current_offer
        with patch.object(self.player, "discover") as discover:
            await self.service.take_offer(session.id)

        discover.assert_not_called()
        self.assertFalse(
            self.player.pedia.is_discovered(offer.ingredient.id)
        )

    async def test_cannot_cook_before_cooking_phase(self):
        self.session.phase = GamePhase.DRAFT

        with self.assertRaises(ValueError):
            await self.service.cook(self.session.id)

        self.service.dish_generator.generate.assert_not_awaited()

    async def test_cannot_cook_twice(self):
        await self.service.cook(self.session.id)

        with self.assertRaises(ValueError):
            await self.service.cook(self.session.id)

    async def test_concurrent_cook_generates_only_once(self):
        entered = asyncio.Event()
        release = asyncio.Event()

        async def generate_dish(**kwargs):
            entered.set()
            await release.wait()
            return Dish(
                name="Single Dish",
                description="Generated once.",
                cooking_steps=["Cook once."],
            )

        self.service.dish_generator.generate.side_effect = generate_dish
        first = asyncio.create_task(self.service.cook(self.session.id))
        await entered.wait()
        second = asyncio.create_task(self.service.cook(self.session.id))
        await asyncio.sleep(0)

        self.assertEqual(self.service.dish_generator.generate.await_count, 1)
        release.set()
        results = await asyncio.gather(first, second, return_exceptions=True)

        self.assertEqual(self.service.dish_generator.generate.await_count, 1)
        self.assertEqual(sum(isinstance(item, ValueError) for item in results), 1)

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
