import base64
import logging
import os
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv
from openai import AsyncOpenAI, OpenAIError

from models.dish import Dish
from models.ingredient import Ingredient


BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent
IMAGE_DIRECTORY = (
    PROJECT_ROOT
    / "frontend"
    / "public"
    / "assets"
    / "dishes"
)
IMAGE_URL_PREFIX = "/assets/dishes"
MODEL = "gpt-image-2.6-flare"
IMAGE_SIZE = "1024x1024"
IMAGE_QUALITY = "medium"
IMAGE_FORMAT = "png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

load_dotenv(BACKEND_DIR / ".env")

logger = logging.getLogger(__name__)


class DishImageGenerator:
    def __init__(
        self,
        client: AsyncOpenAI | None = None,
        image_directory: Path = IMAGE_DIRECTORY,
    ):
        self.client = client
        self.image_directory = image_directory

    async def generate(
        self,
        dish: Dish,
        ingredients: list[Ingredient],
    ) -> str | None:
        api_key = os.getenv("OPENAI_API_KEY")
        client = self.client
        temporary_path = None
        try:
            if client is None:
                if not api_key:
                    logger.warning(
                        "OPENAI_API_KEY is not configured; "
                        "skipping dish image generation."
                    )
                    return None

                client = AsyncOpenAI(
                    api_key=api_key,
                    timeout=120.0,
                    max_retries=1,
                )
                self.client = client

            response = await client.images.generate(
                model=MODEL,
                prompt=self._build_prompt(dish, ingredients),
                size=IMAGE_SIZE,
                quality=IMAGE_QUALITY,
                output_format=IMAGE_FORMAT,
                n=1,
            )

            response_data = getattr(response, "data", None)
            image = response_data[0] if response_data else None
            image_data = getattr(image, "b64_json", None)
            if not image_data:
                raise ValueError("Image API returned no image data.")

            image_bytes = base64.b64decode(image_data, validate=True)
            if not image_bytes.startswith(PNG_SIGNATURE):
                raise ValueError("Image API returned invalid PNG data.")

            filename = f"dish_{uuid4().hex}.{IMAGE_FORMAT}"
            output_path = self.image_directory / filename
            temporary_path = output_path.with_suffix(".tmp")

            self.image_directory.mkdir(parents=True, exist_ok=True)
            temporary_path.write_bytes(image_bytes)
            temporary_path.replace(output_path)

            return f"{IMAGE_URL_PREFIX}/{filename}"
        except (
            OpenAIError,
            OSError,
            TypeError,
            ValueError,
        ):
            logger.exception(
                "Dish image generation failed; continuing without an image."
            )
            return None
        finally:
            if temporary_path is not None and temporary_path.exists():
                try:
                    temporary_path.unlink()
                except OSError:
                    logger.warning(
                        "Could not remove temporary dish image file."
                    )

    @staticmethod
    def _build_prompt(
        dish: Dish,
        ingredients: list[Ingredient],
    ) -> str:
        ingredient_details = "\n".join(
            f"- {ingredient.name}: {ingredient.description}"
            for ingredient in ingredients
        )

        return f"""
Create one premium fantasy RPG food concept-art illustration of the completed dish.

DISH NAME:
{dish.name}

DISH DESCRIPTION:
{dish.description}

SELECTED INGREDIENTS:
{ingredient_details}

ART DIRECTION:
- Dark fantasy alchemy kitchen atmosphere.
- Detailed, appetizing, cinematic food illustration.
- The finished dish is the clear main subject, plated and centered.
- Purple magical ambience with warm amber lighting.
- Rich textures and realistic food details.
- Square 1:1 composition.

Do not include text, letters, labels, numbers, watermarks, borders, or UI.
Represent the named dish and selected ingredients faithfully. Do not add unrelated
main ingredients or let magical effects obscure the food.
""".strip()
