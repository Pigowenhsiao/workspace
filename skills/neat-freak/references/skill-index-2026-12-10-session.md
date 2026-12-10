# neat-freak Session — 2026-12-10 04:00 UTC（/home/pigo，第四十二 run）

**類型**：實質修復輪（non-verification）
**上一輪**：`skill-index-2026-12-09b-session.md`（第四十一 run，2026-12-09 16:00 UTC）
**本檔名稱**：`skill-index-2026-12-10-session.md`
**Cron**：OpenClaw `31f0439f-532f-4e3e-8e14-38d4a82aadd1`（neat-freak daily sync，`0 */12 * * *` Asia/Taipei）

---

## 一句话

兩輪都以「`merge_index.py` 本機跑不了（ROOT 硬編 macOS 路徑）」收尾 —— **本輪修好路徑後才發現，
它真正危險的原因是資料來源過期 + replace 語意，會靜默刪掉 161 條索引列**；
同時 **checker 從來不比對 skill 目錄的頂層檔案、也不看 OpenClaw 這棵樹的任何副本**，
一個月前就被上游刪掉的備份檔一直沒有警報。

---

## Phase 1 — Vault Git Health（`~/Documents/Pigo_Obsidian`）

| 項目 | 值 |
|---|---|
| branch | `main`，`origin/main...HEAD` = **0/0**（已同步） |
| 工作樹 | **5 檔** modified（`00-Inbox/index.md`、`07-Daily/Briefing/2026/12/2026-12-09-晚報.md`、`08-Learning/01_AI-Agent/Agent-Workflow/2026-11-19_KAW_poteto…md`、`08-Learning/99_Maintenance/status/LLM-Wiki-Index.md`、`…/LLM-Wiki-Ingest-Log.md`）+ **77 檔** untracked（x-note / KAW intake）→ **全為併發 job 寫入** |
| stash | **3 筆**完整保留（`news-20261207-wip` / `x-agent-20261204-index-wip` / `rebase-wip-20261201-1323`） |
| `LC_ALL=C git fsck --full` | **19 dangling**（**9 commit / 7 tree / 3 blob**）、**missing = 0**（逐一 `git cat-file -t` 驗證全在磁碟，不清理） |
| 併發寫入者 | **18 個行程** cwd = Vault（omp ×4 / chrome ×8 / node / bash ×2）→ 依既有通則**未對 Vault 做任何 commit** |
| 磁碟 | **78G avail (63%)** |

> **注意**：dangling 由上輪 18 增為 19（本輪多 1 個 commit 類）。逐一驗證全在磁碟，**missing = 0**，故不清理。

---

## Phase 2 — Memory 三軌（`~/.hermes/memory/` → `~/Documents/Agent/memory/`）

| 檔案 | canonical | Agent repo | 判定 |
|---|---|---|---|
| `P0-core.md` | `ab3f10a6…` (12,388 B) | `ab3f10a6…` (12,388 B) | **IDENTICAL** |
| `P2-30days.md` | `1e301a99…` (265 B) | `1e301a99…` (265 B) | **IDENTICAL** |
| `P1-90days.md` | `4448516e…` (1,965 B / 36 行) | `fda15abc…` (2,920 B / 46 行) | **Pattern MMMM 設計**（repo = 兩主機並陳超集）→ **不覆寫** |

P1 方向性驗證：canonical 的 **36 行全部包含在 repo 的 46 行內**（missing = 0）→ repo 是嚴格超集，
覆寫會砍掉 `/home/x` 主機事實。依 11-24b 建立的 Pattern MMMM 規則，**本輪不動**。

---

## Phase 3 — Skill 一致性 / Skill_Index 口徑

| 檢查 | 結果 |
|---|---|
| `sync-check.py`（修前） | DRIFT（但**只報 `scripts/sync-check.py` 本身** = 我剛改的；**頂層檔案完全沒被比對**） |
| `sync-check.py`（修後） | **CLEAN / exit 0**（含**新增**的 top-level 比對 + OpenClaw 兩份副本檢查） |
| `skill-index-check.py` | **ALL CLEAN (7/7)** / **767 rows** / 8 sections / api_key **32 + 197 + 538** / dangling 0 / purpose 腐蝕 0 |
| `verify-patch.py` | Summary **MATCH** / Per-section **ALL CLEAN (8 sections)** |
| 獨立三口徑 count | actual **767** = Summary **767** = Category Map sum **767** |
| 雙向比對（disk ↔ index） | disk-only（排除 `_dead-skills`/`*_revived`/`*.bak`/`examples/`/`test/fixtures`/`.agents/`）= **0**；index-only dangling = **0** |
| **語意補測**（Purpose cell ↔ frontmatter） | 767 rows → **0 mismatch / 0 degenerate** |
| collision（Hermes root） | 662 unique / 4 same-name / 4 identical / **0 AMBIG** |
| collision（OpenClaw workspace tree） | 114 unique / 0 same-name / **0 AMBIG** |
| collision（Agent repo tree） | 788 unique / 472 same-name / 113 identical / **359 AMBIG**（`_dead-skills` / `*_revived` 歷史樹造成，屬結構代際差，非本輪新增） |
| `mojibake-repair.py` | **15,225 md scanned, 0 hits** |
| frontmatter YAML（3 棵樹） | Agent repo **1,586 → 0 invalid**；OpenClaw **114 → 0 invalid**；Hermes root **666 → 4 個 yaml 假陽性** |
| SKILL.md **五份** md5 | 全等 `64ee90ab…`（3,783 行 → 本輪修後 **3,874 行**，五份重新對齊） |
| `references/` | canonical / Agent `skills/` / OpenClaw `skills/` 各 **149**；Agent repo-root 12（僅近期 run log） |

### Hermes root 4 個 frontmatter「yaml 假陽性」複驗

用 `/usr/bin/python3` + `yaml.safe_load` → 4 invalid；用 **Hermes 自己的 parser**
（`agent.skill_utils.parse_frontmatter(content)`，**簽章收 content 不是路徑**）複驗：

| Skill | yaml.safe_load | Hermes parser |
|---|---|---|
| `creative/khazix-writer` | ✗ | ✓ `name='khazix-writer'` |
| `lint` | ✗ | ✓ `name='lint'` |
| `productivity/obsidian-cli` | ✗ | ✓ `name='obsidian-cli'` |
| `openclaw-imports/lightpanda-browser` | ✗ | ✓ `name='Lightpanda'` |

→ 全部假陽性，**不需修**。
另：`openclaw-imports/codex-safety-hooks` canonical 版**根本無 frontmatter**（`name=None`），
OpenClaw workspace 副本**有** → 那是**兩棵不同的樹各自加了 frontmatter**，**不是 drift**，不動。

---

## Phase 4 — 本輪實際修改

| 檔案 | 修改 |
|---|---|
| `~/.hermes/skills/neat-freak/scripts/sync-check.py` | ① 新增 **top-level 檔案比對**（canonical ↔ workspace）；② 新增 `git_tracked()`（tracked → upstream 正常擴充 OK / untracked → 污染計入 DRIFT）；③ 新增 **OpenClaw workspace 兩份副本檢查**（`skills/neat-freak/SKILL.md` + repo-root 鏡像）→ checker 覆蓋 **3 份 → 5 份**；④ 備份檔 `BACKUP_RE` 兩端排除 |
| `~/Documents/Agent/docs/.index-rebuild/merge_index.py` | ① `ROOT` 改 `AGENT_ROOT` env + `Path.home()` fallback；② 新增 **stale guard**（`< live_rows*0.9` → exit 2；不等 → 需 `--force` → exit 3）；③ `EXPECTED` 硬編 per-group counts → 改由各 group 檔自己的 section header 推導並驗證 header == data rows；④ 寫入前 `shutil.copy2` 備份 |
| `~/.hermes/skills/neat-freak/SKILL.md` + 4 份鏡像 | 新增 **Pattern GGGGG** + **Pattern HHHHH** + 本輪附錄（3,783 → 3,874 行） |
| `references/skill-index-2026-12-10-session.md`（新增 ×3 + repo-root mirror） | 本輪 run log |
| `~/.hermes/skills/neat-freak/SKILL.md.bak-20261110` + OpenClaw 副本 | **刪除**（上游 11-24 已移除 Agent repo 端；內容存 `~/.hermes/skills/.curator_backups/neat-freak/` + git history） |
| `~/.openclaw/workspace/skills/neat-freak/SKILL.md.bak-20261110` | `git rm --cached`（OpenClaw workspace 端） |

---

## Pattern GGGGG：重建工具本身是資料遺失地雷 —— 「不能跑」掩蓋了「跑了就壞」

### 現象

`~/Documents/Agent/docs/.index-rebuild/merge_index.py` 是重建 `Skill_Index.md` 的唯一工具。
過去兩輪（12-09b / 08b）都把它列為「未處理：本機無法執行」，理由是
`ROOT = Path("/Users/pigo/Documents/Agent")` 硬編 macOS 路徑。

### 為什麼「不能跑」其實是掩蓋「跑了就壞」

把路徑修好之後，本輪實測發現真正危險的是**它寫入的資料來源已經過期**：

| 來源 | rows |
|---|---|
| `01-disk-inventory.json`（snapshot，mtime **2026-08-24**） | **605** |
| `03-rows-G*.md`（8 組相加） | **606** |
| `docs/Skill_Index.md`（現行，經 12-05～12-09b 六輪增量修復） | **767** |

這個腳本是 **replace 語意**（`INDEX.write_text(final)`），不是 merge。
**照現況執行會靜默刪掉 161 條索引列** —— 而且因為「成功 exit 0、檔案大小正常」，
**沒有任何 checker 會報錯**（`skill-index-check.py` 報的是 dangling = 「索引有但磁碟沒有」，
方向相反，見 Pattern EEEEE）。

### 通則

1. **「工具不能跑」≠「工具沒問題」** —— 先修好路徑再評估，否則你把地雷的引信拔掉卻沒拆彈。
2. **replace 型工具必須自我保護** —— 工具自己要比對「來源總量 vs 目標現況」，
   差異過大就 **abort 而非覆寫**。保護要寫在工具裡，不是靠執行者記得。
3. **過期快照 + replace = 靜默資料遺失** —— 且「寫出成功」的假綠燈比「直接報錯」更危險。
4. **手改的「重建產物」要同步來源快照** —— `03-rows-G8.md` 已被手動補過（12-09b 補 `frontend-design`），
   但 `01-disk-inventory.json` 從沒重掃 → **來源與產物本身就不一致**。
5. **寫入前先備份** —— 工具內建 `shutil.copy2` 備份，成本一行，救的是整份索引。

### 本輪修法

- `ROOT` → `Path(os.environ.get("AGENT_ROOT", str(Path.home() / "Documents" / "Agent")))`
- **stale guard**：`total_active < live_rows * 0.9` → `sys.exit(2)` 並印出差額；
  `total_active != live_rows` → 需 `--force` 才繼續（`sys.exit(3)`）
- `EXPECTED` 的 per-group 硬編 counts 移除 → 改為**由各 group 檔自己的 section header 推導**，
  並驗證 header 數字 == 實際 data rows（原本 G8 寫死 63，12-09b 補完已是 64 → 直接 mismatch 報錯）
- 寫入前 `shutil.copy2` 備份成 `Skill_Index.md.pre-merge-backup`

### 驗證（雙向負向測試）

```
stale 情境（本機現況）:
  ABORT: stale snapshot.
    group row files  -> 606 rows
    disk inventory   -> 605 rows
    live Skill_Index -> 767 rows
    Writing would delete 161 index rows.
  exit 2；Skill_Index.md git diff 為空（未被動）；未產生備份檔

fresh 情境（/tmp 複製 606 列假索引）:
  exit 0 → 寫入成功 + 產生 BACKUP: Skill_Index.md.pre-merge-backup
```

---

## Pattern HHHHH：checker 的「檔案集合比對」漏掉 skill 目錄的頂層檔案 + 覆蓋路徑清單是手寫的

### 現象

`sync-check.py` 的目錄結構比對走 `get_dirs()` + per-subdir 迴圈，
**只比對子目錄內的檔案**。skill 目錄**頂層**的檔案（`SKILL.md`、`README.md` 等）
不在任何 subdir 裡 → 頂層檔案的存在性**從未被比對過**。

### 實測後果

`SKILL.md.bak-20261110`（canonical 端 174,740 B 的備份）
**從 2026-11-10 起就只在 canonical 存在**，workspace 端早已在 11-24 被上游移除
（Agent repo commit `404f57d96f` "remove orphan SKILL.md.bak-20261110, zero references"）。
checker **一個月都沒報 MISSING** —— 因為它根本不比對頂層檔案。

### 三個盲區

1. **頂層檔案不在比對範圍** → 上面那個月零警報。
2. **checker 覆蓋的路徑清單是手寫的**：`repo_root_copy()` 硬編
   `<workspace-root>/neat-freak/SKILL.md`（Pattern FFFFF 的第 3 份）。
   OpenClaw workspace 是**另一棵樹**（`~/.openclaw/workspace/`），它的兩份副本（第 4、5 份）
   **沒有任何 checker 看它們** → Pattern FFFFF 抓到第 5 份落後 44 行，
   但**根因（覆蓋清單手寫）沒被修**，只是又手動 `cp` 一次。
3. **備份檔被當成內容**：canonical 端留著 `.bak` 時，若補上頂層比對，
   就會長期報 MISSING → 訓練讀者忽略 checker 輸出（**假警報比漏報更毒**）。

### 通則

1. **checker 的比對範圍必須涵蓋「目錄結構的所有層級」** —— 頂層檔案 + 每個 subdir，
   少一層就少一個盲區。
2. **修「copy 一次」不算修根因** —— 覆蓋清單要進 checker，否則下一次新增副本還是漏。
3. **未追蹤的額外檔案 = 污染；git 追蹤的額外檔案 = upstream 正常擴充**（Pattern S / Z）。
   用 `git ls-files --error-unmatch` 判定，不要只看檔名。
4. **備份檔（`.bak` / `.orig` / `~` / `.swp`）兩端都要排除** —— 它們不是要同步的內容。
5. **「長期 MISSING」是 checker 盲區的證據，不是資料問題** —— 連續多輪同一項 MISSING
   卻從未處理，代表比對邏輯漏了那一層。

### 本輪修法

- 新增 **top-level 檔案比對**（canonical ↔ workspace），備份檔用 `BACKUP_RE` 兩端排除
- 新增 **git 追蹤判定** `git_tracked()`：tracked → 標為 upstream 正常擴充（OK）；
  untracked → 標為污染並計入 DRIFT
- 新增 **OpenClaw workspace 兩份副本檢查** → Pattern FFFFF 的根因落地，checker 覆蓋 **3 份 → 5 份**
- 刪除 `SKILL.md.bak-20261110`（canonical / OpenClaw 副本；內容已存
  `~/.hermes/skills/.curator_backups/neat-freak/` 且 git history 保留）

---

## 重建產物與現行索引的落差（供裁決）

| 項目 | rows | 說明 |
|---|---|---|
| `01-disk-inventory.json` | 605 | 快照 mtime **2026-08-24**，已過期 |
| `03-rows-G1..G8.md` 相加 | 606 | G8 已於 12-09b 手動補 `frontend-design`（63→64） |
| `02-input-G*.json` 相加 | 606 | 6 條路徑**已不存在於磁碟**（`vault-check` / `x-note2` ×2 / `ppt-master-v2` / `x-note-inbox-upgrade` / `x-twitter-watch`） |
| 現行 `Skill_Index.md` | **767** | 六輪增量修復後的真實值 |
| `03-rows-G*.md` 與現行索引 purpose cell 差異 | **127** | 舊產物的描述已過時 |

→ **重建工具目前不可用是「正確的狀態」**，只是原因被誤標。
正確做法是**重掃磁碟產生新快照 + 重跑 8 組產生器**，
但重掃會把 368 個 `_dead-skills` + 400+ 個 `*_revived` 重新納入討論 → **屬架構決策，需 Pigo 裁決**。
本輪已加上 stale guard，把誤跑的後果從「靜默刪 161 列」降級為「exit 2 拒跑」。

---

## 其他量測

- **cron**：OpenClaw **7 個**（5 ok / 1 skipped = `eae4b457` heartbeat `empty-heartbeat-file`，正常 / 1 = 自身）/ Hermes **22 個**。
  **無任何 job 綁定 `frontend-design`** → 名稱碰撞不影響排程，僅影響人工 bare-name 呼叫。
- **backup**：tarball **7 份 / 0.75 GiB**，最新 `hermes-backup-20261210_000053.tar.gz`（當日 00:01 產出，**存在 ✓**）。
- **cron output**：`~/.hermes/cron/output` 共 **241 檔 / 5.5M**，最大單 job 50 檔（門檻 500）→ 無需清理。
- **Vault 掃描**：`nf-prefix-repair.py --plan` → 19,679 檔 / **0 needing repair**；
  `vault-link-audit.py` → A=5（12-02 歷史爭議）/ B=0 / C=0。
- **reverse-sync**：REPO-ONLY **105** / FORWARD-DRIFT **342**（結構代際差，跨輪延續）。
- **memory/index.md**：19 筆引用**全部存在**；7 筆 AGENTS.md 明列的 learning 筆記全在索引中。
- **README 雙檔**：`skills/neat-freak/` 同時有 `README.md` + `Readme.md`（byte-identical，
  全 repo 40 個目錄同樣雙檔）→ git tracked，屬 upstream 慣例，**不動**。

---

## 未處理（待 Pigo 裁決）

1. **三 repo 的 commit 是否 push** —— 建議 push。
2. **`frontend-design` 名稱碰撞（AMBIG）** —— 建議**保留兩版並列**（索引已如此），不 archive 任一版。
3. **是否重掃 `01-disk-inventory.json` 全碟快照** —— 建議**先不重掃**（架構決策），
   但可考慮**只重掃 active 樹**（排除 `_dead-skills` / `*_revived` / `*.bak`），
   這是比重掃全碟保守得多的第三條路。
4. **`docs/.index-rebuild/merge_index.py` 的 8 組產生器**（subagent 流程）—— 沒有可重播的產生器，
   只有合併器。要恢復可重建能力，需要把產生器也納入版控（目前不在 repo 內）。
5. **全 vault path 型死鏈積壓**（A=5 歷史爭議）—— 沿用前輪結論，不擴大處理範圍。
