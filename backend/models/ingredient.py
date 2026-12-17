from dataclasses import dataclass

@dataclass
class IngredientTag:
    id: str
    name: str
    category: str
    description: str

@dataclass
class Ingredient:
    id: str
    name: str
    description: str
    tags: list[str]
    is_rare: bool = False
    image_path: str | None = None
