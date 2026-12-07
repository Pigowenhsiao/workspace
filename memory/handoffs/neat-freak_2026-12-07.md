# Cron Handover — neat-freak 2026-12-07 17:00 UTC（第三十八 run，本機 `/home/pigo`）

<!-- project: github.com/Pigowenhsiao/workspace -->

> OpenClaw cron `31f0439f-532f-4e3e-8e14-38d4a82aadd1`（neat-freak daily sync，`0 */12 * * *` Asia/Taipei）。
> 延續同日 16:00 UTC 輪（第三十七 run）。**本輪是複驗輪**：前一輪的 commit 仍未 push。
> 前置檔：`memory/handoffs/neat-freak_2026-12-07_1600.md`（16:00 輪，本日真正做修復的那輪）。

## Goal

執行 neat-freak skill 的每日 Vault 整理與同步檢查（Phase 1–5）：三層 Git 狀態、記憶三軌一致性、
neat-freak skill 多副本完整性、Skill_Index 口徑、skill 名稱碰撞、cron output retention、
Hermes backup、Vault 死鏈 / regression 掃描、dangling 物件驗證。

**本輪性質**：前一輪（16:00）已修完兩個真實 regression 並 commit，本輪**只驗不推**——
複驗前一輪成果未腐敗、補做前輪遺留的 `git fsck --full`、記錄三個新 Pattern。
**本輪實際產出**：
1. **補做 `git fsck --full`** → 17 dangling 物件，逐一 `git cat-file -t` → **missing = 0**（全部仍在磁碟，不清）。
2. **確認重複前綴 regression 未復發** → `nf-prefix-repair.py --plan`：19,408 檔 / **0 needing repair / 0 rewritten**。
3. **三個新 Pattern 入 SKILL.md**（YYYYY / ZZZZZ / AAAAA）+ 新 session reference `skill-index-2026-12-07b-session.md`。
4. **SKILL.md 四份 md5 全等 `5fb48821dc02542a46ccb8fd3739413c`**（3,576 行，附錄 112 條）。

## Current State

### ✅ Phase 1 — Vault Git
- 開頭：`origin/main...HEAD` = **0/1**（前一輪 commit `106c6247a` 未 push）。
- 工作樹**乾淨**（0 modified / 0 untracked）→ 16:00 輪的 2 檔 modified + 1 untracked 已被後續流程吸收。
- `git merge-base --is-ancestor origin/main HEAD` → **true**（FF-safe）。
- `git push --dry-run origin main` → `98923bd9b..106c6247a main -> main`（乾淨 fast-forward）。
- `git show --numstat 106c6247a` → **2727 ins / 2727 del / 227 檔 / 零檔案刪除**。
- `git stash list` → 3 筆完整保留（`news-20261207-wip` / `x-agent-20261204-index-wip` / `rebase-wip-20261201-1323`）。
- `git fsck --full` → **17 dangling 物件**（8 commit / 6 tree / 3 blob）；逐一 `git cat-file -t` → **missing = 0**。

### ✅ Phase 2 — Memory 三軌
- `P0-core.md` → canonical ↔ Agent repo **IDENTICAL**（md5 `ab3f10a6…`，12,388 B）。
- `P2-30days.md` → **IDENTICAL**（md5 `1e301a99…`，265 B）。
- `P1-90days.md` → canonical 1,965 B vs repo 2,920 B = **Pattern MMMM 的設計**（repo 為兩主機並陳超集）→ 不覆寫。
- `MEMORY.md`（workspace 端）本輪無 12-07 条目 → 記憶主檔本輪無需變更。

### ✅ Phase 3 — Skill 一致性 / 碰撞治理
- **SKILL.md 四份 md5 全等 `5fb48821dc02542a46ccb8fd3739413c`**（3,576 行）。
  （16:00 輪時為 `80657be8…` / 3,528 行；本輪新增三個 Pattern + 附錄條目。）
- `references/` **146 檔 ×3**（canonical / Agent repo / OpenClaw workspace）；`scripts/` **13 檔 ×3**。
- `sync-check.py` → **CLEAN / exit 0**。
- `skill-index-check.py` → **OVERALL: ✓ ALL CLEAN**（**764 rows** / 8 sections / api_key 32+196+536）。
- `verify-patch.py` → **Summary MATCH / Per-section ALL CLEAN (8 sections)**。
- `skill-collision-check.py` → **662 unique / 4 same-name / 4 identical / 0 AMBIG**。
- `mojibake-repair.py` → **15,185 md / 0 hits**；`verify-skill-frontmatter.sh neat-freak` → **[OK]**。
- canonical `~/.hermes/skills/neat-freak/` 存在且 `.locks/c43fd617dbcf68c1….lock` 在位（curator lock 有效）。

### ✅ Phase 4 — Cron / 備份 / retention
- `cron-output-cleanup.py` → removed **0 檔**（已在門檻內；16:00 輪清過 23 檔 / 519.9 KB）。
- 每日備份 `hermes-backup-20261207_000042.tar.gz`（114 MB / **12,591 筆** / memory 三軌 3 命中 / `.env` 8 / kanban.db ✓）。
- 磁碟 **47G avail (78%)**（16:00 輪為 48G / 77%，正常波動）。
- Hermes cron：`337ca0092eb1` ok、`0c0aca87f467` ok、`ab7c0d1f2a95` ok、`6688a47a4861` ok；
  `fbb0a9e5147b` error、`6ca3edf45d2b` error（**跨輪延續，非本輪 scope**）。
- **`33f50df6ac6b` 每小時 job：02:00 / 08:00 / 14:00 UTC 三次 FAILED，16:00 輪修好後本輪實測 exit 0**
  （`neat-freak-hourly.sh` → exit 0、1 項警告：reverse-sync drift）。

### ✅ Phase 5 — Vault 掃描
- `scratch/nf-prefix-repair.py --plan` → tracked .md **19,408 檔**、**files needing repair = 0**、
  **link targets rewritten = 0** → **重複前綴 regression 未復發**。
- `scratch/vault-link-audit.py` → (A) mis-links **5**（全為 12-02 歷史 commit `4f859b165` 的既有爭議，
  非本輪產生）、(B) STILL LIVE **0**、(C) 獨立 date-prefix mismatch sweep **0**。
- Agent repo 上游 `bbe119b6b1` 的 `references/` = 144 檔，本機 145 檔 → 差額就是 12-07 session ref，
  **上游無同名檔 → 無跨主機撞名**。

### ⚠️ 未完成 / 未處理
- **三個 repo 的 commit 全部未 push**（本 job 規則：commit 後待檢查再推）。最終狀態：
  - Vault `106c6247a`（0/1）
  - Agent repo `71e071ddc9` + `7c118b592c` + **本輪 `77e383d1d0`**（0/3）
  - OpenClaw workspace `1e02353` + **本輪 `bc0bb83`**（對 `origin/neat-freak-2026-11-30` = 0/2；對 `origin/master` = 1/11，已分岔，不可合 master）
- **三個 `git push --dry-run` 全為乾淨 fast-forward**（無 force、無 rejected）。
- `reverse-sync-check.py` → REPO-ONLY **105** / FORWARD-DRIFT **342**（16:00 輪為 107 / 342，屬結構代際差）。
- 全 vault **11,415 條既有 path 型死鏈積壓**（沿用 16:00 輪 Decision #4，本輪未擴大處理範圍）。
- **34 個 reference 檔未被 SKILL.md 附錄列入**（146 檔中 112 檔有附錄條目）→ 屬**上游既有狀態**
  （在 `bbe119b6b1` 基線同樣是 34/144），非本輪造成。

## Source Chain

```bash
# 三 repo 狀態
git -C ~/Documents/Pigo_Obsidian rev-list --left-right --count origin/main...HEAD   # 0 1
git -C ~/Documents/Pigo_Obsidian merge-base --is-ancestor origin/main HEAD          # true
git -C ~/Documents/Pigo_Obsidian show --numstat 106c6247a | awk '$2!=0'             # 空（零刪除）
git -C ~/Documents/Pigo_Obsidian push --dry-run origin main                        # 98923bd9b..106c6247a
git -C ~/Documents/Pigo_Obsidian stash list                                         # 3 筆完整保留
git -C ~/Documents/Agent rev-list --left-right --count origin/main...HEAD          # 0 2
git -C ~/Documents/Agent push --dry-run origin main                               # bbe119b6b1..7c118b592c
git -C ~/.openclaw/workspace rev-list --left-right --count origin/master...HEAD     # 1 11

# dangling 驗證（補做 16:00 輪 Decision #5）
git -C ~/Documents/Pigo_Obsidian fsck --full | grep dangling | awk '{print $3}' > /tmp/dangling_20261207.txt
# 17 筆 → 逐一 git cat-file -t → missing = 0

# skill 一致性
python3 ~/.hermes/skills/neat-freak/scripts/sync-check.py                        # CLEAN / exit 0
AGENT_ROOT=~/Documents/Agent python3 .../skill-index-check.py                      # OVERALL ALL CLEAN (764)
AGENT_ROOT=~/Documents/Agent python3 .../verify-patch.py                          # MATCH / 8 sections CLEAN
python3 .../skill-collision-check.py                                              # 662 / 4 / 4 / 0 AMBIG
python3 .../mojibake-repair.py                                                    # 15185 md / 0 hits
bash ~/.hermes/scripts/neat-freak-hourly.sh                                       # exit 0（1 項警告）
md5sum <4 份 SKILL.md>                                                            # 全等 5fb48821…

# Vault 掃描
python3 ~/.openclaw/workspace/scratch/nf-prefix-repair.py --plan                  # 19408 檔 / 0 needing repair
python3 ~/.openclaw/workspace/scratch/vault-link-audit.py                         # 5 / 0 / 0

# 記憶三軌
md5sum ~/.hermes/memory/P{0-core,2-30days}.md ~/Documents/Agent/memory/P{0-core,2-30days}.md

# 跨主機撞名預查
git -C ~/Documents/Agent ls-tree -r origin/main --name-only | grep "skills/neat-freak/references/" | sed 's|.*/||'
# 144 筆，無 12-07* 同名檔
```

### 驗證輸出摘要
```
sync-check          : RESULT: CLEAN (exit 0)
skill-index-check   : OVERALL: ✓ ALL CLEAN  (764 rows / 8 sections)
verify-patch        : Summary MATCH / Per-section ALL CLEAN
collision           : 662 unique / 4 same-name / 0 AMBIG
mojibake            : 15185 md scanned, 0 hits
hourly script       : exit 0（1 項警告：reverse-sync drift）
nf-prefix-repair    : 19408 tracked md / 0 needing repair / 0 rewritten
vault-link-audit    : A=5（既有歷史爭議）/ B=0 / C=0
git fsck --full     : 17 dangling → cat-file -t missing = 0
Vault 106c6247a     : 227 檔 / 2727 ins / 2727 del / 零檔案刪除 / FF-safe
Agent 7c118b592c    : 4 檔 / 318 ins / 0 del
backup              : hermes-backup-20261207_000042.tar.gz / 12,591 筆
SKILL.md            : 3,576 行 / 附錄 112 條 / 四份 md5 全等
```

## Decision Needed

1. **Vault `106c6247a` 是否 push** —— 227 檔 link target 修復，**零檔案刪除**、零內容損失、CRLF 保留、
   死鏈 −2,768、FF-safe、dry-run 乾淨。**建議 push**（不 push 則下次 merge 會再撞）。
2. **Agent repo `71e071ddc9` + `7c118b592c` + `77e383d1d0` 是否 push** —— 前者修 index 漂移（10 ins / 9 del），
   中者只含 SKILL.md 附錄 + session reference（**0 deletions**），後者為本輪三個 Pattern + session reference
   （4 檔 / 536 ins / **0 deletions**）。**建議 push**。
3. **OpenClaw workspace 分支 `neat-freak-2026-11-30` 是否 push** —— 0/2（`1e02353` + 本輪 `bc0bb83`）。
   **建議 push 該分支，絕不合 master**（master 已分岔 1/11）。
5. **`33f50df6ac6b` 每小時 job 的 `last_status` 仍顯示 error** —— 根因已修（canonical 補回 2 個 script），
   本輪實測 exit 0，但 `jobs.json` 的 `last_status` 要等**下一次排程**才刷新。
   **建議**：不需動作，等 12-08 02:00 UTC 那輪自然轉綠；若仍紅再查。
6. **OpenClaw cron `31f0439f` 連續兩輪 timeout** —— 12-07 04:00 UTC 是 billing 402（**需 Pigo 處理 billing**），
   16:00 UTC 是 **3600 秒 timeout**（工作其實已完成，handover 已寫、commit 已做，只是收尾超時被殺）。
   **建議**：Pigo 決定是否調高 `timeoutSeconds`（目前 3600）；本輪工作已完整產出，屬 registry 層問題。
7. **全 vault 11,415 條既有 path 型死鏈積壓** —— 建議下一輪用同一支 `nf-prefix-repair.py` 擴大範圍。
8. **`reverse-sync-check.py` FORWARD-DRIFT 342 檔** —— 屬結構／代際差，建議另立任務。
9. **`bb-browser` 只存在於 Agent repo**（canonical / workspace 皆無）→ Hermes runtime 載不到；已確認**無名稱碰撞**。
10. **34 個 reference 檔未被 SKILL.md 附錄列入**（上游既有狀態）—— 建議另立任務補附錄。
11. **Hermes cron `fbb0a9e5147b`（週精讀）與 `6ca3edf45d2b`（Gmail）持續 error** —— 跨輪延續，非本輪 scope。

## Recommended Default

- **不刪 Vault 資料、不刪 bundle／refs、不 drop dangling commits、不 drop stash**。
  **特別：`stash@{2}`（rebase-wip-20261201-1323）仍是 12-01 資料遺失的唯一證據來源，絕不可 drop。**
- **canonical skill 必須 `hermes curator lock`**（`pin` 對 bundled skill 無效）。
- **link 改寫只改 target，不動顯示文字與 alias**；候選必須唯一命中；多個活檔同名 → **保留死鏈不猜**。
- **判定「某檔案從未存在」或「資料遺失」之前，先用 `git rev-list --all --objects` 反查整個物件庫**。
- **任何 prefix/path rewrite 批次，必須驗「相鄰 path segment 是否重複」**，不只驗「目標檔案是否存在」。
- **任何 byte-level 修補**：**longest-first** + **從乾淨狀態重跑** + **line-count 與 EOL 守恆驗證**。
- **任何 `git ls-files` 輸出一律 `-z` + `core.quotepath=false`**。
- **audit / checker 的結論必須先驗證工具本身**（Pattern SSSS-2 / TT 家族 / **本輪 ZZZZZ**）。
- **cron job 的健康判定必須查「實測 exit code + 產物存在性」而非只看 `last_status`**（Pattern TTTT / **本輪 YYYYY**）。
- **dangling 數字不可跨輪直接比較** —— 必須用 `git cat-file -t` 逐一驗證物件仍在。
- **Skill_Index 基準數為 764**，下一輪勿沿用 763。
- **本輪類型：複驗輪（verification-only）** —— 同一日第二輪，只驗不推；push 決策留給 Pigo。

## Risks / Do Not Do

- 🚫 **不刪除 Vault 資料、Archive、索引歷史或 dangling 保護 bundle／refs**。
- 🚫 **不 drop Vault stash**（`rebase-wip-20261201-1323` 為 12-01 資料遺失證據）。
- 🚫 **不刪除 Vault dangling 物件**（本輪 17 筆全部仍在磁碟）。
- 🚫 **不直接 commit push**；尤其不可把其他 session 的未提交成果混入本次 commit。
- 🚫 **不可自行 push Vault / Agent repo / workspace**（本 job 規則：commit 後待檢查再推）。
- 🚫 **不可在 Vault 有併發寫入者時執行 rebase / checkout -- / reset --hard**。
- 🚫 **不可把 workspace 的 `DREAMS.md`、`scratch/research-heartbeat/state/LOOP-STATE.md`、
  `memory/dreaming/*`（7 檔 untracked）混入本次提交**。
- 🚫 不可自行修改 cron job 的 `skills` / `skill` 欄位。
- 🚫 不可自行改模型設定或 provider 認證（**billing 需 Pigo 處理**）。
- 🚫 不對外發送或發布任何內容。
- 🚫 **不可用 raw substring 判定 archive / 退役區**（Pattern SSSS）。
- 🚫 **不可把 path 型 wikilink 當 basename 查詢**（會產生數百條假死鏈）。
- 🚫 **不可用「先套 2× pattern」的方式折疊重複前綴**（3× 只修一半，必須 longest-first）。
- 🚫 **不可刪掉 `crlf_safe.py` / `guards.py` 來讓 sync-check 變綠**（它們是上游 `f51b6ce275` 的正當內容）。
- 🚫 **不可因 hourly job 的 `last_status=error` 就去刪檔「讓它變綠」** —— 本輪已證實根因在 canonical 缺檔，
  正確修法是補回；且 `last_status` 有滯後，須以實測 exit code 為準。
- 🚫 **不可把 SKILL.md 整檔覆蓋做「同步」** —— 本輪三份副本用 byte-identical copy 並以 md5 驗證。

## Next Action

1. **Pigo 裁決 Vault `106c6247a` 是否 push**（Decision #1）——建議 push。
2. **Pigo 裁決 Agent repo `71e071ddc9` + `7c118b592c` 是否 push**（Decision #2）——建議 push。
3. **Pigo 裁決 workspace 分支 `neat-freak-2026-11-30` 是否 push**（Decision #3）——建議 push，**不合 master**。
4. **本輪三個 Pattern + `skill-index-2026-12-07b-session.md` 已 commit**（Agent repo `77e383d1d0` /
   workspace `bc0bb83`），待裁決 push。
5. **Pigo 處理 OpenClaw cron `31f0439f` 的 timeoutSeconds 與 minimax billing**（Decision #6）。
6. **下一輪 neat-freak 重跑重點**：
   (a) canonical `~/.hermes/skills/neat-freak/` 是否仍存在 + curator lock 在位；
   (b) **`33f50df6ac6b` 每小時 job 是否已轉綠**（12-08 02:00 UTC 那輪會刷新 `last_status`）；
   (c) **Vault 是否又產生重複 path segment**（本輪 = 0 ✅）；
   (d) **`git ls-files` 一律用 `-z` + `core.quotepath=false`**；
   (e) 12-07b reference 檔名是否撞名 —— 本輪用 `skill-index-2026-12-07b-session.md`，
       upstream `origin/main` 當時**無同名檔**；若下輪 `/home/x` 也跑 12-07 依 11-12c / 12-02 機制
       移到下一個空字母後綴（本機建議 `12-07c`）；
   (f) Vault 是否又進入 rebase 衝突（12-01/12-02 復發，12-03～12-07 未復發）；
   (g) Agent repo 是否又有跨主機撞名；
   (h) mis-link = 0（且先驗工具本身）；目前 A=5 為 12-02 歷史爭議，**非本輪產生**；
   (i) AMBIG = 0；mojibake = 0 hits；
   (j) 每日 tarball 是否「隔天早上檢查存在」（Pattern TTTT）；
   (k) 磁碟 avail 是否跌破 40G（目前 47G）；
   (l) `git stash list` 是否出現新的 rebase-wip stash；
   (m) **SKILL.md 附錄完整性**：確認最新 run 的 reference 有被列入附錄（12-03 附錄曾被誤刪）；
   (n) **Skill_Index 基準 = 764**；
   (o) **OpenClaw cron `31f0439f` 的 3600 秒 timeout** —— 若下輪仍在收尾階段超時，需 Pigo 調高 timeoutSeconds。

---

## 附記 — 本輪三個新 Pattern（已寫入 SKILL.md）

### Pattern YYYYY：cron 的 `last_status` 有滯後期 —— 根因修好不等於燈號立刻轉綠
16:00 輪修好 canonical 缺檔（`sync-check.py` 由 DRIFT → CLEAN），本輪實測 `neat-freak-hourly.sh` **exit 0**，
但 `~/.hermes/cron/jobs.json` 的 `last_status` **仍是 `error`** —— 該欄位只在**下一次排程執行完**才更新。
**誤判風險**：看到 `last_status=error` 就「再修一次」→ 對已修好的系統反覆動手（每次動手都有風險）；
更糟的是可能為了讓燈號轉綠而**刪掉正確的檔案**（本例正當修法是「把上游 legitimate 的檔補回 canonical」，
反向操作 = 刪掉 `crlf_safe.py` / `guards.py` → 下一輪 `sync-check.py` 真的會 DRIFT）。
**通則**：判定 cron 健康度必須「**實測 exit code + 產物存在性**」雙證，**不可用 registry 的 `last_status` 當唯一判據**。
**寧可等 12 小時讓燈號自然刷新，也不要亂修**。

### Pattern ZZZZZ：稽核腳本的「歷史快照」來源會讓 audit 對新 regression 免疫
`vault-link-audit.py` 的 (A) 段只比對 **12-02 commit `4f859b165`** 的 before/after 差異 ——
**它永遠只會報 12-02 那次的爭議**（本輪穩定輸出 A=5），**對 12-07 產生的新 regression 完全無感**。
本輪的 12-07 regression 是靠**另一支獨立腳本**（`nf-prefix-repair.py --plan`，掃全 vault 當前現況）才抓到的。
**通則**：守門必須有**多條獨立路徑**；寫死的 commit ID / 檔案清單 / 日期區間 = **快照檢查器**，不是持續稽核器。

### Pattern AAAAA：跨主機共用的 reference 檔名撞車必須在 commit 前查 upstream
本輪新增 `skill-index-2026-12-07b-session.md` 前先跑 `git ls-tree -r origin/main --name-only`
確認 upstream **無同名檔** → 避免了 11-12 / 12-02 那種 **add/add conflict**。
**通則**：寫 session reference 前**先 `git fetch` + `git ls-tree -r origin/main`**；
檔名一律**日期 + 字母後綴**（`12-07` / `12-07b` / `12-07c`），兩台主機同一天各寫一份。
