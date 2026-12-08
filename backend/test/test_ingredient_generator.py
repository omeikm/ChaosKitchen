
import asyncio

from services.ingredient_generator import IngredientGenerator


async def main():
    generator = IngredientGenerator()

    first_batch = await generator.generate(count=5)

    print("First Batch")
    for ingredient in first_batch:
        print("-" * 50)
        print(f"ID: {ingredient.id}")
        print(f"Name: {ingredient.name}")
        print(f"Description: {ingredient.description}")
        print(f"Tags: {ingredient.tags}")
        print(f"Fantasy: {ingredient.is_fantasy}")

    second_batch = await generator.generate(
        count=5,
        existing_ingredients=first_batch,
    )

    print("Second Batch")
    for ingredient in second_batch:
        print("-" * 50)
        print(f"ID: {ingredient.id}")
        print(f"Name: {ingredient.name}")
        print(f"Description: {ingredient.description}")
        print(f"Tags: {ingredient.tags}")
        print(f"Fantasy: {ingredient.is_fantasy}")


if __name__ == "__main__":
    asyncio.run(main())
