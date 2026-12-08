# 已觀察嘅安裝來源（唔係自動安裝清單）

資料由本機 skill lock 同 Pi package metadata 讀出；只記來源及版本，冇複製 lock 入面嘅安裝時間、登入或機器狀態。版本係盤點快照，並非所有來源都有可重現嘅 commit。安裝前須重新檢查上游、內容、相依同授權。

## Pi packages

| npm package | 觀察到版本 |
| --- | --- |
| `pi-subagents` | 0.90.0 |
| `context-mode` | 2.2.6 |
| `@dietrichgebert/ponytail` | 5.3.3 |
| `pi-agy-provider` | 1.1.20 |
| `pi-xai-oauth` | 1.7.4 |
| `pi-advisor-flow` | 0.18.1 |
| `pi-web-access` | 0.48.0 |
| `pi-codex-image-gen` | 0.3.2 |
| `pi-skill-palette` | 2.2.0 |

`home/.chezmoitemplates/pi-settings.json` 記錄原有未鎖版本嘅套件來源，唔保證重建上述版本；需要完全重現之前先核實 Pi 支援嘅版本鎖定及升級方式。套件安裝可能執行第三方程式碼；應另行審閱，唔會由本 repo 腳本自動執行。

## Shared skills

Lock 記載 76 項；逐項倉庫、路徑及可用嘅完整 commit 已篩選匯出至 `docs/skill-sources.md`，未輸出安裝時間、來源 URL 憑證或其他 lock 欄位。來源分組如下；冇 commit 嘅來源不等於有固定版本。

| GitHub 來源 | 技能／範圍 | 已記 commit |
| --- | --- | --- |
| `mattpocock/skills` | `domain-modeling`, `grill-me`, `grill-with-docs`, `grilling`, `pr`, `setup-matt-pocock-skills`, `to-spec`, `to-tickets` | `5863806dd4e1`（縮寫，完整值應重新向上游確認） |
| `mattpocock/skills` | `ask-matt` | 未記錄 |
| `backnotprop/pstack` | 大部分 `principle-*`、`tdd`、`teach`、`setup-pstack` 等 | 未記錄 |
| `joel611/skills` | `gh-accounts`, `visual-evidence` | 未記錄 |
| `mastra-ai/skills` | `mastra` | 未記錄 |
| `pbakaus/impeccable` | `impeccable` | 未記錄 |
| `stablyai/orca` | `orca-cli`, `orchestration` | 未記錄 |
| `vercel-labs/skills` | `find-skills` | 未記錄 |
| `vercel/turborepo` | `turborepo` | 未記錄 |
| `wshobson/agents` | `monorepo-management` | 未記錄 |

按用戶選擇保留本機版本，已準備 74 個 skills、652 個檔案：8 個與 lock 所記 Matt Pocock commit 相符；60 個嘅本機檔案逐一對上已記錄嘅上游快照，但上游可能有額外檔案。另有 6 個（`how`、`poteto-mode`、`setup-pstack`、`why`、`impeccable`、`mastra`）與比較過嘅上游快照有差異，保留本機內容，不聲稱原 commit；其 lock 來源有 MIT 或 Apache-2.0 許可。比對結果見 `docs/skill-version-research.md`。已複製精確本機內容、檢查 symlinks 同有限度敏感資料模式，並保留八個可執行檔案屬性；現有目標目錄不覆寫。這不是完整安全審計。對應許可文本見 `licenses/`。

其後按用戶要求，將呢部 Mac mini 現有 Impeccable 完整同步至 repo：launcher `scripts/VERSION` 為 `0.1.33`，共 69 個檔案（較之前增加 6 個）。保留本機內容及可執行屬性，未宣稱對應某個上游 commit；前述 Impeccable 上游比對屬更新前快照。更新前已檢查 symlinks 及有限度敏感資料模式，唔代表完整安全審計，亦未執行 launcher。

`statechart` 包含可與上游快照比對嘅 `.out`／`.exit` 測試語料，屬軟件測試 fixtures，不是使用者對話或 shell history。Impeccable launcher 首次執行可能下載工具；Mastra 同其他 skills 亦可能執行外部命令，未於本次執行。

餘下 lock 內 `gh-accounts`、`visual-evidence` 來源 `joel611/skills` 未找到再分發許可，不複製或以新版取代。`ctx-doctor`、`ctx-stats`、`ctx-upgrade`、`orca-computer-use`、`rex` 五個不在 lock；它們係工具提供嘅 discovery stubs，應由原工具重建而非當自訂來源複製。`rex` stub 記載可使用 `rex skill setup`；只作手動候選，未執行。

## Pi RTK extension

`home/private_dot_pi/private_agent/private_extensions/private_rtk.ts` 按用戶要求同步自呢部 Mac mini 嘅 `~/.pi/agent/extensions/rtk.ts`，保留本機 type-only imports／type guard、RTK 不可用時嘅 UI 狀態提示及 OMP 相容註解。屬本機快照，未核實對應嘅上游 commit；需要 PATH 上有相容版本嘅 `rtk`。同步唔會安裝或執行 extension。

## Codex compress skill

本機 `~/.codex/skills/compress` 八個檔案中，七個 Python 檔與 [`dimitriosg/caveman-claude`](https://github.com/dimitriosg/caveman-claude/tree/84cc3c14fa1e10182adaced856e003406ccd250d/caveman-compress) 該快照逐檔相符；`SKILL.md` 有本機差異。上游係 MIT，許可文本見 `licenses/caveman-claude-MIT.txt`；呢個比對唔證明安裝時嘅確切版本。按用戶決定保留八個本機檔案，現有目標目錄不覆寫。該 skill 會呼叫 Claude CLI 同改寫使用者指定檔案，未執行或做完整安全審計。

## 失效 Pi links

19 個失效名稱均不在現有 lock。只讀查詢 `mattpocock/skills` 目前 tree `e4d08bbd9e963d9c2ffabefe892a6b2e7f3d1ed1`，找到以下**同名候選**，不證明係原本來源，亦未審查版本或安全性：

- `skills/engineering/`：`code-review`, `codebase-design`, `diagnosing-bugs`, `improve-codebase-architecture`, `prototype`, `research`, `triage`, `wayfinder`, `wizard`。
- `skills/productivity/`：`handoff`, `to-questionnaire`, `wait-what`, `writing-for-agents`。
- `cavecrew`, `caveman`, `caveman-commit`, `caveman-compress`, `caveman-review`, `computer-use`：上述 tree 冇同名候選，來源仍未確認。

用戶其後授權移除上述 19 條失效 symlinks；已備份後移除，沒有刪除 skill 內容。唔重新部署或修復上述 links，直到來源同目標內容核實；不會憑同名推斷等價。

## herdr-app mods

Herdr.app 為 0.1.20；其本機 `AGENTS.md` 說明 shipped layouts/mods 會由 app 更新及覆寫，`installed.json` 記錄 24 個 shipped mod 及 `main`、`terminals`、`win98` 三個 shipped layouts。應由 app 自行重建，唔同步當前副本。

38 個 mod 目錄各有 `mod.json` 同 `main.js`，其餘 14 個不在 shipped 清單，視為自訂／外來 mods。其中 `eva-agents`, `eva-changes`, `eva-chrome`, `eva-files`, `eva-pane`, `eva-spaces`, `eva-status`, `eva-tabs` 嘅 manifest 標示由其他 mod 嘅 `0.1.12` 複製；`tabs-command-runner` 標示由 `tabs` 嘅 `0.1.16` 複製。其餘未提供 `cloned_from`。已按現有文件、路徑、symlinks、依賴及有限度敏感模式篩選，準備 14 個 mod 嘅 126 個檔案；不複製自動生成嘅 `gpui-kit.d.ts` 或 Digital-7。現有一般檔案由 chezmoi 管理；未受管理檔案不刪除，symlink／非目錄目標會跳過。`eva-chrome` 有 GitHub 網絡程式碼，部分 mods 可執行命令；語法檢查不等於安全審計，app 會執行呢啲程式。`eva.json` 依賴多個 EVA mods、Herdr 自帶 mods、wallpaper 同 `themes/eva.json`；layout 只有自帶 mods 已存在、既有自訂 mods 具備基本入口時才啟用。路徑存在不代表版本或功能正確。

後來加入用戶新製作嘅 `workspace-launcher`：包括 `mod.json`、三個 JavaScript 檔、`jsconfig.json` 及內嵌 YAML bundle 與其 ISC 許可文本，共 7 檔；省略 Herdr 自動生成嘅 `gpui-kit.d.ts`。bundle 上游精確版本及建置來源尚未確認。啟動時會執行專案 `.tmuxinator.yml` 中已預覽嘅命令，只應使用可信任嘅設定。對 parser、preview 同模擬 CLI launch 有隔離測試，並非完整安全審計。

Herdr 上游 `herdrdev/herdr-app` 嘅 v0.1.12（`4aa346074994`）及 v0.1.16（`034f8b85f7e6`）使用 Apache-2.0；克隆來源記錄如上，許可文本見 `licenses/herdr-app-APACHE-2.0.txt`。不在 shipped 清單不代表已驗證全部自訂程式嘅原始作者或相容版本。

`eva-agents/fonts/digital-7 (mono).ttf` 內嵌聲明為 personal-use freeware，商用需聯絡版權人；未找到允許再分發條款，不納入 repo。另有 Shippori Mincho fonts 附 OFL，仍需連同 mod 整體及其他素材確認授權。純文字檔初步掃描未發現常見 token、私鑰、絕對使用者路徑或電郵，但掃描不足以證明無 secrets；36 個 JavaScript 檔通過語法解析，SVG 通過 XML、外部引用及 script 檢查；沒有執行 mods。
