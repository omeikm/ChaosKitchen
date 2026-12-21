import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from services.ingredient_database import IngredientDatabase
from services.player_service import PlayerService


class TestPlayerPoolAndPedia(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)

        records = []
        for index in range(12):
            records.append({
                "id": f"ingredient_{index}",
                "name": f"材料{index}",
                "description": f"測試材料描述{index}",
                "tags": ["origin_vegetable"],
                "is_rare": index == 5,
            })

        self.database_path = self.directory / "ingredients.json"
        self.database_path.write_text(
            json.dumps(records, ensure_ascii=False),
            encoding="utf-8",
        )
        self.player_path = self.directory / "player.json"
        self.database = IngredientDatabase(str(self.database_path))

    def test_initial_pool_does_not_unlock_pedia(self):
        player = PlayerService(
            self.database,
            str(self.player_path),
        )
        self.assertEqual(len(player.pool.get_all()), 5)
        self.assertEqual(len(player.pedia.get_all_discovered()), 0)
        for ingredient in player.pool.get_all():
            self.assertFalse(player.pedia.is_discovered(ingredient.id))

    def test_player_profiles_are_isolated_and_persisted_separately(self):
        player_a_id = "123e4567-e89b-42d3-a456-426614174000"
        player_b_id = "123e4567-e89b-42d3-a456-426614174001"
        player_a = PlayerService(
            self.database,
            str(self.directory / f"{player_a_id}.json"),
            player_id=player_a_id,
        )
        player_b = PlayerService(
            self.database,
            str(self.directory / f"{player_b_id}.json"),
            player_id=player_b_id,
        )
        ingredient = next(
            item
            for item in self.database.get_all()
            if not player_a.pool.contains(item.id)
            and not player_b.pool.contains(item.id)
        )

        player_b.discover(ingredient.id)
        player_b.add_to_pool(ingredient.id)

        self.assertFalse(player_a.pedia.is_discovered(ingredient.id))
        self.assertFalse(player_a.pool.contains(ingredient.id))
        self.assertTrue(player_b.pedia.is_discovered(ingredient.id))
        self.assertTrue(player_b.pool.contains(ingredient.id))
        self.assertTrue((self.directory / f"{player_a_id}.json").exists())
        self.assertTrue((self.directory / f"{player_b_id}.json").exists())

    def test_concurrent_discovery_writes_preserve_all_entries(self):
        player = PlayerService(
            self.database,
            str(self.player_path),
        )
        ingredient_ids = [
            item.id
            for item in self.database.get_all()[:8]
        ]

        with ThreadPoolExecutor(max_workers=8) as executor:
            list(executor.map(player.discover, ingredient_ids))

        reloaded = PlayerService(
            self.database,
            str(self.player_path),
        )
        self.assertEqual(
            {entry.ingredient_id for entry in reloaded.get_pedia()},
            set(ingredient_ids),
        )

    def test_existing_player_is_not_reset_and_pedia_is_independent(self):
        player = PlayerService(
            self.database,
            str(self.player_path),
        )
        ids = [ingredient.id for ingredient in player.pool.get_all()]
        player.discover(ids[0])
        player.remove_from_pool(ids[0])
        self.assertTrue(player.pedia.is_discovered(ids[0]))

        reloaded = PlayerService(
            self.database,
            str(self.player_path),
        )
        self.assertEqual(
            [ingredient.id for ingredient in reloaded.pool.get_all()],
            ids[1:],
        )
        self.assertTrue(reloaded.pedia.is_discovered(ids[0]))

    def test_duplicate_addition_is_rejected(self):
        player = PlayerService(
            self.database,
            str(self.player_path),
        )
        first = player.pool.get_all()[0]
        player.discover(first.id)
        with self.assertRaisesRegex(ValueError, "already in Player Pool"):
            player.add_to_pool(first.id)

    def test_undiscovered_and_unknown_ingredients_are_rejected(self):
        player = PlayerService(
            self.database,
            str(self.player_path),
        )
        undiscovered = next(
            ingredient
            for ingredient in self.database.get_all()
            if not player.pedia.is_discovered(ingredient.id)
        )
        with self.assertRaisesRegex(ValueError, "not discovered"):
            player.add_to_pool(undiscovered.id)
        with self.assertRaisesRegex(ValueError, "Unknown ingredient"):
            player.add_to_pool("ingredient_unknown")

    def test_capacity_is_ten_and_removed_slots_can_be_reused(self):
        player = PlayerService(
            self.database,
            str(self.player_path),
        )
        for ingredient in self.database.get_all():
            if player.pool.contains(ingredient.id):
                continue
            player.discover(ingredient.id)
            player.add_to_pool(ingredient.id)
            if len(player.pool.get_all()) == player.pool.MAX_CAPACITY:
                break

        self.assertEqual(len(player.pool.get_all()), 10)
        additional = next(
            ingredient
            for ingredient in self.database.get_all()
            if not player.pool.contains(ingredient.id)
        )
        player.discover(additional.id)
        with self.assertRaisesRegex(ValueError, "maximum capacity"):
            player.add_to_pool(additional.id)

        removed = player.pool.get_all()[0]
        player.discover(removed.id)
        player.remove_from_pool(removed.id)
        self.assertTrue(player.pedia.is_discovered(removed.id))
        player.add_to_pool(additional.id)

        self.assertEqual(len(player.pool.get_all()), 10)
        reloaded = PlayerService(
            self.database,
            str(self.player_path),
        )
        self.assertTrue(reloaded.pedia.is_discovered(removed.id))
        self.assertTrue(reloaded.pool.contains(additional.id))

    def test_legacy_pool_is_migrated_to_ten_without_clearing_pedia(self):
        ingredient_ids = [
            f"ingredient_{index}"
            for index in range(12)
        ]
        self.player_path.write_text(
            json.dumps(
                {
                    "player_id": "single_player",
                    "pool": ingredient_ids,
                    "pedia": [
                        {
                            "ingredient_id": ingredient_id,
                            "discovered_at": "2026-01-01T00:00:00+00:00",
                        }
                        for ingredient_id in ingredient_ids
                    ],
                }
            ),
            encoding="utf-8",
        )

        player = PlayerService(
            self.database,
            str(self.player_path),
        )

        self.assertEqual(
            [item.id for item in player.pool.get_all()],
            ingredient_ids[:10],
        )
        self.assertEqual(len(player.pedia.get_all_discovered()), 12)
        saved = json.loads(self.player_path.read_text(encoding="utf-8"))
        self.assertEqual(saved["pool"], ingredient_ids[:10])
        self.assertEqual(len(saved["pedia"]), 12)

    def test_existing_empty_pool_is_not_reinitialized(self):
        player = PlayerService(
            self.database,
            str(self.player_path),
        )
        for ingredient in player.pool.get_all().copy():
            player.remove_from_pool(ingredient.id)

        reloaded = PlayerService(
            self.database,
            str(self.player_path),
        )
        self.assertEqual(reloaded.pool.get_all(), [])

    def test_reset_pedia_preserves_pool_and_persists(self):
        player = PlayerService(self.database, str(self.player_path))
        pool_ids = [ingredient.id for ingredient in player.pool.get_all()]
        player.discover(pool_ids[0])
        player.reset_pedia()

        self.assertEqual(player.pedia.get_all_discovered(), [])
        self.assertEqual(
            [ingredient.id for ingredient in player.pool.get_all()],
            pool_ids,
        )

        reloaded = PlayerService(self.database, str(self.player_path))
        self.assertEqual(reloaded.pedia.get_all_discovered(), [])
        self.assertEqual(
            [ingredient.id for ingredient in reloaded.pool.get_all()],
            pool_ids,
        )


if __name__ == "__main__":
    unittest.main()
