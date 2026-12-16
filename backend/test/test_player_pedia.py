import json
import tempfile
import unittest
from pathlib import Path

from services.ingredient_database import IngredientDatabase
from services.player_service import PlayerService


class TestPlayerPoolAndPedia(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)

        records = []
        for index in range(6):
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

    def test_initial_pool_and_pedia(self):
        player = PlayerService(
            self.database,
            str(self.player_path),
        )
        self.assertEqual(len(player.pool.get_all()), 5)
        self.assertEqual(len(player.pedia.get_all_discovered()), 5)
        for ingredient in player.pool.get_all():
            self.assertTrue(player.pedia.is_discovered(ingredient.id))

    def test_existing_player_is_not_reset_and_pedia_is_independent(self):
        player = PlayerService(
            self.database,
            str(self.player_path),
        )
        ids = [ingredient.id for ingredient in player.pool.get_all()]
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

    def test_duplicate_and_capacity_rules(self):
        player = PlayerService(
            self.database,
            str(self.player_path),
        )
        first = player.pool.get_all()[0]
        with self.assertRaises(ValueError):
            player.pool.add(first)

        sixth = self.database.get_by_id("ingredient_5")
        with self.assertRaises(ValueError):
            player.add_to_pool("ingredient_5")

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


if __name__ == "__main__":
    unittest.main()
