# neat-freak session — 2026-12-02 16:00 UTC（第三十二 run，本機 `/home/pigo`）

> OpenClaw cron `31f0439f-532f-4e3e-8e14-38d4a82aadd1`（neat-freak daily sync）。
> 本輪主軸：**Vault rebase 衝突事故（第二度復發）→ 由併發寫入者完成解決，驗證零資料遺失** +
> **Vault 索引死鏈 164 條 → 修補 147 條（362 個 link target 改寫，零刪除）**。
> 新 Pattern：**Vault 索引死鏈有四種根因，只有其中一種是真資料遺失**；
> 新 Pattern：**截斷標題的前綴比對會指向「同作者不同推文」的錯誤筆記 → 必須加 numeric-id 守門**。

## Current State

### ✅ Phase 1 — Vault Git（本輪有實質修復，已 commit，**未 push**）
- `~/Documents/Pigo_Obsidian`：`origin/main...HEAD` = **0/1**（ahead 1，本輪 commit `4f859b165`）。
- **本輪開頭是 rebase 進行中的衝突狀態**（與 12-01 同一失效型別）：
  - `.git/rebase-merge/` 存在，`msgnum=1 / end=1`，`onto=431eeb97c`，`orig-head=cb37118b1`。
  - 衝突檔：`00-Inbox/index.md`（`<<<<<<< HEAD` / `>>>>>>> cb37118b1`）。
  - **HEAD 側**（`431eeb97c`）獨有：`## 2026-11-23 — LLM-Wiki X Article`（DrRabbitAI）區塊。
  - **incoming 側**（`cb37118b1`）獨有：`## 2026-12-02 - KAW x-note`（raywang）區塊。
  - **autostash** `d231dc50e2f2a6827eff0edcef0ea44aac93f738`（6 檔 pending）。
- **盤點期間併發寫入者完成了解法**（cron job `0c0aca87f467`「每日精選晚報」的 push 流程）：
  rebase 收尾 → commit `64d75ac11`（晚報）→ commit `211bc62af`（recover autostashed notes）→
  遠端 `9a957e1ae`（Add news update 2026-12-03）→ 本機 HEAD 與 `origin/main` 一致。
- **零資料遺失驗證（重點）**：以 `difflib.SequenceMatcher` 逐檔比對 autostash 與最終 HEAD 的三個索引檔：
  - `08-Learning/08_Creative-Applications/index.md`：autostash 236 行 → HEAD 247 行，**autostash-only 行 = 0**
  - `08-Learning/99_Maintenance/status/LLM-Wiki-Index.md`：3,325 → 3,340 行，**autostash-only 行 = 0**
  - `08-Learning/99_Maintenance/status/LLM-Wiki-Ingest-Log.md`：1,487 → 1,492 行，**autostash-only 行 = 0**
  → 三檔皆為**嚴格超集**，stash 側無任何獨有內容遺失。
  三個 note 檔（dotey / tuanle ×2）`git hash-object` 與 autostash blob **完全相同**。
- **`00-Inbox/index.md` 最終內容同時包含兩側**（DrRabbitAI 區塊 1 處 + KAW 2026-12-02 區塊 1 處，
  conflict marker 0 處）。
- **本輪新增修復：Vault 索引死鏈 164 → 17**（詳見「本輪修復」段）。
- `git fsck --full` → **無 missing blob**（盤點中途出現的 7 個 missing blob 是 rebase 進行中的暫態，
  rebase 收尾後複測全數消失——**fsck 必須在 rebase 完成後複測**）。
  dangling：commit `1f83a033b` / `d231dc50e`（autostash）/ `0ea09de3c` / `8d3e7ffbe`、
  tree `e0938270` / `f2538be30` / `c9b8f7321`、blob `eef090ca` / `78c1f7e1`（**皆保留，未 gc**）。
- `git stash list` → `stash@{0}: On main: rebase-wip-20261201-1323`（**仍未 drop**，是 12-01 資料遺失的唯一證據來源）。
- 磁碟：217G total / 156G used / **52G avail（76%）**（較 12-01 的 47G 回升 5G）。

### ✅ Phase 2 — Memory 三軌
- `P0-core.md` → canonical ↔ Agent repo **IDENTICAL**（md5 `ab3f10a6…`）。
- `P2-30days.md` → canonical ↔ Agent repo **IDENTICAL**（md5 `1e301a99…`）。
- `P1-90days.md` → canonical（1,965 B）與 repo 副本（2,920 B）分歧——**這是 Pattern MMMM 的設計**：
  repo 副本是「/home/pigo 實測」＋「/home/x 實測」兩邊並陳的超集
  （superset 測試：canonical-only 行 = **0**，repo-only 行 = **10**）。**不以 canonical 覆寫**。
- 本機複測（2026-12-02）：`~/.local/bin/himalaya` **EXISTS**、`~/.local/bin/xurl` **EXISTS**、
  `~/gmail_app_password.txt` **EXISTS**、`~/.config/himalaya/config.toml` **EXISTS**、
  `~/.hermes/skills/mail-triage` **EXISTS**；cron `6ca3edf45d2b` **enabled + last_status=ok**
  → 本機事實仍成立，repo 副本的 /home/x 段落**無需更新**。
- `Agent/infrastructure/memory/` 是 **2026-08-24 組織重整時搬過去的舊版快照**（1,993 / 1,060 / 1,141 B），
  非 canonical 記憶，**不參與三軌比對**（本輪確認，非漂移）。

### ✅ Phase 3 — Skill 一致性 / 碰撞治理（全綠）
- `sync-check.py`（canonical ↔ Agent repo）→ **RESULT: CLEAN**。
- `sync-check.py`（canonical ↔ OpenClaw workspace）→ **RESULT: CLEAN**。
- canonical ↔ workspace 樹級 `diff -rq` → **無差異**（exit 0）。
- **5 份 SKILL.md md5 全等 `73b90d94fcdd03a23953db345c7efb43`**（canonical / Agent repo /
  workspace skills / workspace repo-root 副本 / canonical `SKILL.md.bak-20261110` 除外）。
- `references/` 三份各 **128 檔**，內容一致（含 `skill-index-2026-12-01b-session.md` 9,297 B）。
- `skill-index-check.py` → **OVERALL: ✓ ALL CLEAN**：rows 762 / header 762 / 8 sections 全對 /
  dangling 0 / purpose 腐蝕 0 / API key 32+195+535 / Skill_Category 582。
- `skill-collision-check.py` → **657 unique / 4 same-name / 4 identical / 0 AMBIG**。
- `verify-skill-frontmatter.sh neat-freak` → `[OK]`。
- `mojibake-repair.py`（預設 gate 範圍）→ 掃 **15,006 md / 0 hits**（exit 0）。

### ✅ Phase 4 — Cron / 備份 / retention
- `cron-output-cleanup.py` → removed **20 檔 / 469.6 KB**；複掃 → **0**。
- 每日備份 `hermes-backup-20261202_000058.tar.gz`（114 MB / 12,578 筆）**存在且內容完整**
  （memory 三軌 ✓、`.env` ×6 ✓、`plugins/` ✓、`kanban.db` ✓、`skills/` ✓）→ Pattern TTTT 通過。
- cron jobs 22 個：**20 ok / 2 需觀察**（見 Decision）。
- 每小時健康 job `33f50df6ac6b`（`0 2,8,14,20 * * *`）→ **last_status=ok**，last_run 14:00 ✓。

### ⚠️ Phase 5 — 未處理 / 待裁決
- 17 條仍無法解析的死鏈（3 條帶 numeric-id 但目標不存在，14 條無任何比對到）。
- 3 筆 Vault dangling commit / 3 tree / 2 blob（**全部保留**）。
- Agent repo 與 workspace 各自的未提交變更（**其他 session，不可混入**）。

## 本輪修復（Vault 索引死鏈）

### 死鏈掃描口徑（相較 12-01 的修正）
12-01 的掃描只做 basename fallback + NFC，漏掉「檔名換目錄」「日期前綴漂移」「標題被截斷」三種型別。
本輪加入：**punctuation-insensitive normalization**（全形冒號/底線/連字號/括號一律去除）
+ **date/arxiv 前綴剝除** + **author + title-prefix 比對** + **numeric-id 守門**。

### 分類結果（掃描 4 檔：00-Inbox/index.md、LLM-Wiki-Index.md、LLM-Wiki-Ingest-Log.md、
### 08_Creative-Applications/index.md）
| 類別 | 筆數 | 說明 |
|------|------|------|
| A 路徑改名 | 242 | 檔案存在，但搬到新目錄（如 `X-Notes/<author>/…` → `08-Learning/<topic>/…`） |
| B 標題截斷 | 21 | 索引只寫標題前綴，實際檔名更長 |
| C 日期漂移 | 99 | 同一筆記被歸檔到不同日期前綴 |
| D 真正無解 | 17 | 目標不存在且無任何比對到 |
| **合計** | **379** | |

### 已套用（`4f859b165`，**零刪除**）
- 改寫 **362 個 link target**（`00-Inbox/index.md` 92、`LLM-Wiki-Index.md` 269、
  `LLM-Wiki-Ingest-Log.md` 2；`08_Creative-Applications/index.md` 0）。
- **改寫後死鏈 164 → 17**。
- 驗證：
  - 362/362 新目標**確實存在**；
  - 111/111 可比對的 numeric-id **完全相符**；
  - 三檔**行數不變**（4,317 / 3,340 / 1,492）；
  - 把 link target 換成 placeholder 後，**所有顯示文字與 alias 逐行 byte-identical**
    → 只動了 target，沒動任何內容。

## 新 Pattern（本輪新增）

### Pattern YYY：Vault 索引死鏈有四種根因，只有其中一種是真資料遺失
12-01 的交接把 2 條死鏈（`18-Wealth/docs/每日要聞/2026-10-15/16_yt-note_小翠時政財經_*.md`）
判定為「`18-Wealth/docs/每日要聞/` 從未存在於 git 歷史」→ **該判定是錯的**。
本輪實測：兩檔在 commit `0a44dd3d1` / `3e58b9ae8` / `2866106fe`（2026-10-18 sync）中**確實存在**，
`git show '0a44dd3d1:18-Wealth/docs/每日要聞/2026-10-16_yt-note_...md'` 可完整取回 frontmatter 與內文。
→ **判定「檔案從未存在」之前，必須用 `git rev-list --all --objects` 反查整個物件庫**，
   不能只看 `git log --all --diff-filter=D`（該 filter 對「從未以該路徑被刪除」的情形無命中）。

### Pattern ZZZ：截斷標題的前綴比對會指向「同作者不同推文」的錯誤筆記 → 必須加 numeric-id 守門
本輪 link resolver 以「author + title 前綴 15 字」比對候選，實測產生 **6 筆錯誤指向**：
例如 `…_2105243297287418016`（GPT-6.1 Sol 推文）被指向 `…_2105012597796057438`（另一則同主題推文）。
兩者標題前綴相同、作者相同，但**是不同推文** → 索引會指向錯誤筆記。
**修正**：link target 帶有 numeric-id（推文/貼文 id）時，候選**必須 id 完全相符**才可採用，
否則寧可保留死鏈。修正後 111/111 可比對 id 全部相符。

## Decision Needed

1. **Vault 本輪 commit `4f859b165` 是否 push** ——
   純 link target 改寫，零刪除，3,610 行等量替換，已驗證只動 target。**建議 push**（Vault 為共享 repo，
   6 個併發寫入者，停滯會讓其他 session 持續看到 164 條死鏈）。
   ⚠️ 但本機與遠端當下**一致**（0/0 → 本輪 commit 後 0/1），push 前建議再跑一次 dead-link 掃描確認。
2. **`18-Wealth/docs/每日要聞/` 兩條死鏈（`2026-10-15` / `2026-10-16` 小翠時政財經）**——
   檔案可從 `0a44dd3d1` 完整還原（**推翻 12-01 的「從未存在」判定**）。
   三選一：(a) 從 git 歷史還原到 `18-Wealth/2026/每日要聞/`（現該目錄是 51 檔，
   2026-10 為空 → 推測這兩檔是被 sync 衝突吃掉後未歸檔）；
   (b) 改寫 link 指向 `04-Archive/18-Wealth/2026/每日要聞/`（該處 archive index.md 第 13–14 行仍引用同一路徑）；
   (c) 刪除這 2 筆 index 列。**建議 (a)**：內容確實存在且未在任何現行目錄中。
3. **其餘 15 條死鏈**（`bcherny` ×2、`geminiapp` ×1、`steipete` ×1、`thsottiaux` ×2、
   `minlibuilds` ×2、`xiaoxiaodong` ×1、`0xmoysei` ×1、`0xcodez` ×1、`yibie` ×2、
   `MinLiBuilds_921585` ×1、`cyrilxbt_2104224945647583285` ×1）——
   這些標題帶 numeric-id 但**目標檔不存在**（4 筆被 id 守門擋下，11 筆從未存在於物件庫）。
   **建議 (b) 保留死鏈**，不做任何處置（索引忠實反映「該筆記已不存在」，比移除更有資訊量）。
4. **Agent repo / OpenClaw workspace 的未提交變更是否 commit + push** ——
   Agent repo 本輪自身產物：`skills/neat-freak/SKILL.md` 與 repo-root 副本（各 +4 行，
   12-01b 附錄）、`references/skill-index-2026-12-01b-session.md`（新增 9,297 B）。
   workspace 另 4 筆（`DREAMS.md` / `LOOP-STATE.md` / dreaming 筆記）屬**其他 session，不可混入**。
   **建議**：只 commit neat-freak 自身產物，其餘留給對應 session。
5. **cron `0c0aca87f467`（每日精選晚報）`last_status=error`** ——
   `last_error` 內容是**它自己的報告**（「Pigo，晚報內容已完成並寫入 Vault，但 Git rebase 發生衝突，
   最終 push 尚未完成，因此本輪只能算部分失敗」），`failure_streak=1`，下次排程 12-03 12:00 UTC。
   → **實質已完成**（晚報已寫入 `07-Daily/Briefing/2026/12/2026-12-02-晚報.md`，54,683 B），
   衝突亦已由該 job 自行解決。**建議觀察，不需處理**；下次重跑會自然轉綠。
6. **cron `ab7c0d1f2a95`（每週更新 superpowers + GSD + gstack）`last_status=delivery_failed`** ——
   `last_error=null`，失敗在**投遞層**（Telegram `httpx.ReadError: Timed out`），
   排程在 12-07。→ **沿用 12-01 判定：觀察，不需處理**。
7. **Vault dangling 物件（3 commit / 3 tree / 2 blob）是否 `git gc --prune`** ——
   本輪新增 dangling commit `1f83a033b`（本次 rebase 的 autostash）與 `d231dc50e`。
   → **建議保留**（autostash 與 12-01 的 `8d3e7ffbe` 皆有還原價值）。
8. **`/home/pigo/Documents/Agent/infrastructure/memory/` 三個舊版記憶檔**——
   2026-08-24 組織重整搬過去的快照，非 canonical。**建議不動**（歷史快照，非漂移）。

## Recommended Default

- **不刪 Vault 資料、不刪 bundle／refs、不 drop dangling commits、不 drop stash**。
  **特別：本輪 `stash@{0}` 仍是 12-01 資料遺失的唯一證據來源，絕不可 drop。**
- **Vault 索引 link 改寫的安全邊界**：
  - 只改寫**目前確實是死鏈**的 target，**只動 target，不動顯示文字與 alias**；
  - 候選必須**唯一命中**或經 archive-aware + mtime 挑選後唯一；
  - **帶 numeric-id 的 link 必須 id 完全相符**，否則保留死鏈；
  - 改寫後必須複驗：目標存在性、id 相符性、行數不變、
    「link target 換 placeholder 後全文 byte-identical」。
- **判定「某檔案從未存在」之前，先用 `git rev-list --all --objects` 反查整個物件庫**
  （`--diff-filter=D` 會漏掉「從未以該路徑被刪除」的情形）。
- **每次 neat-freak 開頭都跑 Vault dead-link 掃描**，且口徑須含
  basename fallback + NFC + punctuation-insensitive + date 前綴剝除 + author/title 前綴 + numeric-id 守門。
- **canonical `~/.hermes` 落後時**（本輪**未發生**，三份 md5 全等）：
  superset 測試若為嚴格單向 → 安全單向補齊；雙向分歧 → 只併「規則/教訓」，不併「主機快照」。
- **cron job 的健康判定必須查「產物存在性」而非只看 `last_status`**（Pattern TTTT）。
- **備份範圍**：維持現況（從「資料實際存放位置」反推），多個同名 `.env` 保留相對路徑。
- **CRLF repo 的預設**：`core.whitespace cr-at-eol` 已是 repo 層級設定；不要批次把 CRLF 轉 LF。
- **cron output retention**：維持 7 天 + root 層口徑。

## Risks / Do Not Do

- 🚫 **不刪除 Vault 資料、Archive、索引歷史或 dangling 保護 bundle／refs**。
- 🚫 **不 drop Vault `stash@{0}`（rebase-wip-20261201-1323）**。
- 🚫 **不刪除 Vault dangling 物件**（commit `1f83a033b` / `d231dc50e` / `0ea09de3c` / `8d3e7ffbe`、
  tree `e0938270` / `f2538be30` / `c9b8f7321`、blob `eef090ca` / `78c1f7e1`）。
- 🚫 **不直接 commit push**；尤其不可把其他 session 的未提交成果混入本次 commit。
- 🚫 **不可用「author + title 前綴」比對去改寫帶 numeric-id 的 link**——
  會指向同作者的不同推文（本輪實測 6 筆）。必須 id 守門。
- 🚫 **不可用整檔覆蓋做「同步」**；link 改寫必須逐條、逐 target。
- 🚫 **不可在 rebase 進行中執行 fsck 判定資料遺失**——missing blob 會是暫態（本輪實測 7 個暫態 missing，
  rebase 收尾後全數消失）。**fsck 必須在 rebase 完成後複測**。
- 🚫 **不可在 Vault 有併發寫入者（6 個 PID）時執行 rebase / checkout -- / reset --hard**。
- 🚫 不可自行修改 cron job 的 `skills` / `skill` 欄位。
- 🚫 不對外發送或發布任何內容。
- 🚫 **不可把 restored note 移出 `00-Inbox/`**——屬 Vault 內容組織，需 Pigo 的 filing authority 裁定。
- 🚫 **不可自行 push Vault**（本 job 規則：commit 後待檢查再推）。

## Next Action

1. **Pigo 裁決 Vault commit `4f859b165` 是否 push**（Decision #1）——建議 push。
2. **Pigo 裁決 `18-Wealth/docs/每日要聞/` 兩條死鏈**（Decision #2）——建議 (a) 從 `0a44dd3d1` 還原。
3. **Pigo 檢查後決定 Agent repo / workspace 本輪變更是否 commit + push**（Decision #4）。
4. 下一輪 neat-freak 重跑重點：
   (a) **Vault 是否又進入 rebase 衝突**（本輪為 12-01 同一失效型別的第二度復發，需加「rebase 狀態偵測」常態檢查）；
   (b) **dead-link 掃描**：以本輪 379 筆分類口徑複驗，目標維持 ≤ 17；
   (c) 每小時 `33f50df6ac6b` 是否維持 `last_status=ok`；
   (d) AMBIG 是否維持 **0**；
   (e) mojibake 是否維持 **0 hits**；
   (f) 每日 tarball 是否「隔天早上檢查存在」（Pattern TTTT）；
   (g) 磁碟 avail 是否跌破 40G（目前 52G，較上輪回升 5G）；
   (h) `git stash list` 是否出現新的 rebase-wip stash。

---

## 附：2026-12-02 16:00 UTC run 數據

- Vault：`origin/main...HEAD` = 0/1（ahead 1：`4f859b165`）；working tree clean（commit 後）。
- 死鏈：379 分類 → 修補 362 target → 殘餘 **17**（修補前 164 實數死鏈）。
- Skill_Index：762 rows / 8 sections / dangling 0 / purpose 腐蝕 0 / API key 32+195+535 / Category 582。
- collision：657 unique / 4 same-name / 4 identical / **0 AMBIG**。
- mojibake：15,006 md / **0 hits**。
- cron output：removed 20 檔 / 469.6 KB；複掃 0。
- 備份：`hermes-backup-20261202_000058.tar.gz`（114 MB / 12,578 筆 / memory 三軌 + `.env`×6 + kanban.db ✓）。
- 磁碟：217G total / 156G used / **52G avail（76%）**。
- cron jobs：22 個 → 20 ok / 1 error（已自行解決，觀察）/ 1 delivery_failed（投遞層，觀察）。
- 5 份 SKILL.md md5 全等 `73b90d94fcdd03a23953db345c7efb43`；references 3×128 檔一致。
