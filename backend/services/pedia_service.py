from datetime import datetime, timezone

from models.player import PediaEntry
from services.ingredient_database import IngredientDatabase


class PediaService:
    def __init__(self, database: IngredientDatabase):
        self.database = database
        self.entries: dict[str, PediaEntry] = {}

    def initialize_from_entries(self, entries: list[PediaEntry]) -> None:
        self.entries = {
            entry.ingredient_id: entry
            for entry in entries
            if self.database.get_by_id(entry.ingredient_id) is not None
        }

    def discover(self, ingredient_id: str) -> PediaEntry:
        existing = self.entries.get(ingredient_id)
        if existing is not None:
            return existing
        if self.database.get_by_id(ingredient_id) is None:
            raise ValueError("Unknown ingredient")

        entry = PediaEntry(
            ingredient_id=ingredient_id,
            discovered_at=datetime.now(timezone.utc),
        )
        self.entries[ingredient_id] = entry
        return entry

    def is_discovered(self, ingredient_id: str) -> bool:
        return ingredient_id in self.entries

    def reset(self) -> None:
        self.entries.clear()

    def get_all_discovered(self) -> list[PediaEntry]:
        return sorted(
            self.entries.values(),
            key=lambda entry: entry.discovered_at,
        )
