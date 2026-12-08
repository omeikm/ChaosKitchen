
from pydantic import BaseModel, ConfigDict, Field, field_validator


class EvaluationOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    satisfied: bool
    score: int = Field(ge=0, le=100)
    reason: str
    feedback: str

    @field_validator("reason", "feedback")
    @classmethod
    def validate_non_empty(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Text fields cannot be empty")

        return value


EVALUATION_SCHEMA = {
    "type": "object",
    "properties": {
        "satisfied": {
            "type": "boolean",
        },
        "score": {
            "type": "integer",
            "minimum": 0,
            "maximum": 100,
        },
        "reason": {
            "type": "string",
        },
        "feedback": {
            "type": "string",
        },
    },
    "required": [
        "satisfied",
        "score",
        "reason",
        "feedback",
    ],
    "additionalProperties": False,
}
