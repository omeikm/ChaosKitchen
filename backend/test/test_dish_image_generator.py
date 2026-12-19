import base64
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from openai import OpenAIError

from models.dish import Dish
from models.ingredient import Ingredient
from services.dish_image_generator import (
    IMAGE_FORMAT,
    IMAGE_QUALITY,
    IMAGE_SIZE,
    MODEL,
    DishImageGenerator,
)


PNG_BYTES = b"\x89PNG\r\n\x1a\nmock-image"


class TestDishImageGenerator(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.dish = Dish(
            name="月光蘑菇燉湯",
            description="以月光蘑菇燉煮的暖心濃湯。",
            cooking_steps=["備料。", "燉煮。"],
        )
        self.ingredients = [
            Ingredient(
                id="ingredient_mooncap",
                name="月光蘑菇",
                description="散發柔和銀光的蘑菇。",
                tags=["origin_fungi"],
            )
        ]

    async def test_generate_saves_png_and_returns_public_path(self):
        client = SimpleNamespace(
            images=SimpleNamespace(
                generate=AsyncMock(
                    return_value=SimpleNamespace(
                        data=[
                            SimpleNamespace(
                                b64_json=base64.b64encode(
                                    PNG_BYTES
                                ).decode("ascii")
                            )
                        ]
                    )
                )
            )
        )

        with tempfile.TemporaryDirectory() as directory:
            generator = DishImageGenerator(
                client=client,
                image_directory=Path(directory),
            )

            image_path = await generator.generate(
                self.dish,
                self.ingredients,
            )

            self.assertTrue(
                image_path.startswith("/assets/dishes/dish_")
            )
            saved_path = Path(directory) / Path(image_path).name
            self.assertEqual(saved_path.read_bytes(), PNG_BYTES)

        request = client.images.generate.await_args.kwargs
        self.assertEqual(request["model"], MODEL)
        self.assertEqual(request["size"], IMAGE_SIZE)
        self.assertEqual(request["quality"], IMAGE_QUALITY)
        self.assertEqual(request["output_format"], IMAGE_FORMAT)
        self.assertEqual(request["n"], 1)
        self.assertIn(self.dish.name, request["prompt"])
        self.assertIn(self.dish.description, request["prompt"])
        self.assertIn(self.ingredients[0].name, request["prompt"])
        self.assertIn(self.ingredients[0].description, request["prompt"])

    async def test_api_failure_returns_no_image(self):
        client = SimpleNamespace(
            images=SimpleNamespace(
                generate=AsyncMock(
                    side_effect=OpenAIError("Image service unavailable")
                )
            )
        )

        with tempfile.TemporaryDirectory() as directory:
            generator = DishImageGenerator(
                client=client,
                image_directory=Path(directory),
            )

            with self.assertLogs(
                "services.dish_image_generator",
                level="ERROR",
            ):
                image_path = await generator.generate(
                    self.dish,
                    self.ingredients,
                )

            self.assertIsNone(image_path)
            self.assertEqual(list(Path(directory).iterdir()), [])

    async def test_missing_api_key_skips_image_generation(self):
        generator = DishImageGenerator()

        with patch(
            "services.dish_image_generator.os.getenv",
            return_value=None,
        ):
            with self.assertLogs(
                "services.dish_image_generator",
                level="WARNING",
            ):
                image_path = await generator.generate(
                    self.dish,
                    self.ingredients,
                )

        self.assertIsNone(image_path)


if __name__ == "__main__":
    unittest.main()
