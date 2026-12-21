
import asyncio
import tempfile
import unittest
from unittest.mock import AsyncMock
from pathlib import Path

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
        self.data_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.data_directory.cleanup)
        self.service = GameService(
            data_directory=Path(self.data_directory.name)
        )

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

    async def test_sessions_and_players_are_isolated(self):
        player_a = "123e4567-e89b-42d3-a456-426614174000"
        player_b = "123e4567-e89b-42d3-a456-426614174001"
        session_a, session_b = await asyncio.gather(
            self.service.create_session(player_a),
            self.service.create_session(player_b),
        )

        self.assertNotEqual(session_a.id, session_b.id)
        self.assertEqual(session_a.owner_id, player_a)
        self.assertEqual(session_b.owner_id, player_b)
        self.assertIs(
            self.service.get_owned_session(session_a.id, player_a),
            session_a,
        )
        with self.assertRaisesRegex(ValueError, "Session not found"):
            self.service.get_owned_session(session_a.id, player_b)

        profile_a = self.service.get_player_service(player_a)
        profile_b = self.service.get_player_service(player_b)
        ingredient = next(
            item
            for item in self.service.database.get_all()
            if not profile_b.pool.contains(item.id)
        )

        profile_b.discover(ingredient.id)
        profile_b.add_to_pool(ingredient.id)

        self.assertFalse(profile_a.pedia.is_discovered(ingredient.id))
        self.assertFalse(profile_a.pool.contains(ingredient.id))
        self.assertTrue(profile_b.pedia.is_discovered(ingredient.id))
        self.assertTrue(profile_b.pool.contains(ingredient.id))
        self.assertNotEqual(profile_a.file_path, profile_b.file_path)

    async def test_legacy_profile_is_not_assigned_to_new_player(self):
        legacy_path = self.service.data_directory / "player.json"
        legacy_path.parent.mkdir(parents=True, exist_ok=True)
        legacy_data = (
            '{"player_id":"single_player","pool":["old-item"],"pedia":[]}'
        )
        legacy_path.write_text(legacy_data, encoding="utf-8")
        player_id = "123e4567-e89b-42d3-a456-426614174002"

        player = self.service.get_player_service(player_id)

        self.assertEqual(
            legacy_path.read_text(encoding="utf-8"),
            legacy_data,
        )
        self.assertEqual(player.profile.player_id, player_id)
        self.assertEqual(
            player.file_path,
            self.service.data_directory
            / "player_profiles"
            / f"{player_id}.json",
        )

    async def test_pool_changes_do_not_reset_active_session_inventory(self):
        session = await self.service.create_session()
        provider = self.service.providers[session.id]
        original_ingredients = provider.collection.ingredients.copy()
        additional = next(
            ingredient
            for ingredient in self.service.database.get_all()
            if not self.service.get_player_service(
                session.owner_id
            ).pool.contains(ingredient.id)
        )

        player = self.service.get_player_service(session.owner_id)
        player.discover(additional.id)
        player.add_to_pool(additional.id)
        player.remove_from_pool(additional.id)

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
