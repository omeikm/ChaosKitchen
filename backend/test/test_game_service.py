
import unittest
from unittest.mock import AsyncMock

from models.customer import CustomerRequest
from models.game import GamePhase
from models.ingredient import Ingredient
from models.ingredient_offer import IngredientOffer, IngredientSource
from services.game_service import GameService


def make_ingredients(count: int) -> list[Ingredient]:
    return [
        Ingredient(
            id=f"ingredient_{i}",
            name=f"Ingredient {i}",
            description=f"Test ingredient {i}",
            tags=["origin_vegetable"],
            is_rare=False,
        )
        for i in range(count)
    ]


class TestGameService(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.service = GameService()

        # Mock the generator.
        self.service.generator.generate = AsyncMock(
            side_effect=[
                make_ingredients(5),  # Initial collection
                *[
                    make_ingredients(1)
                    for _ in range(10)
                ],
            ]
        )

        self.request = CustomerRequest(
            description="A test dish",
            required_ingredient_count=3,
        )
        self.service.customer_request_generator.generate = AsyncMock(
            return_value=self.request
        )

    async def test_create_session(self):
        session = await self.service.create_session()

        self.assertEqual(session.phase, GamePhase.DRAFT)
        self.assertEqual(session.draft_remaining, 10)
        self.assertEqual(len(session.selected_ingredients), 0)

        provider = self.service.providers[session.id]
        self.assertEqual(len(provider.collection.ingredients), 5)

    async def test_pool_changes_do_not_reset_active_session_inventory(self):
        session = await self.service.create_session()
        provider = self.service.providers[session.id]
        original_ingredients = provider.collection.ingredients.copy()
        additional = next(
            ingredient
            for ingredient in self.service.database.get_all()
            if not self.service.player.pool.contains(ingredient.id)
        )

        self.service.player.discover(additional.id)
        self.service.player.add_to_pool(additional.id)
        self.service.player.remove_from_pool(additional.id)

        self.assertEqual(
            provider.collection.ingredients,
            original_ingredients,
        )
        self.assertIs(self.service._get_session(session.id), session)
        self.assertEqual(session.phase, GamePhase.DRAFT)

    async def test_start_draft(self):
        session = await self.service.create_session()
        await self.service.start_draft(session.id)

        self.assertIsNotNone(session.current_offer)
        self.assertEqual(session.draft_remaining, 10)
        self.assertEqual(len(session.seen_ingredients), 1)

    async def test_take_offer(self):
        session = await self.service.create_session()
        await self.service.start_draft(session.id)

        first_offer = session.current_offer

        await self.service.take_offer(session.id)

        self.assertEqual(len(session.selected_ingredients), 1)
        self.assertIs(
            session.selected_ingredients[0],
            first_offer,
        )
        self.assertEqual(session.draft_remaining, 9)
        self.assertIsNotNone(session.current_offer)

    async def test_skip_offer(self):
        session = await self.service.create_session()
        await self.service.start_draft(session.id)

        await self.service.skip_offer(session.id)

        self.assertEqual(len(session.selected_ingredients), 0)
        self.assertEqual(session.draft_remaining, 9)
        self.assertIsNotNone(session.current_offer)

    async def test_must_take(self):
        session = await self.service.create_session()

        # Simulate a state where only 3 offers remain
        # and the player still needs 3 ingredients.
        session.draft_remaining = 3

        # Generate a current offer.
        await self.service.start_draft(session.id)

        self.assertTrue(self.service.must_take(session))

        with self.assertRaises(ValueError):
            await self.service.skip_offer(session.id)

    async def test_draft_finishes_when_enough_ingredients_selected(self):
        session = await self.service.create_session()
        await self.service.start_draft(session.id)

        await self.service.take_offer(session.id)
        await self.service.take_offer(session.id)
        await self.service.take_offer(session.id)

        self.assertEqual(len(session.selected_ingredients), 3)
        self.assertEqual(session.phase, GamePhase.EXCHANGE)
        self.assertIsNone(session.current_offer)


    async def test_must_take_until_target_is_reached(self):
        session = await self.service.create_session()
        await self.service.start_draft(session.id)

        # Simulate 2 selected ingredients and 2 remaining offers.
        session.selected_ingredients = [
            IngredientOffer(
                ingredient=make_ingredients(1)[0],
                source=IngredientSource.AI,
            )
            for _ in range(2)
        ]
        session.draft_remaining = 2

        # One offer can still be skipped.
        self.assertFalse(self.service.must_take(session))

        await self.service.skip_offer(session.id)

        # Only one offer remains, so taking is mandatory.
        self.assertEqual(session.draft_remaining, 1)
        self.assertTrue(self.service.must_take(session))

        await self.service.take_offer(session.id)

        self.assertEqual(len(session.selected_ingredients), 3)
        self.assertEqual(session.phase, GamePhase.EXCHANGE)



if __name__ == "__main__":
    unittest.main()
