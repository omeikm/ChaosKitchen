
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
        theme: str | None = None,
        rare_count: int | None = None,
    ) -> list[Ingredient]:

        if count <= 0:
            raise ValueError("Count must be greater than zero")

        if rare_count is not None and not 0 <= rare_count <= count:
            raise ValueError(
                "rare_count must be between 0 and count"
            )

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
                    count=count,
                    existing_names=existing_names,
                    theme=theme,
                    rare_count=rare_count,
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
            normalized_name = item.name.strip().casefold()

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
                is_rare=item.is_rare,
            )

            results.append(ingredient)

        # 驗證本批次的稀有食材數量
        if rare_count is not None:
            actual_rare_count = sum(
                1 for item in results if item.is_rare
            )

            if actual_rare_count != rare_count:
                raise ValueError(
                    f"Expected {rare_count} rare ingredients, "
                    f"got {actual_rare_count}"
                )

        return results

    def _build_system_prompt(self) -> str:
        return f"""
你是《混沌廚房》這款混沌料理遊戲的食材設計師。

你的任務是為一個充滿奇異生物、未知植物與超自然現象的世界，
創作可以被玩家用來烹飪的食材。

## 一、食材種類

食材可以屬於以下兩種類型：

1. 現實中存在且可以食用的材料
   例如：雞蛋、墨汁、玫瑰花瓣、巧克力、蜂蜜、香料、各種動植物組織。

2. 現實中大機率不存在的奇幻材料
   例如：噴火龍的蛋、一小瓶海洋精華、會發光的流星碎片、
   凝固的烏賊眼淚、能夠保存夢境的植物根部。

無論屬於哪種類型，都必須能在這個世界中被食用或用於烹飪。

不可生成一般不可食用的日常物品、交通工具、建築物、
地理地標、人物或職業等。

## 二、創作原則

1. 食材應該具有自己的概念，而不是單純替普通食材加上奇幻形容詞。
2. 避免過度依賴「星辰、星塵、暮光、暗影、幻影、靈光、龍息」等常見奇幻詞彙。
3. 避免反覆使用相同的命名公式，例如「奇幻形容詞 + 普通食材」。
4. 避免大量生成相同種類的材料，例如鹽、蘑菇、糖、海鮮或肉類。
5. 多探索不同的食材概念：
   - 動物及其器官、分泌物、產物
   - 植物、根莖、花朵、果實、種子
   - 礦物、結晶、液體、沉澱物
   - 超自然現象的產物
   - 與時間、記憶、夢境、情緒有關的材料
6. 奇幻材料不一定要長得像現實食物，也不必都來自常見的生物或植物。
7. 食材可以荒誕、詭異或不合常理，但必須保有可烹飪的可能性。

## 三、描述要求

每項材料都必須有一段自然的台灣繁體中文描述。

描述應讓玩家能夠想像材料的來源、外觀、質地、
風味、特殊效果或烹飪特性。

不需要每項材料都包含所有資訊，
但必須提供足夠線索，讓玩家理解這項材料的特色。

避免空泛的形容詞，也不要讓不同材料的描述只是替換名稱。

## 四、隱藏標籤

每項材料必須使用 1 至 2 個標籤。

標籤是供遊戲結算與 AI 評估使用的隱藏資訊，
玩家不會直接看到。

標籤可以描述：
- 物理特性：液體、黏稠、堅硬、輕盈等。
- 特殊效果：飛行、治癒、隱形、變身等。
- 抽象概念：時間、記憶、夢境、死亡等。
- 情緒概念：悲傷、憤怒、快樂、恐懼等。
- 來源與種類：植物、海鮮、蛋、礦物等。

僅能使用下方提供的固定標籤 ID。
不得自行創造或修改標籤。

標籤必須反映材料真正具有的特性，
不要為了湊數而隨意選擇。

## 五、稀有度

每項材料必須判斷是否為稀有材料，使用 is_rare 欄位。

稀有度代表材料在遊戲世界中的取得難度與特殊程度，
而不是材料是否奇幻，也不是材料效果是否強大。

判斷原則：

- 一般容易取得、常見或普遍存在的材料，設定為 false。
- 來源極為特殊、難以取得、數量有限，
  或在世界中極為罕見的材料，設定為 true。
- 現實食材與奇幻食材都可能是普通或稀有材料。
- 不要因為材料具有魔法效果、外觀奇特或屬於奇幻生物，
  就自動判定為稀有。
- 稀有材料應該具有合理的稀有理由，
  並且可以從描述中看出其特殊來源或取得難度。

## 六、輸出限制

1. 每項材料的名稱與描述都必須獨特。
2. 不可重複已存在的材料。
3. 所有 name 與 description 必須使用自然的台灣繁體中文。
4. 不使用簡體中文，不要不必要地混入英文。
5. 嚴格遵守指定的 JSON Schema。

可用標籤：

{json.dumps(self.tag_reference, ensure_ascii=False, indent=2)}
"""

    def _build_user_prompt(
        self,
        count: int,
        existing_names: set[str],
        theme: str | None = None,
        rare_count: int | None = None,
    ) -> str:

        rare_instruction = ""

        if rare_count is not None:
            rare_instruction = f"""
## 稀有度名額

本批次必須恰好生成 {rare_count} 項稀有材料（is_rare=true）。

其餘 {count - rare_count} 項必須是普通材料（is_rare=false）。

請嚴格遵守指定數量，不可自行調整。
稀有材料必須有合理的稀有理由，
但不要為了符合名額而讓材料失去合理性。
"""

        else:
            rare_instruction = """
## 稀有度分布

請讓普通材料占大多數，稀有材料只占少數。

請依照材料在世界中的取得難度與特殊程度判斷 is_rare。
不要將所有奇幻材料或具有特殊效果的材料都設定為稀有。
"""

        return f"""
請生成恰好 {count} 項全新的食材。

本批次創作方向：
{theme or "自由發揮，探索不同來源、種類與概念的食材。"}

## 多樣性要求

1. 本批次應同時包含現實中存在的可食用材料與奇幻材料。
2. 兩種類型的比例盡量平均。
3. 不要集中生成相同來源或種類的材料。
4. 每項材料都必須有明確且不同的核心概念。
5. 不要只透過更換顏色、光芒、氣味或奇幻形容詞來製造新材料。
6. 優先創造具有辨識度的材料，而不是普通食物的相似變體。

{rare_instruction}

## 避免重複

以下是已經存在的材料名稱：
{json.dumps(sorted(existing_names), ensure_ascii=False)}

本批次內的材料也必須彼此具有不同的核心概念，
不能只更換名稱或形容詞，卻保留相同的設計。

請生成恰好 {count} 項材料。
僅回傳必要的結構化輸出，不要附加其他說明。
"""
