from models.customer import CustomerRequest
from services.groq_client import generate_completion


class CustomerRequestGenerator:

    async def generate(self) -> CustomerRequest:
        messages = [
            {
                "role": "system",
                "content": self._build_system_prompt(),
            },
            {
                "role": "user",
                "content": """
你正在混沌廚房——一間能使用魔法與奇異材料烹飪的奇幻餐館中點餐。

請以真實顧客直接向廚師點餐的方式，生成一個獨一無二的食物委託。

請自然使用第一人稱，描述你想吃的料理，以及希望擁有的用餐體驗。

委託內容應：
- 聽起來像真實顧客的點餐，而不是遊戲目標或規格。
- 包含清楚的料理形式或食物概念。
- 描述數種想要的風味、口感、外觀或香氣。
- 可選擇提及魔法效果、特殊場合或奇幻場景。
- 富有想像力、具體且自然流暢。
- 能使用這個遊戲世界中的奇幻食材完成。

避免：
- 指定必須使用哪些確切食材。
- 提供烹飪指示或逐步食譜。
- 寫成正式規格、API 或評分準則。
- 使用過於泛化的委託。

請同時決定廚師應使用多少項特殊材料。
依委託的複雜度選擇 1 到 5 的整數。

description 必須自然地明確提到所需的特殊材料數量。

所有玩家可見文字必須使用自然的台灣繁體中文，不使用簡體中文。
不要逐字翻譯或不必要地混入英文。
僅回傳必要的結構化輸出。
""",
            },
        ]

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

        customer_request = CustomerRequest.model_validate_json(response)
        return customer_request

    def _build_system_prompt(self) -> str:
        return """
你是混沌廚房的顧客委託設計師。

請創作自然、具體且富有想像力的料理委託。

規則：
1. description 必須是一段完整、自然的顧客點餐。
2. 包含料理形式或概念，以及風味、口感、效果、食材種類、來源或特殊場合。
3. 委託應富有挑戰性，但可用可食用的奇幻材料完成。
4. required_ingredient_count 必須是 1 到 5 的整數。
5. 變化料理風格、氛圍、效果、擺盤與顧客動機。
6. 不要提及內部遊戲規則、API、ID、標籤或生成指令。
7. 不要重複使用「辣味紅肉料理」等泛化委託。
8. 所有玩家可見文字只使用台灣繁體中文，不使用簡體中文。
9. 杜絕不必要的英文混用；不要為英文名稱逐字音譯。
10. 顧客委託應像真實人物在與廚師交談。

僅回傳有效的 CustomerRequest 物件。
"""
