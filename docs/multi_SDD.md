# Chaos Kitchen：多人獨立遊玩架構修改

請以目前專案的實際程式碼為基礎，將 Chaos Kitchen 修改為支援多位玩家同時獨立遊玩。

## 一、核心目標

目前專案已支援多個獨立 GameSession，但所有玩家共用同一份 PlayerService、Pool 和 Pedia。

本次修改的目標是：

- 每位玩家擁有獨立的 Pool。
- 每位玩家擁有獨立的 Pedia。
- 每場 GameSession 必須綁定建立它的玩家。
- 多位玩家可以同時遊玩，互不影響。
- 不需要註冊、登入或密碼系統。

採用匿名 Player ID 作為玩家識別。

## 二、匿名玩家識別

### Frontend
1. 首次開啟遊戲時，產生唯一的 UUID 作為 Player ID。
2. 將 Player ID 儲存在 localStorage。
3. 後續所有 Backend 請求都必須透過 `X-Player-ID` header 帶上 Player ID，包含一般 API 與 Dish image 請求。
4. 同一瀏覽器重新整理或重新開啟網站時，應保留原本的 Player ID。
5. 不要在每次建立 GameSession 時重新產生 Player ID。

### Backend
1. 所有玩家資料必須依 Player ID 分開管理。
2. 不再使用單一全域 PlayerService 作為所有玩家共用的資料來源。
3. 建立 GameSession 時，必須記錄建立者的 Player ID。
4. 每次讀取或修改 GameSession，都必須驗證請求者是否為該 Session 的擁有者。
5. 未授權或不存在的 Session，應回傳適當的 HTTP 錯誤，不可洩漏其他玩家的資料。
6. Backend 必須驗證 Player ID 為 UUID；缺少或格式錯誤時拒絕請求。

注意：匿名 UUID 是玩家識別方式，不是可靠的身份驗證。請勿將其描述成完整的安全認證系統。

## 三、Pool 與 Pedia 隔離

1. 每位玩家擁有獨立的 Pool。
2. 每位玩家擁有獨立的 Pedia。
3. 玩家完成料理後，只能更新自己的 Pedia。
4. Pool 和 Pedia 的 API 必須依照 Player ID 取得對應資料。
5. 不同玩家的資料不得互相覆蓋。
6. 保留現有 Pool、Pedia 的資料結構與 UI 行為。
7. 如果目前使用 JSON 檔案儲存，請調整為依 Player ID 分開儲存。
8. 儲存時應避免共用固定暫存檔造成寫入競態，並保留原子寫入機制。
9. 既有 `backend/data/player.json` 是 `single_player` 資料，不能複製給每個新 Player ID。
10. 若無法確認舊 profile 對應哪個瀏覽器，保留原檔，不自動分配給新匿名玩家。

## 四、GameSession 隔離

1. 每個 GameSession 都必須包含 owner/player ID。
2. 建立遊戲時，使用請求中的 Player ID 建立 Session。
3. Draft、Exchange、Cooking、Evaluation 等所有操作都必須驗證 Session 所有權。
4. 玩家不能透過猜測或取得其他人的 game_id 操作別人的遊戲。
5. 不要改變目前既有的遊戲流程與規則。

## 五、併發安全

請處理以下問題：

- 同一個 GameSession 不應同時執行多次 Cooking。
- 同一個 GameSession 不應同時執行多次 Evaluation。
- AI 請求等待期間，應避免其他請求再次通過相同階段的檢查。
- 不同玩家的 AI 請求仍應能正常並行執行。
- 不同玩家更新 Pool/Pedia 時，不應發生資料遺失或互相覆蓋。

優先採用符合目前架構的最小修改，不要為此引入大型新技術。

## 六、向下相容與資料遷移

1. 檢查目前既有的 single_player profile。
2. 若存在舊玩家資料，請提出合理的遷移方式，避免直接遺失。
3. 不要讓舊有的全域資料被所有新玩家共用。
4. 如果無法安全自動遷移，請保留原始資料並說明處理方式。

## 七、明確不在本次範圍內的功能

請不要加入：

- 帳號註冊或登入系統。
- 密碼、Email 驗證。
- 多人房間或即時協作。
- WebSocket。
- Redis。
- PostgreSQL 或其他大型資料庫。
- 不必要的前端 UI 改版。

目前仍維持一位玩家獨立遊玩一場遊戲的體驗。

## 八、實作要求

1. 先檢查現有架構，再決定修改方式。
2. 優先沿用現有 Service、Model、API Router 的設計。
3. 不要大規模重構與本次目標無關的程式碼。
4. 不要任意修改 AI Prompt、遊戲評分規則、食材生成方式或料理圖片生成流程。
5. 保留現有 API 的功能；如需修改 API 請求格式，前後端必須同步更新。
6. 所有修改應有清楚的型別與錯誤處理。
7. 更新或新增必要的測試。

## 九、測試要求

至少驗證以下情境：

1. 玩家 A 和玩家 B 可以同時建立 GameSession。
2. A 和 B 的 Pool 內容互不影響。
3. A 和 B 的 Pedia 解鎖紀錄互不影響。
4. A 無法操作 B 的 GameSession。
5. A 完成料理後，不會修改 B 的 Pedia。
6. 同一個 Session 重複送出 Cooking 請求，不會重複生成料理。
7. 同一個 Session 重複送出 Evaluation 請求，不會重複評分。
8. 不同玩家可以同時執行 AI 請求。
9. 同一瀏覽器重新整理後，Player ID 不會改變。
10. 原本的單人完整遊戲流程測試仍然通過。

## 十、完成後的回報

請整理：

- 修改了哪些檔案。
- Player ID 的建立與傳遞方式。
- Backend 如何隔離玩家資料。
- GameSession 如何驗證擁有者。
- 如何避免併發寫入與重複請求。
- 舊資料如何處理。
- 執行了哪些測試及測試結果。
- 尚存的限制與風險。

## 十一、實作決策與已知限制

- Frontend 使用 `localStorage` key `chaos-kitchen.player-id` 保存 UUID，並在所有 Backend fetch 請求附加 `X-Player-ID`。
- Backend 將匿名玩家 profile 儲存在 `backend/data/player_profiles/<player-id>.json`；舊的 `backend/data/player.json` 保留為 `single_player` 舊資料，不會自動併入任何新玩家。
- GameSession 目前仍存放在 Backend 程序記憶體中。這符合不引入大型儲存系統的範圍，但 Backend 重啟會遺失進行中的遊戲；多 worker 部署也需要共享 session 儲存後才可支援。
- Cooking 與 Evaluation 使用 per-session 非同步鎖；Pool/Pedia profile 使用 per-player 執行緒鎖、唯一暫存檔名及原子 replace。這些鎖適用於目前單一 Backend 程序，不提供跨程序同步。
- Player ID 可由用戶端自行指定或仿冒，因此只能隔離一般瀏覽器資料，不能作為具安全保證的身份認證或防止惡意存取。

請直接實作，不要只提供建議或偽程式碼。

如果遇到需要改變既有架構才能完成的部分，先選擇最小且合理的方案，並在完成報告中說明。

**最重要：保留目前已經正常運作的遊戲體驗，這次只處理多人獨立遊玩的資料隔離與併發安全。**