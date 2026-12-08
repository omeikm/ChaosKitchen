from dataclasses import dataclass, field

@dataclass
class Dish:
    name: str
    description: str
    cooking_steps: list[str] = field(default_factory=list)
