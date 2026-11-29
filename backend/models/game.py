from dataclasses import dataclass, field
from enum import Enum

from models.ingredient import Ingredient
from models.customer import CustomerRequest

class GamePhase(Enum):
    DRAFT = "draft"
    EXCHANGE = "exchange"
    EVALUATION = "evaluation"
    FINISHED = "finished"

@dataclass
class GameSession:
    id: str
    customer_request: CustomerRequest
    phase: GamePhase = GamePhase.DRAFT
    selected_ingredients: list[Ingredient] = field(
        default_factory=list
    )
    seen_ingredients: list[str] = field(
        default_factory=list
    )
    draft_remaining: int = 10
