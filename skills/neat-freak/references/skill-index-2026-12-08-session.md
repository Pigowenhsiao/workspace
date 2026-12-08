# neat-freak Session — 2026-12-08 04:00 UTC（/home/pigo，第三十九 run）

**類型**：實質修復輪（non-verification）
**上一輪**：`skill-index-2026-12-07b-session.md`（第三十八 run，17:00 UTC，複驗輪）
**本檔名稱**：`skill-index-2026-12-08-session.md`
**跨主機撞名預查**：`git fetch origin && git ls-tree -r origin/main --name-only | grep 2026-12-08`
→ upstream **無同名檔**（無 `12-08*`）→ 符合 Pattern AAAAA 機制，安全。

---

## 本輪兩句話總結

1. **找出一個真 bug（Pattern BBBBB）**：本機 `LANG=zh_TW.UTF-8` 使 `git fsck` 輸出中文「懸空」，
   導致 SKILL.md 與 reference 多處記載的 `git fsck --full | grep "dangling"`
   **永遠回傳 0 → 假乾淨**。實測：`LC_ALL=C` = **18**、`zh_TW` = **0**（同一 repo、同一 commit）。
2. **修掉一處知識層腐敗**：workspace `AGENTS.md` 兩處宣稱 `760` skills，
   權威值是 **764** → 已修。

---

## Phase 1 — Vault Git（`~/Documents/Pigo_Obsidian`）

| 項目 | 值 |
|------|-----|
| branch | `main` |
| divergence | `origin/main...HEAD` = **0 / 1** |
| ahead commit | `c51489654`（`chore: auto commit by Codex at 2026-12-07T23:26:02+00:00`） |
| FF-safe | `git merge-base --is-ancestor origin/main HEAD` → **true** |
| unmerged | `git ls-files -u` → **0** |
| `core.whitespace` | `cr-at-eol`（持續有效） |
| 工作樹 | **700 筆變更**（329 ` D` + 276 `??` + 95 ` M`） |
| stash | **3 筆完整保留**：`news-20261207-wip` / `x-agent-20261204-index-wip` / `rebase-wip-20261201-1323` |
| `git fsck --full` | **18 dangling**（8 commit / 7 tree / 3 blob） |
| dangling 逐一驗證 | `git cat-file -t` → **missing = 0**（全部仍在磁碟，**不清**） |
| 磁碟 | **80G avail (62%)** |

### 工作樹 700 筆變更的定性（Pattern CCCCC 的實例）

**不是資料遺失，是批次搬移。** 判定鏈：

```
1. status 統計 + 目錄分布
   → 329 D 全部在 00-Inbox/；276 ?? 主要在 08-Learning/ (259) + 03-Resources/ (16)
2. 目錄 mtime
   → 00-Inbox mtime = 2026-12-08 02:25:36（搬移當刻），磁碟只剩 index.md / STATUS_ALL.md / log.md
3. 執行者 state 檔
   → 12-Meta/states/sorter.md: last-run "2026-12-08" / inbox-count 3 / filed-count 251 / deleted-count 69
4. decision trail + digest
   → /home/pigo/Documents/Pigo_Obsidian_backups/inbox-triage-2026-12-08/
     （decision-trail.tsv / digest.md / backup-files.json / final-path-map.json，13 檔）
   → digest 明載：320 篇分類、251 搬移、69 份重複副本併入 61 組 canonical 後移除、來源 URL 已保留
5. ★ 逐檔存活檢查（329/329 全查）
   → 以 source_url 為內容層指標，對全 vault 建 URL 索引後查詢
   → 326 檔：source_url 在 vault 內有存活位置
   → 剩 3 檔也各有對應搬移位置：
       00-Inbox/2026-12-07_finance-cron-summary.md
         → 08-Learning/06_Finance-Markets/2026-12-07_finance-cron-summary.md
       00-Inbox/transcripts/UBz4J-KlmBw.transcript.txt
         → 08-Learning/01_AI-Agent/transcripts/UBz4J-KlmBw.transcript.txt
       00-Inbox/transcripts/sfBZQFJv4qs.transcript.txt
         → 08-Learning/03_Prompt-Context-Engineering/transcripts/sfBZQFJv4qs.transcript.txt
   → 結論：零資料遺失
```

**byte 比對交叉驗證**（256 個有同名 untracked 對應者）：
`identical_moves = 6` / `content_diff = 250` —— 差異是 frontmatter 正規化
（`status: filed` / `filed-date` / `location`）與 self-wikilink 路徑更新，**內容主體保留**。

**14 檔「basename 在 vault 找不到」者 → 全數是去重合併的來源副本**，
逐一以 source_url 反查，14/14 都在對應 canonical 筆記中（例：
`2127873184880074782` → `08-Learning/07_Business-Finance/business/2026-12-02_x-note_shao__meng_795463_…md`）。

---

## Phase 2 — 記憶三軌

| 軌 | canonical | Agent repo | 判定 |
|----|-----------|-----------|------|
| `P0-core.md` | `ab3f10a6…` | `ab3f10a6…` | **IDENTICAL**（12,388 B） |
| `P2-30days.md` | `1e301a99…` | `1e301a99…` | **IDENTICAL**（265 B） |
| `P1-90days.md` | 1,965 B | 2,920 B | **Pattern MMMM 的設計**（repo 為兩主機並陳超集）→ **不覆寫** |

`MEMORY.md`（workspace 端）本輪無需變更。

---

## Phase 3 — Skill 一致性 / 碰撞治理

| 檢查 | 結果 |
|------|------|
| `sync-check.py` | **CLEAN / exit 0**（canonical ↔ Agent repo 全檔 byte-identical；`__pycache__` 乾淨） |
| `skill-index-check.py` | **OVERALL: ✓ ALL CLEAN** — **764 rows** / 8 sections / api_key 32+196+536 |
| `verify-patch.py` | **Summary MATCH / Per-section ALL CLEAN (8 sections)** |
| `skill-collision-check.py` | **662 unique / 4 same-name / 4 identical / 0 AMBIG** |
| `mojibake-repair.py` | **15,204 md scanned / 0 hits** |
| `verify-skill-frontmatter.sh neat-freak` | **[OK]** |
| SKILL.md 三份 md5 | 全等 `5fb48821dc02542a46ccb8fd3739413c`（3,576 行；本輪新增後行數增加） |
| `references/` | **146 檔 ×3**（canonical / Agent repo / OpenClaw workspace） |
| `scripts/` | **13 檔 ×3** |

---

## Phase 4 — Cron / 備份 / retention

- `cron-output-cleanup.py` → removed **15 檔 / 357.7 KB**（多個 job 各清 1–2 檔 + root-level 3 檔）
- 每日備份 `hermes-backup-20261208_000034.tar.gz`（114.5 MB / **12,667 筆**）
  - memory 三軌命中 **4**、`.env` 命中 **8**
- 磁碟 **80G avail (62%)**
- Hermes cron：**22 個中 20 ok / 2 error**
  - `fbb0a9e5147b`（週精讀）error — **跨輪延續**
  - `6ca3edf45d2b`（Gmail Ingest）error — **跨輪延續**
  - **`33f50df6ac6b`（每小時）已轉 `ok`** ✅（12-07 輪的 YYYY 預期成立：`last_status` 已刷新）
  - `421c65050d13`（Vault Git Sync）ok
- `neat-freak-hourly.sh` → **exit 0**，3 項警告：reverse-sync drift、Vault 707 筆未 commit、Agent 9 筆未 commit

---

## Phase 5 — Vault 掃描

- `scratch/nf-prefix-repair.py --plan` → tracked .md **19,147 檔** / **files needing repair = 0** /
  **link targets rewritten = 0** → **重複前綴 regression 未復發**
- `scratch/vault-link-audit.py` →
  - (A) mis-links **5**（全為 12-02 歷史 commit `4f859b165` 的既有爭議，**非本輪產生**）
  - (B) STILL LIVE **0**
  - (C) 獨立 date-prefix mismatch sweep **0**

---

## 本輪實際修改

### 1. `references/dangling-objects.md`（canonical）
新增「⚠️ locale 陷阱」段落：實測對照表（`LC_ALL=C` = 18 vs `zh_TW` = 0）+ 三種正確寫法 +
「共用文件不得含主機特定 locale 假設」的通則。

### 2. `scripts/git-dangling-cleanup.sh`（canonical）
Step 3 驗證改為 `LC_ALL=C git fsck --full --no-progress 2>&1 | grep -q "dangling"`
（原寫法在 zh_TW locale 會把「仍有 dangling」誤判成「已清乾淨」→ exit 0 假綠燈）

### 3. `SKILL.md`（canonical）
新增 **Pattern BBBBB**（locale 本地化假乾淨）與 **Pattern CCCCC**
（第三方排程器批次搬移的工作樹 ` D` 必須用 URL 存活檢查判定），
並新增本 run 的附錄條目。

### 4. `AGENTS.md`（OpenClaw workspace）
- L44：`760 active skills 索引` → **`764 active skills 索引`**
- L107：`（760 skills）` → **`（764 skills）`**

---

## 跨主機撞名預查（Pattern AAAAA）

```bash
git -C ~/Documents/Agent fetch origin
git -C ~/Documents/Agent ls-tree -r origin/main --name-only | grep -i "2026-12-08"
# → 無輸出（upstream 無 12-08* 檔）
```

---

## 未處理 / 待裁決

1. **三個 repo 的 commit 全部未 push**（本 job 規則：commit 後待檢查再推）
   - Vault：`c51489654`（0/1，FF-safe，dry-run 乾淨）
   - Agent repo：`71e071ddc9` + `7c118b592c` + `77e383d1d0`（0/3，dry-run `bbe119b6b1..77e383d1d0`）
   - OpenClaw workspace：`neat-freak-2026-11-30` 分支 0/3（**不合 master**，master 已分岔）
2. **全 vault 11,415 條既有 path 型死鏈積壓**（沿用 12-07 Decision #7）
3. **`reverse-sync-check.py` FORWARD-DRIFT 342 檔 / REPO-ONLY 105 檔**（屬結構／代際差）
4. **34 個 reference 檔未被 SKILL.md 附錄列入**（上游基線同樣 34/144，**非本輪造成**）
5. **Hermes cron `fbb0a9e5147b` / `6ca3edf45d2b` 持續 error**（跨輪延續）
6. **Agent repo 的 `artifacts/` 8 個 12-07 JSON 產物 + `poster_summary.py` 修改未 commit**（非 neat-freak scope）

---

## 下輪重點

- (a) canonical `~/.hermes/skills/neat-freak/` 是否仍存在 + curator lock 在位
- (b) **所有 fsck 量測務必用 `LC_ALL=C`**（本輪新增）
- (c) Vault 是否又產生重複 path segment（`nf-prefix-repair.py --plan` → 本輪 0）
- (d) **Vault 工作樹若再出現大量 ` D`，先跑 source_url 存活檢查再下結論**（本輪新增流程）
- (e) `git ls-files` 一律 `-z` + `core.quotepath=false`
- (f) session reference 檔名撞名預查（`git fetch` + `git ls-tree -r origin/main`）
- (g) Vault rebase 衝突（12-01/12-02 復發，12-03～12-08 未復發）
- (h) mis-link = 0（目前 A=5 為歷史爭議）；AMBIG = 0；mojibake = 0 hits
- (i) 每日 tarball 隔天早上檢查存在（Pattern TTTT）
- (j) 磁碟 avail 是否跌破 40G（目前 80G）
- (k) `git stash list` 是否出現新的 rebase-wip stash
- (l) **SKILL.md 附錄完整性**：本 run 的 `12-08` reference 已列入
- (m) **Skill_Index 基準 = 764**
