# SDD：Evaluation Stage Frontend Integration

## 1. 目標

完成 Chaos Kitchen 最後一個核心階段 Evaluation。

串接現有 DishEvaluator，讓顧客根據原始委託與最終料理進行評價，並展示完整結果。

本次範圍：
- Evaluation API integration
- Evaluation UI
- Cooking → Evaluation 畫面切換
- Game Finished 結算畫面
- 提供重新開始遊戲的入口

圖鑑、Collection 管理與其他額外功能不在本次範圍。

## 2. 現有 Backend Logic

GameService 已有：

`evaluate(session_id)`

功能：
- 確認 phase 為 EVALUATION。
- 確認 Dish 已生成。
- 取得玩家最終使用的材料。
- 呼叫 DishEvaluator.evaluate()。
- 將結果存入 session.evaluation。
- 成功後將 phase 設為 FINISHED。

Evaluation 包含：
- `satisfied`：是否滿足顧客需求。
- `score`：0–100 分。
- `reason`：評分理由。
- `feedback`：顧客回饋。

請沿用現有邏輯，不要重寫 DishEvaluator。

## 3. Backend API

先檢查目前 routes。

若尚未建立，新增：

`POST /games/{game_id}/evaluate`

- 呼叫 `game_service.evaluate(game_id)`。
- 回傳完整 GameResponse。
- ValueError 回傳 HTTP 400。
- 其他錯誤依照目前專案的錯誤處理慣例處理。

## 4. Frontend API Layer

在 `src/api/game.js` 新增：

`evaluateGame(gameId)`

- 呼叫 POST `/games/{game_id}/evaluate`。
- 使用後端回傳的 GameResponse 更新狀態。
- 不使用 optimistic updates。

## 5. Evaluation UI

延續 Dark Fantasy / Witch's Culinary Lab 視覺風格。

### 畫面結構

#### A. Customer Tasting

標題：THE CUSTOMER'S VERDICT

展示：
- 顧客原始委託。
- 最終料理名稱。
- 顧客正在品嚐料理的情境文字。

#### B. Evaluation Result

醒目展示：
- Score（0–100）。
- Satisfied / Not Satisfied。
- 使用明顯的視覺差異呈現成功與未滿足的結果。

不要只用顏色區分，必須同時顯示文字或圖示。

#### C. Customer Feedback

展示：
- `reason`：評分理由。
- `feedback`：顧客的直接回饋。

希望呈現成顧客對廚師說話的感覺，而不是系統日誌。

#### D. Final Dish

保留料理資訊：
- Dish name
- Description
- Cooking steps

讓玩家可以回顧自己完成的作品。

#### E. Final Ingredients

展示最後實際使用的材料，讓玩家知道這道料理是由哪些材料完成的。

## 6. 狀態管理與流程

當 GameResponse.phase === "evaluation"：

- 切換到 Evaluation 畫面。
- 若 evaluation 尚未生成，自動呼叫 evaluateGame(gameId)。
- 顯示顧客品嚐中的 loading 狀態。
- 避免 React re-render 或 StrictMode 導致重複呼叫。
- 若 evaluation 已存在，不要再次呼叫。

當 GameResponse.phase === "finished"：

- 停止 loading。
- 顯示完整評價結果。
- 顯示最終結算畫面。

所有遊戲狀態以後端 GameResponse 為唯一真實來源。

## 7. 錯誤處理

- API 失敗時顯示錯誤訊息。
- 不得自行將 phase 改成 finished。
- 提供重試功能。
- 重試前確認後端尚未成功生成 evaluation。

## 8. New Game

在最終結算畫面提供：

`Cook Another Dish`

點擊後：
- 回到首頁。
- 清除目前遊戲的前端狀態。
- 建立新遊戲時重新呼叫 `POST /games`。
- 取得新的 AI 顧客委託。

不需要在這次實作歷史紀錄或保存多局遊戲。

## 9. 驗收條件

- Cooking 完成後可以進入 Evaluation。
- Evaluation API 正確呼叫。
- 顧客品嚐中的 loading 狀態正常。
- 正確顯示 Score、Satisfied、Reason、Feedback。
- 正確顯示最終料理及材料。
- 成功與未滿足兩種結果都有合理的呈現。
- 評價成功後 phase 為 FINISHED。
- 可以重新開始一局新遊戲。
- 不會重複呼叫 Evaluation API。
- 原有 Draft、Exchange、Cooking 流程不受影響。

完成後列出修改檔案及測試結果。