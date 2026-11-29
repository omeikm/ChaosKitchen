from dataclasses import dataclass

@dataclass
class CustomerRequest:
    description: str
    required_ingredient_count: int
