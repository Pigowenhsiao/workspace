# Cron Handover — Vault Defrag 2026-12-06

<!-- project: github.com/Pigowenhsiao/workspace -->

## Goal
對 `/home/pigo/Documents/Pigo_Obsidian` 執行五階段深度整理（defrag）：盤點結構與分類、深度審查（死鏈 / frontmatter / 重複 / tag）、修補 Low-risk 破損、輸出報告，並對 Vault 與 Agent 兩個 trusted repo 做 git 維護與 push。

## Current State
- ✅ Phase 1 結構探測：20,200 檔 md；vault root staging 僅 `.path-config.json`；命名異常 0；source-type 殘留 12 處
- ✅ Phase 2 分類掃描：Inbox 209 檔；source_url 重複群 115；byte-identical 重複群 1,252；tag 7,356 unique / 500 變體簇
- ✅ Phase 3 深度審查 + Low-risk 修復：**191 條索引死鏈修復（644 → 453，−29.7%）**、**9 檔 frontmatter fence 修復**（破損 12 → 3，剩 3 為假陽性 + 退役區）
- ✅ Phase 4 報告輸出：`12-Meta/health-reports/2026-12-06 — Vault Defrag Report.md`（已 commit + push）
- ✅ Phase 5 Git 維護：Vault `be574f856` push ✅；Agent `c842089348` push ✅；兩 repo 工作樹乾淨、HEAD == origin/main
- ✅ 交接清單：本檔
- ⚠️ 記憶同步：P0/P2 SYNC-OK；**P1 DIFF**（跨主機並陳超集，非本機事實 → 依 Pattern MMMM 未覆寫）
- ⚠️ 備份：`~/.hermes/workspace-backups/20261201_160825` 為最新（本機備份根在 `~/.hermes/`，非 `~/Documents/Backup/hermes/`）
- ✅ Cron 輸出留存：最大 50 檔（門檻 500），無需清理

## Source Chain

### 掃描與驗證
```bash
python3 /tmp/defrag_20261206/scan1.py          # 結構 + 分類（root staging / source-type / frontmatter / dup）
python3 /tmp/defrag_20261206/scan3.py          # 準確 wikilink 稽核（380 個 index 檔 / 20,556 links）
python3 /tmp/defrag_20261206/validate_links.py  # 死鏈主張的檔案系統二次驗證（find 逐一 probe）
python3 /tmp/defrag_20261206/fm_check.py        # frontmatter fence 破損盤點
python3 /tmp/defrag_20261206/fm_classify.py    # 破損型態分類（T0–T4）
```

### 修復
```bash
python3 /tmp/defrag_20261206/repair_fm.py --apply          # 9 檔 frontmatter（先 dry-run）
python3 /tmp/defrag_20261206/apply_strict.py --apply       # 99 條 B-moved 死鏈
python3 /tmp/defrag_20261206/fix_c_archived.py --apply     # 92 條 C-archived 死鏈
python3 /tmp/defrag_20261206/fix_crlf.py                   # CRLF 還原 + 以 byte 模式重套編輯
```

### Git 操作日誌
**Repo A — Vault（`/home/pigo/Documents/Pigo_Obsidian`）**
- `git ls-files -u` → 0（無未解決衝突）
- `git pull origin main --rebase` → 失敗（工作樹有未暫存變更）→ 先 commit 再 pull
- `git add -A` → 37 檔
- `git commit -m "Weekly defrag 2026-12-06: ..."` → `be574f856`（37 files changed, 404 insertions, 197 deletions）
- `git pull origin main --rebase` → `Current branch main is up to date`
- `git push origin main` → `1a47329c7..be574f856 main -> main` ✅

**Repo B — Agent（`/home/pigo/Documents/Agent`）**
- `git ls-files -u` → 0；ahead 6 / behind 0
- `git pull origin main --rebase` → **CONFLICT**（4 檔：2× SKILL.md content、2× `skill-index-2026-12-04-session.md` add/add）
- `git rebase --abort` → 回到乾淨狀態
- `git fetch origin` → ahead 7 / behind 0；`git merge-base --is-ancestor origin/main HEAD` → **true**（遠端已完全包含在我們分支內）
- `git diff origin/main..HEAD` → **純新增**（neat-freak references +1,203 行、SKILL.md +498 行，**0 刪除**）
- `git add -A` → 49 檔；`.gitignore` 補 `herdr-essentials/`（第三方 clone，與既有 `Horizon/`、`spinedigest/` 同類處理）
- `git commit -m "Weekly defrag sync 2026-12-06: ..."` → `c842089348`（49 files changed, 244,154 insertions）
- `git push origin main` → `c8b18f8333..c842089348 main -> main` ✅

### 驗證輸出摘要
```
索引死鏈：644 → 453（−191，−29.7%）
frontmatter 破損：12 → 3
Vault：HEAD be574f856 == origin/main ✅
Agent：HEAD c842089348 == origin/main ✅
```

## Decision Needed

1. **LLM-Wiki-Index 六份分岔無唯一權威**（root 717KB / `99_Maintenance/status/` 829KB / `08-Learning/status/` 120KB / `10-LLM-Wiki/` 42KB / `99_Maintenance/` 577B / 退役區 1.9KB）。**兩個 writer 在寫兩個「權威」副本**（root 與 status/ 兩份都是活躍且 diff 數千行）。需指定唯一權威 + 其餘轉 redirect stub。
2. **`07-Daily/Briefing/2026/{07,08,09,10,11,12}/index.md` 缺檔** — 只有 `05`、`06` 有月度 index，導致 `07-Daily/Briefing/index.md` 的月份連結全死。需決定：由 briefing 產出器每月生成 index，或該檔改用檔案清單。
3. **Inbox 堆積 209 檔** — 沿用 11-12 / 11-13 結論：handle→目的地先例分散，無可安全自動化的路由規則。瓶頸是 taxonomy 不是 triage 頻率。
4. **Tag 體系失控**（7,356 unique / 500 變體簇）— 需定規範 → 批量 normalise 腳本 → intake pipeline 加正規化，三步屬架構決策。
5. **`10-LLM-Wiki/` 四路鏡像** — 1,252 組 byte-identical 重複絕大多數來自 `10-LLM-Wiki/` ↔ `08-Learning/` ↔ `09-Article-Notes/` ↔ `X-Notes/`。唯一權威指定後可一次收斂數百檔。
6. **`10-LLM-Wiki/{log.md,README.md,index.md}`** legacy runtime 殘留 — 歷年同款，需確認是否仍有 runtime 依賴。
7. **6 條守門擋下的死鏈**（未修，需人工裁決）：
   - G3 日期漂移 3 條：`12-Meta/index.md` ×2（`2026-07-13 晚報`）、`12-Meta/inbox-triage/index.md` ×1（`2026-09-13 晚報`）— 實體從未存在
   - G5 URL 碰撞 2 條：`Vault-Tag-Index.md`（Hyper-Extract）、`11-MOC/Index.md`（第一性原理）
   - G1 basename 不符 1 條：`Skills-Library/index.md` 的 `01.2-Functional skill/2026-06-06_PrajwalTomar...`（大小寫）
8. **P1 記憶檔跨主機並陳差異** — repo 副本多出 `/home/x` 主機實測段落 + HF papers pipeline 裁定。屬 Pattern MMMM，非本機事實，本輪未覆寫任何一側。
9. **Agent repo 的 84MB `artifacts/` JSON 產物** — 依 repo 既有慣例（330 個 artifacts 已被追蹤，含上週完全相同的 12-03 批次）隨 `git add -A` 收納。若 Pigo 認為大型產物應 gitignore，需另立決策。

## Recommended Default
發生衝突時**保留兩版、標記需 review**，不做覆蓋或丟棄。
本輪實際採用的預設：守門未通過的連結**寧可保留死鏈也不改**（死鏈是資訊，「改錯指向」是更大破壞）。
跨主機內容分歧方向由**實測 superset 判定**（`'<' = 0` → 單向補齊），不靠 mtime 猜。

## Risks / Do Not Do
- 🚫 禁止刪除 vault 檔案
- 🚫 禁止 force push / 強制覆寫 remote
- 🚫 禁止跳過 conflict review（本輪 rebase 衝突 → abort → 改用 merge 語義驗證，未 `--skip`、未 `--theirs` 覆蓋）
- 🚫 禁止用 `git checkout --theirs` / `--ours` 硬解跨主機 SKILL.md（會抹掉另一台主機的 Pattern 段落）
- 🚫 禁止以未驗證的數字（如本輪第一版「12,807 條死鏈」）驅動批次改寫
- 🚫 禁止在未備份情況下批次改寫；本輪每個被改檔都備份到 `/tmp/defrag_20261206/backup/`
- 🚫 禁止用文字模式寫回 CRLF 檔（Python `open(...,"w")` 會吃掉 `\r\n` → 本輪已實踩並修復，見下）
- 🚫 禁止把第三方 clone 當成 submodule 提交（`herdr-essentials/` → gitignore）

## Next Action

1. **Pigo 裁決 LLM-Wiki-Index 唯一權威** → 下一輪執行「其餘轉 redirect stub」並停止第二個 writer。
2. **補 `07-Daily/Briefing/2026/{07–12}/index.md`**（或改該檔為檔案清單）→ 消除 3 條月份死鏈。
3. **下一輪沿用本輪守門模組** `/tmp/defrag_20261206/guards.py`（解析順序 + G1–G5 守門）；但 `/tmp` 會被清 → 下輪需先複製到 `~/.hermes/skills/neat-freak/scripts/` 或 `~/Documents/Agent/skills/neat-freak/scripts/`。
4. **把本輪兩個新 Pattern 寫入 neat-freak SKILL.md**（見下方 Source Chain 附記），避免下輪重蹈。
5. 觀察 `07-Daily/Briefing/2026/12/` 是否會產生月度 index。

---

## 附記 — 本輪兩個新 Pattern（尚未入 SKILL.md，待寫入）

### Pattern VVVV：wikilink checker 本身會造假死鏈 —— 三個必檢陷阱
第一版掃描器報「12,807 條死鏈」，**其中 12,354 條是假的**：
1. **`.md` 副檔名未剝除** — link target 通常帶 `.md`，vault 索引存的是不含副檔名的路徑
2. **未處理「相對於所在檔案」的解析** — `[[../08-Learning/x]]`、`[[reports/index]]`
3. **path 型 link 不做 basename fallback** — `[[含/的路徑]]` 在 Obsidian 語意下只走 vault-root 解析

**正確判定順序**：剝 `.md` → vault-root 精確命中 → 相對於所在檔案的 normpath 命中 → basename 全庫比對（僅限不含 `/` 的 target）→ 才是 DEAD。
**每個自製 checker 必須先用「已知有效的 link」做負向測試**。

### Pattern VVVV-2：日期 token 抽取必須做月份合法性與前綴邊界檢查
`20\d{2}(?:[-/](\d{2}))?` 會把 `AI-News/2026/2026-07-21` 誤抽成 `2026-20`（`2026` + `/20`）→ 10 條本可安全修復的連結被誤判「日期漂移」而拒修。
**守門規則本身也會造假阻斷；守門誤拒 = 假綠燈的變體**（動作沒做，但報告看起來像「已審查、無問題」）。

### 附：CRLF 事故（Pattern SS 家族）
第一版修復用 `open(p,"w")` 寫回，**把 5 個 CRLF 檔的 1,943 個 `\r\n` 全清成 `\n`**（`LLM-Wiki-Ingest-Log.md` 一檔就 1,774 行全檔重寫）。
偵測方式：`git diff --stat` 異常膨脹（2 條連結卻 3,548 行 diff）→ 逐檔比對 HEAD 與 worktree 的 `\r` 數量。
修法：以 **bytes** 模式讀寫，偵測原檔 dominant EOL 後用它做替換（`/tmp/defrag_20261206/crlf_safe.py`）。
**通則：批次改寫前先量測「預期 diff 行數 vs 實際 diff 行數」，不符即停手。**
