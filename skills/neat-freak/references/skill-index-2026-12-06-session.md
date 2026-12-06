# neat-freak session reference — 2026-12-06 16:00 UTC（/home/pigo，第三十六 run）

## 一句话

**新 Pattern UUUU-2：Vault 的「重複筆記清理」會製造死鏈，而 MOC（`11-MOC/*.md`）不在既有 link-fix 腳本的 TARGETS 內 —— 所以死鏈會一直留在那裡等人類發現。**
本輪把受管索引檔（5 檔）的死鏈降到 **0**；同時**澄清一個被誤報的「Vault 資料遺失」**（`2026-06-09-Hermes-Agent-orange-paper` 早在 07-13 就被 `a21005fab` 去重刪除，link 卻留在 MOC）。

---

## 1. Pattern UUUU-2：去重刪檔 → link 沒跟著修 → 死鏈棲身在「沒人掃的索引檔」

### 症狀

`11-MOC/AI-Agent-MOC.md:69` 有一條死 wikilink：

```
- [[2026-06-09-Hermes-Agent-orange-paper]] — Hermes Agent 0.7→0.16：橙皮書重寫83頁 (hermes-agent)
```

目標檔 `08-Learning/01_AI-Agent/2026-06-09-Hermes-Agent-orange-paper.md` **在磁碟上不存在**。

### 為什麼一直沒人發現

`vault-link-fix.py` 與 `vault-link-audit.py` 的 TARGETS 只涵蓋 **4 個檔**：

```python
TARGETS = {
    "00-Inbox/index.md": "dir",
    "08-Learning/99_Maintenance/status/LLM-Wiki-Index.md": "root",
    "08-Learning/99_Maintenance/status/LLM-Wiki-Ingest-Log.md": "root",
    "08-Learning/08_Creative-Applications/index.md": "root",
}
```

**`11-MOC/` 下的 MOC 不在名單裡** → 掃描器每次都「全綠」，因為它從來沒看過那個檔。
本輪把 `11-MOC/AI-Agent-MOC.md` 加進獨立掃描，才第一次看到這條死鏈。

### 死鏈的真正成因（**不是資料遺失**）

`git log --diff-filter=D` 查到：

```
a21005fab cleanup: auto-remove 303 duplicate notes by source_url
  D 08-Learning/01_AI-Agent/2026-06-09-Hermes-Agent-orange-paper.md
```

該筆記與 `08-Learning/01_AI-Agent/2026-06-10-Hermes-orange-paper-83p.md` **同一篇 source_url**
（`https://x.com/AlchainHust/status/2064191302070137336`）→ 07-13 的去重批次刪了舊檔，
但 MOC 的 link 沒跟著改。

**重點：這是「link 沒修」，不是「檔案遺失」。** 用 `git rev-list --all --objects` 反查可證物件仍在磁碟
（`0db5d8877f0d32a7d9df56e09935152c57ebd01b` / `18c0b9b3574f711e08adeac019e9c852d91bf994`）。

### 修法（零刪除，只改 target）

```diff
-- [[2026-06-09-Hermes-Agent-orange-paper]] — Hermes Agent 0.7→0.16：橙皮書重寫83頁 (hermes-agent)
++ [[2026-06-10-Hermes-orange-paper-83p]] — Hermes Agent 0.7→0.16：橙皮書重寫83頁 (hermes-agent)
```

- 目標唯一命中（`find` → 只有 1 個 `2026-06-10-Hermes-orange-paper-83p.md`），無歧義。
- **保留顯示文字與 alias**（只動 target，符合既有 link 改寫安全邊界）。
- MOC 行數不變（418 → 418）。
- Vault commit `464a10c11`（1 檔 / 1 ins / 1 del）。

### 通則

1. **link 改寫腳本的 TARGETS 是「人工白名單」→ 覆蓋率必然有缺口。**
   每輪應另外跑一次「全 vault 受管索引檔」獨立掃描，把 `11-MOC/`、`02-Areas/`、
   `10-LLM-Wiki/` 下的 index 一併納入。
2. **被去重刪掉的筆記，link 不會自動跟著修** —— 去重批次（`cleanup: auto-remove ...`）
   必須連動更新引用該檔的所有索引，否則每次去重都在製造新的死鏈。
3. **判定「檔案遺失」前先反查物件庫**（`git rev-list --all --objects`）——
   這次又驗證一次：檔案不存在 ≠ 資料遺失。

---

## 2. 本輪實修（Vault）

### 2.1 死鏈掃描（獨立於既有腳本，含 11-MOC）

受管索引檔 5 檔：`00-Inbox/index.md`、`LLM-Wiki-Index.md`、`LLM-Wiki-Ingest-Log.md`、
`08_Creative-Applications/index.md`、**`11-MOC/AI-Agent-MOC.md`（本輪新增納入）**。

| 指標 | 修復前 | 修復後 |
|---|---|---|
| DEAD（完全無法解析） | 1 | **0** |
| AMBIGUOUS（basename 多重命中） | 3 | 3（皆為 `[[README]]` / `[[index]]` 之類泛用名，非本次範圍） |

> ⚠️ **量測陷阱（本次實踩）**：第一版掃描器把「含 `/` 的 path 型 link」也丟進 basename 索引查詢，
> 導致 **370+ 條假死鏈**。Obsidian 的解析語意是：
> - `[[含/的/路徑]]` → 相對 vault root 解析，**不做 basename fallback**；
> - `[[純檔名]]` → 全 vault basename 比對。
>
> 修正後才得到真值 1 條。**「wikilink checker」本身會造假死鏈**（Pattern TT 家族），
> 每次寫新的掃描器都要用「已知有效 link」做負向測試。

### 2.2 剩下的 1 條無解死鏈（保留）

`08-Learning/08_Creative-Applications/index.md:79`：
`[[2026-10-31_x-note_MinLiBuilds_921585_聊聊黄果短剧...]]`
→ `vault-link-fix.py --dry-run` 報 `unresolvable: 1`，磁碟上**從未存在**（prefix 比對 0 命中）。
**保留**：索引忠實反映「該筆記已不存在」，比移除更有資訊量。

### 2.3 未列管 intake（13 筆，僅登記不搬移）

`00-Inbox/` 有 208 檔 `.md`，其中 **13 檔未在 `00-Inbox/index.md` 登記**：

| 類別 | 筆數 | 檔案 |
|---|---|---|
| 12-06 Readwise（週精讀） | 7 | Joe-Maddalone / Justin-Michael / Lauren-Tan / Noah-Smith-Bumbition / Richard-Feldman / Wharton-Primer / jacob-Spawn |
| 12-05/12-06 youtube | 4 | AI造物所_Gemini與Flow製作MV / GaryChen_Hermes個人代理 / GeminiNotebook互動網站 / 科技牛馬_GoogleAIPro與Antigravity |
| AI-Builders-Digest | 1 | AI-Builders-Digest-20261205.md |
| 狀態檔（非筆記） | 1 | STATUS_ALL.md |

**本輪僅登記、不搬移**（Coordinator 未指派，且 Vault 有 46 個 `omp` / `herdr-core` 進程
的 cwd 指向 vault，搬移風險高）。沿用 12-03 / 12-04 既有「補登記未列管 intake」章節慣例。

**根因仍是同一個**：ingest 寫入器落檔後**不維護 index 登記**（病灶「filing/登記非原子」）。
2026-12-06 的 7 篇 Readwise 由 `fbb0a9e5147b` 寫入 —— 該 job 12-06 03:17 的 `last_status=error`，
但 7 篇檔案**確實寫入成功**（registry status 不可信，見 MEMORY 06-27「Apply Patch failed 假警報」家族）。

---

## 3. 其餘五 Phase 量測

### Phase 1 — Vault Git
- 開頭 `origin/main...HEAD` = **0/0**；`git status` 顯示 1 檔 staged（`00-Inbox/index.md`）
  + 10 檔 untracked（12-06 Readwise ×7 + youtube ×2 + transcript + 晚報）→ **由併發 job
  `1a47329c7`（Hermes Agent, 16:09）自行 commit**，本輪不需處理。
- 本輪 commit：`464a10c11`（1 檔 / 1 ins / 1 del）→ **0/1，未 push**。
- `git fsck --full` → **0 missing / 16 dangling**（4 commit / 8 tree / 3 blob + 其他），
  逐一 `git cat-file -t` 驗證 **16/16 物件仍在磁碟**（0 missing）。
- stash **3 筆**（`news-20261207-wip`、`x-agent-20261204-index-wip`、`rebase-wip-20261201-1323`）。
- 磁碟 **49G avail (77%)**。

### Phase 2 — Memory 三軌
- `P0-core.md` → canonical ↔ Agent repo **IDENTICAL**（md5 `ab3f10a6…`，12,388 B）。
- `P2-30days.md` → **IDENTICAL**（md5 `1e301a99…`，265 B）。
- `P1-90days.md` → canonical 1,965 B vs repo 2,920 B = Pattern MMMM 設計（repo 為兩主機並陳超集），
  **不以 canonical 覆寫**。

### Phase 3 — Skill 一致性 / 碰撞治理
- canonical `~/.hermes/skills/neat-freak/` 存在，`state: active` / **`locked: true`**（Pattern BBBB 防護有效）。
- **Agent repo merge**：fetch 後 **3 behind / 4 ahead** → `merge-tree --write-tree` **無衝突**（單一 tree OID
  `da8288e199be`）→ `git merge origin/main` **零衝突成功**，merge commit `ff4846508c`
  （7 檔 / 1978 ins / 31 del，全部是上游的 `STATUS_ALL.md` + `audio-cpp-local` + `x-agent` 改動，
  **neat-freak 產物零刪除**）。
- merge 前 safety bundle `.git/pre-merge-safety-20261206.bundle` → `bundle verify` **通過**。
- **SKILL.md 四份 md5 全等 `de930f466e7241a9d9cc4081bb648bde`**（3,520 行 / 附錄 72 段）。
- `references/` **143 檔 ×3 全等**（`diff -rq` canonical vs Agent repo vs workspace 全空）。
- `scripts/` 全等；`sync-check.py`（canonical ↔ Agent repo）→ **CLEAN**。
- `skill-index-check.py` → **OVERALL: ✓ ALL CLEAN**（**763 rows**（上游新增 `audio-cpp-local`）/ 8 sections /
  dangling 0 / purpose 0 / API key 32+195+536）。
  ⚠️ 合併前先在 `/tmp/nf_check` 用 `AGENT_ROOT` 預演 → dangling 763（該目錄沒有 `skills/` 樹）→ **證明 checker 可用 `AGENT_ROOT` 做隔離驗證**。
- `skill-collision-check.py` → **656 unique / 4 same-name / 4 identical / 0 AMBIG**。
- `mojibake-repair.py` → **15,078 md / 0 hits**。
- `verify-skill-frontmatter.sh neat-freak` → **[OK]**。
- `vault-link-fix.py --dry-run` → **0 candidates / 1 unresolvable**（已知無解集合）。
- `vault-link-audit.py` → section A 5 筆舊 mis-link（**全部已於 12-05 修復並 re-point**，
  該 audit 工具重建 12-02 commit 的 before/after 對照，屬**歷史快照報告**，非現況）；
  **STILL LIVE = 0**、**date-prefix mismatch = 0**。

### Phase 4 — Cron / 備份 / retention
- `cron-output-cleanup.py` → removed **19 檔 / 444.3 KB**。
- 每日備份 **`hermes-backup-20261206_000041.tar.gz`**（**12,586 筆** / memory 三軌 3 命中 / `.env` ×8 ✓
  （含 root + profiles ×4 + external/Documents）/ plugins ✓ / kanban.db ✓）→ Pattern TTTT 通過。備份目錄維持 7 份。
- Hermes cron：`337ca0092eb1` 備份 **ok**；`6ca3edf45d2b` Gmail **ok**；`0c0aca87f467` 晚報 **ok**；
  `33f50df6ac6b` 每小時 **ok**；`6688a47a4861` X 監控 **ok**（上輪 error streak 1 已自癒）；
  `fbb0a9e5147b` 週精讀 **error (streak 1)** —— 但**產物 7 篇 Readwise 確實寫入**（registry status 不可信）；
  `ab7c0d1f2a95` **delivery_failed**（投遞層，沿用判定）。

### Phase 5 — 提交（**全部未 push**）
- **Agent repo** `ff4846508c`（merge，7 檔）+ `1a47329c7`（12-06 16:00 UTC run 的 reference + appendix）→ **0/2，未 push**。
- **Vault** `464a10c11`（1 檔 / 1 ins / 1 del）→ **0/1，未 push**。
- **OpenClaw workspace**（本機分支 `neat-freak-2026-11-30`）→ 本輪無 commit（handover 檔待寫）。
- **未混入他 session 成果**：Agent repo 的 `skills/x-agent/scripts/link_related_notes.py`（worktree modified，**未 stage**）、
  `artifacts/`（22 筆 untracked）、`herdr-essentials/`；workspace 的 `DREAMS.md`、
  `scratch/research-heartbeat/state/LOOP-STATE.md`、`memory/dreaming/*`（5 檔 untracked）。

---

## 4. 新上呈（需 Pigo 裁決）

1. **OpenClaw cron `31f0439f`（本 job）上一輪 04:00 UTC 失敗** —— 根因 **minimax Token Plan 402 billing**
   （「All models failed (2)」），**非 vault 問題**。但本輪 16:00 執行成功（model `minimax/MiniMax-M3` 可用），
   推測為額度恢復或 fallback 生效。**建議觀察**：若下輪又 402，需 Pigo 執行
   `openclaw models auth login --provider minimax` 或升級方案。
2. **Agent repo `ff4846508c` + `1a47329c7` 是否 push** —— merge commit 只含上游 `STATUS_ALL.md` /
   `audio-cpp-local` / `x-agent` 改動 + 本輪 neat-freak 產物，neat-freak 區 **0 deletions**。
   **建議 push**（否則下次 merge 會再撞）。
3. **Vault `464a10c11` 是否 push** —— 1 檔死鏈修復，零刪除。**建議 push**。
4. **`11-MOC/` 與其他 index 是否納入 link-fix 腳本的 TARGETS** —— 本輪用獨立腳本掃描才發現死鏈。
   **建議**把 `11-MOC/*.md` 正式加進 `vault-link-fix.py` 的 `TARGETS`（改腳本，非本輪 scope）。
5. **`fbb0a9e5147b`（週精讀）error streak 1 但產物成功** —— 建議**不要**依 registry status 判失敗，
   改依產物存在性（Pattern TTTT）。

---

## 5. 下一輪重跑重點

- (a) canonical `~/.hermes/skills/neat-freak/` 是否存在且 `state: active`（curator 封存是靜默的）；
- (b) **12-06 reference 檔名是否撞名** —— `/home/x` 主機當天已有 `12-06` 系 run，
      若撞名依 11-12c / 12-02 機制移到下一個空字母後綴（本機建議 `12-06b`）；
- (c) Vault 是否又進入 rebase 衝突（12-01/12-02 復發，12-03～12-06 未復發）；
- (d) **Agent repo 是否又有跨主機撞名**（merge 後 references 143 檔）；
- (e) **死鏈掃描必須含 `11-MOC/`**（本輪新發現的缺口）；
- (f) mis-link = 0（且先驗工具本身）；
- (g) 每小時 `33f50df6ac6b` 是否維持 `last_status=ok`；
- (h) AMBIG = 0；mojibake = 0 hits；
- (i) 每日 tarball 是否「隔天早上檢查存在」；
- (j) 磁碟 avail 是否跌破 40G（目前 49G）；
- (k) `git stash list` 是否出現新的 rebase-wip stash（新的遺失風險窗口）；
- (l) SKILL.md 內 102 條 unique reference link 是否全部可解析（本輪實測 MISSING = 0）；
- (m) **Skill_Index 數字已由 762 → 763**（上游新增 `audio-cpp-local`）—— 下一輪以 763 為基準，不要沿用 762。
