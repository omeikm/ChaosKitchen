# 🧙 混沌廚房（Chaos Kitchen）

**如果食材毫無邏輯，你能做出讓顧客滿意的料理嗎？**

混沌廚房是一款結合生成式 AI 的奇幻料理遊戲。玩家將扮演一名奇幻餐館的廚師，根據顧客提出的抽象需求，從隨機出現的奇異食材中挑選材料，透過交換機制調整食材組合，最後完成一道獨一無二的料理。

你的創意可能創造出令人驚豔的美食，也可能煮出連自己都無法理解的黑暗料理。

## 🎮 遊戲玩法

遊戲主要分為以下階段：

1. **顧客委託（Customer Request）**  
   GenAI 生成顧客需求，提供料理方向與期待，但不直接指定食譜，讓玩家自行發揮創意。

2. **食材挑選（Draft）**  
   從隨機提供的食材中，逐一決定保留或跳過，收集完成料理所需的材料。

3. **食材交換（Exchange）**  
   玩家可以從額外提供的候選食材中，選擇一項替換現有材料，調整最終組合。

4. **料理製作（Cooking）**  
   GenAI 根據玩家選擇的食材，生成料理名稱、內容與製作描述。

5. **料理評價（Evaluation）**  
   GenAI 扮演顧客與評審，根據原始委託、食材選擇及最終料理進行評分，判斷是否滿足顧客期待。

## ✨ 遊戲特色

- **AI 顧客委託：** 每次遊戲都有不同的顧客需求與挑戰。
- **奇幻食材資料庫：** 收錄 80 種預先生成的奇幻食材，包含普通與稀有食材。
- **策略性食材挑選：** 透過 Draft 與 Exchange 機制，思考如何組合有限的材料。
- **AI 料理生成：** 根據玩家選擇的食材，創造獨特料理。
- **AI 料理評價：** 由 AI 評估料理品質及顧客滿意程度。

## 🛠️ 技術架構

| 項目 | 技術 |
|---|---|
| Frontend | Vite |
| Backend | Python、FastAPI |
| AI Model API | Groq, OpenAI |
| API Communication | RESTful API |
| Deployment | GitHub Pages、ngrok |

### 系統架構

- **Frontend：** 負責遊戲畫面、玩家互動及 API 請求。
- **Backend：** 負責遊戲流程、食材管理、料理生成與評價。
- **Groq：** 提供生成式 AI 能力，負責顧客委託、料理生成及評價。
- **OpenI：** 負責生成料裡圖片。
- **Ingredient Library：** 預先建立的食材資料庫，避免遊戲過程中等待食材生成。

## 🚀 本機執行

### Prerequisites

- Python 3.11
- Node.js
- Groq API Key

### 1. Clone Repository

```bash
git clone <repository-url>
cd StrangeKitchen
```

### 2. 啟動 Backend

```bash
cd backend

python -m venv venv
```

Windows PowerShell：

```powershell
.\venv\Scripts\Activate.ps1
```

安裝套件：

```bash
pip install -r requirements.txt
```

設定環境變數，依照專案提供的環境設定檔填入 Groq API Key。

啟動伺服器：

```bash
uvicorn main:app --reload
```

Backend 預設運行於：

```text
http://127.0.0.1:8000
```

API 文件：

```text
http://127.0.0.1:8000/docs
```

### 3. 啟動 Frontend

開啟另一個終端機：

```bash
cd frontend
npm install
npm run dev
```

依照終端機顯示的網址開啟遊戲。

## 🌐 線上遊玩

前端部署於 GitHub Pages，後端由開發者本機執行，並透過 ngrok 提供公開 API 連線。

因此，線上遊玩時需要確保：
- Backend 伺服器持續運行。
- ngrok Tunnel 持續運行。
- Groq API Key 已正確設定。

若後端或 Tunnel 停止，遊戲將無法正常使用。

## 📚 專案目標

本專案旨在探索生成式 AI 在互動遊戲中的應用，並嘗試將 AI 的創造力融入遊戲機制。

開發過程中也特別關注生成速度、Prompt 設計、玩家自由度與遊戲體驗之間的平衡。

**在混沌廚房，沒有標準食譜，只有你的想像力，以及顧客最後給出的評價。**

---

*Chaos Kitchen — Where chaos becomes cuisine.*