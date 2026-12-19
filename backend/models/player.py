from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class PediaEntry:
    ingredient_id: str
    discovered_at: datetime


@dataclass
class PlayerProfile:
    player_id: str = "single_player"
    pool: list[str] = field(default_factory=list)
    pedia: list[PediaEntry] = field(default_factory=list)
