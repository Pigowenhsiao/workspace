# Cron Handover — neat-freak 2026-12-08 04:00 UTC（第三十九 run，本機 `/home/pigo`）

<!-- project: github.com/Pigowenhsiao/workspace -->

> OpenClaw cron `31f0439f-532f-4e3e-8e14-38d4a82aadd1`（neat-freak daily sync，`0 */12 * * *` Asia/Taipei）。
> 延續 12-07 兩輪（16:00 / 17:00 UTC）。
> **本輪是實質修復輪（非複驗輪）**：找出並修掉一個真 bug + 一處知識層數字腐敗。
> 前置檔：`memory/handoffs/neat-freak_2026-12-07.md`（第三十八 run，17:00 UTC，複驗輪）。

## Goal

執行 neat-freak skill 的每日 Vault 整理與同步檢查（Phase 1–5）：三層 Git 狀態、記憶三軌一致性、
neat-freak skill 多副本完整性、Skill_Index 口徑、skill 名稱碰撞、cron output retention、
Hermes backup、Vault 死鏈 / regression 掃描、dangling 物件驗證。

**本輪實際產出**：
1. **修掉一個真 bug（Pattern BBBBB）**：`git fsck` 輸出**跟隨 locale 本地化** → 本機 `LANG=zh_TW.UTF-8`
   下 git 印「懸空」，導致 SKILL.md / reference 多處記載的 `git fsck --full | grep "dangling"`
   **永遠回傳 0 → 假乾淨**。同一 repo 實測：`LC_ALL=C` = **18**、`zh_TW` = **0**。
   已修 `references/dangling-objects.md` + `scripts/git-dangling-cleanup.sh`。
2. **修掉一處知識層腐敗**：workspace `AGENTS.md` 兩處宣稱 `760` skills，權威值 **764** → 已修。
3. **新增 Pattern CCCCC**：第三方排程器批次搬移會在工作樹留下大量 ` D`，
   必須用 **source_url 存活檢查**（而非 basename 比對）判定資料遺失。
4. **Vault 700 筆變更定性完成**（329 ` D` + 276 `??` + 95 ` M`）→ **零資料遺失**，逐一驗證。
5. 新增 session reference `skill-index-2026-12-08-session.md`（188 行）。

## Current State

### ✅ Phase 1 — Vault Git（`~/Documents/Pigo_Obsidian`）
- branch `main`，`origin/main...HEAD` = **0/1**（`c51489654` 未 push）。
- `git merge-base --is-ancestor origin/main HEAD` → **true**（FF-safe）；`git ls-files -u` → **0**。
- `core.whitespace = cr-at-eol` 持續有效；stash **3 筆完整保留**
  （`news-20261207-wip` / `x-agent-20261204-index-wip` / `rebase-wip-20261201-1323`）。
- **`git fsck --full` → 18 dangling**（8 commit / 7 tree / 3 blob）→ 逐一 `git cat-file -t` → **missing = 0**
  （全部仍在磁碟，**不清**）。
- 工作樹 **700 筆變更** → **確認為批次搬移、零資料遺失**（詳見下方「700 筆變更定性」）。
- 磁碟 **80G avail (62%)**（12-07 輪為 47G / 78%，主因是 `~/.hermes` 備份輪替 + inode 回收）。
- `git push --dry-run origin main` → `5af9d94ce..c51489654 main -> main`（乾淨 FF）。

### ✅ Phase 2 — Memory 三軌
- `P0-core.md` → canonical ↔ Agent repo **IDENTICAL**（md5 `ab3f10a6…`，12,388 B）。
- `P2-30days.md` → **IDENTICAL**（md5 `1e301a99…`，265 B）。
- `P1-90days.md` → canonical 1,965 B vs repo 2,920 B = **Pattern MMMM 的設計**（repo 為兩主機並陳超集）→ 不覆寫。
- `MEMORY.md`（workspace 端）本輪無 12-08 條目 → 記憶主檔本輪無需變更。

### ✅ Phase 3 — Skill 一致性 / 碰撞治理
- `sync-check.py` → **CLEAN / exit 0**（canonical ↔ Agent repo 全檔 byte-identical；`__pycache__` 乾淨）。
  （過程中曾因漏同步 repo-root copy 而報 DRIFT，已補齊後轉綠。）
- `skill-index-check.py` → **OVERALL: ✓ ALL CLEAN**（**764 rows** / 8 sections / api_key 32+196+536）。
- `verify-patch.py` → **Summary MATCH / Per-section ALL CLEAN (8 sections)**。
- `skill-collision-check.py` → **662 unique / 4 same-name / 4 identical / 0 AMBIG**。
- `mojibake-repair.py` → **15,204 md / 0 hits**；`verify-skill-frontmatter.sh neat-freak` → **[OK]**。
- SKILL.md **三份**（canonical / Agent repo / workspace root copy）md5 全等 `99f1884dc02542a…`
  → **3,656 行**（本輪 +80 行）；`references/` **147 檔 ×3**；`scripts/` **13 檔 ×3**。

### ✅ Phase 4 — Cron / 備份 / retention
- `cron-output-cleanup.py` → removed **15 檔 / 357.7 KB**（多 job 各 1–2 檔 + root-level 3 檔）。
- 每日備份 `hermes-backup-20261208_000034.tar.gz`（114.5 MB / **12,667 筆** / memory 三軌 4 命中 / `.env` 8）。
- Hermes cron：**22 個中 20 ok / 2 error**
  - `fbb0a9e5147b`（週精讀）、`6ca3edf45d2b`（Gmail Ingest）→ **跨輪延續，非本輪 scope**。
  - **`33f50df6ac6b`（每小時）已轉 `ok`** ✅ —— 12-07 輪的 Pattern YYYYY 預期成立（`last_status` 已刷新）。
  - `421c65050d13`（Vault Git Sync）ok。
- `neat-freak-hourly.sh` → **exit 0**，3 項警告：reverse-sync drift、Vault 707 筆未 commit、Agent 9 筆未 commit。

### ✅ Phase 5 — Vault 掃描
- `scratch/nf-prefix-repair.py --plan` → tracked .md **19,147 檔**、**files needing repair = 0**、
  **link targets rewritten = 0** → **重複前綴 regression 未復發**。
- `scratch/vault-link-audit.py` → (A) mis-links **5**（全為 12-02 歷史 commit `4f859b165` 的既有爭議，
  非本輪產生）、(B) STILL LIVE **0**、(C) 獨立 date-prefix mismatch sweep **0**。

### ✅ 700 筆變更定性（Pattern CCCCC 的實例，零資料遺失）
判定鏈：`status 統計 + 目錄分布` → `目錄 mtime` → `12-Meta/states/sorter.md`（`last-run: 2026-12-08` /
`filed-count: 251` / `deleted-count: 69`）→ 外部備份 `/home/pigo/Documents/Pigo_Obsidian_backups/inbox-triage-2026-12-08/`
（13 檔，含 `decision-trail.tsv` / `digest.md` / `final-path-map.json`）→ **★ 逐檔 source_url 存活檢查（329/329 全查）**。

- **329 ` D` 全部在 `00-Inbox/`**；磁碟上 `00-Inbox/` 僅剩 `index.md` / `STATUS_ALL.md` / `log.md`
  （mtime = 2026-12-08 02:25:36 = 搬移當刻）。
- **326 檔**的 `source_url` 在全 vault 有存活位置；**剩 3 檔**也各自有對應搬移位置：
  - `00-Inbox/2026-12-07_finance-cron-summary.md` → `08-Learning/06_Finance-Markets/2026-12-07_finance-cron-summary.md`
  - `00-Inbox/transcripts/UBz4J-KlmBw.transcript.txt` → `08-Learning/01_AI-Agent/transcripts/UBz4J-KlmBw.transcript.txt`
  - `00-Inbox/transcripts/sfBZQFJv4qs.transcript.txt` → `08-Learning/03_Prompt-Context-Engineering/transcripts/sfBZQFJv4qs.transcript.txt`
- **14 檔「basename 在 vault 找不到」者 → 全數是去重合併的來源副本**，逐一以 source_url 反查
  **14/14 都在對應 canonical 筆記中**（例：`2127873184880074782` →
  `08-Learning/07_Business-Finance/business/2026-12-02_x-note_shao__meng_795463_…md`）。
- byte 交叉驗證（256 個有同名 untracked 對應者）：`identical_moves = 6` / `content_diff = 250`
  → 差異是 frontmatter 正規化（`status: filed` / `filed-date` / `location`）與 self-wikilink 路徑更新，
  **內容主體保留**。
- **結論：零資料遺失。**

### ✅ 本輪實際修改（皆已 commit）
| 檔案 | 修改 |
|------|------|
| `references/dangling-objects.md`（canonical + 2 份） | 新增「⚠️ locale 陷阱」段落（實測對照表 + 三種正確寫法） |
| `scripts/git-dangling-cleanup.sh`（canonical + 2 份） | Step 3 驗證改為 `LC_ALL=C git fsck … \| grep -q "dangling"` |
| `SKILL.md`（canonical + 3 份含 root copy） | 新增 Pattern BBBBB / CCCCC + 本 run 附錄條目（3,576 → 3,656 行） |
| `references/skill-index-2026-12-08-session.md`（新增 ×3） | 本輪 run log + 完整量測值 |
| `AGENTS.md`（workspace） | L44 + L107：`760` → **`764`** |

### ⚠️ 未完成 / 未處理
- **三個 repo 的 commit 全部未 push**（本 job 規則：commit 後待檢查再推）。最終狀態：
  - Vault `c51489654`（0/1）
  - Agent repo `71e071ddc9` + `7c118b592c` + `77e383d1d0` + **本輪 `3eb142e267`**（0/4）
  - OpenClaw workspace `1e02353` + `bc0bb83` + `ef174da` + **本輪 `c37b9bc`**
    （對 `origin/neat-freak-2026-11-30` = 0/4；對 `origin/master` = 0/14，已分岔，**不可合 master**）
- **三個 `git push --dry-run` 全為乾淨 fast-forward**（無 force、無 rejected）：
  - Vault `5af9d94ce..c51489654`
  - Agent `bbe119b6b1..3eb142e267`
  - workspace `e1d5f11..c37b9bc`（分支 `neat-freak-2026-11-30`）
- `reverse-sync-check.py` → REPO-ONLY **105** / FORWARD-DRIFT **342**（屬結構代際差）。
- 全 vault **11,415 條既有 path 型死鏈積壓**（沿用 12-07 Decision #7，本輪未擴大處理範圍）。
- **34 個 reference 檔未被 SKILL.md 附錄列入**（147 檔中 113 檔有附錄條目）→ 屬**上游既有狀態**
  （在 `bbe119b6b1` 基線同樣是 34/144），非本輪造成。
- **Agent repo 的 `artifacts/` 8 個 12-07 JSON 產物 + `skills/x-agent/scripts/poster_summary.py` 修改未 commit**
  → 非 neat-freak scope，**刻意未混入**本次 commit。

## Source Chain

```bash
# ── Phase 1：Vault Git ──
git -C ~/Documents/Pigo_Obsidian rev-list --left-right --count origin/main...HEAD   # 0 1
git -C ~/Documents/Pigo_Obsidian merge-base --is-ancestor origin/main HEAD          # true
git -C ~/Documents/Pigo_Obsidian ls-files -u | wc -l                                # 0
git -C ~/Documents/Pigo_Obsidian stash list                                         # 3 筆
git -C ~/Documents/Pigo_Obsidian push --dry-run origin main                         # 5af9d94ce..c51489654

# ★ locale 假乾淨（Pattern BBBBB 的核心實測）
cd ~/Documents/Pigo_Obsidian
LC_ALL=C git fsck --full 2>&1 | grep -cE "dangling"                                 # 18
LC_ALL=zh_TW.UTF-8 git fsck --full 2>&1 | grep -cE "dangling"                       # 0  ❌
LC_ALL=zh_TW.UTF-8 git fsck --full 2>&1 | head -3                                   # 懸空 commit 2149f0198f…
git fsck --full 2>&1 | grep -E "dangling|懸空" | awk '{print $3}' > /tmp/dang2.txt  # 18 筆
while read o; do git cat-file -t "$o" || echo "MISSING $o"; done < /tmp/dang2.txt    # missing=0

# ── 700 筆變更定性（Pattern CCCCC）──
git -C ~/Documents/Pigo_Obsidian -c core.quotepath=false status --short -z          # 700 筆
git -C ~/Documents/Pigo_Obsidian -c core.quotepath=false status --short | awk '{print substr($0,1,2)}' | sort | uniq -c
#   276 ?? / 329 " D" / 95 " M"
stat -c '%y %n' ~/Documents/Pigo_Obsidian/00-Inbox                                # 02:25:36（搬移當刻）
cat ~/Documents/Pigo_Obsidian/12-Meta/states/sorter.md                             # last-run 2026-12-08 / filed 251 / deleted 69
# ★ 逐檔 source_url 存活檢查（329/329 全查，非抽樣）
#   → 326 檔 source_url 有存活位置；3 檔各有對應搬移位置；14 檔去重者 14/14 在 canonical

# ── Phase 2：記憶三軌 ──
md5sum ~/.hermes/memory/P{0-core,2-30days}.md ~/Documents/Agent/memory/P{0-core,2-30days}.md

# ── Phase 3：skill 一致性 ──
python3 ~/.hermes/skills/neat-freak/scripts/sync-check.py                        # CLEAN / exit 0
AGENT_ROOT=~/Documents/Agent python3 .../skill-index-check.py                      # ALL CLEAN (764)
AGENT_ROOT=~/Documents/Agent python3 .../verify-patch.py                          # MATCH / 8 sections
python3 .../skill-collision-check.py                                              # 662 / 4 / 4 / 0 AMBIG
python3 .../mojibake-repair.py                                                    # 15204 md / 0 hits
bash ~/.hermes/skills/neat-freak/scripts/verify-skill-frontmatter.sh neat-freak   # [OK]
md5sum <3 份 SKILL.md> <3 份 dangling-objects.md> <3 份 git-dangling-cleanup.sh> # 全等

# ── Phase 4：cron / 備份 ──
python3 .../cron-output-cleanup.py                                                 # 15 檔 / 357.7 KB
tar tzf ~/Documents/hermes-backups/hermes-backup-20261208_000034.tar.gz | wc -l    # 12,667
df -h / | tail -1                                                                 # 80G avail (62%)
bash ~/.hermes/scripts/neat-freak-hourly.sh                                       # exit 0

# ── Phase 5：Vault 掃描 ──
python3 ~/.openclaw/workspace/scratch/nf-prefix-repair.py --plan                  # 19147 檔 / 0 needing repair
python3 ~/.openclaw/workspace/scratch/vault-link-audit.py                         # 5 / 0 / 0

# ── 跨主機撞名預查（Pattern AAAAA）──
git -C ~/Documents/Agent fetch origin
git -C ~/Documents/Agent ls-tree -r origin/main --name-only | grep -i "2026-12-08" # 無輸出
```

### 驗證輸出摘要
```
sync-check          : RESULT: CLEAN (exit 0)
skill-index-check   : OVERALL: ✓ ALL CLEAN  (764 rows / 8 sections)
verify-patch        : Summary MATCH / Per-section ALL CLEAN (8 sections)
collision           : 662 unique / 4 same-name / 0 AMBIG
mojibake            : 15204 md scanned, 0 hits
frontmatter         : [OK]
hourly script       : exit 0（3 項警告：reverse-sync drift / 2 個 repo 未 commit）
SKILL.md            : 3,656 行 / 三份 md5 全等 99f1884d… / references 147×3 / scripts 13×3
git fsck --full     : LC_ALL=C → 18 dangling（8 commit / 7 tree / 3 blob）→ cat-file missing = 0
                      LC_ALL=zh_TW → 0  ❌（假乾淨，Pattern BBBBB）
Vault 工作樹        : 700 筆（276 ?? / 329 " D" / 95 " M"）→ 329/329 source_url 存活 → 零資料遺失
Skill_Index         : 764 rows / 8 sections ALL CLEAN
backup              : hermes-backup-20261208_000034.tar.gz / 12,667 筆
磁碟                : 80G avail (62%)
nf-prefix-repair    : 19147 tracked md / 0 needing repair / 0 rewritten
vault-link-audit    : A=5（既有歷史爭議）/ B=0 / C=0
```

## Decision Needed

1. **Vault `c51489654` 是否 push** —— 68 檔（含 43 檔 `00-Inbox/` 新增 + 12-Meta + scripts），
   零檔案刪除（3 筆是行數修改，非刪檔）、FF-safe、dry-run 乾淨。**建議 push**。
2. **Agent repo `71e071ddc9` + `7c118b592c` + `77e383d1d0` + `3eb142e267` 是否 push** ——
   前三者為 12-07 兩輪產出（口徑修正 + Pattern YYYYY/ZZZZZZ/AAAAA），
   `3eb142e267` 為本輪（Pattern BBBBB/CCCCC + locale-safe 修補 + session reference，**0 deletions**）。
   **建議 push**。
3. **OpenClaw workspace 分支 `neat-freak-2026-11-30` 是否 push** —— 0/4
   （`1e02353` + `bc0bb83` + `ef174da` + 本輪 `c37b9bc`）。**建議 push 該分支，絕不合 master**
   （master 已分岔 0/14）。
4. **Vault 700 筆工作樹變更何時 commit** —— 這是 inbox-triage 排程器的批次搬移成果，
   已確認零資料遺失，但**不在 neat-freak scope 內**，本輪刻意未動。是否要讓
   `421c65050d13`（Vault Git Sync，每 720 分鐘）自動收斂，或另開任務專門 commit？
   **建議**：讓 Vault Git Sync 自動收斂即可，不另開任務。
5. **全 vault 11,415 條既有 path 型死鏈積壓** —— 建議下一輪用同一支 `nf-prefix-repair.py` 擴大範圍。
6. **`reverse-sync-check.py` FORWARD-DRIFT 342 檔** —— 屬結構／代際差，建議另立任務。
7. **34 個 reference 檔未被 SKILL.md 附錄列入**（上游既有狀態）—— 建議另立任務補附錄。
8. **Hermes cron `fbb0a9e5147b`（週精讀）與 `6ca3edf45d2b`（Gmail）持續 error** —— 跨輪延續，非本輪 scope。
9. **Agent repo 的 `artifacts/` 8 個 12-07 JSON 產物（+ `poster_summary.py` 修改）** ——
   依 repo 既有慣例（330 個 artifacts 已被追蹤）隨 `git add -A` 收納，或該改 gitignore？需 Pigo 裁決。

## Recommended Default

- **不刪 Vault 資料、不刪 bundle／refs、不 drop dangling commits、不 drop stash**。
  **特別：`stash@{2}`（rebase-wip-20261201-1323）仍是 12-01 資料遺失的唯一證據來源，絕不可 drop。**
- **canonical skill 必須 `hermes curator lock`**（`pin` 對 bundled skill 無效）。
- **link 改寫只改 target，不動顯示文字與 alias**；候選必須唯一命中；多個活檔同名 → **保留死鏈不猜**。
- **判定「某檔案從未存在」或「資料遺失」之前，先用 `git rev-list --all --objects` 反查整個物件庫**。
- **判定「資料遺失」用內容層指標（source_url / arXiv ID / 唯一長句），不用 basename。**
- **所有 git 輸出的文字比對一律 `LC_ALL=C`**（本輪新發現，見 Pattern BBBBB）。
- **任何 prefix/path rewrite 批次，必須驗「相鄰 path segment 是否重複」**。
- **任何 byte-level 修補**：**longest-first** + **從乾淨狀態重跑** + **line-count 與 EOL 守恆驗證**。
- **任何 `git ls-files` 輸出一律 `-z` + `core.quotepath=false`**。
- **audit / checker 的結論必須先驗證工具本身**（Pattern SSSS-2 / TT 家族 / ZZZZZ / **BBBBB**）。
- **cron job 的健康判定必須查「實測 exit code + 產物存在性」而非只看 `last_status`**（Pattern TTTT / YYYYY）。
- **dangling 數字不可跨輪直接比較** —— 必須用 `git cat-file -t` 逐一驗證物件仍在。
- **Skill_Index 基準數為 764**，下一輪勿沿用 763。
- **不自行 push**（本 job 規則：commit 後待檢查再推）。

## Risks / Do Not Do

- 🚫 **不刪除 Vault 資料、Archive、索引歷史或 dangling 保護 bundle／refs**。
- 🚫 **不 drop Vault stash**（`rebase-wip-20261201-1323` 為 12-01 資料遺失證據）。
- 🚫 **不刪除 Vault dangling 物件**（本輪 18 筆全部仍在磁碟）。
- 🚫 **不直接 commit push**；尤其不可把其他 session 的未提交成果混入本次 commit。
- 🚫 **不可自行 push Vault / Agent repo / workspace**（本 job 規則：commit 後待檢查再推）。
- 🚫 **不可在 Vault 有併發寫入者時執行 rebase / checkout -- / reset --hard**。
- 🚫 **不可把 workspace 的 `DREAMS.md`、`scratch/research-heartbeat/state/LOOP-STATE.md`、
  `memory/dreaming/*`（9 檔 untracked）混入本次提交**（本輪已確實隔離）。
- 🚫 **不可把 Agent repo 的 `artifacts/*.json` 與 `x-agent/scripts/poster_summary.py` 混入 neat-freak commit**
  （本輪已確實隔離）。
- 🚫 不可自行修改 cron job 的 `skills` / `skill` 欄位。
- 🚫 不可自行改模型設定或 provider 認證。
- 🚫 不對外發送或發布任何內容。
- 🚫 **不可用 raw substring 判定 archive / 退役區**（Pattern SSSS）。
- 🚫 **不可把 path 型 wikilink 當 basename 查詢**（會產生數百條假死鏈）。
- 🚫 **不可用「先套 2× pattern」的方式折疊重複前綴**（3× 只修一半，必須 longest-first）。
- 🚫 **不可刪掉 `crlf_safe.py` / `guards.py` 來讓 sync-check 變綠**。
- 🚫 **不可因 hourly job 的 `last_status=error` 就去刪檔「讓它變綠」**。
- 🚫 **不可把 SKILL.md 整檔覆蓋做「同步」** —— 用 byte-identical copy 並以 md5 驗證。
- 🚫 **不可在 zh_TW locale 下用 `grep "dangling"` 判定 fsck 乾淨**（本輪已證偽，見 Pattern BBBBB）。
- 🚫 **不可用 basename 在 vault 找不到就判定資料遺失**（本輪 14 個反例，見 Pattern CCCCC）。
- 🚫 **不可把 Vault 700 筆搬移成果混入 neat-freak commit**（非本 job scope）。

## Next Action

1. **Pigo 裁決 Vault `c51489654` 是否 push**（Decision #1）——建議 push。
2. **Pigo 裁決 Agent repo 4 個 commit 是否 push**（Decision #2）——建議 push。
3. **Pigo 裁決 workspace 分支 `neat-freak-2026-11-30` 是否 push**（Decision #3）——建議 push，**不合 master**。
4. **本輪變更已 commit**：Agent repo `3eb142e267`、workspace `c37b9bc`；待裁決 push。
5. **下一輪 neat-freak 重跑重點**：
   (a) canonical `~/.hermes/skills/neat-freak/` 是否仍存在 + curator lock 在位；
   (b) **所有 fsck 量測務必用 `LC_ALL=C`**（本輪新增，Pattern BBBBBB）；
   (c) **Vault 工作樹若再出現大量 ` D`，先跑 source_url 存活檢查再下結論**（本輪新增，Pattern CCCCC）；
   (d) Vault 是否又產生重複 path segment（`nf-prefix-repair.py --plan` → 本輪 0 ✅）；
   (e) **`git ls-files` 一律 `-z` + `core.quotepath=false`**；
   (f) session reference 檔名撞名預查（`git fetch` + `git ls-tree -r origin/main`；
       本輪用 `skill-index-2026-12-08-session.md`，upstream 當時無同名檔；
       若下輪 `/home/x` 也跑 12-08 → 移到 `12-08b`）；
   (g) Vault 是否又進入 rebase 衝突（12-01/12-02 復發，12-03～12-08 未復發）；
   (h) Agent repo 是否又有跨主機撞名；
   (i) mis-link = 0（且先驗工具本身）；目前 A=5 為 12-02 歷史爭議，**非本輪產生**；
   (j) AMBIG = 0；mojibake = 0 hits；
   (k) 每日 tarball 是否「隔天早上檢查存在」（Pattern TTTT）；
   (l) 磁碟 avail 是否跌破 40G（目前 80G）；
   (m) `git stash list` 是否出現新的 rebase-wip stash；
   (n) **SKILL.md 附錄完整性**：確認最新 run 的 reference 有被列入附錄；
   (o) **Skill_Index 基準 = 764**；
   (p) **`33f50df6ac6b` 每小時 job 維持 ok**（本輪已轉綠 ✅）。

---

## 附記 — 本輪兩個新 Pattern（已寫入 SKILL.md）

### Pattern BBBBB：`git fsck` 輸出跟隨 locale 本地化 —— `grep "dangling"` 在非英文 locale 回傳 0（假乾淨）

**這是本輪實測到的真 bug，且已污染多輪歷史結論。**

`git fsck --full` 的輸出文字會**跟隨 `LC_ALL` / `LANG` 本地化**。
`/home/pigo` 的 `LANG=zh_TW.UTF-8` → git 輸出中文 **「懸空 commit / 懸空 tree / 懸空 blob」**，
於是 SKILL.md 與 `references/dangling-objects.md` 多處記載的標準指令：

```bash
git fsck --full 2>&1 | grep "dangling"   # ❌ 在 zh_TW locale 永遠回傳 0
```

**回傳 0，但 repo 其實有 18 個 dangling 物件 → 假乾淨（false clean）。**

**同一個 repo、同一個 commit、同一個 fsck 的 locale 對照（2026-12-08 實測）**：

| locale | 指令 | 結果 |
|--------|------|------|
| `LC_ALL=C` | `git fsck --full 2>&1 \| grep -cE "dangling"` | **18** |
| `LC_ALL=zh_TW.UTF-8`（本機預設） | 同上 | **0** ❌ |
| `LC_ALL=zh_TW.UTF-8` | `git fsck --full 2>&1 \| head -3` | `懸空 commit 2149f0198f…` |

**歷史影響**：12-07 輪報「17 dangling」、更早多輪報「fsck 完全無輸出」——
本輪實測 Vault 實際有 **18 個** dangling（8 commit / 7 tree / 3 blob）。
過往的「17」與「0」很可能混入了 locale 口徑誤差。
**dangling 數字不可跨輪比較**（既有通則）之外，還要加上：**必須先固定 locale 才能取數**。

**通則**：
1. **任何用文字比對 git 輸出的稽核指令，都必須固定 locale** —— 一律 `LC_ALL=C`。
   同一份 script 在兩台主機（`/home/pigo` zh_TW vs `/home/x` en_US）會給出相反的「乾淨 / 不乾淨」判定。
2. 更穩的做法：**用物件庫層級的驗證代替文字比對**（`git count-objects -v` 期望 `count: 0` / `garbage: 0`）。
3. 若非要用文字比對，**寫成 `grep -cE "dangling|懸空"`** 雙語，或加 `LC_ALL=C` 前綴。
4. 這是 **Pattern LLLL（共用文件不得含主機特定值）的 locale 面向**：
   **共用文件不得含主機特定 locale 假設**。

**已修復**：
- `references/dangling-objects.md` → 新增「locale 陷阱」段落（含對照表與三種正確寫法）
- `scripts/git-dangling-cleanup.sh` → Step 3 驗證改為 `LC_ALL=C git fsck --full … | grep -q "dangling"`

### Pattern CCCCC：第三方排程器的批次搬移會在工作樹留下大量 ` D`，必須用 URL 存活檢查而非檔名比對判定資料遺失

本輪 Vault 工作樹出現 **700 筆變更**（329 ` D` + 276 `??` + 95 ` M`），
全部集中在 `00-Inbox/` → `08-Learning/<分類>/` 的搬移。**第一時間看起來像「329 檔被刪除」。**

**但這不是刪除，是 `33741928dfc8`（Vault 00-Inbox 每日合成）與 inbox-triage 的批次搬移。**
判定路徑（不可省略任何一步）：

```
1. status 統計 + 目錄分布 → 329 D 全部在 00-Inbox/；276 ?? 主要在 08-Learning/ (259) + 03-Resources/ (16)
2. 目錄 mtime 佐證      → 00-Inbox mtime = 搬移當刻（02:25），磁碟只剩 index/STATUS_ALL/log
3. 找執行者證據         → 12-Meta/states/sorter.md: last-run "2026-12-08" / filed-count 251 / deleted-count 69
4. 讀執行者的 decision trail / digest → 確認「69 份是去重合併，來源 URL 已保留」
5. ★ 逐檔存活檢查       → 對 329 檔逐一取 HEAD 版 source_url，在全 vault 建 URL 索引後查詢
6. 結論                → 329/329 全有對應存活位置 → 零資料遺失
```

**關鍵教訓（兩個容易踩的坑）**：

1. **不能用「檔名相同」當存活判據** — 搬移後檔名通常**不變**（basename 相同、只換父目錄），
   所以 `find **/<basename>` 會命中搬移後的檔案；**但去重合併的 69 檔會「命中」只是因為同 URL 的
   canonical 檔也含同一個 URL** —— 這是**正確**的存活證據，不是「檔案沒搬」。
   **真正該查的是「source_url 是否還存在於 vault 某處」**。
2. **不要用「basename 找得到」和「URL 找得到」混為一談** — 兩者回答不同問題：
   basename 回答「檔案搬走了嗎」，URL 回答「這份內容還在嗎」。**後者才是資料遺失的判準。**

**通則**：
1. `git status` 的 ` D` **永遠不能直接判成資料遺失**（既有 MEMORY `[P2][2026-11-12]` 已記同一結論，
   本輪再驗一次並補上「URL 存活檢查」這個可重複執行的標準流程）。
2. 判定「資料遺失」必須用**內容層指標**（source_url / arXiv ID / 唯一長句）做存活檢查，
   並且**逐檔報告**（本輪 329 檔全查），不要抽樣。
3. 批次搬移後，**執行者的 state 檔（`12-Meta/states/sorter.md`）與外部備份目錄**是查證的關鍵證據，
   應在報告裡連帶引用。
