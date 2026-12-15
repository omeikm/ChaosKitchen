
import json

from models.customer import CustomerRequest
from models.dish import Dish
from models.dish_output import DishOutput, DISH_SCHEMA
from models.ingredient import Ingredient
from services.groq_client import generate_completion


class DishGenerator:

    async def generate(
        self,
        customer_request: CustomerRequest,
        ingredients: list[Ingredient],
    ) -> Dish:

        if not ingredients:
            raise ValueError("At least one ingredient is required")

        ingredient_data = [
            {
                "name": ingredient.name,
                "description": ingredient.description,
                "tags": ingredient.tags,
                "is_fantasy": ingredient.is_fantasy,
            }
            for ingredient in ingredients
        ]

        messages = [
            {
                "role": "system",
                "content": self._build_system_prompt(),
            },
            {
                "role": "user",
                "content": self._build_user_prompt(
                    customer_request,
                    ingredient_data,
                ),
            },
        ]

        response = await generate_completion(
            messages=messages,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "dish_output",
                    "strict": True,
                    "schema": DISH_SCHEMA,
                },
            },
        )

        output = DishOutput.model_validate_json(response)

        return Dish(
            name=output.name,
            description=output.description,
            cooking_steps=output.cooking_steps,
        )

    def _build_system_prompt(self) -> str:
        return """
你是混沌廚房的創意主廚。

你的任務是使用玩家提供的材料創作一道料理。

規則：
1. 必須使用每一項提供的材料。
2. 不可替換或忽略任何提供的材料。
3. 可以使用一般烹飪方式與基本調味。
4. 發揮創意，料理可以奇異，有時也可以荒誕。
5. 尊重每項材料的性質與效果。
6. 可以使用奇幻食材與效果。
7. 即使概念怪異，料理整體也應是連貫的作品。
8. 在奇幻世界觀內提供清楚且實際可行的烹飪步驟。
9. 不需要判斷顧客是否喜歡，這不在你的職責中。
10. 不可臆造額外的主要食材，只使用提供的材料作為主成分。
11. 水、鹽、油、奶油等基本調味與烹飪材料可以使用。
12. 料理名稱、描述與烹飪步驟都必須使用自然的台灣繁體中文。
13. 不使用簡體中文，不要不必要地混入英文。
14. 名稱應具有奇幻料理特色，不要逐字翻譯英文名稱。

請回傳料理名稱、描述，以及 2 至 6 個烹飪步驟。
"""

    def _build_user_prompt(
        self,
        customer_request: CustomerRequest,
        ingredients: list[dict],
    ) -> str:
        return f"""
顧客委託：
{customer_request.description}

所需主要材料數量：
{customer_request.required_ingredient_count}

玩家選擇的材料：
{json.dumps(ingredients, ensure_ascii=False, indent=2)}

請使用全部選擇的材料創作一道料理。

所有產出都使用自然的台灣繁體中文。
僅回傳必要的結構化輸出。
"""
