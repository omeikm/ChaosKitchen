import json
import tempfile
import unittest
from pathlib import Path

from services.ingredient_database import IngredientDatabase


VALID_RECORD = {
    "id": "ingredient_test",
    "name": "測試材料",
    "description": "測試用奇幻材料。",
    "tags": ["origin_fantasy", "effect_healing"],
    "is_rare": True,
    "image_path": "/assets/ingredients/ingredient_test.png",
}


class TestIngredientDatabase(unittest.TestCase):
    def write_json(self, data):
        directory = tempfile.TemporaryDirectory()
        path = Path(directory.name) / "ingredients.json"
        path.write_text(
            json.dumps(data, ensure_ascii=False),
            encoding="utf-8",
        )
        self.addCleanup(directory.cleanup)
        return str(path)

    def test_load_valid_json(self):
        database = IngredientDatabase(self.write_json([VALID_RECORD]))
        self.assertEqual(len(database.get_all()), 1)
        self.assertEqual(database.get_by_id("ingredient_test").name, "測試材料")
        self.assertEqual(
            database.get_by_id("ingredient_test").image_path,
            "/assets/ingredients/ingredient_test.png",
        )

    def test_missing_file(self):
        with self.assertRaises(RuntimeError):
            IngredientDatabase("missing_ingredients.json")

    def test_malformed_json(self):
        directory = tempfile.TemporaryDirectory()
        path = Path(directory.name) / "ingredients.json"
        path.write_text("{bad", encoding="utf-8")
        self.addCleanup(directory.cleanup)
        with self.assertRaises(RuntimeError):
            IngredientDatabase(str(path))

    def test_duplicate_ids_rejected(self):
        with self.assertRaises(RuntimeError):
            IngredientDatabase(
                self.write_json([VALID_RECORD, VALID_RECORD])
            )

    def test_invalid_record_rejected(self):
        invalid = dict(VALID_RECORD)
        invalid["tags"] = ["unknown_tag"]
        with self.assertRaises(RuntimeError):
            IngredientDatabase(self.write_json([invalid]))

    def test_exclusions_and_insufficient_selection(self):
        database = IngredientDatabase(
            self.write_json([
                VALID_RECORD,
                dict(VALID_RECORD, id="ingredient_test_2", name="第二項"),
            ])
        )
        selected = database.get_random(1, {"ingredient_test"})
        self.assertEqual(selected[0].id, "ingredient_test_2")
        with self.assertRaises(RuntimeError):
            database.get_random(2, {"ingredient_test"})


if __name__ == "__main__":
    unittest.main()
