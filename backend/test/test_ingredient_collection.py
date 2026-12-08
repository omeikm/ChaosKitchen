
from models.ingredient import Ingredient
from services.ingredient_collection import IngredientCollection


def make_ingredients(count: int, prefix: str = "test"):
    return [
        Ingredient(
            id=f"{prefix}_{i}",
            name=f"Ingredient {prefix} {i}",
            description=f"Test ingredient {i}",
            tags=["origin_vegetable"],
            is_fantasy=False,
        )
        for i in range(count)
    ]


def test_initialize():
    collection = IngredientCollection()
    ingredients = make_ingredients(5)

    collection.initialize(ingredients)

    assert len(collection.ingredients) == 5
    assert collection.ingredients == ingredients

    print("Initialize test passed!")


def test_random_draw():
    collection = IngredientCollection()
    collection.initialize(make_ingredients(5))

    before = len(collection.ingredients)

    ingredient = collection.get_random()

    assert ingredient in collection.ingredients
    assert len(collection.ingredients) == before

    print("Random draw test passed!")


def test_update():
    collection = IngredientCollection()
    collection.initialize(make_ingredients(5))

    new_ingredients = make_ingredients(3, "new")
    remove_ids = ["test_0", "test_1"]

    collection.update(new_ingredients, remove_ids)

    assert len(collection.ingredients) == 6
    assert "test_0" not in {
        i.id for i in collection.ingredients
    }
    assert all(
        i.id in {item.id for item in collection.ingredients}
        for i in new_ingredients
    )

    print("Update test passed!")


def test_capacity_limit():
    collection = IngredientCollection()
    collection.initialize(make_ingredients(5))

    before = collection.ingredients.copy()

    try:
        collection.update(
            add_ingredients=make_ingredients(16, "overflow"),
            remove_ids=[],
        )
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError")

    assert collection.ingredients == before

    print("Capacity limit test passed!")


if __name__ == "__main__":
    test_initialize()
    test_random_draw()
    test_update()
    test_capacity_limit()

    print("\nAll tests passed!")
