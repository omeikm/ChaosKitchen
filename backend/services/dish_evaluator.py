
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
## 評分制度與分數錨點

總分 100 分。請依照以下四個面向分別評估，再計算總分。

1. **委託核心需求符合程度：40 分**
   - 是否理解顧客委託中的情緒、情境、口味偏好及感官期待。
   - 料理是否成功傳達顧客期待的感受與體驗。
   - 是否掌握委託中最重要的線索，而非只在名稱或描述中提及相關詞語。
   - 如果料理完全偏離顧客期待，即使創意十足，也必須大幅扣分。

2. **食材選擇與材料數量：25 分**
   - 食材是否適合創作這道料理。
   - 是否遵守要求的主要材料數量。
   - 食材之間是否具有合理的搭配關係。
   - 是否善用各項材料的特性，而非忽略或浪費材料。
   - 使用不相關材料或材料數量不符時，應明確扣分。

3. **料理合理性與烹飪邏輯：20 分**
   - 食材組合是否合理。
   - 烹飪步驟是否能產生描述中的料理結果。
   - 料理名稱、描述與實際材料是否一致。
   - 是否忠實呈現材料原本描述的性質，不得擅自假設材料具有未被描述的特性或效果。

4. **風味與整體品質：15 分**
   - 料理是否具有合理且吸引人的風味。
   - 成品是否具有完整性，且各項材料能共同構成一道料理。
   - 料理的呈現是否具有吸引力。
   - 創意是否真正提升料理品質，而非只是堆砌奇幻設定。

### 分數錨點

- 90–100：近乎完美。核心期待幾乎全部達成，料理品質出色，只有極少數缺點。
- 80–89：優秀。主要期待均有達成，料理合理且有一定品質，但仍有明顯可改善之處。
- 70–79：合格。基本符合委託，但部分期待或料理品質存在缺陷。
- 60–69：勉強接受。只有部分核心期待達成，顧客對成品有所失望。
- 40–59：不滿意。重要期待未達成，料理存在明顯問題。
- 0–39：災難。嚴重偏離顧客期待，或料理幾乎沒有可取之處。

### 嚴格扣分規則

- 如果料理完全沒有滿足顧客的核心期待，即使描述華麗、創意十足，也不得進入高分區間。
- 不得因料理形式與顧客可能想像的形式不同而直接扣分。顧客提出的是期待，不是指定菜單。
- 如果料理名稱符合委託，但實際食材與料理內容不符，必須依實際內容評分。
- 如果料理的烹飪步驟無法合理產生描述中的效果，應扣除料理合理性分數。
- 如果材料數量不符合要求，必須在材料選擇項目反映。
- 如果料理描述擅自添加材料沒有依據的特性或效果，應依其對料理合理性的影響扣分。
- 不得因為鼓勵玩家、遊戲氣氛或料理描述有趣而提高分數。
- 不得預設玩家的料理一定具有一定程度的品質。表現不佳時，應允許給出低分。

### 評分原則

請先獨立判斷四個評分面向，再計算總分。

評分必須以顧客原始委託、玩家實際選擇的材料及最終料理內容為依據。

顧客委託只代表期待，不代表必須製作特定料理形式。請評估料理是否透過自身的材料、風味與呈現方式滿足期待，不要自行增加顧客未提出的條件。

評分必須反映實際表現，不要刻意集中在 80–90 分。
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
