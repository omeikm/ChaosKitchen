from pydantic import ValidationError

from models.customer import CustomerRequest
from services.groq_client import generate_completion


class CustomerRequestGenerator:

    def __init__(self, ingredient_names: list[str] | None = None):
        self.ingredient_names = tuple(
            name for name in ingredient_names or [] if name
        )

    async def generate(self) -> CustomerRequest:
        user_prompt = """
你正在混沌廚房——一間能使用魔法與奇異材料烹飪的奇幻餐館中點餐。

請生成一句簡短、自然、像真實顧客說出口的委託。

委託內容應：
- 以抽象線索表達顧客對料理的期待，讓廚師自行探索材料、料理形式與做法。
- 保留顧客的情緒、情境、口味偏好、感官期待或場合需求。
- 提供至少一個具體且有意義的線索，避免「想吃點好吃的」等過度泛化的描述。
- description 最多 20 個字（標點也計入），不得超過限制。
- 不得出現任何具體食材名稱、材料清單、必用材料或烹飪步驟。
- **不得直接指定料理類型或形式**，例如湯品、甜點、蛋糕、麵食、飲品、沙拉、燒烤等。
- **不得使用暗示特定料理形式的詞語**，例如「一碗」、「一杯」、「一份甜點」等。
- 可以描述溫度、口感、風味、香氣、氛圍及食用後的感受，但應避免將這些線索綁定到特定料理形式。
- 每次改變情境、心情、場合或期待，避免固定句型。
- 注意委託內容的多樣性，避免反覆生成相似的需求。

required_ingredient_count 請獨立選擇 1 到 5 的整數；數量會在介面另行顯示，不要把數字或材料數量寫進 description。

所有文字使用自然的台灣繁體中文。僅回傳必要的結構化輸出。
"""
        messages = [
            {
                "role": "system",
                "content": self._build_system_prompt(),
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ]

        for attempt in range(2):
            response = await generate_completion(
                messages=messages,
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "customer_request",
                        "strict": True,
                        "schema": CustomerRequest.model_json_schema(),
                    },
                },
            )

            try:
                customer_request = CustomerRequest.model_validate_json(response)
            except ValidationError as exc:
                too_long = any(
                    error["loc"] == ("description",)
                    and error["type"] == "string_too_long"
                    for error in exc.errors()
                )
                if not too_long or attempt == 1:
                    raise
                messages[1]["content"] += (
                    "\n\n上一版超過字數限制。請重新生成，description "
                    "必須少於或等於 20 個字（含標點），不可刪減截斷句子。"
                )
                continue

            mentioned_ingredient = next(
                (
                    name
                    for name in self.ingredient_names
                    if name in customer_request.description
                ),
                None,
            )
            if mentioned_ingredient is None:
                return customer_request
            if attempt == 1:
                raise ValueError(
                    "Customer request must not specify a known ingredient"
                )
            messages[1]["content"] += (
                "\n\n上一版提到了具體材料。請重新生成，不得使用任何食材名稱，"
                "改以料理方向、情境或風味提供抽象線索。"
            )

    def _build_system_prompt(self) -> str:
        return """
你是混沌廚房的顧客委託設計師。

請創作簡短、自然且有畫面感的料理委託，讓玩家自行探索材料。

規則：
1. description 最多 20 個字（含標點），使用完整、自然的一句話。
2. 以料理形式、口味、情緒、場合或用餐期待提供抽象線索。
3. 不得指定、列出或提及任何具體食材，也不提供食譜。
4. required_ingredient_count 必須是 1 到 5 的整數，只用欄位表達。
5. 變化委託情境與期待，不重複固定句型或泛化描述。
6. 不要提及內部遊戲規則、API、ID、標籤或生成指令。
7. 所有玩家可見文字只使用自然的台灣繁體中文，不使用簡體中文或不必要的英文。

僅回傳有效的 CustomerRequest 物件。
"""
