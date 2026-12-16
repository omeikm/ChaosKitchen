
import json
from uuid import uuid4

from data.tags import TAGS
from models.ingredient import Ingredient
from models.ingredient_output import (
    IngredientBatchOutput,
    INGREDIENT_SCHEMA,
)
from services.groq_client import generate_completion


class IngredientGenerator:

    def __init__(self):
        self.tag_reference = [
            {
                "id": tag.id,
                "name": tag.name,
                "category": tag.category,
                "description": tag.description,
            }
            for tag in TAGS
        ]

    async def generate(
        self,
        count: int,
        existing_ingredients: list[Ingredient] | None = None,
    ) -> list[Ingredient]:

        if count <= 0:
            raise ValueError("Count must be greater than zero")

        existing_ingredients = existing_ingredients or []

        existing_names = {
            ingredient.name.strip().casefold()
            for ingredient in existing_ingredients
        }

        messages = [
            {
                "role": "system",
                "content": self._build_system_prompt(),
            },
            {
                "role": "user",
                "content": self._build_user_prompt(
                    count,
                    existing_names,
                ),
            },
        ]

        response = await generate_completion(
            messages=messages,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "ingredient_batch",
                    "strict": True,
                    "schema": INGREDIENT_SCHEMA,
                },
            },
        )

        batch = IngredientBatchOutput.model_validate_json(
            response
        )

        if len(batch.ingredients) != count:
            raise ValueError(
                f"Expected {count} ingredients, "
                f"got {len(batch.ingredients)}"
            )

        results = []
        generated_names = set(existing_names)

        for item in batch.ingredients:
            normalized_name = item.name.casefold()

            if normalized_name in generated_names:
                raise ValueError(
                    f"Duplicate ingredient name: {item.name}"
                )

            generated_names.add(normalized_name)

            ingredient = Ingredient(
                id=f"ingredient_{uuid4().hex}",
                name=item.name,
                description=item.description,
                tags=item.tags,
                is_fantasy="origin_fantasy" in item.tags,
            )

            results.append(ingredient)

        return results

    def _build_system_prompt(self) -> str:
        return f"""
你是混沌廚房這款混沌料理遊戲的材料設計師。

你的任務是創作有趣、奇異，有時甚至荒誕的材料。

規則：

1. 每項材料在遊戲奇幻世界中都必須可以食用。
2. 材料可以是真實、虛構或奇幻的。
3. 發揮創意，不要侷限於日常食物。
4. 每項材料必須使用 1 至 2 個標籤。
5. 僅能使用下方提供的固定標籤 ID。
6. 材料名稱與描述都必須獨特。
7. 不可重複已存在的材料。
8. 所有 name 與 description 必須使用自然的台灣繁體中文。
9. 材料名稱應具有奇幻世界原生的創作感，不可逐字翻譯英文名稱。
10. 不使用簡體中文，不要不必要地混入英文。

可用標籤：

{json.dumps(self.tag_reference, ensure_ascii=False, indent=2)}
"""

    def _build_user_prompt(
        self,
        count: int,
        existing_names: set[str],
        theme: str | None = None,
    ) -> str:
        return f"""
請生成恰好 {count} 項新材料。

本批次創作方向：
{theme or "自由發揮，保持多樣性"}

避免生成以下既有名稱：
{json.dumps(sorted(existing_names), ensure_ascii=False)}

請讓材料在來源、外觀、風味、口感與效果上彼此多元。
名稱與描述都使用自然的台灣繁體中文。
僅回傳必要的結構化輸出。
"""