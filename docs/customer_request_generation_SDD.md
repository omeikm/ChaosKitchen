# SDD：AI Customer Request Generation

## 1. 目標

將目前由玩家輸入顧客需求的流程，改為由 AI 自動生成顧客委託。

玩家不再自行決定：
- 顧客的料理需求
- 需要使用的材料數量

這兩項資訊全部由 AI 生成。

## 2. 新遊戲流程

1. 前端呼叫 `POST /games`，不需要傳入任何 request body。
2. 後端呼叫 AI 生成一份 CustomerRequest。
3. AI 產生：
   - `description`：顧客的自然語言料理需求。
   - `required_ingredient_count`：所需材料數量，範圍為 1–5。
4. 後端初始化玩家的 IngredientCollection（維持目前初始 5 個材料的設計）。
5. 建立 GameSession 並回傳。
6. 前端顯示顧客委託，玩家可以開始遊戲。
7. 玩家開始 Draft，後續流程維持現有設計。

## 3. Backend 修改

### 3.1 新增 CustomerRequestGenerator

新增 `services/customer_request_generator.py`。

參考現有 `IngredientGenerator`、`DishGenerator` 的實作方式：
- 使用目前專案的 Groq LLM 呼叫方式。
- 使用 Structured Output。
- 輸出必須符合現有 `CustomerRequest` model。
- 不要另外建立重複的資料模型。

生成規則：
- 顧客需求必須是自然、具體的料理委託。
- 可以包含口味、食材種類、料理效果或特殊情境。
- 需求應有一定挑戰性，但必須能透過遊戲中的幻想食材完成。
- `required_ingredient_count` 必須介於 1–5。
- 每次生成的委託應有足夠多樣性，避免總是出現類似需求。

### 3.2 修改 GameService

修改 `GameService.__init__()`，初始化 `CustomerRequestGenerator`。

修改 `create_session()`：
- 移除 `customer_request` 參數。
- 在建立 Session 前，先呼叫 CustomerRequestGenerator 產生需求。
- 將生成結果作為 GameSession 的 `customer_request`。
- 保留目前 Collection 初始化、Provider 建立及 Session 儲存邏輯。
- 不要改動 Draft、Exchange、Cooking、Evaluation 的遊戲邏輯。

### 3.3 修改 API

修改 `POST /games`：

- 不再要求 `CreateGameRequest`。
- 不需要 request body。
- 呼叫 `game_service.create_session()`。
- 回傳格式維持現有 `GameResponse`。
- 保留目前錯誤處理方式。

預期呼叫：

`POST /games`

不帶任何 JSON body。

### 3.4 Schema

檢查 `CreateGameRequest` 是否還有其他用途。

若已無用途，移除該 schema，避免留下過時的玩家輸入欄位。

`GameResponse` 不應改變，仍然回傳：
- `customer_request`
- `required_ingredient_count`
- `phase`
- `selected_ingredients`
- `current_offer`
- 其他既有遊戲狀態

## 4. Frontend 修改

修改首頁的遊戲開始流程：

- 移除顧客需求文字輸入框。
- 移除材料數量選擇器。
- 玩家只需要按下「開始遊戲」。
- 呼叫不帶參數的 `createGame()`。
- 顯示後端回傳的顧客需求與材料數量。
- 玩家確認委託後，再呼叫 `startDraft()`。

顧客需求必須直接使用後端回傳的資料，不要在前端自行生成或修改。

## 5. 測試與驗收

### Backend
- `POST /games` 不帶 body 可以成功建立遊戲。
- 每次建立遊戲都會生成 CustomerRequest。
- `description` 不為空。
- `required_ingredient_count` 介於 1–5。
- Collection 仍然正常初始化。
- GameSession 的其他欄位正常。
- 原有 Draft、Exchange、Cooking、Evaluation 測試仍然通過。

### Frontend
- 首頁不再要求玩家輸入需求。
- 點擊開始遊戲後可以取得 AI 生成的委託。
- 顧客需求與材料數量正確顯示。
- 可以正常開始 Draft。
- 後續遊戲流程不受影響。

## 6. 限制

- 不要重構整個 GameService。
- 不要更換 LLM Provider 或模型。
- 不要改動既有 IngredientGenerator。
- 不要改動遊戲核心機制。
- 優先沿用現有架構與程式碼風格。
- 完成後執行相關測試，並列出修改的檔案與測試結果。