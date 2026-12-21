import json
import logging
from datetime import datetime
from pathlib import Path
from threading import RLock
from uuid import uuid4

from models.ingredient import Ingredient
from models.player import PediaEntry, PlayerProfile
from services.ingredient_database import IngredientDatabase
from services.ingredient_pool import IngredientPool
from services.pedia_service import PediaService


logger = logging.getLogger(__name__)


class PlayerService:
    def __init__(
        self,
        database: IngredientDatabase,
        file_path: str,
        player_id: str = "single_player",
    ):
        self.database = database
        self.file_path = Path(file_path)
        self.player_id = player_id
        self._lock = RLock()
        profile_existed = self.file_path.exists()
        self.profile = self._load_profile()
        if self.profile.player_id != self.player_id:
            raise RuntimeError("Player profile ID does not match its owner")

        self.pool = IngredientPool(database)
        self.pedia = PediaService(database)

        saved_pool_exceeded_capacity = (
            len(self.profile.pool) > self.pool.MAX_CAPACITY
        )
        self.pool.initialize_from_ids(self.profile.pool)
        self.pedia.initialize_from_entries(self.profile.pedia)

        pool_was_missing = not profile_existed
        if pool_was_missing:
            self.pool.initialize()
            self.profile.pool = [
                ingredient.id
                for ingredient in self.pool.get_all()
            ]

            self._save_profile()
        elif saved_pool_exceeded_capacity:
            logger.warning(
                "Saved Pool exceeded capacity; retaining the first %s "
                "valid ingredients.",
                self.pool.MAX_CAPACITY,
            )
            self._save_profile()

    def _load_profile(self) -> PlayerProfile:
        if not self.file_path.exists():
            return PlayerProfile(player_id=self.player_id)

        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as exc:
            raise RuntimeError(
                f"Invalid JSON in player profile {self.file_path}: {exc}"
            ) from exc

        if not isinstance(data, dict):
            raise RuntimeError("Invalid player profile: expected a JSON object")

        pool = data.get("pool", [])
        pedia_data = data.get("pedia", [])
        if not isinstance(pool, list) or not all(
            isinstance(item, str) for item in pool
        ):
            raise RuntimeError("Invalid player pool in player profile")

        pedia_entries: list[PediaEntry] = []
        if not isinstance(pedia_data, list):
            raise RuntimeError("Invalid Pedia in player profile")
        for item in pedia_data:
            if not isinstance(item, dict):
                raise RuntimeError("Invalid Pedia entry")
            ingredient_id = item.get("ingredient_id")
            discovered_at = item.get("discovered_at")
            if not isinstance(ingredient_id, str):
                raise RuntimeError("Invalid Pedia ingredient_id")
            if not isinstance(discovered_at, str):
                raise RuntimeError("Invalid Pedia discovered_at")
            try:
                timestamp = datetime.fromisoformat(
                    discovered_at.replace("Z", "+00:00")
                )
            except ValueError as exc:
                raise RuntimeError(
                    "Invalid Pedia discovered_at timestamp"
                ) from exc
            pedia_entries.append(
                PediaEntry(
                    ingredient_id=ingredient_id,
                    discovered_at=timestamp,
                )
            )

        return PlayerProfile(
            player_id=data.get("player_id", self.player_id),
            pool=list(pool),
            pedia=pedia_entries,
        )

    def _save_profile(self) -> None:
        with self._lock:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            self.profile.pool = [
                ingredient.id
                for ingredient in self.pool.get_all()
            ]
            self.profile.pedia = self.pedia.get_all_discovered()

            data = {
                "player_id": self.profile.player_id,
                "pool": self.profile.pool,
                "pedia": [
                    {
                        "ingredient_id": entry.ingredient_id,
                        "discovered_at": entry.discovered_at.isoformat(),
                    }
                    for entry in self.profile.pedia
                ],
            }
            temporary = self.file_path.with_name(
                f"{self.file_path.name}.{uuid4().hex}.tmp"
            )
            try:
                with temporary.open("w", encoding="utf-8") as file:
                    json.dump(data, file, ensure_ascii=False, indent=2)
                temporary.replace(self.file_path)
            finally:
                if temporary.exists():
                    temporary.unlink()

    def get_pool(self) -> list[Ingredient]:
        with self._lock:
            return self.pool.get_all()

    def get_pedia(self) -> list[PediaEntry]:
        with self._lock:
            return self.pedia.get_all_discovered()

    def get_pedia_entry(self, ingredient_id: str) -> PediaEntry | None:
        with self._lock:
            return self.pedia.entries.get(ingredient_id)

    def is_in_pool(self, ingredient_id: str) -> bool:
        with self._lock:
            return self.pool.contains(ingredient_id)

    def add_to_pool(self, ingredient_id: str) -> None:
        ingredient = self.database.get_by_id(ingredient_id)
        if ingredient is None:
            raise ValueError("Unknown ingredient")
        with self._lock:
            if not self.pedia.is_discovered(ingredient_id):
                raise ValueError("Ingredient is not discovered")
            self.pool.add(ingredient)
            self._save_profile()

    def remove_from_pool(self, ingredient_id: str) -> None:
        with self._lock:
            self.pool.remove(ingredient_id)
            self._save_profile()

    def discover(self, ingredient_id: str) -> None:
        with self._lock:
            self.pedia.discover(ingredient_id)
            self._save_profile()

    def reset_pedia(self) -> None:
        with self._lock:
            self.pedia.reset()
            self._save_profile()
