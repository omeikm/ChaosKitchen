
from models.customer import CustomerRequest
from models.dish import Dish
from models.evaluation_output import (
    EvaluationOutput,
    EVALUATION_SCHEMA,
)
from models.ingredient import Ingredient
from services.groq_client import generate_completion


class DishEvaluator:

    async def evaluate(
        self,
        customer_request: CustomerRequest,
        dish: Dish,
        ingredients: list[Ingredient],
    ) -> EvaluationOutput:

        if not ingredients:
            raise ValueError("Ingredients cannot be empty")

        messages = [
            {
                "role": "system",
                "content": self._build_system_prompt(),
            },
            {
                "role": "user",
                "content": self._build_user_prompt(
                    customer_request,
                    dish,
                    ingredients,
                ),
            },
        ]

        response = await generate_completion(
            messages=messages,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "dish_evaluation",
                    "strict": True,
                    "schema": EVALUATION_SCHEMA,
                },
            },
        )

        return EvaluationOutput.model_validate_json(response)

    def _build_system_prompt(self) -> str:
        return """
你是混沌廚房的顧客評審。

你的工作是判斷生成的料理是否符合顧客原始委託。

評價規則：

1. 對照顧客使用自然語言提出的委託。
2. 綜合考量料理名稱、描述、烹飪步驟與材料。
3. 評估料理對風味、效果與其他需求的符合程度。
4. 考量是否遵守所需的主要材料數量。
5. 不要求逐字相符，應依語意理解委託。
6. 發揮創意，擁抱這款遊戲的混沌特色。
7. 依整體滿意度給出 0 到 100 分。
8. 是否滿意的判定應與分數互相獨立判斷。
9. 清楚說明你的判斷理由。
10. 以顧客的角色語氣撰寫回饋。
11. 不可臆造委託中未提供的材料。
12. reason 與 feedback 必須使用自然、流暢的台灣繁體中文。
13. 不使用簡體中文，不要不必要地混入英文。

僅回傳必要的結構化輸出。
"""

    def _build_user_prompt(
        self,
        customer_request: CustomerRequest,
        dish: Dish,
        ingredients: list[Ingredient],
    ) -> str:

        ingredient_data = [
            {
                "name": ingredient.name,
                "description": ingredient.description,
                "tags": ingredient.tags,
            }
            for ingredient in ingredients
        ]

        dish_data = {
            "name": dish.name,
            "description": dish.description,
            "cooking_steps": dish.cooking_steps,
        }

        return f"""
顧客委託：
{customer_request.description}

所需主要材料數量：
{customer_request.required_ingredient_count}

選擇的材料：
{ingredient_data}

生成的料理：
{dish_data}

請依顧客委託評價這道料理。
所有評價文字必須使用台灣繁體中文。
"""
