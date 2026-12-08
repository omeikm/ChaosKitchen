
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

from models.ingredient import Ingredient
from models.ingredient_offer import IngredientSource
from services.ingredient_collection import IngredientCollection
from services.ingredient_provider import IngredientProvider


def make_ingredient(id: str, name: str) -> Ingredient:
    return Ingredient(
        id=id,
        name=name,
        description=f"Test ingredient: {name}",
        tags=["origin_vegetable"],
        is_fantasy=False,
    )


async def test_collection_source():
    collection = IngredientCollection()
    ingredients = [
        make_ingredient("pool_1", "Pool Ingredient")
    ]
    collection.ingredients = ingredients

    generator = MagicMock()

    provider = IngredientProvider(
        collection=collection,
        generator=generator,
    )

    with patch(
        "services.ingredient_provider.random.random",
        return_value=0.3,
    ):
        offer = await provider.provide()

    assert offer.ingredient == ingredients[0]
    assert offer.source == IngredientSource.COLLECTION

    generator.generate.assert_not_called()

    print("Collection source test passed!")


async def test_ai_source():
    collection = IngredientCollection()
    collection.ingredients = [
        make_ingredient("pool_1", "Pool Ingredient")
    ]

    ai_ingredient = make_ingredient("ai_1", "AI Ingredient")

    generator = MagicMock()
    generator.generate = AsyncMock(
        return_value=[ai_ingredient]
    )

    provider = IngredientProvider(
        collection=collection,
        generator=generator,
    )

    with patch(
        "services.ingredient_provider.random.random",
        return_value=0.8,
    ):
        offer = await provider.provide()

    assert offer.ingredient == ai_ingredient
    assert offer.source == IngredientSource.AI

    generator.generate.assert_awaited_once_with(count=1)

    print("AI source test passed!")


async def test_empty_collection_fallback():
    collection = IngredientCollection()

    ai_ingredient = make_ingredient("ai_1", "AI Ingredient")

    generator = MagicMock()
    generator.generate = AsyncMock(
        return_value=[ai_ingredient]
    )

    provider = IngredientProvider(
        collection=collection,
        generator=generator,
    )

    with patch(
        "services.ingredient_provider.random.random",
        return_value=0.3,
    ):
        offer = await provider.provide()

    assert offer.ingredient == ai_ingredient
    assert offer.source == IngredientSource.AI

    print("Empty collection fallback test passed!")


async def main():
    await test_collection_source()
    await test_ai_source()
    await test_empty_collection_fallback()

    print("\nAll tests passed!")


if __name__ == "__main__":
    asyncio.run(main())
