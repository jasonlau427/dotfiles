# Mac dotfiles 共用與 chezmoi 遷移計劃

更新日期：2026-12-04

狀態：第 1–6 階段部分完成，未達全部完成條件；已準備部分 skills、Pi、Codex 及 Herdr 設定，並按用戶確認在本機套用目錄權限變更。詳見 `docs/inventory.md`、`docs/sources.md` 及下方執行記錄。

## 目標

用呢個 Git repo 同 chezmoi，喺其他 Mac 重建 AI agent 設定、共用 skills，以及 herdr-app 嘅設定、layouts 同 mods。Homebrew 配合 runtime 管理工具，重建 JS、TS、Python 同 Java 開發環境。

由 agent 負責實作、檢查同驗證，途中解釋關鍵決定。完成後提供日常操作方法，方便自己更新設定同同步其他 Mac。

## 管理範圍

| 路徑 | 預計管理內容 |
| --- | --- |
| `~/.agents` | 共用 skills、支援檔案，以及經檢查嘅安裝來源資料 |
| `~/.pi/agent` | Instructions、設定、MCP、自訂 extensions、套件清單同 skill links |
| `~/.codex` | Instructions、共用設定、hooks、rules、keybindings 同自訂 skills |
| `~/.config/herdr-app/shared.json` | 經檢查嘅共用設定 |
| `~/.config/herdr-app/layouts` | 自訂 layouts 同必要資源 |
| `~/.config/herdr-app/mods` | 自訂 mods，或重建外部 mods 所需嘅來源與版本資料 |
| `Brewfile` | 每部 Mac 需要嘅工具同 apps |
| Runtime 設定 | 項目需要嘅 Node、Python 同 JDK 版本及啟用方法 |

唔會直接整批匯入上述目錄。逐項檢查後，先加入需要管理嘅檔案。

## 資料處理原則

- 共用設定直接納入 repo。有實際機器差異嘅檔案先用 template。
- Credentials、API keys 同登入資料留喺各機，按實際需要接 password manager。唔將實際 secret 值寫入 repo 或報告。
- Sessions、對話紀錄、history、logs、cache、SQLite 資料庫同裝置狀態留喺各機。
- 自動安裝嘅 plugins、套件同系統 skills，優先記錄來源同版本，再用原本機制重建。
- 自訂 skills 同 mods 檢查支援檔案、路徑、symlinks 同外部依賴後，先決定點管理。
- 每部機保留自己嘅登入身份、專案信任設定同裝置資料。

## 現有進度與限制

初始盤點時 repo 有 `README.md`、`Brewfile.example` 同 `.gitignore`，當時未設定為 chezmoi source；現況見上方狀態同執行記錄。

之前盤點見到 Homebrew 有 188 個 formulae 同 5 個 casks，並有多個 Node、Python 同 JDK 版本。呢啲係當時快照，實作時需要重新確認。

先前檢查嘅 Pi skills 有 34 個 symlinks，其中 19 個指向不存在嘅 `~/.agents/skills` 目錄；該 19 條已按用戶授權備份並移除，原來源未完全確認。

初始盤點時 Herdr-app 嘅三個指定位置尚未檢查；其後已有限度檢查，尚未完成安全審計或實際載入測試。

## 執行記錄（準備階段）

- 第 1 階段：完成只讀初步盤點及分類；設定敏感欄位、外部來源與 app 資源仍待逐項審查，未達完成條件。
- 第 2 階段：19 個失效 links 已按用戶授權備份並移除；lock 無同名項目，13 個喺上游現有 tree 有同名候選但未確認為原來源。剩餘 15 條 links 均有效；Codex 三個同名 skills 內容不同。76 個 lock skills 逐項來源見 `docs/skill-sources.md`；按用戶選擇保留本機版本，已準備 74 個 MIT／Apache 來源嘅 skills 同 15 個有效 links；當中 68 個嘅本機檔案逐一對上上游快照，6 個保留本機差異。其餘 7 個由工具管理或未確認再分發授權，未納入。未確認嘅失效 links 不部署。
- 同步方式：已將可攜 skills、mods 同其他純檔案改為一般管理；shell 使用 include，Pi JSON 同 Codex TOML/instructions 使用局部合併，保留未管理狀態。額外 Pi packages 不會自動刪除；Codex 受管理欄位有 inline comments 時停止。隔離測試涵蓋更新、既有私人欄位及 symlink；本機修改同權限變更尚未部署，須逐項審閱及備份。
- 第 3 階段：納入 Pi instructions、RTK extension、篩選後 Pi/Codex 預設、Codex instructions 同 keybindings。Pi instructions、RTK、Codex keybindings、EVA theme、preview、layout 同 14 個 mods 現改為一般管理；Pi／Codex 混合設定作局部合併。未執行 mods 或驗證 app 功能，其他 extensions 同 Codex 設定未完成審查。
- 第 4 階段：建立精簡候選 `Brewfile`，並加入 Codex CLI 同 Herdr 官方 casks；Pi npm 安裝步驟已列於 README，但未執行。確認 Homebrew Node 有兩個安裝中依賴，並掃描 37 個頂層專案版本標記；其他 apps、巢狀專案同 shell 載入順序尚未核實，未完成。
- 第 5 階段：建立 `.chezmoiroot` 與最小 source；部署同工具安裝分開；chezmoi modify templates 用作局部合併，但不自動安裝工具。現階段不足以重建完整環境。
- 第 6 階段：隔離測試全新目標、已有設定、懸空 symlink、skill 同 EVA 依賴條件；兩次 apply 後 diff 空白。本機只讀 diff 有十二個目錄權限收緊，完整快照見 `docs/deployment-diff.md`。詳情及未測範圍見 `docs/inventory.md`；因其餘內容未納入，不能聲稱整個階段完成。
- 用戶確認兩部 Mac 只作個人用途；公開 repo 不納入再分發授權未明嘅 Digital-7，新機需私人安裝。76 個 lock skills 中 68 個無 commit；其中 60 個嘅本機檔案同上游快照逐一相符，餘下版本尚未確認；保留已審查嘅本機變體，不以新版取代。具體處理見 `docs/sources.md` 同 `docs/skill-sources.md`。
- 後續補充：已準備 shell 共用 include 及一般管理嘅 Starship 設定、Pi subagent 並發／model 設定及 Codex `compress` skill，並將 Worktrunk 列入候選清單；新內容尚未套用。Codex hooks 及工具自管 extensions 已記錄已確認嘅重建方法同仍須審閱嘅項目；Codex command allow rules、Herdr 每機狀態不直接複製。`.codex/skills` 目錄權限以 0755 管理；如目標原本權限不同，部署前需先確認及備份。詳見 `docs/inventory.md`。
- 用戶選擇以 Herdr Workspace Launcher 處理 tabs、panes 及工作環境；repo 已移除 tmux 設定及 Brewfile 中 tmux／tmuxinator，新增該 mod，但不移除本機工具或設定。Workspace Launcher 接受 `.tmuxinator.yml` 嘅子集並可執行命令；用戶表示已試用，本 repo 尚未驗證 Herdr UI。共用 shell 設定現會偵測已初始化嘅工具；隔離測試模擬 `.zshrc` 先載入 `.bash_profile`。非標準初始化及實際登入仍需審閱。
- 第 7 階段（部分）：按用戶授權備份並移除 19 條失效 skill symlinks；其後核對 diff、建立並驗證家目錄以外嘅備份，套用 12 個目錄由 0755 收緊至 0700 嘅變更。套用後 diff 空白，備份所涵蓋嘅檔案及 symlink 內容不變，15 條 Pi links 全部有效。其後用戶批准有限度 app 啟動驗證：Pi RPC 同 Codex app-server 初始化成功；Herdr 進程在運行及 EVA 設定／資源存在，但 UI 同 mods 未實測。工具安裝及第二部 Mac 尚未驗證；第 8 階段未開始。沒有為此登入、安裝或移除套件、commit 或 push。

## 第 1 階段：重新盤點與分類

- [ ] 檢查 repo 現況同現有 chezmoi 安裝，避免覆蓋已有工作。
- [ ] 盤點管理範圍內嘅檔案、symlinks、安裝來源同相關 app 版本。
- [ ] 檢查 agent 設定結構、路徑同可能包含 secrets 嘅欄位。
- [ ] 檢查 herdr-app 三個位置，分清手動設定同執行狀態。
- [x] 只讀更新 Homebrew 清單、runtime 版本同 shell 初始化盤點；沒有修改 shell 設定。
- [ ] 將每項列為直接同步、template、本機保留、安裝重建或待確認。

完成條件：有逐項處理清單，未知項目同原因清楚列出，未改動現有 app 設定。

## 第 2 階段：整理 skills 與失效連結

- [x] 比較現有各 agent 同名 skills；Pi 有效連結指向共用目錄，Codex 三個同名目錄內容不同。
- [ ] 以 `~/.agents/skills` 作為共用 skills 嘅主要來源，保留有需要嘅 agent 專用內容。
- [ ] 分清自訂、外部安裝、系統同 plugin 提供嘅 skills。
- [ ] 外部 skills 記錄來源同版本，決定直接納入 repo 定由安裝清單重建。
- [ ] 逐個調查 19 個失效 Pi links，確認原來源、改名或替代品。
- [x] 準備已確認目標嘅相對 symlinks；無法確認嘅 links 列為待處理，唔自行猜測替代目標。

完成條件：每個納入部署嘅 skill 來源清楚，預期部署結果冇失效連結。修改本機留待第 7 階段。

## 第 3 階段：抽出 agent 與 herdr-app 共用設定

- [ ] 檢查 Pi 嘅 `AGENTS.md`、`settings.json`、`mcp.json` 同自訂 extensions。
- [ ] Pi settings 保留可共用偏好同套件來源，分開 `deviceId` 同其他本機資料。
- [ ] 檢查 Codex 嘅 `AGENTS.md`、`config.toml`、`hooks.json`、`rules`、`keybindings.json` 同自訂 skills。
- [ ] 分開 Codex 共用偏好、本機路徑、專案信任資料同登入狀態。
- [ ] 檢查 herdr-app `shared.json` 嘅敏感資料、絕對路徑同裝置欄位。
- [ ] 檢查 layouts 有冇依賴 monitor ID、螢幕尺寸、app ID 或其他資源。
- [ ] 檢查 mods 嘅來源、版本、相依套件、symlinks 同安裝方式。
- [ ] 按需要建立 templates，並確認 app 寫回設定時點保留本機欄位。

完成條件：產生可共用嘅來源檔，冇無意帶入個人 secret 或舊機狀態。未匯入無法判斷用途嘅檔案。

## 第 4 階段：整理開發工具與 runtime

- [ ] 將 `Brewfile.example` 收窄成正式 `Brewfile`。
- [ ] JS 與 TS 確認 nvm、pnpm、Yarn 各自用途，同 Homebrew Node 嘅依賴關係。
- [x] Python 共用版本管理選擇 uv；用戶已移除 pyenv 同 Miniforge。未完整驗證所有現有專案依賴。
- [ ] Java 按現有項目要求揀 JDK 版本同 distribution，確認 Maven 同 Ant 嘅需要。
- [ ] 加入 agent 實際需要嘅 CLI，同確認要共用嘅 apps。
- [ ] 記錄 runtime 安裝同啟用方法，檢查 shell 初始化及 PATH。

完成條件：清單足以建立所需環境，唔依賴複製舊機所有套件。Runtime 版本需要另外管理，唔當 Brewfile 係完整版本鎖定。

舊套件同舊 runtime 暫時保留。冇加入新清單唔代表應該移除。

## 第 5 階段：建立 chezmoi 結構與初始化流程

預計結構如下，細節按盤點結果調整：

```text
dotfiles/
├── README.md
├── PLAN.md
├── Brewfile
├── .chezmoiroot
├── home/
│   ├── .chezmoi.toml.tmpl
│   ├── .chezmoiignore
│   ├── dot_agents/
│   ├── dot_pi/
│   ├── dot_codex/
│   └── dot_config/
│       └── herdr-app/
├── scripts/
└── docs/
```

- [x] 用 `.chezmoiroot` 將部署來源設為 `home/`。
- [ ] 只加入已檢查嘅檔案，保留所需檔案權限同 symlink 類型。
- [ ] 初始化只詢問必要嘅機器差異，避免固定 username 同 hostname。
- [x] 將工具安裝同設定部署分成清楚步驟，執行 scripts 前可以預覽。
- [ ] 為安裝 scripts 設定合適執行時機，重複執行唔會產生重覆資料。
- [ ] 文件列明需要先登入或手動完成嘅外部步驟。

完成條件：repo 有可檢閱嘅來源檔、templates、安裝方法同預期部署 diff。

## 第 6 階段：隔離驗證

- [x] 使用臨時 HOME、獨立 chezmoi 設定同狀態測試，目的地指向隔離目錄。
- [x] 第一輪只測試產生設定同檔案部署，停用會安裝套件或更改系統嘅 scripts（目前無自動安裝 scripts）。
- [ ] 驗證 JSON、TOML 同其他設定格式，檢查 symlinks 同必要資源。
- [ ] 檢查來源及產物有冇無意包含 secrets、本機身份或歷史資料。
- [ ] 測試本機差異資料，確認路徑可以正確產生。
- [x] 重複套用，確認第二次冇意外改動（目前已納入嘅來源）。
- [ ] 另外檢查 scripts 嘅觸發條件、失敗處理同重複執行行為。

完成條件：有實際驗證結果同完整預期 diff。隔離部署通過唔當作 app 實際載入已驗證。

## 第 7 階段：本機分批試用與第二部 Mac 驗證

- [ ] 套用前展示新增、修改、移除檔案清單，指出仍未確認嘅項目。
- [ ] 備份所有將被修改嘅檔案、權限同 symlinks，記錄回復步驟。備份放喺部署範圍之外。
- [ ] 確認相關 app 有冇需要先關閉，避免 app 寫回舊設定。
- [ ] 先套用共用 skills 同 instructions，再驗證載入。
- [ ] 分別套用 Pi 同 Codex 設定，驗證啟動、MCP、extensions 同 hooks。
- [ ] 套用 herdr-app 三個位置，驗證 layouts、mods 同重啟後嘅保存行為。
- [ ] 驗證工具安裝流程、runtime 啟用同項目要求。
- [ ] 喺另一部 Mac 驗證 clone、初始化、安裝、各自登入同套用流程。

完成條件：每批設定喺實際 app 正常使用，並有可操作嘅回復方法。未有第二部 Mac 可測時，明確列為未完成驗證。

## 第 8 階段：日常操作與舊環境清理

- [ ] 寫低修改來源、預覽、套用、commit、push 同其他機更新嘅流程。
- [ ] 說明直接喺 app 改設定後，點將變更收返入 chezmoi。
- [ ] 說明新增 skill、Pi extension、herdr-app mod 同 layout 嘅處理方法。
- [ ] 說明 app 或 plugin 升級後點重新檢查設定格式。
- [ ] 環境穩定後，另外列出舊套件、舊 runtime 同遺留 links 嘅清理候選。
- [ ] 每項清理列出依賴、用途、影響同恢復方法，再決定是否移除。

完成條件：可以按文件維護同重建環境，清理結果有依據。

## 執行次序與決策

先完成第 1 至 5 階段，產出可檢閱嘅改動，再做隔離驗證同本機套用。遇到可以安全決定嘅實作細節，由 agent 處理並記錄原因。

涉及缺失資料、無法判斷嘅 skill 去留、登入操作、項目指定 runtime 版本，或實際套用時嘅重大衝突，先列出具體選項再決定。唔會為咗遷移而自行移除舊套件、永久刪除資料或發佈 repo。

## 參考文件

實作時重新確認相關工具版本同官方文件：

- [chezmoi 日常操作](https://www.chezmoi.io/user-guide/daily-operations/)
- [chezmoi 多機差異](https://www.chezmoi.io/user-guide/manage-machine-to-machine-differences/)
- [chezmoi source directory](https://www.chezmoi.io/user-guide/advanced/customize-your-source-directory/)
- [chezmoi macOS 指引](https://www.chezmoi.io/user-guide/machines/macos/)
- [Homebrew Bundle](https://docs.brew.sh/Brew-Bundle-and-Brewfile)
