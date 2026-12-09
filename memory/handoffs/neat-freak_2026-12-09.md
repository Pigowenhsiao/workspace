# Cron Handover — neat-freak 2026-12-09 16:00 UTC（第四十一 run，本機 `/home/pigo`）

<!-- project: github.com/Pigowenhsiao/workspace -->

> OpenClaw cron `31f0439f-532f-4e3e-8e14-38d4a82aadd1`（neat-freak daily sync，`0 */12 * * *` Asia/Taipei）。
> 延續同日 04:00 UTC 輪（第四十 run，見 `memory/handoffs/neat-freak_2026-12-08.md` 與 `references/skill-index-2026-12-08b-session.md`）。
> **該輪因 minimax Token Plan 402 billing 失敗**，本輪是自那次失敗後第一次真正執行的整輪。

## Goal

執行 neat-freak skill 的每日 Vault 整理與同步檢查（Phase 1–5）：三層 Git 狀態、記憶三軌一致性、
neat-freak skill 多副本完整性、Skill_Index 口徑（含雙向比對與名稱碰撞）、skill 名稱碰撞、
cron 狀態、Vault 死鏈 / regression 掃描、dangling 物件驗證。

**本輪實際產出**：
1. **新 Pattern EEEEE**：抓出並修掉一個 **upstream 新增 skill 未同步進索引**的缺口
   （`skills/frontend-design/`），並在補列時發現**同名碰撞**。
2. **新 Pattern FFFFF**：抓出 **SKILL.md 五份副本中第五份長期失檢**
   （`~/.openclaw/workspace/neat-freak/SKILL.md` 停在 3,656 行）。
3. 新增 session reference `skill-index-2026-12-09b-session.md`（四棵樹，md5 全等）。
4. 更新 `docs/Skill_Index.md`（766 → 767）+ 重建產物 + workspace `AGENTS.md` 計數。

## Current State

### ✅ Phase 1 — Vault Git（`~/Documents/Pigo_Obsidian`）
- branch `main`，`origin/main...HEAD` = **0/0**（已同步）。
- stash **3 筆完整保留**（`news-20261207-wip` / `x-agent-20261204-index-wip` / `rebase-wip-20261201-1323`）。
- `LC_ALL=C git fsck --full` → **18 dangling**、**missing = 0**（逐一 `git cat-file -t` 驗證全在磁碟，**不清**）。
- 工作樹 **1 檔** modified：`07-Daily/Briefing/2026/12/2026-12-09-晚報.md`（併發 job 寫入，非本輪造成）。
- **併發寫入者 17 個行程 cwd = Vault**（omp / herdr-core / chrome / bb-browser node）
  → 依既有通則「有 active writer 就不 commit Vault」，**本輪未對 Vault 做任何 commit**。
- 磁碟 **78G avail (63%)**。

### ✅ Phase 2 — Memory 三軌
- `P0-core.md` → canonical ↔ Agent repo **IDENTICAL**（md5 `ab3f10a64033bcfca57862ed814ddf75`）。
- `P2-30days.md` → **IDENTICAL**（md5 `1e301a99cd7d81d6850017ebd0c9054e`）。
- `P1-90days.md` → canonical 1,965 B vs repo 2,920 B = **Pattern MMMM 的設計**（repo 為兩主機並陳超集）→ 不覆寫。

### ✅ Phase 3 — Skill 一致性 / 索引口徑
- `sync-check.py` → **CLEAN / exit 0**（canonical ↔ Agent repo 全檔 byte-identical；repo-root copy in sync；`__pycache__` 乾淨）。
- `skill-index-check.py` → **OVERALL: ✓ ALL CLEAN (7/7)** / **767 rows** / 8 sections /
  api_key **32 + 197 + 538** / dangling 0 / purpose 腐蝕 0。
- `verify-patch.py` → Summary **MATCH** / Per-section **ALL CLEAN (8 sections)**。
- **獨立三口徑 count** → actual **767** = Summary **767** = Category Map sum **767**。
- **雙向比對**（index ↔ disk）→ disk-only（排除 `_dead-skills` / `*_revived` / `*.bak` /
  `examples/` / `test/fixtures` / `.agents/`）= **0**；index-only dangling = **0**。
- collision → Hermes root **662 unique / 4 same-name / 4 identical / 0 AMBIG**；
  OpenClaw workspace tree **114 / 0 / 0 / 0 AMBIG**；
  **Agent repo tree 新增 1 個 AMBIG：`frontend-design`**（本輪上游帶入，詳見 Pattern EEEEE）。
- `mojibake-repair.py` → **15,219 md scanned, 0 hits**；`verify-skill-frontmatter.sh neat-freak` → **[OK]**。
- SKILL.md **五份**（canonical / Agent repo `skills/` / Agent repo repo-root /
  OpenClaw `skills/` / OpenClaw repo-root）md5 全等 `64ee90ab…` → **3,783 行**；
  `references/` **149 檔 ×4**（12-09b 新檔 ×4 全等 `5f2a1d0a…`）。

### ✅ 本輪實際修改
| 檔案 | 修改 |
|------|------|
| `docs/Skill_Index.md` | (1) 新增 `frontend-design` row（Root-level 區段、字母序 `expert-skill` → `frontend-design` → `follow-builders` → `git-broken-submodule-recovery`）；(2) description 用 frontmatter 原文（233 字，未截斷）；(3) api_key = `不需要`；(4) 四個計數更新（Active 766→767、不需要 537→538、Root-level 158→159、Category Map sum 766→767）；(5) header 加 `repair 2026-12-09b`；(6) `Last updated` 改寫 + 原 12-09 條目降為 `Previous`（metadata 與內容同 commit） |
| `docs/.index-rebuild/02-input-G8-root-level.json` | 補 `frontend-design` entry（63 → 64 筆） |
| `docs/.index-rebuild/03-rows-G8.md` | 補 row + header `63` → `64` |
| `skills/neat-freak/SKILL.md` + 4 份鏡像 | 新增 Pattern EEEEE + Pattern FFFFF + 2026-12-09 16:00 UTC run 附錄（3,700 → 3,783 行） |
| `references/skill-index-2026-12-09b-session.md`（新增 ×3 + repo-root mirror） | 本輪 run log + 完整量測值 |
| `AGENTS.md`（OpenClaw workspace） | L44 + L107：`765` → **`767`** |

### ⚠️ 未完成 / 未處理
- **三個 repo 的 commit 全部未 push**（本 job 規則：commit 後待檢查再推）。最終狀態：
  - Vault **0/0**（無待推 commit）
  - Agent repo `cfc9f5816f` + `04f0d36cd6`（upstream 已含）＋ **本輪 commit**
  - OpenClaw workspace branch `neat-freak-2026-11-30`（對 `origin/neat-freak-2026-11-30` = 0/N）
- **`frontend-design` 名稱碰撞（AMBIG）待裁決**：索引已並列兩列，但 loader 拒絕猜。
  **無 cron 綁定**該名稱 → 不影響排程，僅影響人工 bare-name 呼叫。
- **`docs/.index-rebuild/merge_index.py` 的 `ROOT` 硬編 `/Users/pigo/...`**（macOS 路徑）
  → 在本機**無法直接執行**。本輪索引修正走**直接編輯 `docs/Skill_Index.md` + 同步
  `02-input-G8` / `03-rows-G8`**，**沒有**跑 merge_index.py
  → 這是 Pattern DDDDD 的**第二個可修點**：重建工具本身不能用，等於「沒有可重播的重建流程」。
- **`01-disk-inventory.json` 快照仍停在 2026-08-24** —— 本輪已手動補 G8 輸入檔，
  但**未重掃全碟快照**（重掃會把 368 個 `_dead-skills` + 400+ 個 `*_revived` 重新納入討論，屬大工程需裁決）。
- `reverse-sync-check.py` → REPO-ONLY **105** / FORWARD-DRIFT **342**（屬結構代際差，跨輪延續）。
- 全 vault **既有 path 型死鏈積壓**（本輪 `vault-link-audit.py` A=5 為 12-02 歷史爭議 / B=0 / C=0）→ 未擴大處理範圍。

## Source Chain

```bash
# ── Phase 1：Vault Git ──
git -C ~/Documents/Pigo_Obsidian rev-list --left-right --count origin/main...HEAD   # 0 0
git -C ~/Documents/Pigo_Obsidian stash list                                         # 3 筆
git -c core.quotepath=false -C ~/Documents/Pigo_Obsidian status --short             # 1 檔

# ★ locale 假乾淨複驗（Pattern BBBBB 生效）
LC_ALL=C git -C ~/Documents/Pigo_Obsidian fsck --full 2>&1 | grep -c dangling       # 18
LC_ALL=C git -C ~/Documents/Pigo_Obsidian fsck --full 2>&1 | grep -ci missing       # 0

# ── 併發寫入者偵測 ──
for p in $(ls /proc | grep -E '^[0-9]+$'); do readlink /proc/$p/cwd; done | grep -c Pigo_Obsidian
#   → 17（omp / herdr-core / chrome / bb-browser）→ 不 commit Vault

# ── Phase 2：記憶三軌 ──
md5sum ~/.hermes/memory/P{0-core,2-30days}.md ~/Documents/Agent/memory/P{0-core,2-30days}.md

# ── Phase 3：skill 一致性 ──
python3 ~/.hermes/skills/neat-freak/scripts/sync-check.py                     # CLEAN / exit 0
python3 ~/.hermes/skills/neat-freak/scripts/skill-index-check.py               # ALL CLEAN (767)
python3 ~/.hermes/skills/neat-freak/scripts/verify-patch.py                   # MATCH / 8 sections
python3 ~/.hermes/skills/neat-freak/scripts/skill-collision-check.py           # 662/4/4/0 AMBIG
python3 ~/.hermes/skills/neat-freak/scripts/skill-collision-check.py --root ~/Documents/Agent/skills
python3 ~/.hermes/skills/neat-freak/scripts/mojibake-repair.py                 # 15219 md / 0 hits
bash ~/.hermes/skills/neat-freak/scripts/verify-skill-frontmatter.sh neat-freak  # [OK]
md5sum <5 份 SKILL.md> <4 份 12-09b reference>                                # 全等

# ★ Pattern EEEEE 診斷鏈
cd ~/Documents/Agent
git log --oneline --since='2026-12-08 16:00' origin/main
#   → cfc9f5816f (新增 skills/frontend-design/SKILL.md，47 行；同時補 auditing-agent-docs)
grep -n "frontend-design" docs/Skill_Index.md    # 只命中 design-frontend-visual/frontend-design → 新版未列
stat -c '%y %n' docs/.index-rebuild/01-disk-inventory.json   # 2026-08-24  ← ★ 早於加入日
python3 ~/.hermes/skills/neat-freak/scripts/skill-collision-check.py --root ~/Documents/Agent/skills \
  | grep -A4 frontend-design
#   → AMBIG frontend-design（design-frontend-visual / _revived / skills/frontend-design ← newest）

# ★ Pattern FFFFF 診斷鏈
md5sum ~/.hermes/skills/neat-freak/SKILL.md \
       ~/Documents/Agent/skills/neat-freak/SKILL.md \
       ~/Documents/Agent/neat-freak/SKILL.md \
       ~/.openclaw/workspace/skills/neat-freak/SKILL.md \
       ~/.openclaw/workspace/neat-freak/SKILL.md
#   → 前四份 9b52e9d4…（3,700 行）／第五份 99f1884d…（3,656 行）← ★ 第五份從未被任何 checker 覆蓋
git -C ~/.openclaw/workspace show --stat 87a289b   # 12-08 run 只同步 skills/neat-freak/，未同步 repo-root

# ★ Hermes frontmatter 假陽性複驗（注意簽章收 content 不是路徑）
python3 -c "
import sys,os; sys.path.insert(0, os.path.expanduser('~/.hermes/hermes-agent'))
from agent.skill_utils import parse_frontmatter
print(parse_frontmatter(open(fp,encoding='utf-8').read())[0].get('name'))
"
#   → 5 個全部 OK → 皆假陽性，不需修

# ── Vault 掃描 ──
python3 ~/.openclaw/workspace/scratch/nf-prefix-repair.py --plan   # 19,621 檔 / 0 needing repair
python3 ~/.openclaw/workspace/scratch/vault-link-audit.py          # A=5 / B=0 / C=0

# ── cron ──
openclaw cron list --json                                          # 7 個 / 5 ok / 1 skipped / 1 error
```

## Decision Needed

1. **`frontend-design` 名稱碰撞怎麼裁決**（Decision #1）——建議**保留兩版並列**（索引已如此），
   不 archive 任一版。理由：兩版內容實質不同（舊版 15,146 B「design quality, not AI slop」、
   新版 3,751 B「subject-specific visual direction」），新版是 Anthropic 官方改寫版且較新，
   舊版仍被 `design-frontend-visual/` 同族使用。**無 cron 綁定** → 人工 bare-name 呼叫才有影響。
   若要收斂，建議把舊版 `skills/design-frontend-visual/frontend-design/` archive 掉。
2. **三個 repo 的 commit 是否 push**（Decision #2）——建議 push。
   Agent repo 本輪只動 `docs/` + `skills/neat-freak/` + `neat-freak/`（無風險）；
   OpenClaw workspace 本輪只動 `AGENTS.md` + `skills/neat-freak/` + `neat-freak/` + handover
   （**不碰** `DREAMS.md` / `scratch/` / `memory/dreaming/*`）。
3. **`merge_index.py` 的硬編 macOS 路徑要不要修**（Decision #3）——建議修成
   `os.path.expanduser('~/Documents/Agent')`（約 2 行），因為目前**沒有可重播的索引重建流程**。
4. **`01-disk-inventory.json` 要不要重掃全碟快照**（Decision #4）——建議**先不重掃**。
   重掃會把 368 個 `_dead-skills` + 400+ 個 `*_revived` 重新納入討論，
   屬架構決策（這些復原樹該不該算 active），不該由 neat-freak 自行拍板。
5. **minimax Token Plan 402 billing**（Decision #5）——本 job 自己的 `last_status=error`
   就是這個原因（`31f0439f` 的 `lastRunError` 明載 402）。
   **這是唯二會讓本 job 持續失敗的原因**，需要 Pigo 處理額度或改 provider。

## Recommended Default

- **不 push**（本 job 規則：commit 後待檢查再推）。已在三個 repo 本地 commit，等 Pigo 裁決。
- **不 commit Vault**（有 17 個併發寫入者）。
- **不刪除、不 archive 任何 skill**（碰撞採「並列」處置，最小破壞）。
- **不重掃磁碟快照**（架構決策，留給 Pigo）。
- **下一輪若 `frontend-design` 仍無 cron 綁定 → 維持並列**，不反覆上呈同一件事。

## Risks / Do Not Do

- 🚫 **不可自行 push Vault / Agent repo / workspace**（本 job 規則：commit 後待檢查再推）。
- 🚫 **不可在 Vault 有併發寫入者時執行 rebase / checkout -- / reset --hard 或 commit**。
- 🚫 **不可把 workspace 的 `DREAMS.md`、`scratch/research-heartbeat/state/LOOP-STATE.md`、
  `memory/dreaming/*`（11 檔 untracked）混入本次提交**。
- 🚫 **不可把 Agent repo 的 `artifacts/*.json` 與 `x-agent/scripts/poster_summary.py` 混入 neat-freak commit**
  （本輪已確實隔離 —— upstream `cfc9f5816f` 已自行帶入，本輪 commit 未碰）。
- 🚫 不可自行修改 cron job 的 `skills` / `skill` 欄位。
- 🚫 不可自行改模型設定或 provider 認證。
- 🚫 不對外發送或發布任何內容。
- 🚫 **不可用 raw substring 判定 archive / 退役區**（Pattern SSSS）。
- 🚫 **不可用 basename 在 vault 找不到就判定資料遺失**（Pattern CCCCC）。
- 🚫 **不可在 zh_TW locale 下用 `grep "dangling"` 判定 fsck 乾淨**（Pattern BBBBB）。
- 🚫 **不可用 `git ls-files -- <submodule>/SKILL.md` 判定 submodule 的 skill**（會 fatal）。
- 🚫 **不可沿用舊的磁碟快照做「增量 repair」**（Pattern DDDDD 根因）。
- 🚫 **不可把 `yaml.safe_load` 的失敗當成 frontmatter 損壞** —— 必須用 Hermes 自己的
  `parse_frontmatter(content)` 複驗（簽章收 **content** 不是路徑）。
- 🚫 **不可把「`skill-index-check.py` 綠」當成「索引沒有漏列」** —— dangling 是單向檢查。
- 🚫 **不可沿用「三份 SKILL.md 全等」的口徑** —— 實際是**五份**。

## Next Action

1. **Pigo 裁決 `frontend-design` 碰撞**（Decision #1）——建議保留兩版並列。
2. **Pigo 裁決三 repo 是否 push**（Decision #2）——建議 push。
3. **Pigo 裁決 `merge_index.py` 路徑是否修**（Decision #3）——建議修（2 行）。
4. **Pigo 裁決是否重掃磁碟快照**（Decision #4）——建議先不重掃。
5. **Pigo 處理 minimax 402 billing**（Decision #5）——否則本 job 每輪都會 error。
6. **本輪變更已 commit**：Agent repo、OpenClaw workspace；待裁決 push。
7. **下一輪 neat-freak 重跑重點**：
   (a) **所有 fsck 量測務必用 `LC_ALL=C`**；
   (b) **索引雙向比對（磁碟有但索引沒有）每輪必跑** —— 不能只信 `skill-index-check.py`；
   (c) **SKILL.md 一律驗**五份** md5**（canonical / Agent `skills/` / Agent repo-root /
       OpenClaw `skills/` / OpenClaw repo-root），不是三份；
   (d) 補索引列前必查同名碰撞（`skill-collision-check.py --root <tree>`）；
   (e) canonical `~/.hermes/skills/neat-freak/` 是否仍存在 + curator lock 在位；
   (f) Vault 工作樹若再出現大量 ` D`，先跑 source_url 存活檢查（Pattern CCCCC）；
   (g) Vault 是否又產生重複 path segment（`nf-prefix-repair.py --plan` → 本輪 0 ✅）；
   (h) **`git ls-files` 一律 `-z` + `core.quotepath=false`**；
   (i) session reference 檔名撞名預查（本輪用 `skill-index-2026-12-09b-session.md`，
       四棵樹皆無同名；upstream `origin/main` 亦無）；
   (j) Vault 是否又進入 rebase 衝突（12-01/12-02 復發，12-03～12-09 未復發）；
   (k) AMBIG 是否 = 0（Hermes root 現為 0；**Agent repo tree 現為 1 個 `frontend-design`**，待裁決後複驗）；
   (l) mojibake = 0 hits；每日 tarball 是否「隔天早上檢查存在」（Pattern TTTT）；
   (m) 磁碟 avail 是否跌破 40G（目前 78G）；
   (n) `git stash list` 是否出現新的 rebase-wip stash（現為 3 筆）；
   (o) **SKILL.md 附錄完整性**：確認最新 run 的 reference 有被列入附錄；
   (p) **Skill_Index 基準 = 767**；
   (q) **索引磁碟快照 mtime 是否仍早於最新收編事件**（Pattern DDDDD 根因 ——
       本輪仍停在 2026-08-24，未重掃）；
   (r) `33f50df6ac6b` 每小時 job 維持 ok。
