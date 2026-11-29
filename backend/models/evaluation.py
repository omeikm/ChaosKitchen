from dataclasses import dataclass

@dataclass
class DishEvaluation:
    is_satisfied: bool
    dish_name: str
    description: str
    score: float
    reasoning: str
