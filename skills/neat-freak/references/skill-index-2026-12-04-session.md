# neat-freak session — 2026-12-04 16:00 UTC run (/home/pigo)

第三十三 run。**本輪主軸：兩個真實缺陷的發現與修復。**

1. **canonical neat-freak 被 Hermes curator 自動封存 → 每小時 job 紅燈**（Pattern BBBB）
2. **12-02 的 362 筆死鏈修補中，5 筆指向「同標題不同日期」的錯誤筆記**（Pattern CCCC）

---

## Pattern BBBB（2026-12-04 初發現）：curator 自動封存 canonical skill → 整條 hourly 檢查鏈失效

### 症狀

每小時 cron `33f50df6ac6b`（Neat-freak 每日四次雙目標掃描，`neat-freak-hourly.sh`）
自 2026-12-03 16:32 起持續 `last_status=error`：

```
--- Checking: Agent skill sync ---
❌ canonical 不存在: /home/pigo/.hermes/skills/neat-freak
--- Checking: skill name collisions ---
⚠️  skill-collision-check.py 不存在，無法檢查
```

### 根因

Hermes curator（`~/.hermes/config.yaml` → `curator:` 段）
`enabled: true` / `interval_hours: 168` / `archive_after_days: 30` / `prune_builtins: true`，
於 **2026-12-03T16:32:38Z** 把 `~/.hermes/skills/neat-freak/` 搬到
`~/.hermes/skills/.archive/neat-freak/`。

`skills/.usage.json` 殘留紀錄：

```json
{"archived_at": "2026-12-03T16:32:38.871996+00:00",
 "last_used_at": "2026-11-03T06:54:28.373196+00:00",
 "pinned": false, "state": "archived", "use_count": 343, "view_count": 280}
```

**為何 curator 沒有保護它**：
- `agent/curator.py::apply_automatic_transitions` 的保護名單有兩個軸：
  1. `pinned`（`pinned: false` → 未保護）
  2. `_cron_referenced_skills()`（cron job 宣告引用的 skill 名）
  3. `locked`（`locked` 欄位不存在 → 未保護）
- **`hermes curator pin` 對 bundled skill 直接拒絕**
  （`is_agent_created()` = False → `_set_field(..., require_curation_eligible=True)` 失敗）。
  訊息：`curator: 'neat-freak' is bundled or hub-installed — cannot pin (only agent-created skills participate in curation)`
- **`_cron_referenced_skills()` 也救不了**：
  本機 `~/.hermes/cron/jobs.json` 的 `skills` 欄位沒有任何 job 宣告 `neat-freak`——
  每小時 job 是 **script 型**（`"script": "neat-freak-hourly.sh"`），不帶 skill binding。
  宣告 `neat-freak` 的是 **OpenClaw cron**（本 repo 的 `31f0439f-…`），
  對 Hermes curator 完全不可見。

**結果**：`neat-freak-hourly.sh` 的第 1 節（sync-check）、第 2.5 節（skill-collision-check）
同時失效，且第 2.6 節（reverse-sync-check）報 `REPO-ONLY: 105 / FORWARD-DRIFT: 340` 的
**誤報**——那是因為 canonical 根本不存在，比對退化成「repo 有檔案、canonical 沒檔案」。

### 修復（本輪已執行）

```bash
cd ~/.hermes/hermes-agent
.venv/bin/hermes curator restore neat-freak     # → /home/pigo/.hermes/skills/neat-freak
.venv/bin/hermes curator lock neat-freak       # ✅ 成功（lock 不受 bundled 限制）
```

`lock` 與 `pin` 的關鍵差異（`hermes_cli/curator.py:243-271`）：
`lock` 走 `skill_usage.set_locked()` → `_mutate()`（**不** gated by curation-eligibility），
所以 bundled / hub / 手寫 skill 都能 lock；`pin` 走 `_set_field(..., require_curation_eligible=True)`，
bundled skill 一定失敗。

`agent/curator.py:233` 的保護條件包含 `is_locked_skill(name, locked_names)`，
因此 **lock 是唯一對 bundled skill 有效的防護手段**。

修復後 hourly job 複測 → `✅ sync-check OK`、`✅ skill-index-check OK`、
`✅ 無 ambiguous skill 名稱碰撞`、exit 0（僅剩 2 項非致命 WARN）。

### 教訓

- **canonical skill 必須 `hermes curator lock`**。`pin` 對 bundled skill 無效。
- 每一輪 neat-freak 開頭必須確認 `~/.hermes/skills/neat-freak/` 存在；
  被封存時的徵兆是 hourly job 連續 error 且訊息含「canonical 不存在」。
- curator 的 `_cron_referenced_skills()` 只看 Hermes 自己的 cron jobs，
  **script 型 job 不帶 skill binding → 不受保護**；OpenClaw 的 cron binding 對它不可見。

---

## Pattern CCCC（2026-12-04 複驗 12-02 的修復時發現）：日期剝除索引 + mtime tiebreak → 指向錯誤筆記

### 症狀

12-02 的 run（commit `4f859b165`）把 362 個死鏈改寫成有效連結，
驗證項目寫「362/362 目標存在、111/111 可比對 id 相符」——**全部通過**，
因為錯的那幾筆**確實指向一個存在的檔案**，只是**不是原本那一篇**。

實例（`LLM-Wiki-Index.md`）：

| 原本的 link | 12-02 改成 | 正確答案 |
|---|---|---|
| `2026-09-26_x-note_0xjeff_state-of-onchain-ai-narratives-privacy-2` | `08-Learning/2026-09-25_…privacy-2.md` | `09-Article-Notes/x-note/2026-09-26_…privacy-2.md` |
| `2026-09-26_x-note_0xwast3_anthropic-went-after-the-largest-bacteri` | `…2026-09-27_…bacteri.md` | `…2026-09-26_…bacteri.md` |
| `2026-10-02_bensbites_openai-devday-2026` | `09-Article-Notes/2026-10-11_BensBites-…md` | `09-Article-Notes/00-hubs/Newsletters/2026-10-02_bensbites-…md` |
| `2026-11-17_News-Update` | `2026-12-03_News-Update.md` | `09-Article-Notes/每日要聞/2026-11-17_News-Update.md` |
| `2026-10-15_x-note_karpathy_Dusting-off-this-tweet-from-Ap.md` | `08-Learning/01_AI-Agent/x-note/2026-10-12_…Ap.md` | `08-Learning/04_AI-Engineering-Tools/x-note/2026-10-15_…Ap.md` |

（另 1 筆 `akshay_pachaar_This-is-huge-Xiaomi` 只是大小寫差異，目標筆記其實正確。）

### 根因

`scratch/vault-link-fix.py` 的索引把檔名**剝掉日期前綴**再當 key：

```python
def strip_prefix(s):
    s = re.sub(r'^\d{4}-\d{2}-\d{2}_', '', s)   # ← 這一步是元凶
    ...
def norm(s):  ...  # 再去掉標點、空白、全形
```

於是磁碟上 **112 個 `*_News-Update.md` 全部塌進 `newsupdate` 同一個 bucket**，
`72` 個 `*_finance-cron-summary.md` 塌進同一個 bucket，
`7` 個 `*_alert-research-heartbeat.md` 塌進同一個 bucket。

resolver 的 `pick()` 在該 bucket 內**用 mtime 取最新**：

```python
pool.sort(key=lambda p: os.path.getmtime(...), reverse=True)
```

→ 任何點名某一天的 link，都會落到**最新那一篇**。

Pattern ZZZ（12-02 當輪已發現）只守了 **numeric-id**（推文 id）這一個軸，
**沒有守「日期」這個軸**。id 守門對 `News-Update` 這類無 id 的筆記完全失效。

### 量測

- 12-02 的 362 筆改寫中，**46 筆的日期前綴被改變**（link 現在指向另一天）
- 其中 **5 筆**在磁碟上存在「完全符合原 stem」的檔案 → 可判定為**誤導**（mis-link）
- 其餘 41 筆是「截斷標題」或「大小寫差異」，無法判定對錯，但同屬日期漂移風險

### 本輪修復

1. **修 resolver（治本）**：`scripts/vault-link-fix.py` 新增 date-aware 守門。
   link stem 帶日期時，候選必須帶**同一個日期前綴**；該日檔案不存在時，
   只允許「日期剝除後唯一」的 fallback，否則保留死鏈（`date-guard`）。
2. **修既有誤導（4 筆，零刪除）**：commit `586d7c5ed`。

### 修復時必須的三道守門（缺一即誤修）

1. **hunk-local minus/plus 配對**——全域 zip 會在 hunk 筆數不等時錯位，
   憑空生出「phantom repair」。
2. **完全行比對**——只對「12-02 commit 產出的那一行完全相同」的位置動手。
   只比對 stem 會誤傷後來其他 session 合法新增的同名列。
3. **section header 日期守門**——`0xwast3` 那筆 note 同時出現在
   `## x-note 2026-09-26`（該修）與 `## x-note 2026-09-27`（本來就對，不該動）。
   必須以所屬 section 的日期比對原 stem 的日期。

驗證：0 mis-links 殘留、0 日期前綴被改動、重跑 idempotent（0 candidates）、
2166 條 wikilink 掃描 / 15 條死鏈（= 已知刻意保留的無解集合）。

---

## 各 Phase 結果

### Phase 1 — Vault Git
- 開頭：`origin/main...HEAD` = 2/1（behind 2 / ahead 1），**無 rebase 狀態**（12-01/12-02 的 rebase 衝突本輪未復發）
- 併發寫入者 8 個 PID 在跑；`00-Inbox/index.md` mtime 16:07（= 本輪盤點當下）
- 本輪 commit **`586d7c5ed`**（3 檔 / 24 insertions / 24 deletions，**僅 link target 改寫，零刪除**）
- 結尾：`origin/main...HEAD` = **0/1**（ahead 1，**未 push**）
- `git stash list`：`stash@{0}: x-agent-20261204-index-wip`（新增）、`stash@{1}: rebase-wip-20261201-1323`（12-01 遺失證據，**保留**）
- `git fsck --full` → **0 missing blob**、11 個 dangling（4 commit / 4 tree / 3 blob，**全保留未 gc**）
- 磁碟：217G total / 158G used / **50G avail（77%）**（較 12-02 的 52G 降 2G）

### Phase 2 — Memory 三軌
- `P0-core.md` → canonical ↔ Agent repo **IDENTICAL**（md5 `ab3f10a6…`）
- `P2-30days.md` → canonical ↔ Agent repo **IDENTICAL**（md5 `1e301a99…`）
- `P1-90days.md` → canonical 1,965 B vs repo 2,920 B = **Pattern MMMM 設計**（repo 為跨主機超集），**不以 canonical 覆寫**
- `Agent/infrastructure/memory/` 三檔仍為 2026-08-24 舊版快照，非 canonical，不參與比對

### Phase 3 — Skill 一致性 / 碰撞治理
- **canonical 曾被封存 → 本輪已 restore + lock**（見 Pattern BBBB）
- `sync-check.py`（canonical ↔ Agent repo）→ **CLEAN**（132 refs、scripts 全一致）
- canonical ↔ Agent repo tree diff → 僅 `Readme.md`/`README.md` 與 `.bak` 差異（預期）
- **5 份 SKILL.md md5 全等 `a947bfe7af8c9c24e872b2c6e2c065e5`**（3,237 行）
- **workspace 副本補齊 3 個 reference**（12-03 / 12-03b / 12-03c）→ 129 → **132**，與 canonical 一致
- **新增 `scripts/vault-link-fix.py`**（含 date-aware 守門）→ 三副本 md5 `bdb85a5b…` 全等
- `skill-index-check.py` → **OVERALL: ✓ ALL CLEAN**（762 rows / 8 sections / dangling 0 / purpose 0 / API key 32+195+535 / Category 582）
- `skill-collision-check.py` → **656 unique / 4 same-name / 4 identical / 0 AMBIG**
- `mojibake-repair.py` → **14,895 md / 0 hits**
- `verify-skill-frontmatter.sh` → canonical [OK]、workspace [OK]

### Phase 4 — Cron / 備份 / retention
- `cron-output-cleanup.py` → removed **18 檔 / 517.5 KB**
- 每日備份 `hermes-backup-20261204_000058.tar.gz`（114 MB / **12,581 筆**）**存在且完整**
  （memory 三軌 3 命中、`.env` ×6 ✓、plugins ✓、kanban.db ✓）→ Pattern TTTT 通過
- cron jobs：`0c0aca87f467` 晚報 → **last=ok**（12-02 的 error 已自癒）；
  `6ca3edf45d2b` Gmail → **last=error（interrupted）**，需觀察；
  `ab7c0d1f2a95` 每週 → **delivery_failed**（投遞層，沿用 12-01 判定）
- 每小時 `33f50df6ac6b` → 本輪修復後 **exit 0**

### Phase 5 — 提交
- **Vault** `586d7c5ed`（3 檔）— **未 push**
- **Agent repo**：`a5fd51b211` 等前次 commit 已在 origin（0/0）；本輪新增檔案待 commit
- **OpenClaw workspace**：ahead 3（`7cc0099` 等）；本輪新增檔案待 commit
- 兩者皆**未 push**（job 規則：commit 後待檢查）
- 未混入他 session 成果：Agent repo 的 `artifacts/`、`herdr-essentials/`、
  `skills/x-agent/artifacts/`；workspace 的 `DREAMS.md`、`LOOP-STATE.md`、`memory/dreaming/*`

---

## 開頭待驗證的 12-02 遺留事項 → 本輪結論

| 12-02 Decision | 本輪結論 |
|---|---|
| #1 Vault commit `4f859b165` push？ | **已 push**（`git branch -r --contains 4f859b165` → origin/main ✓）。但它含 5 筆誤導，本輪已 commit `586d7c5ed` 修正 |
| #2 `18-Wealth/docs/每日要聞/` 兩條死鏈 | **已由 `cf02f74c9` 處理**（2026-12-03）：還原到 `18-Wealth/2026/每日要聞/`、repoint index links、刪除 21 條死鏈列 |
| #4 Agent repo / workspace push？ | 兩者 12-03 的 commit 已在 origin；本輪新增待 push |
| #5 canonical 反向同步機制 | 已於 `a5fd51b211` 建置（reverse-sync-check.py + SKILL.md「長期機制」段）。本輪實測該機制在 canonical 被封存時**誤報**，已修（restore + lock） |
| #6 晚報 cron error | **已自癒**，last=ok |
| #7 每週 job delivery_failed | 沿用判定：投遞層，觀察 |

---

## 引用

- **scripts/vault-link-fix.py** — 本輪新增並加入 skill `scripts/`，含 date-aware 守門。
- **scratch/vault-link-audit.py** — 稽核既有 commit 是否產生 mis-link（唯讀）。
- **scratch/vault-link-repair4.py** — 以 hunk-local 配對 + 完全行比對 + section 日期守門修復誤導。
