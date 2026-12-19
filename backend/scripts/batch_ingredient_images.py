
import argparse
import base64
import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, APIError, APITimeoutError, RateLimitError


# ============================================================
# Paths
# ============================================================

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent

DATA_PATH = BACKEND_DIR / "data" / "ingredients.json"

IMAGE_DIR = (
    PROJECT_ROOT
    / "frontend"
    / "public"
    / "assets"
    / "ingredients"
)

IMAGE_URL_PREFIX = "/assets/ingredients"


# ============================================================
# Settings
# ============================================================

MODEL = "gpt-image-2.6-flare"
IMAGE_SIZE = "1024x1024"
IMAGE_QUALITY = "medium"
IMAGE_FORMAT = "png"

MAX_RETRIES = 3
RETRY_DELAY = 10
REQUEST_DELAY = 2


# ============================================================
# Environment
# ============================================================

load_dotenv(BACKEND_DIR / ".env")

API_KEY = os.getenv("OPENAI_API_KEY")


# ============================================================
# Prompt
# ============================================================

PROMPT_TEMPLATE = """
Create a high-quality fantasy ingredient illustration for a
dark fantasy cooking game.

INGREDIENT:
{name}

DESCRIPTION:
{description}

ART STYLE:
- Dark fantasy alchemy kitchen aesthetic.
- Detailed painterly realism.
- Premium fantasy RPG item illustration.
- Consistent visual identity across a collectible encyclopedia.
- Atmospheric purple magical ambience.
- Warm amber highlights and dramatic cinematic lighting.
- Rich material details and natural textures.

SUBJECT:
The ingredient itself must be the unmistakable main subject.
Faithfully represent its appearance, shape, texture and colors.
The ingredient should occupy approximately 70-80% of the image.

COMPOSITION:
- Square 1:1 composition.
- One ingredient only.
- Centered composition.
- Simple, softly blurred background.
- Minimal supporting props.
- Clear silhouette and recognizable appearance.

RARITY:
{rarity_instruction}

RESTRICTIONS:
- No text, letters, labels, numbers or watermarks.
- No UI or borders.
- No people or characters.
- No unrelated ingredients.
- Do not turn raw ingredients into prepared dishes.
- Do not let magical effects obscure the subject.
- Avoid excessive background decorations.
"""


def build_prompt(ingredient: dict) -> str:
    if ingredient.get("is_rare", False):
        rarity_instruction = """
This is a RARE ingredient.
Give it subtle but distinctive magical details,
unusual material properties, refined highlights,
and a mysterious presence.

Its rarity should be visually noticeable but not overwhelming.
"""
    else:
        rarity_instruction = """
This is a COMMON ingredient.
Keep its appearance natural, grounded and believable.
Avoid excessive magical glow or extraordinary effects.
"""

    return PROMPT_TEMPLATE.format(
        name=ingredient["name"],
        description=ingredient["description"],
        rarity_instruction=rarity_instruction,
    )


# ============================================================
# JSON
# ============================================================

def load_ingredients() -> list[dict]:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Missing file: {DATA_PATH}")

    with DATA_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, dict):
        ingredients = data.get("ingredients")
    else:
        ingredients = data

    if not isinstance(ingredients, list):
        raise ValueError("Invalid ingredients.json structure.")

    return ingredients


def save_ingredients(ingredients: list[dict]) -> None:
    """Atomically replace the original JSON file."""

    temp_path = DATA_PATH.with_suffix(".tmp")

    original_data = json.loads(
        DATA_PATH.read_text(encoding="utf-8")
    )

    if isinstance(original_data, dict):
        original_data["ingredients"] = ingredients
        output = original_data
    else:
        output = ingredients

    temp_path.write_text(
        json.dumps(output, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    temp_path.replace(DATA_PATH)


# ============================================================
# Image generation
# ============================================================

def generate_image(
    client: OpenAI,
    ingredient: dict,
    output_path: Path,
) -> None:

    prompt = build_prompt(ingredient)

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = client.images.generate(
                model=MODEL,
                prompt=prompt,
                size=IMAGE_SIZE,
                quality=IMAGE_QUALITY,
                output_format=IMAGE_FORMAT,
                n=1,
            )

            image_base64 = response.data[0].b64_json

            if not image_base64:
                raise ValueError("Empty image response.")

            image_bytes = base64.b64decode(image_base64)

            output_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            output_path.write_bytes(image_bytes)
            return

        except (RateLimitError, APITimeoutError, APIError) as error:
            if attempt >= MAX_RETRIES:
                raise

            wait = RETRY_DELAY * attempt

            print(f"  API error: {error}")
            print(f"  Retry in {wait}s...")

            time.sleep(wait)


# ============================================================
# Main
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="Generate ingredient images and update JSON."
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Maximum number of images to generate.",
    )

    parser.add_argument(
        "--ids",
        type=str,
        default=None,
        help="Comma-separated ingredient IDs.",
    )

    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Regenerate existing images.",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview without calling the API.",
    )

    args = parser.parse_args()

    if not API_KEY:
        raise RuntimeError(
            "OPENAI_API_KEY not found in backend/.env"
        )

    ingredients = load_ingredients()

    # Filter by IDs
    if args.ids:
        selected_ids = {
            item.strip()
            for item in args.ids.split(",")
            if item.strip()
        }

        ingredients = [
            item for item in ingredients
            if item["id"] in selected_ids
        ]

    # Skip completed images
    if not args.overwrite:
        ingredients = [
            item for item in ingredients
            if not item.get("image_path")
            or not (
                PROJECT_ROOT
                / "frontend"
                / "public"
                / item["image_path"].lstrip("/")
            ).exists()
        ]

    if args.limit is not None:
        ingredients = ingredients[:args.limit]

    print("=" * 60)
    print("Chaos Kitchen - Ingredient Image Generator")
    print("=" * 60)
    print(f"Model: {MODEL}")
    print(f"Selected: {len(ingredients)}")
    print(f"Output: {IMAGE_DIR}")
    print("=" * 60)

    if not ingredients:
        print("Nothing to generate.")
        return

    if args.dry_run:
        for item in ingredients:
            rarity = "Rare" if item.get("is_rare") else "Common"
            print(f"[{rarity}] {item['name']} - {item['id']}")

        print("Dry run completed.")
        return

    client = OpenAI(api_key=API_KEY)

    IMAGE_DIR.mkdir(parents=True, exist_ok=True)

    success = 0
    failed = []

    # Update the original database after every successful image.
    all_ingredients = load_ingredients()

    ingredient_lookup = {
        item["id"]: item for item in all_ingredients
    }

    for index, ingredient in enumerate(ingredients, start=1):
        ingredient_id = ingredient["id"]
        name = ingredient["name"]

        filename = f"{ingredient_id}.{IMAGE_FORMAT}"
        output_path = IMAGE_DIR / filename

        image_path = f"{IMAGE_URL_PREFIX}/{filename}"

        print(
            f"\n[{index}/{len(ingredients)}] "
            f"{name} "
            f"({'Rare' if ingredient.get('is_rare') else 'Common'})"
        )

        try:
            generate_image(
                client=client,
                ingredient=ingredient,
                output_path=output_path,
            )

            # Update the matching ingredient.
            ingredient_lookup[ingredient_id]["image_path"] = image_path

            # Save immediately to preserve progress.
            save_ingredients(all_ingredients)

            success += 1

            print(f"  Image saved: {output_path}")
            print(f"  JSON updated: {image_path}")

        except Exception as error:
            print(f"  FAILED: {error}")

            failed.append({
                "id": ingredient_id,
                "name": name,
                "error": str(error),
            })

        if index < len(ingredients):
            time.sleep(REQUEST_DELAY)

    # Failure report
    if failed:
        report_path = IMAGE_DIR / "generation_errors.json"

        report_path.write_text(
            json.dumps(
                failed,
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

    print("\n" + "=" * 60)
    print("Generation completed")
    print("=" * 60)
    print(f"Success: {success}")
    print(f"Failed: {len(failed)}")
    print(f"Output: {IMAGE_DIR}")


if __name__ == "__main__":
    main()
