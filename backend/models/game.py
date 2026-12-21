from dataclasses import dataclass, field
from enum import Enum

from models.customer import CustomerRequest
from models.ingredient_offer import IngredientOffer
from models.dish import Dish
from models.evaluation_output import EvaluationOutput


class GamePhase(Enum):
    DRAFT = "draft"
    EXCHANGE = "exchange"
    COOKING = "cooking"
    EVALUATION = "evaluation"
    FINISHED = "finished"

@dataclass
class GameSession:
    id: str
    customer_request: CustomerRequest
    owner_id: str = "single_player"

    phase: GamePhase = GamePhase.DRAFT

    selected_ingredients: list[IngredientOffer] = field(
        default_factory=list
    )

    current_offer: IngredientOffer | None = None

    seen_ingredients: list[str] = field(
        default_factory=list
    )

    draft_remaining: int = 10

    exchange_offers: list[IngredientOffer] = field(
        default_factory=list
    )

    exchange_used: bool = False
    dish: Dish | None = None

    evaluation: EvaluationOutput | None = None