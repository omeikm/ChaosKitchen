
import argparse
import asyncio
import json
from collections import Counter
from pathlib import Path

from services.ingredient_generator import IngredientGenerator
from models.ingredient import Ingredient


DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "ingredients.json"
)

BATCH_SIZE = 10
RARE_RATE = 0.1

BATCH_SLEEP = 5
RETRY_SLEEP = 15
MAX_RETRIES = 3

BATCH_THEMES = [
    "基礎食材與日常食材，以及它們在奇幻世界中的特殊變體",
    "植物、花草、果實、種子與菌類",
    "動物、器官、分泌物、肉類與海鮮",
    "礦物、結晶、液體與特殊天然材料",
    "超自然現象、抽象概念與難以分類的混沌食材",
]


def load_ingredients() -> list[Ingredient]:
    if not DATA_PATH.exists():
        return []

    with DATA_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)

    return [Ingredient(**item) for item in data]


def save_ingredients(ingredients: list[Ingredient]):
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)

    data = [
        {
            "id": item.id,
            "name": item.name,
            "description": item.description,
            "tags": item.tags,
            "is_rare": item.is_rare,
        }
        for item in ingredients
    ]

    temp_path = DATA_PATH.with_suffix(".tmp")

    with temp_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    temp_path.replace(DATA_PATH)


def calculate_rare_quota(
    batch_count: int,
    previous_count: int,
) -> int:
    """
    根據累積生成數量計算稀有材料名額。

    每 10 個材料分配 1 個稀有名額。
    使用整數除法，避免浮點數與四捨五入誤差。
    """
    previous_quota = (
        previous_count * 1 // 10
    )

    current_quota = (
        (previous_count + batch_count) * 1 // 10
    )

    return current_quota - previous_quota


async def generate_batch(
    generator: IngredientGenerator,
    count: int,
    rare_count: int,
    existing: list[Ingredient],
    theme: str,
) -> list[Ingredient]:

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(f"\nGenerating {count} ingredients...")
            print(f"Theme: {theme}")
            print(f"Rare quota: {rare_count}/{count}")

            batch = await generator.generate(
                count=count,
                existing_ingredients=existing,
                theme=theme,
                rare_count=rare_count,
            )

            actual_rare = sum(
                1 for item in batch if item.is_rare
            )

            print(f"Generated: {len(batch)}")
            print(f"Rare: {actual_rare}/{len(batch)}")

            return batch

        except Exception as e:
            print(
                f"Attempt {attempt}/{MAX_RETRIES} failed: {e}"
            )

            if attempt == MAX_RETRIES:
                raise

            wait_time = RETRY_SLEEP * attempt

            print(f"Waiting {wait_time}s before retry...")
            await asyncio.sleep(wait_time)

    return []


async def generate_ingredients(
    count: int,
    existing: list[Ingredient],
) -> list[Ingredient]:

    generator = IngredientGenerator()
    generated = []

    batches = [
        min(BATCH_SIZE, count - i)
        for i in range(0, count, BATCH_SIZE)
    ]

    previous_count = 0

    for index, batch_count in enumerate(batches):
        theme = BATCH_THEMES[index % len(BATCH_THEMES)]

        rare_count = calculate_rare_quota(
            batch_count=batch_count,
            previous_count=previous_count,
        )

        batch = await generate_batch(
            generator=generator,
            count=batch_count,
            rare_count=rare_count,
            existing=existing + generated,
            theme=theme,
        )

        generated.extend(batch)
        previous_count += batch_count

        print(
            f"\nProgress: {len(generated)}/{count}"
        )

        if index < len(batches) - 1:
            print(f"Sleeping {BATCH_SLEEP}s...")
            await asyncio.sleep(BATCH_SLEEP)

    return generated


def show_ingredients(ingredients: list[Ingredient]):
    total = len(ingredients)

    rare_count = sum(
        1 for item in ingredients if item.is_rare
    )

    print(f"\nTotal ingredients: {total}")

    if total > 0:
        print(
            f"Rare ingredients: {rare_count}/{total} "
            f"({rare_count / total:.1%})"
        )
    else:
        print("Rare ingredients: 0")

    tag_counts = Counter(
        tag
        for ingredient in ingredients
        for tag in ingredient.tags
    )

    print("\n=== Tag Distribution ===")

    for tag, count in tag_counts.most_common():
        print(f"{tag}: {count}")

    print("\n=== Ingredients ===")

    for item in ingredients:
        rarity = "Rare" if item.is_rare else "Common"

        print(
            f"{item.id} | {item.name} | "
            f"{item.tags} | {rarity}"
        )


async def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--count",
        type=int,
        default=50,
    )

    parser.add_argument(
        "--replace",
        action="store_true",
        help="Replace the existing database",
    )

    args = parser.parse_args()

    if args.count <= 0:
        raise ValueError("Count must be greater than zero")

    existing = load_ingredients()

    if args.replace and existing:
        confirm = input(
            "Replace the entire ingredient database? (y/N): "
        )

        if confirm.lower() != "y":
            print("Cancelled.")
            return

        existing = []

    print(f"Existing ingredients: {len(existing)}")
    print(f"Target generation: {args.count}")
    print(f"Target rare rate: {RARE_RATE:.0%}")

    new_ingredients = await generate_ingredients(
        count=args.count,
        existing=existing,
    )

    # 只有全部生成成功才寫入資料庫
    final_ingredients = existing + new_ingredients

    save_ingredients(final_ingredients)

    print("\nDatabase updated successfully.")
    show_ingredients(final_ingredients)


if __name__ == "__main__":
    asyncio.run(main())
