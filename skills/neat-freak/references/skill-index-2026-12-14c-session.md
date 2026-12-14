# neat-freak session — 2026-12-14 16:00 UTC（本機 `/home/pigo`，第四十八 run）

<!-- project: github.com/Pigowenhsiao/workspace -->

跨主機收斂輪。開盤抓到 **3 個真實缺陷**：五副本 SKILL.md 分裂、索引 purpose cell 語意失同步、
canonical 4 檔 frontmatter 無效。全部已修。

## Phase 1 — Vault Git

- `origin/main...HEAD` = 1 behind / 0 ahead。遠端新 commit `bb2704db2`
  （`Add news update 2026-12-15`，+`00-Inbox/2026-12-15_News-Update.md`）→ 尚未 pull。
- 工作樹：4 個 ` D`（`00-Inbox/2026-12-09..12_News-Update.md`）+ 2 個 ` M`
  （`08-Learning/99_Maintenance/status/LLM-Wiki-{Index,Ingest-Log}.md`）+ 多個 `??`。
- stash 5 筆（`rebase-wip-briefing-2026-12-13` / `mail-triage-2026-12-13-unstaged` /
  `news-20261207-wip` / `x-agent-20261204-index-wip` / `rebase-wip-20261201-1323`）。
- 無 live git 行程、無 `.git/index.lock`、近 20 分鐘 0 檔案變動 → 可安全操作。
- **Pattern VVVVV 判定**：4 個 ` D` 是 `71159e1ea`（「move 5 daily news updates」）只做了一半的
  殘留——`git show 71159e1ea --name-status` 只有 `A` 沒有 `D`。**但 4 檔內容已 byte-identical
  存在於 `08-Learning/AI-News/`**（實測 8795/19488/19462/25055 B）→ **move 其實已完成，
  只是 deletion 沒被 stage**。與 `stash@{0}` 裡的 `DD` 記錄一致。

## Phase 2 — Memory 三軌

- `P0-core.md`：canonical (`~/.hermes/memory/`) ↔ repo (`~/Documents/Agent/memory/`) **IDENTICAL**（md5 `ab3f10a6…`）
- `P2-30days.md`：**IDENTICAL**（md5 `1e301a99…`）
- `P1-90days.md`：canonical 1,965 B vs repo 2,916 B → **Pattern MMMM 的設計**
  （repo = 兩主機並陳 superset），**不覆寫**
- `~/Documents/Agent/infrastructure/memory/` 三檔 = 2026-08-24 舊版快照，**非 canonical，不參與比對**
  （依 `skill-index-2026-12-02c-session.md` 既定裁定）

## Phase 3 — 🔴 五副本 SKILL.md 分裂（本輪最有價值的發現）

### 開盤狀態

| 副本 | 行數 | md5 |
|---|---|---|
| canonical `~/.hermes/skills/neat-freak/SKILL.md` | 4,186 | `ae400119…` |
| repo `~/Documents/Agent/skills/neat-freak/SKILL.md` | 1,330 | `cc60204c…` |
| repo-root `~/Documents/Agent/neat-freak/SKILL.md` | 1,330 | `cc60204c…` |
| OpenClaw `~/.openclaw/workspace/skills/neat-freak/SKILL.md` | 4,186 | `ae400119…` |
| OpenClaw repo-root `~/.openclaw/workspace/neat-freak/SKILL.md` | 4,186 | `ae400119…` |

`reverse-sync-check.py` → **REVERSE-DRIFT 1 檔**（`neat-freak/SKILL.md [content-newer-in-repo]`）。

### 根因：這是**另一台主機的刻意壓縮**，不是 corruption

`origin/main` 的 commit `a88279f49f`（另一主機 `/home/x`，2026-12-14 04:32）把 SKILL.md
**4,055 → 1,191 行**，commit message 明寫：

> `check in 04:32 SKILL.md compression 4055->1191 lines (context-overflow fix for failed 12-13 18:00 run)`

`references/skill-index-2026-12-14-session.md`（另一主機 run log）記錄了完整動機：
12-13 18:00 CST 的 run **context overflow 失敗**（`RuntimeError: Prompt used 261694 of 262144
context tokens`），所以壓縮是為了讓 skill 能被載入。

### 壓縮實際丟失什麼（獨立量測）

- **79 個 `##` section 消失**，共 **121,986 B**（canonical 總量 248,343 B 的 49%）
- **24 項 QC checklist 全數消失**（`- [ ]` 計數：canonical 24 → compressed 0）
- 消失的高價值 section（依 bytes）：
  `參考資料` (5,737B)、`Pattern VVV` (4,113B)、`Pattern SSSS` (3,864B)、
  `Pattern KKKK` (3,538B)、`Pattern V` (3,447B)、`Pattern LLLL` (2,974B)
- **不可逆**：79 個 section 中 **78 個的內容在 references/ 裡找不到**（逐 section 實測
  抽取首段 probe 比對 160 個 reference 檔案）→ 全文明只在 git history

### 關鍵判斷：方向

canonical（4,186）與 repo（1,330）**都不是上游的壓縮版**：
- canonical = git `127f9f6600`（本機 run-46 的完整版，4,186 行）
- repo working tree = 上游壓縮版 **+ 本機 run-46 的 TTTTT/UUUUU/VVVVV 三個 Pattern**（1,330 行）

→ **兩邊各有一半正確內容，純單向覆寫都會丟東西。**

### 處置：精簡重納（依另一主機的明確建議）

`skill-index-2026-12-14-session.md` 的「待裁決」段落明寫：

> SKILL.md 正文的 QC checklist 與兩段驗證 code block 隨壓縮移出正文（git history 可取回）。
> **若後續 run 需要，建議精簡重納而非整段還原。**

本輪採取該路徑，**不整段還原 121KB**（那會重新製造 context overflow）：

1. **還原 QC Checklist**（24 項）+ 兩段驗證 code block（ftfy badness、frontmatter parse）
   → 插入為 `## QC Checklist（2026-12-14 精簡重納）`
2. **保留 run-46 三個 Pattern**（TTTTT/UUUUU/VVVVV）原文 —— 已在 repo copy 中，未動
3. **補上 Pattern 全文取回路徑**（`git show 127f9f6600:...`），讓 78 個消失的 Pattern 仍可取得
4. **五副本收斂**：以 repo copy 為源 → canonical / repo-root / OpenClaw ×2

### 結果

- **五副本 md5 全等 `c0d3c5808e…`（1,446 行）**
- `sync-check.py` → **RESULT: CLEAN / exit 0**（references/ scripts/ 全部 byte-identical）
- `reverse-sync-check.py` → **REVERSE-DRIFT 消除**
- references **160 × 3 棵樹 byte-identical**（把 repo-only 的 `skill-index-2026-12-14{,-b}-session.md`
  補進 canonical + OpenClaw）
- 內容損失：canonical 4,186 → 1,446 行（**保留 61%**，較純壓縮版的 1,191 多 255 行）

## Phase 4 — 🔴 索引 purpose cell 語意失同步（RRR）

- `skill-index-check.py` → **ALL CLEAN (7/7)**，但 RRR 語意補測（769 row 全掃）→ **1 mismatch**
- `skills/browser-web-social/bb-browser/SKILL.md`：frontmatter 已被 upstream commit `13206ab105`
  （v0.14.2 usage）改寫，index row 仍是 2026-12-07 的舊 description
- **修復**：以 frontmatter 為準重寫 purpose cell → **RRR 1 → 0**
- 修復後 `skill-index-check.py` **ALL CLEAN (7/7)**、`verify-patch.py` **MATCH / ALL CLEAN (8)** /
  **Actual rows 769 = Summary 769**
- **Path set 未變**（只改 cell 內容，零增刪 row）

## Phase 5 — 🔴 canonical 4 檔 frontmatter 無效

獨立 frontmatter 掃描（canonical 665 檔 / repo 1,588 檔）發現 **canonical 4 檔 INVALID、repo 0 檔**：

| 檔案 | 根因 | 修復 |
|---|---|---|
| `creative/khazix-writer/SKILL.md` | frontmatter 內混入 `**重要：…**`（Markdown bold 被 YAML 當 alias） | `**` → `#` YAML comment |
| `lint/SKILL.md` | 同上 | 同上 |
| `productivity/obsidian-cli/SKILL.md` | 同上 | 同上 |
| `openclaw-imports/lightpanda-browser/SKILL.md` | `source: "…",` 區塊 mapping 的**尾逗號** | 移除尾逗號 |

**注意 scanner 口徑**：`raw.split(b'---', 2)` 會在 `description: |` 的 block scalar 內的 `---`
處誤切 → 產生假陽性。改用 `\A---\r?\n(.*?)\r?\n---\s*` 正則才準確。

修復後：**canonical 665 檔 → invalid 0**（僅 `openclaw-imports/codex-safety-hooks` 無 frontmatter，
且不在 Skill_Index 內 → 既有狀況，非本輪引入）。

## Phase 6 — Vault 死鏈修復

掃描 `00-Inbox/index.md` + `08-Learning/AI-News/index.md` 的 `[[...]]` 目標：

- `00-Inbox/index.md`：**13 個死鏈** → **0**
  - 4 檔新聞（12-09/10/11/12）指向 `[[00-Inbox/…]]` 但檔案已搬到 `08-Learning/AI-News/`
    → **改指向實際位置**（含帶 `|display` 的兩種寫法）
  - `[[01-Projects/AI協作/…_618631]]` → 該子目錄不存在，實際在 `01-Projects/` 根
  - 2 個 `llm-wiki_boss_leo_liu` 裸連結 → 實際在 `08-Learning/07_Business-Finance/business/`
    與 `08-Learning/09_General-Learning/misc/`
- `08-Learning/AI-News/index.md`：46 個死鏈 **為既有狀況**（HEAD 版本同樣存在）→ 本輪不動
- `00-Inbox/index.md` 另有 2 個 `../` 相對路徑連結，經實測**正確解析**（scanner 假陽性）

**同時在 `08-Learning/AI-News/index.md` 補登 4 檔新聞**（新增
`## Inbox filing follow-up — 2026-12-14 (re-registration)` 區段），比照 12-13/12-14 既有慣例。

## Phase 7 — 上游 merge 評估（**決定不合併**）

Agent repo `HEAD` 落後 origin/main 5 commit。`git merge-tree --write-tree` 預演結果：

| 項目 | 數值 | 判定 |
|---|---|---|
| 合併後新增檔案 | 14,540（其中 skills/ 14,226） | — |
| `_dead-skills/` 檔案數 | 1,555 → **15,587** | ⚠️ /archive 區膨脹 10 倍 |
| `_archived/` + `Unused_Codex_Skills/` | 0 → **704** | ⚠️ 退役 skill 進 active 樹 |
| policy-excluded disk count | 807 → **934** | 索引需重算 |
| 刪除 reference 檔 | **50 檔**（含 `skill-index-2026-12-13b-session.md`） | 🔴 |
| **合併後 SKILL.md 的 dangling reference** | **46 個** | 🔴 上游自己的 SKILL.md 引用已刪檔 |
| 合併後 dangling 記錄 | `stash@{0}` 的 `DD` 等 | — |

上游 commit `5b7bbf207d`（「Integrate Agent branches by latest file date」）是**用 timestamp
挑檔案的 tree synthesizer**：374 個檔案從 merge base 消失，其中 **373 個被某個 branch 合法刪除**，
但其中也包含上游 SKILL.md 仍在引用的 46 個 reference → 合併會直接製造 46 個 dangling reference。

**判定：不合併。** 理由：
1. 合併後上游自己的 SKILL.md 有 46 個 dangling reference（不是我方資料損壞，是上游不一致）
2. `_dead-skills/` 膨脹 10 倍、`_archived/` + `Unused_Codex_Skills/` 704 檔進 active 樹
3. 上游 `verify-patch.py` 的 `AGENT_ROOT` 寫死 `/Users/pigo/Documents/Agent`（macOS 路徑）
   → **在 Linux 上必然失效**（Pattern HHH）
4. 上游 `skill-index-check.py` 的 dangling regex 是 `r'^\| [^|]+\| ([^\s|]+\.md)\|'`
   （尾隨 `\|` 缺 `\s+`）→ 會**假 CLEAN**（本機版本已修，見 Pattern RRRR）
5. 索引 769 rows 與磁碟一致，無實質 drift 需求

**本輪不合併，僅記錄並交由 Pigo 裁決。**

## Phase 8 — Cron / Backup

- **Hermes backup**：`~/Documents/hermes-backups/` **7 份**（保留上限 7，符合），
  最新 `hermes-backup-20261214_000052.tar.gz`（116 MB / 00:01）→ 正常
- **cron output**：22 目錄，3 個達 50 檔上限（< 500 門檻）→ 無需清理；總 331 檔
- **Hermes cron 4 個 job error**（皆為「工具迭代上限截斷，未完成 commit/push」）：
  `ab7c0d1f2a95`（superpowers/gstack/gstack render 未完成）、
  `7c0ef3b50e5a`（AI Builders Digest 未寫入 Vault）、
  `6688a47a4861`（X 帳號監控 Auditor 迴圈未跑完）、
  `33f50df6ac6b`（Neat-freak 四次掃描 → 開盤報 `sync-check FAILED` + index drift → **本輪已修**）
- **磁碟**：82G avail（61%）；`LC_ALL=C` locale 提醒（Pattern BBBBB）

## 本輪實際修改

| 位置 | 修改 |
|---|---|
| `skills/neat-freak/SKILL.md`（5 副本） | 精簡重納 QC Checklist（24 項）+ 2 段驗證 code block + Pattern 全文取回路徑 → **md5 全等 `c0d3c5808e…`（1,446 行）** |
| `skills/neat-freak/references/`（3 棵樹） | repo-only 的 12-14 / 12-14b session ref 補齊 → **160 × 3 byte-identical** |
| `docs/Skill_Index.md` | bb-browser purpose cell 依 frontmatter 校正（**RRR 1 → 0**），**row 零增刪** |
| `~/.hermes/skills/{creative/khazix-writer,lint,productivity/obsidian-cli,openclaw-imports/lightpanda-browser}/SKILL.md` | frontmatter 修復 → **canonical invalid 4 → 0** |
| `references/skill-index-2026-12-14c-session.md` | **新增**（本檔） |
| Vault `00-Inbox/index.md` | 13 個死鏈 → 0（4 個新聞改指向實際位置 + 3 個路徑修正） |
| Vault `08-Learning/AI-News/index.md` | 補登 4 檔新聞 |

## 驗證

```
sync-check.py          → RESULT: CLEAN (exit 0)
reverse-sync-check.py  → REVERSE-DRIFT 消除
skill-index-check.py   → OVERALL: ✓ ALL CLEAN (7/7), 769 rows
verify-patch.py        → Summary: MATCH / Per-section: ALL CLEAN (8)
RRR 語意補測 (769 row) → mismatch 1 → 0
frontmatter 掃描        → canonical 665 invalid 0 / repo 1,588 invalid 0
mojibake gate           → canonical 3,098 檔 0 hits / repo 8,802 檔 0 hits
5 副本 SKILL.md         → md5 全等 c0d3c5808e… (1,446 行)
references 3 棵樹      → 160 × 3 byte-identical
Vault 死鏈              → 00-Inbox/index.md 13 → 0
```
