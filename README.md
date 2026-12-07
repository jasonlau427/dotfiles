# Mac dotfiles（準備中）

本 repo 使用 chezmoi；`.chezmoiroot` 指向 `home/`。可攜設定、74 個已審查來源及授權嘅 skills、Codex `compress`、15 個 Herdr mods（包括 Workspace Launcher）同 EVA 資源可透過 chezmoi 正常預覽及同步；未受管理嘅檔案不會被刪除。15 條 Pi skill 相對連結只在目標存在或本次將建立時部署；EVA layout 需 Herdr 自帶 mods 齊備。

Shell 及 Codex instructions 用標記區塊或受管理 include 保留原有內容；Pi JSON 同 Codex TOML 只管理指定欄位，保留其他欄位。Pi 本機額外 packages 會保留：因此從來源移除一個 package **不會**自動從現有機器移除，需另行處理；同一 npm package 嘅版本規格衝突時會停止並要求人工審閱。局部合併嘅其他欄位亦一樣：由來源刪除欄位會停止管理佢，不會自動刪除目標已有值。Codex TOML 受管理欄位帶 inline comment 時會停止，需手動審閱。`.chezmoiignore` 跳過現有 symlink／非普通目標，檢查並非原子操作。上述合併可能重排 Pi JSON，`chezmoi diff` 可能因此顯示私人設定或 secrets，切勿公開貼上完整輸出。現有 shell 內容仍會執行；共用設定會偵測已初始化嘅 Homebrew、nvm、RVM、Zoxide 同 Starship，但依賴各工具目前嘅環境變數或函數名稱，並不能識別所有自訂初始化方式。部署前仍須審閱載入順序及 diff。tmux、tmuxinator 同 TPM 不再由 repo 安裝或管理；現有本機設定和套件不會被移除。其餘工具自管或未確認授權嘅 skills、登入及機器狀態不納入；詳見 `docs/PLAN.md`、`docs/inventory.md`。唔好視為完整環境重建。

## 預覽與部署

先審閱 `Brewfile`；喺已安裝 Homebrew 嘅新機，可另行執行 `brew bundle --file=Brewfile --no-upgrade`。清單包括 Codex CLI 同 Herdr casks，會安裝套件及 apps，並非 chezmoi 自動執行。版本未鎖定；已有 Codex 或 Herdr app 嘅機器須先檢查安裝來源及衝突，唔好為覆蓋而使用 `--force`。Node、Python 同 JDK 版本依各專案要求另行安裝；Maven 唔會指定 JDK。

Runtime 例子（按各專案要求，唔會自動執行）：

```sh
# 當前 shell 載入 Homebrew 嘅 nvm；每個新 shell 需再載入或自行設定初始化。
. "$(brew --prefix nvm)/nvm.sh"
nvm install 24.18.0
nvm use 24.18.0
# 審閱後喺新機安裝目前本機版本嘅 Pi（可自行選其他版本）：
npm install -g --ignore-scripts @earendil-works/pi-coding-agent@1.8.0
# Python 版本按專案需要指定：
uv python install 3.12.2
```

Pi 上述 npm 安裝方式依賴該 Node 版本；切換 nvm 版本後可能要重新安裝。若已有 Pi，先檢查現有安裝來源及 PATH，唔好疊加。安裝及登入需另行確認。

本機頂層專案標記曾見 Node 24.18.0、16 同 Java 11；並非完整專案掃描。新機可評估官方 Homebrew cask `zulu@11`；本機已有來自第三方 tap 嘅 Zulu 11，可能與官方 cask 管理相同套件，唔好直接疊加安裝。先按專案選擇及安裝 JDK，再以 `java -version`、`mvn -version` 核對 Maven 實際使用嘅 JDK；唔好假設 Maven 會自行選版本。其他現有 runtimes、Yarn、Ant 同 apps 不在此自動安裝或移除。

clone repo 後，安裝 chezmoi，並參考以下指令：

```sh
chezmoi --source "$PWD/home" --destination "$HOME" diff
# 確認 diff 同備份後先執行：
chezmoi --source "$PWD/home" --destination "$HOME" apply
```

以上指令只為該次執行指定來源；請喺 repo 根目錄執行。使用已有 chezmoi 設定前，先確認現有設定同目的地。套用前應關閉相關 app，並重新檢查 diff；來源會將 `.agents`、`.agents/skills`、`.pi`、`.pi/agent`、`.pi/agent/skills`、`.pi/agent/extensions`、`.codex`、`.config`、`.config/herdr-app`、`.config/herdr-app/layouts`、`.config/herdr-app/mods` 同 `.config/herdr-app/themes` 目錄權限設為 0700，可能影響需要其他使用者讀取嗰啲目錄嘅工作流程。`.codex/skills` 目錄則設為 0755；其上層 `.codex` 設為 0700，但如果目標原本設定更嚴格，目錄自身權限會放寬。`lstat` 排除依賴預覽／套用期間檔案狀態不變，並非原子操作；避免同時執行其他設定管理程式。新機 shell 預設包含已篩選 aliases 同部分 runtime；仍需自行安裝所需 runtime。Python 版本管理使用 uv；共用 shell 設定不會初始化 pyenv 或 Conda。其他原有 PATH 同 JDK 設定需另行審閱合併。Codex 預設 model 為舊機所用嘅 `gpt-6.1-sol`；如新機帳戶或版本不支援，須先修改該項。Codex 0.174.0 嘅 `multi_agent` 旗標已 deprecated，但 V1 fallback 預設仍啟用；新機設定不再顯式設定該旗標，版本更新時應重新確認預設值。Codex 既有 `config.toml` 只更新 repo 指定欄位，並保留其他 TOML 欄位；帶 inline comment 嘅受管理欄位會停止並要求人工處理。新建嘅 Pi settings 記錄未鎖版本套件同本機 subagent model／extension 選擇；新機須具備相應 provider 帳戶、model 權限及 packages，否則個別 subagent 可能無法啟動。Pi 可能在啟動時安裝第三方套件；Impeccable launcher 首次執行亦可能下載工具，需先審閱。登入、憑證、信任設定及 app 實際啟動需要各機手動處理。

## 備份及回復目前管理範圍

套用前先關閉相關 app，喺家目錄以外建立私有備份。以下按當刻 `chezmoi managed` 列出每個目標，記錄原本存在與否，並用非遞迴 tar 保存每個已存在嘅受管理檔案、目錄權限及 symlink；亦包括受管理嘅 skill／mod 檔案。備份可能含私人資料，唔好放入 repo；`/private/tmp` 可能被系統清理。檔案名含換行時呢個方法不適用。喺 repo 根目錄執行：

```sh
backup=$(mktemp -d /private/tmp/dotfiles-backup.XXXXXX) || exit 1
chmod 700 "$backup"
chezmoi --source "$PWD/home" --destination "$HOME" managed > "$backup/managed" || exit 1
while IFS= read -r path; do
  if [ -e "$HOME/$path" ] || [ -L "$HOME/$path" ]; then
    printf '%s\n' "$path" >> "$backup/present"
  else
    printf '%s\n' "$path" >> "$backup/absent"
  fi
done < "$backup/managed"
if [ -s "$backup/present" ]; then
  tar -C "$HOME" --no-recursion -cpf "$backup/files.tar" -T "$backup/present" || exit 1
  chmod 600 "$backup/files.tar"
  tar -tf "$backup/files.tar" > "$backup/archived" || exit 1
fi
printf '備份位置：%s\n' "$backup"
```

回復時先停止 Pi 同 Codex；如有 `files.tar`，先預覽 `tar -tf "$backup/files.tar"`，再用 `tar -C "$HOME" -xpf "$backup/files.tar"` 還原（包括目錄權限；備份不遞迴複製目錄）。對 `absent` 清單，逐個檢查檔案及 symlink 是否本次部署產生、之後有否新增資料；確認毋須保留才手動刪除。原本不存在嘅目錄只可在確認已清空後用 `rmdir` 移除。還原後暫勿再執行 `chezmoi apply`，否則會重新部署。

## 重建工具管理嘅整合

- Herdr **Workspace Launcher** 從當前 Git 專案根目錄（非 Git 目錄則從目前目錄）讀取 `.tmuxinator.yml`，預覽後喺本機 Herdr space 開 tabs、panes 同執行命令，無須安裝 tmux 或 tmuxinator。它只支援該格式嘅一部分；不支援 ERB、YAML aliases／anchors 等，`on_project_exit` 不會執行。repo 不同步專案配置，請自行喺各專案準備及審閱；只喺信任該檔案及命令時先按 Run。啟動失敗時部分 tabs 可能已建立；重新執行前請檢查。
- `~/.codex/hooks.json` 混合多個工具生成嘅 hooks；唔直接複製舊機路徑。安裝 context-mode 後，先用 `context-mode setup --dry-run --agents codex` 預覽；確認改動後再按該工具指示執行 setup。官方說明：[Codex 安裝](https://github.com/mksglu/context-mode/blob/main/docs/install/codex.md)。Orca hooks 同 Pi extensions 由 Orca 自己管理，安裝 Orca 後按其指示重建。本機尚有 Clawd on Desk、Rex 同 Impeccable hooks：前兩者依賴各自 app，應按各 app 文件審閱同重建；Impeccable 的 PostToolUse hook 執行專案內 `.agents/skills/impeccable/scripts/hook.mjs`，可能執行專案提供嘅程式，唔會自動複製，需自行判斷信任及相容性。
- Worktrunk 已列入 `Brewfile`；安裝後可先審閱 `wt config plugins pi install` 將做嘅事，再自行執行以重建 Pi activity extension。此步會修改 Pi 設定，唔由 chezmoi 自動執行。
- `~/.codex/rules/default.rules` 係命令許可決策，含本機路徑；不複製到另一部機，按需要在該機重新批准。
- `~/.config/herdr-app/shared.json` 混有面板、命令及執行狀態，暫不自動複製；啟動 Herdr 後手動選 EVA layout；已篩選嘅共用 command 為 `Run Prod` → `npm run prod`，可按需要在新 space 重新建立。舊機 `eva.signal` 為 `true`；EVA layout 同 mods 已在 repo 準備。
- Codex `compress` 依賴外部 `claude` CLI，會覆寫用戶指定嘅目標檔案並建立備份；使用前先審閱其程式及依賴，唔會自動執行。來源比對見 `docs/sources.md`。
- `gh-accounts` 同 `visual-evidence` 未確認可公開再分發；如果兩部機之間嘅私人複製符合其授權，可喺新機使用以下指令（先將 `OLD_MAC` 換成已設定 SSH 嘅舊機名稱）。指令遇到既有目標或 symlink 會停止，不會覆蓋：

```sh
mkdir -p "$HOME/.agents/skills"
for skill in gh-accounts visual-evidence; do
  target="$HOME/.agents/skills/$skill"
  if [ -e "$target" ] || [ -L "$target" ]; then
    printf '已存在，跳過：%s\n' "$target"
  else
    rsync -a "OLD_MAC:.agents/skills/$skill" "$HOME/.agents/skills/" || break
  fi
done
```

此私人複製方法未實機測試；SSH 登入及舊機檔案讀取權限須自行設定。

## EVA 字體

`eva-agents` 使用 Digital-7 Mono；字體只聲明免費供個人使用，未確認再分發權利，因此不放入呢個公開 repo。另一部個人 Mac 需透過合法來源自行安裝，或透過私人途徑自行複製 `digital-7 (mono).ttf` 到其 `~/.config/herdr-app/mods/eva-agents/fonts/`。未安裝時可能會用 fallback 字體。Shippori Mincho 附帶 OFL；來自 Herdr 0.1.12/0.1.16 嘅克隆有 Apache-2.0 許可文本，見 `licenses/` 及 `docs/sources.md`。

## 日常操作

修改 `home/` 來源後先用上述 `--source` 指令預覽，確認及備份後才套用；正常管理嘅設定、skills 及 mods 會顯示差異。EVA layout 僅在所需 mods 就緒時管理；symlinks 同非普通目標會跳過。安裝已審查嘅 skills 或啟動 Herdr 以重建內置 mods 後，重新預覽先可建立相應 links 或 layout；檔案存在不代表內容或版本已驗證。從目標收回修改前先檢查內容有否 secrets、登入、歷史或裝置資料，再使用 `chezmoi re-add`；唔好整批匯入。Commit、push 或其他機更新需由使用者另行決定。
