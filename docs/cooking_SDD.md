# SDD：Cooking Stage Frontend Integration

## 1. 目標

完成 Chaos Kitchen 的 Cooking Stage，串接現有後端 DishGenerator，讓玩家能看到 AI 使用所選材料製作出的料理。

本次範圍：
- Cooking API integration
- Cooking UI
- Exchange → Cooking 的畫面切換
- Cooking → Evaluation 的狀態切換

不實作 Evaluation UI。

## 2. 現有 Backend Logic

GameService 已有：

`cook(session_id)`

功能：
- 確認目前 phase 為 COOKING。
- 確認料理尚未生成。
- 取得玩家最終選擇的材料。
- 呼叫 DishGenerator.generate()。
- 將生成結果存入 session.dish。
- 成功後將 phase 設為 EVALUATION。

Dish 包含：
- name
- description
- cooking_steps

請沿用現有邏輯，不要重寫 DishGenerator。

## 3. Backend API

先檢查目前 routes。

若尚未建立，新增：

`POST /games/{game_id}/cook`

- 呼叫 `game_service.cook(game_id)`。
- 回傳完整 GameResponse。
- ValueError 回傳 HTTP 400。
- LLM 或其他錯誤依照目前專案的錯誤處理慣例處理。

## 4. Frontend API Layer

在 `src/api/game.js` 新增：

`cookGame(gameId)`

- 呼叫 POST `/games/{game_id}/cook`。
- 使用後端回傳的 GameResponse 更新遊戲狀態。
- 不使用 optimistic updates。

## 5. Cooking UI

延續 Dark Fantasy / Witch's Culinary Lab 視覺風格。

### 畫面內容

1. 標題：THE WITCH'S CAULDRON
2. 副標題：A new creation is taking shape...
3. 顧客需求：簡短顯示原始委託。
4. 最終使用材料：展示所有 selected ingredients。
5. AI 料理結果：
   - Dish name
   - Dish description
   - Cooking steps

### 呈現方式

料理生成前：
- 顯示魔女大鍋爐的料理中畫面。
- 顯示簡單的 loading 動畫或狀態文字。
- 不要讓玩家誤以為操作失敗。

料理生成後：
- 以醒目的區域展示料理名稱。
- 描述料理的外觀、香氣、口感與特色。
- Cooking steps 使用清楚的編號列表。
- 讓料理成為整個畫面的視覺焦點。

圖片素材目前不是必要條件，不要為了圖片額外增加依賴。

## 6. 狀態管理與流程

當 GameResponse.phase === "cooking"：

- 切換到 Cooking 畫面。
- 自動呼叫 cookGame(gameId)。
- 請求期間顯示 loading 狀態。
- 避免 React re-render 或 StrictMode 導致重複呼叫。
- 若已有 `dish`，不要再次呼叫 Cooking API。

當 GameResponse.phase === "evaluation"：

- 停止 Cooking loading。
- 顯示完整料理結果。
- 保留 Dish 資訊。
- 顯示繼續按鈕，讓玩家進入下一階段。

所有遊戲狀態以後端 GameResponse 為唯一真實來源。

## 7. 錯誤處理

- API 失敗時顯示錯誤訊息。
- 不得自行將 phase 改成 evaluation。
- 提供重試功能。
- 重試前確認後端尚未成功生成 dish，避免重複生成。

## 8. 驗收條件

- Exchange 成功或 Skip 後可以進入 Cooking。
- Cooking API 正確呼叫。
- Loading 狀態正常顯示。
- AI 生成的料理名稱、描述、步驟正確顯示。
- 料理生成成功後 phase 為 evaluation。
- 不會因 React 重複 render 而產生重複料理。
- 原有 Draft 和 Exchange 流程不受影響。
- 不實作 Evaluation UI。

完成後列出修改檔案及測試結果。