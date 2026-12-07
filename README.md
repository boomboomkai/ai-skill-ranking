# GitHub AI Skill 排行榜

依 GitHub 星數排名、分類 GitHub 上的 AI Agent Skills（SKILL.md 格式，適用 Claude Code、Codex、Cursor、Gemini CLI 等），並為每個專案附上一句功能說明。

- **排行榜（Markdown）**：[RANKING.md](RANKING.md)
- **互動網頁**：用瀏覽器打開 [docs/index.html](docs/index.html)，可以篩選分類、搜尋

## 專案結構

```
ai-skill-ranking/
├── data/
│   ├── categories.json   分類（名稱、說明、顏色）
│   ├── skills.json       收錄的專案（repo、分類、中文功能說明）← 主要手動維護的檔案
│   ├── stars.json        最新一次抓到的星數與日期
│   ├── history/          每次抓取的星數快照，用來算週增星數
│   ├── candidates.json   discover.py 找到、尚未收錄的候選專案
│   └── ignore.json       審核後決定不收錄的專案
├── scripts/
│   ├── update_stars.py   更新星數
│   ├── discover.py       搜尋新的 Skill 專案
│   ├── build.py          產生 RANKING.md 與 docs/index.html
│   └── common.py         共用函式
├── templates/index.html  網頁樣板
├── docs/index.html       產生出來的網頁（可直接放到 GitHub Pages）
├── RANKING.md            產生出來的排行榜
└── update.bat            Windows 一鍵更新
```

## 環境需求

- Python 3.8 以上（只用標準函式庫，不需要 pip install）
- GitHub Token（建議）：未登入時 GitHub API 每小時只能呼叫 60 次，不夠抓完全部專案。二選一：
  - 安裝 [GitHub CLI](https://cli.github.com/) 並執行 `gh auth login`，腳本會自動取用
  - 或設定環境變數 `GITHUB_TOKEN`（到 GitHub → Settings → Developer settings → Personal access tokens 建立，不需要任何權限）

Windows PowerShell 設定 token（只對目前視窗有效）：

```powershell
$env:GITHUB_TOKEN = "你的 token"
```

## 日常使用

Windows 直接雙擊 `update.bat`，或手動依序執行：

```bash
python scripts/update_stars.py
```

```bash
python scripts/build.py
```

## 收錄新專案

1. 搜尋候選（參數是最低星數，預設 5000）：

   ```bash
   python scripts/discover.py 5000
   ```

2. 打開 `data/candidates.json` 審核：
   - 要收錄：在 `data/skills.json` 加一筆 `{"repo": "owner/name", "category": "分類 id", "desc": "一句中文功能說明"}`
   - 不收錄：把 repo 名稱加進 `data/ignore.json`，之後就不會再出現
3. 執行 `update_stars.py` 與 `build.py`。

分類 id 見 `data/categories.json`：`eng` 軟體工程、`design` UI 設計、`diagram` 圖表、`media` 簡報影片、`write` 寫作、`biz` 行銷產品、`research` 研究、`know` 記憶知識、`persona` 人物蒸餾、`sec` 資安、`domain` 其他領域、`hub` 官方與合集。

## 收錄標準

- 專案本身就是 Agent Skill、Skill 合集，或 Skill 的規範、安裝工具、精選清單。
- 排除只是「提到 skill」的一般 AI 應用（聊天客戶端、SaaS 樣板、低程式碼平台等）。
- 一個專案只歸入一個主分類，以最主要的用途為準。

## 更新節奏建議

- 每週更新一次星數。累積兩次以上快照後，RANKING.md 會自動多出「週增」欄與「本週增星最多」排行。
- 星數只代表熱度，不代表品質。安裝第三方 Skill 前先讀 SKILL.md 與腳本，可用 NVIDIA/SkillSpector 掃描。

## 發佈到 GitHub Pages（選用）

推上 GitHub 後，到 Settings → Pages，來源選 `main` 分支的 `/docs` 資料夾，網頁就會公開在 `https://<你的帳號>.github.io/ai-skill-ranking/`。
