# neat-freak Session — 2026-12-08 16:00 UTC（/home/pigo，第四十 run）

**類型**：實質修復輪（non-verification）
**上一輪**：`skill-index-2026-12-08-session.md`（第三十九 run，04:00 UTC）
**本檔名稱**：`skill-index-2026-12-08b-session.md`（同日第二 run，檔名帶 `b` 後綴避免覆蓋）
**跨主機撞名預查**：`git fetch origin && git ls-tree -r origin/main --name-only | grep 2026-12-08`
→ upstream **無同名檔** → 符合 Pattern AAAAA 機制，安全。

---

## 本輪兩句話總結

1. **修掉一個「索引缺列」缺口（Pattern DDDDD 新增）**：`skills/follow-builders/` 是 2026-11-25
   收編進 repo 的 git submodule，其 `SKILL.md` 是**真實且活躍**的 skill（支撐運作中的 cron
   `7c0ef3b50e5a` AI Builders Digest，`docs/CRON-COUPLING.md` 有記載），
   但**從未被列入 `Skill_Index.md`** —— 連同族 submodule `skills/darwin-skill/` 都有列。
   根因：index 重建用的磁碟快照 `01-disk-inventory.json` mtime = **2026-08-24**，
   **早於 submodule 收編日** → 快照漏掃 → 後續增量 repair 沿用舊快照，未補。
2. **修掉一處 purpose cell 語意漂移（Pattern RRR-2 復發）**：upstream `bbe119b6b1` 重寫
   `skills/llm-wiki/SKILL.md`（18 insertions / 335 deletions），frontmatter `description`
   換成中文 v4.0.0 文案，但 index 的 purpose cell 仍是舊的 v3.1.0-darwin 英文版。

---

## Phase 1 — Vault Git（`~/Documents/Pigo_Obsidian`）

| 項目 | 值 |
|------|-----|
| branch | `main` |
| divergence | `origin/main...HEAD` = **0 / 0** |
| FF-safe | `git merge-base --is-ancestor origin/main HEAD` → **true** |
| unmerged | `git ls-files -u` → **0** |
| stash | **3 筆完整保留**（`news-20261207-wip` / `x-agent-20261204-index-wip` / `rebase-wip-20261201-1323`） |
| 工作樹 | **6 筆**（2 ` M` + 4 `??`）→ 量測期間被併發寫入者自動 commit 成 `787c23b4b`，複測 → **完全乾淨** |
| dangling | `LC_ALL=C git fsck --full` → **18**（8 commit / 7 tree / 3 blob）→ 逐一 `git cat-file -t` → **missing = 0** |
| 磁碟 | 79G avail (62%) |

### 併發寫入者（Pattern 11-12 條目複驗）

`/proc/*/cwd` 掃描 → **5 個行程 cwd = `~/Documents/Pigo_Obsidian`**：
`omp --restore`（PID 11318/11319）、herdr-core（PID 9940/9944）、以及本輪自身的 shell。
→ 依既有通則「有 active writer 就不 commit Vault」，本輪**未對 Vault 做任何 commit**。

### 700 筆 → 6 筆的收斂

04:00 輪記錄的 700 筆變更（329 ` D` + 276 `??` + 95 ` M`）在 16:00 輪已收斂為 6 筆 →
`787c23b4b Add news update 2026-12-09`（news cron）與 `33e79135d feat(daily): 2026-12-08 晚報` 已把
搬移成果收進 commit。**零資料遺失**（04:00 輪已逐檔 source_url 驗證）。

---

## Phase 2 — 記憶三軌

| 檔案 | canonical (`~/.hermes/memory/`) | Agent repo (`~/Documents/Agent/memory/`) | 結論 |
|------|------|------|------|
| `P0-core.md` | md5 `ab3f10a64033bcfca57862ed814ddf75` | md5 `ab3f10a64033bcfca57862ed814ddf75` | **IDENTICAL** |
| `P2-30days.md` | md5 `1e301a99cd7d81d6850017ebd0c9054e` | md5 `1e301a99cd7d81d6850017ebd0c9054e` | **IDENTICAL** |
| `P1-90days.md` | 1,965 B | 2,920 B | Pattern MMMM 設計（repo 為兩主機並陳超集）→ 不覆寫 |

---

## Phase 3 — Skill 一致性 / 索引口徑

| 檢查 | 結果 |
|------|------|
| `sync-check.py` | **CLEAN / exit 0**（canonical ↔ Agent repo 全檔 byte-identical；repo-root copy in sync；`__pycache__` 乾淨） |
| `skill-index-check.py`（修前） | 765 rows / header 764 → **DRIFT -1** + Root-level header=156 actual=157 + 可能需要 196≠197 |
| `skill-index-check.py`（修後） | **OVERALL: ✓ ALL CLEAN**（7/7）/ **765 rows** / 8 sections / api_key 32+197+536 |
| `verify-patch.py` | Summary **MATCH** / Per-section **ALL CLEAN (8 sections)** |
| RRR 語意補測 | 修前 **1 mismatch**（llm-wiki）→ 修後 **0 mismatch / 0 degraded** |
| 雙向比對 | index↔disk：disk-only（排除 `_dead-skills` / `_revived` / `*.bak` / `examples/` / `test/fixtures` / `.agents/`）= **0**；index-only dangling = **0** |
| `skill-collision-check.py` | 662 unique / 4 same-name / 4 identical / **0 AMBIG** |
| `mojibake-repair.py` | **15,212 md scanned, 0 hits** |
| `verify-skill-frontmatter.sh neat-freak` | **[OK]** |
| SKILL.md 三副本 | md5 全等 `99f1884dcdb0d53472eac57243e32b7b` / **3,656 行** / `references/` 147×3 / `scripts/` 13×3 |

### Pattern DDDDD（新增）：submodule 收編日 vs 索引快照日 —— 索引漏列的時序根因

**現象**：`skills/follow-builders/` 有 `SKILL.md`、被 git 追蹤（submodule）、被運作中的 cron 使用、
在 `docs/CRON-COUPLING.md` 有記載，**但 index 沒有它的 row**。

**診斷鏈**：

```
1. git ls-files -- skills/follow-builders/SKILL.md
   → fatal: Pathspec 'skills/follow-builders/SKILL.md' is in submodule 'skills/follow-builders'
   → 不是「沒被追蹤」，是「被 submodule 追蹤」
2. .gitmodules → 確認 3 個 submodule：darwin-skill / awesome-design-md / follow-builders
3. 對照 disk inventory：
   python3 -c "json.load(open('docs/.index-rebuild/01-disk-inventory.json'))"
   → entries 605；darwin-skill 有、follow-builders 無
4. stat docs/.index-rebuild/01-disk-inventory.json
   → mtime 2026-08-24 14:13  ← ★ 早於 submodule 收編日 2026-11-25
5. git log -1 -- skills/follow-builders/SKILL.md → 461ff3cc46 (2026-11-25 22:26)
6. 對照：darwin-skill 有 row、follow-builders 沒 row、awesome-design-md 根本沒有 SKILL.md
   → 收編後新增的那個有 SKILL.md 的 submodule 正是漏掉的那個
```

**通則**：
1. **索引快照的 mtime 必須與收編事件比對** —— 快照早於事件 → 快照天然漏掃，
   後續「增量 repair」若沿用舊快照，就會永遠漏。
2. **submodule 的 skill 判定不能用 `git ls-files -- <path>/SKILL.md`**（會 fatal），
   要用 `git submodule status` + `.gitmodules` 對照。
3. **「同族中一個有列、一個沒列」是強訊號** —— darwin-skill 有列而 follow-builders 沒列，
   這種不對稱比「兩者都沒列」更值得追。
4. **索引 row 存在與否不影響 skill 載入**（Hermes 掃磁碟，不讀 index），
   但會影響**人查索引找 skill**與**下游文件引用** —— 屬知識層缺口，必須補。

---

## Phase 4 — Cron / 備份 / retention

- `cron-output-cleanup.py` → removed **10 檔 / 134.4 KB**（多 job 各 1–2 檔 + root-level 4 檔）。
- 每日備份 `hermes-backup-20261208_000034.tar.gz`（114.5 MB）存在且 mtime = 2026-12-08 00:00 ✅。
- Hermes cron：**22 個中 21 ok / 1 error**
  - `fbb0a9e5147b`（BensBites + Readwise 每週精讀）→ error，streak=1。
    **定性：不是執行失敗，是「自檢未達門檻」** —— `last_error` 內容顯示本輪**已寫入 7 篇 Readwise 筆記**
    （實測 vault `08-Learning/*/2026-12-06_Readwise-*.md` **7 檔全部存在**），
    但 agent 自評「未從 vol-150 探測到 404」「未完成 BensBites 全清單計數」→ 依自身 FENCE 規則回報 FAILED。
    **資料層無損失；是 agent 對「完整盤點」的自我要求過高。**
  - `33f50df6ac6b`（每小時）**維持 ok** ✅（Pattern YYYYY 預期成立）。
  - `421c65050d13`（Vault Git Sync）ok。
- `neat-freak-hourly.sh` → **exit 0**，2 項警告：reverse-sync drift（REPO-ONLY 105 / FORWARD-DRIFT 342）、
  Agent repo 有未 commit 變更（本輪 9 筆 → 修後 10 筆）。

---

## Phase 5 — Vault 掃描

- `scratch/nf-prefix-repair.py --plan` → tracked .md **19,421 檔**、**files needing repair = 0**、
  **link targets rewritten = 0** → 重複前綴 regression 未復發。
- `scratch/vault-link-audit.py` → (A) mis-links **5**（全為 12-02 歷史 commit `4f859b165` 的既有爭議，
  非本輪產生）、(B) STILL LIVE **0**、(C) 獨立 date-prefix mismatch sweep **0**。
- 死鏈積壓 11,415 條（沿用 12-07 Decision #7，本輪未擴大）。

---

## 本輪實際修改

| 檔案 | 修改 |
|------|------|
| `docs/Skill_Index.md` | (1) 新增 `follow-builders` row（Root-level 區段，字母序位置）；(2) `llm-wiki` purpose cell 改為 frontmatter 原文；(3) 全部計數更新（Active 764→765、可能需要 196→197、Root-level 156→157、Category Map sum 764→765、header 說明 764→765）；(4) changelog 補 2026-12-08 條目 |
| `AGENTS.md`（OpenClaw workspace） | L44 + L107：`764` → **`765`** |
| `references/skill-index-2026-12-08b-session.md`（新增 ×3） | 本輪 run log + 完整量測值 |

## 口徑基準（下一輪勿沿用舊值）

- **Skill_Index Active Skills = 765**（8 sections；api_key 32 + 197 + 536）
- **SKILL.md = 3,656 行**（三副本 md5 全等）
- **references = 147 檔 ×3** / **scripts = 13 檔 ×3**
- **mojibake 掃描檔數 = 15,212**
- **collision = 662 unique / 4 same-name / 4 identical / 0 AMBIG**
- **Vault dangling = 18**（但**不可跨輪直接比較**，必須先 `LC_ALL=C` 再逐一 `cat-file -t` 驗證）
- **cron = 22 jobs / 21 ok / 1 error**
