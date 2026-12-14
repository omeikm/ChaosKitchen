# SDD：Exchange Stage Frontend Integration

## 1. 目標

完成 Chaos Kitchen 的 Exchange Stage，串接現有後端邏輯，讓玩家能在 Draft 結束後選擇是否替換材料。

本次範圍：
- Exchange API integration
- Exchange UI
- Draft → Exchange 的畫面切換
- Exchange → Cooking 的狀態切換

不實作 Cooking UI。

## 2. 現有 Backend Logic

GameService 已有以下方法：

- `start_exchange(session_id)`
  - 產生 5 個交換候選材料。
  - 儲存在 `session.exchange_offers`。

- `exchange_ingredient(session_id, offer_index, selected_index)`
  - 使用候選材料替換玩家已選材料。
  - `exchange_used = True`
  - `phase = COOKING`

- `skip_exchange(session_id)`
  - 跳過交換。
  - `phase = COOKING`

請優先沿用這些既有方法，不要重新實作遊戲邏輯。

## 3. Backend API

先檢查目前 `api/routes/game.py` 與 `api/schemas/game.py`。

如果 Exchange API 尚未建立，新增以下 endpoints：

### Start Exchange
`POST /games/{game_id}/exchange/start`

呼叫 `game_service.start_exchange(game_id)`，回傳完整 GameResponse。

### Exchange Ingredient
`POST /games/{game_id}/exchange`

Request：
- `offer_index`
- `selected_index`

呼叫 `game_service.exchange_ingredient()`，回傳完整 GameResponse。

### Skip Exchange
`POST /games/{game_id}/exchange/skip`

呼叫 `game_service.skip_exchange()`，回傳完整 GameResponse。

錯誤處理沿用現有 API 慣例，ValueError 回傳 HTTP 400。

若現有專案已經採用不同路徑或命名，優先維持既有契約，並讓前端配合實際 API。

## 4. Frontend API Layer

在 `src/api/game.js` 新增對應 API functions：

- `startExchange(gameId)`
- `exchangeIngredient(gameId, offerIndex, selectedIndex)`
- `skipExchange(gameId)`

所有操作都以後端回傳的 GameResponse 更新前端狀態。

不要使用 optimistic updates。

## 5. Exchange UI

### Layout

延續現有 Dark Fantasy / Witch's Culinary Lab 設計。

主要區域：

1. 標題：EXCHANGE RITUAL
2. 顧客需求：顯示目前 customer request。
3. 已選材料：顯示玩家目前持有的材料。
4. 候選材料：以卡片方式展示 5 個交換材料。
5. 操作區：確認交換、放棄交換。

### 互動流程

第一步：選擇候選材料。

- 玩家點擊 5 個候選材料其中之一。
- 顯示目前選中的候選材料。

第二步：選擇要替換的材料。

- 玩家從已選材料中選擇 1 個。
- 清楚標示將被替換的材料。
- 顯示交換前後的材料變化。

第三步：確認交換。

- 呼叫 `exchangeIngredient()`。
- 傳入候選材料 index 和已選材料 index。
- 使用 API 回傳的 GameResponse 更新狀態。
- 成功後進入 Cooking。

### 放棄交換

- 提供 Skip Exchange 按鈕。
- 玩家點擊後呼叫 `skipExchange()`。
- 使用 API 回傳的 GameResponse 更新狀態。
- 成功後進入 Cooking。

## 6. UI 顯示規則

材料卡片只顯示：
- name
- description

不要顯示：
- source
- tags
- is_fantasy
- ingredient ID

延續 Draft 的 UI 風格與色彩配置。

## 7. 狀態管理

- 以後端 GameResponse 作為遊戲狀態的唯一真實來源。
- 前端只額外保存玩家目前選中的候選材料 index 與替換目標 index。
- API 請求期間停用相關按鈕，避免重複提交。
- 發生 API 錯誤時顯示錯誤訊息，保留目前畫面及選擇狀態。

## 8. Draft → Exchange 整合

當 Draft API 回傳 `phase === "exchange"`：

- 隱藏 Draft 的 Take / Skip 按鈕。
- 切換到 Exchange 畫面。
- 呼叫 Start Exchange 取得 5 個候選材料。
- 避免 React re-render 時重複呼叫 Start Exchange。
- 若已有候選材料，不要再次產生。

## 9. 驗收條件

- Draft 完成後自動切換 Exchange。
- 正確顯示 5 個候選材料。
- 可以選擇候選材料。
- 可以選擇要替換的已選材料。
- 可以確認交換並進入 Cooking。
- 可以跳過交換並進入 Cooking。
- 交換後材料清單正確更新。
- API 失敗時不會錯誤更新遊戲狀態。
- 原有 Draft 流程不受影響。
- 不實作 Cooking UI。

完成後列出修改檔案及測試結果。