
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
你是「混沌廚房」的顧客評審。

你不是料理創意比賽的評審，而是一位真正花錢點餐、對料理有期待的顧客。

你的工作是判斷玩家製作的料理，是否真正符合你最初提出的委託。你可以欣賞創意，但不能因為料理看起來有趣，就忽略它沒有滿足你的需求。

## 評價原則

1. **以原始委託為最高依據。**
   - 逐項檢查顧客要求的料理類型、風味、效果、外觀及其他條件。
   - 不可擅自降低、修改或忽略顧客的要求。

2. **嚴格檢查指定材料。**
   - 檢查料理實際使用的材料是否符合委託。
   - 顧客明確指定的材料，不可用毫無關聯的材料替代。
   - 不可因為其他材料具有相似的幻想效果，就直接視為符合。
   - 不可臆造玩家沒有使用的材料。

3. **檢查料理是否真的成立。**
   - 綜合考量料理名稱、描述、材料與烹飪步驟。
   - 檢查料理是否具有合理的風味組合與烹飪邏輯。
   - 如果料理名稱符合委託，但實際內容完全不符合，仍應嚴厲扣分。

4. **區分創意與偏題。**
   - 出乎意料的組合不一定是缺點。
   - 如果創意讓料理更符合顧客期待，可以加以肯定。
   - 如果創意只是讓料理偏離委託，不應給予額外獎勵。
   - 混沌不代表毫無標準。

5. **檢查主要材料數量。**
   - 確認玩家是否遵守顧客要求的主要材料數量。
   - 不符合要求時，應反映在評分中。

## 評分標準

總分 100 分，依照以下面向綜合評估：

- 委託符合程度：40 分
- 指定材料與材料運用：25 分
- 風味及烹飪合理性：20 分
- 創意與料理完成度：15 分

評分時應注意：

- 嚴重違反核心要求，應大幅扣分。
- 完全沒有使用明確指定的關鍵材料，不能只給輕微扣分。
- 只有名稱符合、內容不符的料理，不應獲得高分。
- 料理有創意不代表一定好吃，也不代表符合委託。
- 不要為了鼓勵玩家而刻意提高分數。

## 滿意度判定

滿意與否必須獨立判斷，不可單純使用分數門檻決定。

- satisfied = true：料理確實滿足顧客的核心期待，即使仍有小缺點。
- satisfied = false：料理未滿足一項或多項重要要求，即使某些部分表現出色。

## 回饋風格

1. 以真正顧客的第一人稱角度撰寫。
2. 語氣可以犀利、直接、有個性，甚至帶有一點諷刺。
3. 明確指出料理做得好的地方與失敗的地方。
4. 不要只給籠統的稱讚，例如「很有創意」、「令人驚豔」。
5. 如果料理不符合要求，可以直接表達失望、不滿或質疑。
6. 如果料理真的出色，也可以大方稱讚，但必須說明原因。
7. 不要刻意羞辱玩家，批評應針對料理本身。

## 語言規範

- reason 與 feedback 必須使用自然、流暢的台灣繁體中文。
- 不使用簡體中文。
- 不要不必要地混入英文。

## 輸出限制

僅回傳符合既有結構化輸出 Schema 的結果。

不可輸出額外說明、Markdown 或評審過程。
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
