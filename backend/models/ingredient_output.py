
from pydantic import BaseModel, ConfigDict, field_validator

from data.tags import TAG_MAP, TAGS


class IngredientOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    description: str
    tags: list[str]
    is_rare: bool

    @field_validator("name", "description")
    @classmethod
    def validate_non_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Field cannot be empty")
        return value.strip()

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, value: list[str]) -> list[str]:
        if not 1 <= len(value) <= 2:
            raise ValueError("An ingredient must have 1-2 tags")

        if len(value) != len(set(value)):
            raise ValueError("Duplicate tags are not allowed")

        invalid = set(value) - set(TAG_MAP)
        if invalid:
            raise ValueError(f"Invalid tags: {invalid}")

        return value


class IngredientBatchOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ingredients: list[IngredientOutput]


INGREDIENT_SCHEMA = {
    "type": "object",
    "properties": {
        "ingredients": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string"
                    },
                    "description": {
                        "type": "string"
                    },
                    "tags": {
                        "type": "array",
                        "items": {
                            "type": "string",
                            "enum": [tag.id for tag in TAGS]
                        },
                        "minItems": 1,
                        "maxItems": 2
                    },
                    "is_rare": {
                        "type": "boolean"
                    }
                },
                "required": [
                    "name",
                    "description",
                    "tags",
                    "is_rare"
                ],
                "additionalProperties": False
            }
        }
    },
    "required": ["ingredients"],
    "additionalProperties": False
}

