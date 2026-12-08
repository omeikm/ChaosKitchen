from pydantic import BaseModel, ConfigDict, Field, field_validator

class DishOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    description: str
    cooking_steps: list[str] = Field(min_length=2, max_length=6)

    @field_validator("name", "description")
    @classmethod
    def validate_non_empty(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Field cannot be empty")

        return value

    @field_validator("cooking_steps")
    @classmethod
    def validate_steps(cls, steps: list[str]) -> list[str]:
        cleaned = [step.strip() for step in steps]

        if any(not step for step in cleaned):
            raise ValueError("Cooking steps cannot be empty")

        return cleaned


DISH_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {
            "type": "string",
        },
        "description": {
            "type": "string",
        },
        "cooking_steps": {
            "type": "array",
            "items": {
                "type": "string",
            },
            "minItems": 2,
            "maxItems": 6,
        },
    },
    "required": [
        "name",
        "description",
        "cooking_steps",
    ],
    "additionalProperties": False,
}
