
from pydantic import BaseModel, ConfigDict, Field

from models.game import GamePhase


# ==========================================
# Shared Schemas
# ==========================================

class IngredientResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    description: str
    tags: list[str]
    is_fantasy: bool


class IngredientOfferResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    ingredient: IngredientResponse
    source: str


class DishResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    description: str
    cooking_steps: list[str]


class EvaluationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    satisfied: bool
    score: int
    reason: str
    feedback: str


# ==========================================
# Request Schemas
# ==========================================

class CreateGameRequest(BaseModel):
    customer_description: str = Field(min_length=1)
    required_ingredient_count: int = Field(ge=1, le=5)


class ExchangeRequest(BaseModel):
    offer_index: int = Field(ge=0, le=4)
    selected_index: int = Field(ge=0)


# ==========================================
# Response Schemas
# ==========================================

class GameResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    customer_request: str
    required_ingredient_count: int
    phase: GamePhase

    selected_ingredients: list[IngredientOfferResponse]

    current_offer: IngredientOfferResponse | None
    draft_remaining: int

    exchange_offers: list[IngredientOfferResponse]
    exchange_used: bool

    dish: DishResponse | None
    evaluation: EvaluationResponse | None


def to_game_response(session) -> GameResponse:
    return GameResponse(
        id=session.id,
        customer_request=session.customer_request.description,
        required_ingredient_count=(
            session.customer_request.required_ingredient_count
        ),
        phase=session.phase,
        selected_ingredients=session.selected_ingredients,
        current_offer=session.current_offer,
        draft_remaining=session.draft_remaining,
        exchange_offers=session.exchange_offers,
        exchange_used=session.exchange_used,
        dish=session.dish,
        evaluation=session.evaluation,
    )
