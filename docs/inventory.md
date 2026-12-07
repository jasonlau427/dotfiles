# 只讀盤點與處理清單

盤點為執行時快照，冇輸出憑證值或複製歷史。未列明可部署嘅項目均保留原狀。

| 項目 | 決定及原因 |
| --- | --- |
| Repo / chezmoi | 原本未有 chezmoi source；PATH 無 chezmoi，亦無 `~/.config/chezmoi/chezmoi.toml`。不能因此推斷不存在其他格式或位置嘅設定。現有 source 只放經篩選嘅內容。 |
| App 版本 | Pi 1.8.0、Codex CLI 0.174.0、Herdr 0.1.20、RTK 1.2.0。版本為本機快照；新機套件未鎖版本。Pi 官方 npm 安裝方法已記錄並以本機版本為示例，未實際安裝。 |
| Pi `AGENTS.md` | 直接同步；內容只有一般開發規則。 |
| Pi `settings.json` | 原檔含 `deviceId`、packages、provider/model、extension 狀態；以 chezmoi modify template 更新共用欄位及 subagent models／overrides，保留其他欄位及額外本機 packages；兩個 extension 路徑按目標 HOME 產生。從來源移除 package 不會自動移除目標額外 package。新機須具備所需 provider 帳戶、model 權限及 packages。 |
| Pi `mcp.json`、extensions | MCP 只管理 `context-mode` 命令與參數，保留其他 servers；`rtk.ts` 已審查及改為一般管理，依賴 RTK >= 0.23 同 Pi API。`subagent/config.json` 只更新四個並發限制，保留其他欄位。Orca extensions 由 Orca 管理，Worktrunk 可由 `wt config plugins pi install` 重建；不直接複製工具生成嘅 extension。其餘設定尚待審查。 |
| Codex `AGENTS.md`、`config.toml`、hooks、rules、keybindings | keybindings 全檔管理；instructions 用標記區塊更新並保留其他內容；config 只更新 model、reasoning、personality、hooks 及 js_repl，移除 deprecated multi_agent。原 config projects 同本機路徑等其他欄位保留；受管理欄位有 inline comment 時停止，不自動刪除註解。hooks 檔同 rules 由工具／本機管理；instructions 依賴 RTK。 |
| 共用 skills | `~/.agents/skills` 有 81 個實體目錄；lock 有 76 個 entries，全部有對應目錄。`ctx-doctor`, `ctx-stats`, `ctx-upgrade`, `orca-computer-use`, `rex` 不在 lock。來源摘要見 `docs/sources.md`；76 個 lock entries 其中 68 個未記 commit。只讀比較多個上游快照後，部分 skills 嘅現有檔案可逐一匹配，但上游可能有額外檔案，不能以此推斷原始安裝版本；詳見 `docs/skill-version-research.md`。已準備其中 74 個本機版本（646 個檔案），其中 68 個已作上游逐檔比對，另有 6 個保留與快照不同嘅本機內容；相關來源提供 MIT 或 Apache-2.0 許可。餘下 7 個未納入；已納入嘅檔案正常管理，其他檔案不刪除，symlink 跳過。 |
| Pi skill links | 初步盤點有 34 個相對 links，其中下列 19 個失效且不在現有 lock。經用戶授權，已備份並移除該 19 條失效 symlinks，沒有刪除 skill 內容；重新檢查剩餘 15 條均有效。已準備該 15 個名稱嘅相對 links，只在 link 不存在、目標已存在或會由本次部署建立時建立。 |
| Codex skills | `compress` 八個本機檔案已準備；七個 Python 檔與 MIT 上游快照一致，`SKILL.md` 有差異，見 `docs/sources.md`。已納入嘅檔案正常管理，其他檔案不刪除。`.system` 同工具管理內容保留本機；`ctx-doctor`、`ctx-stats`、`ctx-upgrade` 與共用目錄同名但內容不同，由工具重建，不覆蓋。 |
| herdr `shared.json` | layout 為 EVA，另有按 space ID 記錄嘅顏色、面板、commands、按機器記錄嘅 agent 安裝狀態；保留本機、不部署。新機使用已準備嘅 EVA layout 後手動選擇及配置 commands。 |
| herdr layouts | 4 個 JSON 可解析；`main`、`terminals`、`win98` 由 Herdr 自行重建，`.state` 屬本機狀態。自訂 `eva` layout、preview 及 `themes/eva.json` 為一般管理；layout 需要 Herdr 自帶 mods 就緒及現有自訂 mods 有入口。 |
| herdr mods | 38 個目錄各有 `mod.json` 同 `main.js`，其中 24 個為 Herdr 記錄嘅 shipped mods；原有 14 個自訂／外來 mods 及新製作嘅 Workspace Launcher 已納入一般管理；未受管理檔案不刪除。Workspace Launcher 讀取專案 `.tmuxinator.yml` 並執行其中命令；只應使用可信設定。用戶表示已試用，但未由本次測試驗證 UI 或做完整安全審計；Digital-7 字體因再分發授權未明需另外私人安裝。 |
| Credentials、登入、信任、sessions、logs、history、cache、資料庫 | 本機保留，不匯入。 |
| Homebrew | 195 formulae、6 casks；`Brewfile` 列基本候選工具（包括 Worktrunk）及重建此設定所需嘅官方 `codex`、`herdr-app` casks；版本未鎖。Codex 本機由 cask 安裝；Herdr 本機 app 非該 cask 管理，舊機可能衝突，不應強行覆蓋。未安裝、升級或移除任何東西。 |
| JS / TS | nvm 安裝多個 Node 14–24；現用 Node 24.22.1，pnpm 12.4.2，Yarn 1.22.19。Homebrew Node 26.5.0 由已安裝 `agent-browser` 同 `firebase-cli` 依賴，不能當成 nvm 完全取代。Yarn 暫不放共用清單；不移除本機套件。 |
| Python | 用戶已移除 pyenv 同 Miniforge／Conda；uv 仍在，且已安裝獨立 Python 3.12.2。`~/.python-version` 指定 3.12.2，uv 亦可使用此版本標記；目前直接執行 `python3` 指向 Homebrew Python 3.14.5，唔會自動指向 uv Python。`~/.conda/environments.txt` 仍存在，未讀取或刪除。頂層項目未見 `.python-version`，不足以排除巢狀項目或 notebooks 依賴。Brewfile 暫以 uv 為新機候選，不改動現有工具。 |
| Java | 有 JDK 8、11（兩款）、17、21、23；目前 Java 21，Maven、Ant 均已安裝。頂層一個 Maven 項目指定 Java 11；已確認官方 Homebrew cask `zulu@11` 可供新機候選，但本機既有第三方 tap `mdogan/zulu/zulu-jdk11` 不受 Homebrew 信任，未改信任設定。兩者可能管理同一系統套件，不能在舊機直接當成無衝突替換；故不自動加入 Brewfile 或安裝。 |
| Shell | 已準備由 chezmoi 管理並在現有 `.zprofile`／`.zshrc` 加入 include 嘅共用設定，處理 Homebrew、nvm、pnpm、zoxide、starship、fzf 同 aliases；按用戶選擇不再初始化 pyenv；Starship 為一般管理。按用戶選擇，tmux 設定同 tmux／tmuxinator 套件候選已由 repo 移除；不移除本機工具或設定。保留現有 shell 內容，不強制 JDK 版本或複製機器路徑；共用設定偵測已初始化嘅工具，但對非標準初始化不保證有效，仍需審閱。已抽出 Bash 使用嘅 nvm、RVM 同 Android SDK 初始化；不再初始化 Conda 或 pyenv，亦不複製舊機 Maven 絕對路徑。實際登入 shell 載入順序同 PATH 衝突未核實。 |
| 項目版本標記 | 只掃描 `~/Documents/projects` 下 37 個直接子目錄嘅根目錄：1 個 `.nvmrc` 同 2 個 `.node-version`，值分別有 24.18.0 同 16；1 個 `pom.xml` 有 `java.version` 11。未掃描巢狀項目，未檢查額外 Maven profiles 或變數展開。 |

已備份並移除嘅失效 links：`cavecrew`, `caveman`, `caveman-commit`, `caveman-compress`, `caveman-review`, `code-review`, `codebase-design`, `computer-use`, `diagnosing-bugs`, `handoff`, `improve-codebase-architecture`, `prototype`, `research`, `to-questionnaire`, `triage`, `wait-what`, `wayfinder`, `wizard`, `writing-for-agents`。

## 驗證（本次）

- 下載官方 chezmoi v2.74.2 至臨時目錄，按 GitHub release 提供嘅 SHA-256 驗證；無安裝到系統。
- 隔離 HOME、config、cache 及目的地：測試空目標、既有檔案及 skill 目錄、懸空 symlinks、可用 skill 目標、新建及已有 EVA mods；JSON/TOML 格式及 36 個 Herdr JS 語法解析通過，兩次 apply 後 diff 空白。126 個已篩選 mod 來源同本機對應檔案 hash 相同；省略 Digital-7 同自動產生嘅型別宣告。
- 歷史測試曾保護所有 create-only 檔案；其後改用一般管理及局部合併。新隔離測試涵蓋來源更新、保留其他設定及存活／懸空 symlinks；`lstat` 檢查並非原子保證。技能連結只在目標存在時建立；EVA layout 僅在依賴齊備時建立。
- 用戶確認後，已備份並套用本機 HOME 嘅十二個目錄由 0755 收緊至 0700；套用後 diff 空白，備份涵蓋嘅檔案內容、權限及 symlinks 不變。其他本機用戶或服務可能受目錄權限影響。
- 無自動安裝 script；已測 `.chezmoiignore` template，但不能當成已驗證被排除內容或 app 真正載入。
- 重現測試：`CHEZMOI=/path/to/chezmoi python3 tests/test_isolated.py`、`CHEZMOI=/path/to/chezmoi python3 tests/test_managed_updates.py`、`python3 tests/test_backup.py`、`python3 tests/test_skill_sources.py`、`python3 tests/test_staged_skills.py`、`python3 tests/test_herdr_sources.py`。Brewfile 通過 `ruby -c`；來源通過有限度 secret、絕對 home 路徑及 `deviceId` 模式掃描，並非完整秘密掃描。
- Bash／Zsh、Starship、Codex `compress`、Pi subagent、skills 及 mods 已改為一般管理或局部合併；仍須另行預覽及確認後才部署。tmux 同 TPM 現已移出管理範圍；隔離測試應確認本機既有 tmux 設定不受影響。
- 用戶確認兩部 Mac 只作個人用途；GitHub repo 為公開，Digital-7 不複製入 repo，另一部機需私人安裝。
- 公開前補充掃描 841 個文字檔，涵蓋常見私鑰、token、secret assignment、使用者 home path 及本機身份模式；命中只見公開 repo 名、測試用偵測模式及 `/Users/you` 範例。兩個 PNG 無文字或 EXIF chunks；字體及其他 binary 未做完整內容審核。此掃描不能證明冇 secrets，亦未做完整程式安全審計。
- 按用戶同意進行有限度本機 app 啟動驗證：Pi 1.8.0 喺禁網、受保護套件目錄、無持久 session 嘅 subprocess 成功回應 RPC，列出 86 個 extension commands 同 92 個 skill commands；冇送模型 prompt。Codex 0.174.0 喺禁網 subprocess 成功完成 app-server initialize，但本機設定報 `[features].multi_agent` 已 deprecated。隔離測試確認移除該行前後 V1 fallback 都啟用、V2 都停用，移除後初始化警告消失；repo 新機設定已移除；用戶確認後，本機設定亦只移除同一行，其他內容、0600 權限及 extended attributes 已核對不變。私人備份位於 `/private/tmp/dotfiles-codex-backup-6yb1p3u_/config.toml`，系統可能清理；回復可用 `cp -p` 複製到 `~/.codex/config.toml`。此結論只適用於該版本及測試設定，升級前需再審閱。Herdr 進程正運行，設定選 EVA，相關 layout、theme、preview、兩個 EVA mod 入口存在；冇驗證 UI 渲染或 mods 執行。
- 先前本機只讀 diff 曾有 184 個目標；其後移出 tmux 並加入 Workspace Launcher，該快照已過時。部署前必須重新預覽，diff 可能包含私人資料。
- Shell 初始化新增偵測，隔離測試模擬既有 `.zshrc` 先載入 `.bash_profile`，驗證既有本機 hook、nvm、Zoxide 及 Starship 各執行一次；另測新機、重複載入及 Homebrew，並確認不呼叫 pyenv 或 Conda。依賴工具現有函數名稱，未實測用戶實際登入 shell 或所有自訂初始化。
- 未驗證 app 全部功能、登入及 provider、第二部 Mac、完整秘密掃描、跨機路徑變化或 Homebrew 安裝。
