import asyncio
from collections import Counter

from services.ingredient_generator import IngredientGenerator


async def main():
    generator = IngredientGenerator()

    ingredients = await generator.generate(count=30)

    print(f"Generated: {len(ingredients)}")

    names = [i.name.casefold().strip() for i in ingredients]
    print(f"Unique names: {len(set(names))}")

    tag_counts = Counter(
        tag
        for ingredient in ingredients
        for tag in ingredient.tags
    )

    print("\n=== Tag Distribution ===")
    for tag, count in tag_counts.most_common():
        print(f"{tag}: {count}")

    print("\n=== Ingredients ===")
    for ingredient in ingredients:
        print(
            f"{ingredient.name} | "
            f"{ingredient.tags} | "
            f"Fantasy={ingredient.is_fantasy}"
        )


if __name__ == "__main__":
    asyncio.run(main())