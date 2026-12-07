# 本機部署預覽

此頁保留之前已獲批准並套用嘅快照。後續新增嘅來源尚未部署；每次部署前須重新預覽 diff。（快照）

只讀預覽：隔離 chezmoi v2.74.2 嘅 config、cache 同 HOME，明確指定 source 為 `home/`，destination 指向本機家目錄；未執行本機 apply。以下係當時完整 diff，套用前必須重新執行 `chezmoi --source "$PWD/home" diff`，因目標及動態條件可能改變。

```diff
diff --git a/.agents b/.agents
old mode 40755
new mode 40700
diff --git a/.agents/skills b/.agents/skills
old mode 40755
new mode 40700
diff --git a/.codex b/.codex
old mode 40755
new mode 40700
diff --git a/.config b/.config
old mode 40755
new mode 40700
diff --git a/.config/herdr-app b/.config/herdr-app
old mode 40755
new mode 40700
diff --git a/.config/herdr-app/layouts b/.config/herdr-app/layouts
old mode 40755
new mode 40700
diff --git a/.config/herdr-app/mods b/.config/herdr-app/mods
old mode 40755
new mode 40700
diff --git a/.config/herdr-app/themes b/.config/herdr-app/themes
old mode 40755
new mode 40700
diff --git a/.pi b/.pi
old mode 40755
new mode 40700
diff --git a/.pi/agent b/.pi/agent
old mode 40755
new mode 40700
diff --git a/.pi/agent/extensions b/.pi/agent/extensions
old mode 40755
new mode 40700
diff --git a/.pi/agent/skills b/.pi/agent/skills
old mode 40755
new mode 40700
```

用戶確認後，以上十二個目錄權限變更已於本機套用；套用後 diff 空白。現有 create-only 檔案、skills links 同 EVA 資源沒有覆寫，Pi instructions 內容不變。目錄收緊權限可能影響其他用戶或服務。新機目標不存在時 diff 會不同，並視乎 skill 同 EVA mod 依賴是否已存在而改變。
