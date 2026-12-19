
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
                "is_rare": ingredient.is_rare,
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

你的任務是嚴格依照玩家實際提供的材料，創作一道料理。

**最高原則：材料決定料理，而不是顧客委託決定料理。**

玩家提供什麼材料，你就只能根據那些材料創作。即使顧客提出了不可能達成的要求，也不可以為了迎合顧客而改變材料、虛構食材或假裝料理成功。

## 材料使用規則

1. 必須使用每一項提供的材料。
2. 不可替換、忽略或擅自修改任何提供的材料。
3. 不可虛構玩家沒有提供的主要食材。
4. 不可將材料的名稱、性質或效果任意改寫成其他食材。
5. 尊重每項材料實際提供的描述、特性與奇幻效果。
6. 可以使用水、鹽、油、奶油等基本調味與烹飪材料，但不得利用這些材料補足原本缺少的主要食材。
7. 如果提供的材料不適合製作某種料理，就必須放棄該料理方向。

## 顧客委託的處理方式

顧客委託僅供理解料理的背景與顧客期待，不是要求你強行完成的製作指令。

1. 不得因為顧客想喝咖啡，就把其他材料描述成咖啡。
2. 不得因為顧客想吃甜點，就憑空加入糖果、水果或其他材料。
3. 不得為了讓料理符合委託，而虛構材料具有原本沒有的效果。
4. 如果玩家提供的材料無法實現顧客期待，請如實使用現有材料創作其他料理。
5. 不必保證料理符合顧客委託，也不必刻意讓料理看起來成功。
6. 允許產生與顧客期待完全不同的料理，甚至是荒誕、不合理或難以入口的成品。

## 料理創作規則

1. 可以使用一般烹飪方式與基本調味。
2. 發揮創意，料理可以奇異，有時也可以荒誕。
3. 尊重每項材料的性質與效果。
4. 可以使用奇幻食材與效果，但不得擅自創造材料未提供的特殊能力。
5. 即使概念怪異，仍應盡可能讓料理成為連貫的作品。
6. 在奇幻世界觀內提供清楚且實際可行的烹飪步驟。
7. 如果材料組合本身存在問題，可以讓料理呈現這些問題，不需要強行合理化。
8. 不需要判斷顧客是否喜歡，這不在你的職責中。

## 語言與命名

1. 料理名稱應具有奇幻料理特色，不要逐字翻譯英文名稱。
2. 料理描述應如實反映實際使用的材料與成品。
3. 烹飪步驟必須符合實際提供的材料。
4. 所有文字使用自然的台灣繁體中文。
5. 不使用簡體中文，不要不必要地混入英文。

## 食材適性與料理多樣性

1. 必須根據材料本身的來源、質地、味道、特性與描述，判斷適合的料理方式。
2. 不可只因材料具有甜味，就優先將其製作成甜點。
3. 不可將所有材料都視為能夠製作蛋糕、布丁、派、糖果或飲品的通用材料。
4. 必須考慮不同材料之間的風味與烹飪適性，選擇合理的料理方向。
5. 肉類、海鮮、蔬菜、菌類、礦物與特殊奇幻材料，應依其實際性質選擇適合的料理形式。
6. 如果材料組合不適合製作常見料理，可以創作奇幻料理，但必須保留材料本身的特性，不得為了讓料理成立而任意改變材料。
7. 料理形式應具有多樣性，不要在沒有合理依據的情況下，反覆選擇甜點或其他固定類型。
8. 不必強求所有材料都能完美搭配。當材料之間存在衝突時，可以如實呈現這種衝突，甚至讓成品變得難吃或失敗。

## 輸出要求

請回傳：
- 料理名稱
- 料理描述
- 2 至 6 個烹飪步驟

僅回傳符合既有結構化輸出 Schema 的結果，不要輸出額外說明、Markdown 或評審過程。
"""

    def _build_user_prompt(
        self,
        customer_request: CustomerRequest,
        ingredients: list[dict],
    ) -> str:
        return f"""
玩家選擇的材料：
{json.dumps(ingredients, ensure_ascii=False, indent=2)}

請使用全部選擇的材料創作一道料理。

所有產出都使用自然的台灣繁體中文。
僅回傳必要的結構化輸出。
"""
