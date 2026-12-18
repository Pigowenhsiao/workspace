# Cron Handover — neat-freak 2026-12-18 16:00 UTC（第五十八 run，本機 `/home/pigo`）

<!-- project: github.com/Pigowenhsiao/workspace -->

> OpenClaw cron `31f0439f-532f-4e3e-8e14-38d4a82aadd1`（neat-freak daily sync）`0 4 * * *`。
> 延續 `neat-freak_2026-12-17_1600.md`（第五十七 run，三 PR 解衝突輪）。
> ⚠️ **本輪定位：並發搶跑稽核輪** —— 本機完成完整 Vault 修復並開 PR #30，
> 卻在 PR 開著等回應時被上游 `/home/x` 側的同時段 run **搶先落地同一處置**；
> 本輪的價值在於**稽核對方結果 → 判定更優 → 關閉本機 PR**（而不是盲目 reconcile）。

## Goal

執行 neat-freak skill 的每日 Vault 整理與同步檢查（Phase 0–8）：三層 Git 狀態、記憶三軌一致性、
neat-freak skill 多副本完整性、Skill_Index 口徑、上游 merge 吸收與驗證、cron / backup 健康度。

**本輪定位**：上游吸收 + Vault x-note 雙份歸檔缺陷的深度體檢 + **並發搶跑稽核**。

## Current State

### ✅ Phase 0 — Canonical self-check
- `sync-check.py` → **CLEAN**（exit 0）；`skill-index-check.py` → **ALL CLEAN (7/7), 769**
- `rrr-purpose-check.py` → **checked=769 / mismatches=0**
- `skill-collision-check.py` → **unique 660 / same-name 4 / AMBIGUOUS 0**
- mojibake gate（canonical 工具口徑）→ **14,335 檔 → 0 hits**
- frontmatter live 區 → hermes 664 / Agent 1,220 / openclaw 114 檔，**全部 0 invalid**

### ✅ Phase 1 — Vault 開盤：PR 真相 + 孤兒 + 衝突掃描
- `gh pr list --state all` → PR #23/#26/#28/#29 已 MERGED；仍 open：#24 / #25 / #27
- **merge-tree 不落地預演**：三個 open PR **全部 exit 0（零衝突）**，且 merged tree vs main 皆為**純新增**
  （+102 / +355 / +410，0 刪除）→ **run 57 的 merge-back damage 三變體未再現**
- 孤兒分支掃描：18 本機分支 × 22 remote ref → `unique_not_in_any_remote = 0`
- 全 vault conflict-marker 三段式掃描（20,942 檔）→ **0 檔真衝突**

### ✅ Phase 2 — 🔴 新發現：merge-back damage 第 4 變體「檔案復活」
`origin/main` 的 `00-Inbox/` 有 **43 檔 `2026-12-16_x-note_*.md`**，但 `edad41cb3`（上游 run 58）
已把同批檔案 `git mv` 到 10 個目的地。**同一批在 main 裡同時存在「未歸檔版」與「已歸檔版」兩份。**

證據鏈（檔案數 × inbox 數）：
```
f1d26cf0a (rescue)   total=42 inbox=42  ← 全在 Inbox
edad41cb3 (run58)    total=42 inbox=0   ← git mv 乾淨
743f27240 (PR#28)    total=86 inbox=43  ← 回捲 + 已歸檔同時存在
```
破口在 `2ce6eae4e`「local run outputs」—— 以 **44 個 `A`（新增，非 move）** 把同一批灌回 `00-Inbox/`。
索引現況：**85 個 x-note row、66 個 basename 重複**（42 列 `../08-Learning/` + 43 列 `./`）。

分類（`source_url` 為準 + `## 原文全文` 相似度 ≥0.90 交叉驗證）：
**19 真重複 / 4 ID-drift twin（tweet ID 不同 → 獨立來源）/ 20 真未歸檔**

### ✅ Phase 2.5 — ⚠️ 上游搶跑：稽核後關閉本機 PR #30
本輪在 isolated worktree 完成完整處置並開 PR #30（43 個 rename R094–R100、**零新增零刪除**、
24 檔 canonical frontmatter、index **0 殘留 `./`**、7 目的地 index + 2 MOC 併入既有 section、
log/STATUS 更新、md 數守恆 20771、body 逐位元組比對無損、index 死鏈 169 = 基線 169）。

**上游 `ae7fa369e` 在同一時間把同樣處置推上 `origin/main`** → PR 立刻 CONFLICTING/DIRTY。

| 面向 | 上游 `ae7fa369e` | 本分支 PR #30 | 勝出 |
|---|---|---|---|
| 完整性 | 43 檔全在 origin/main，body 相似度 ≥0.85，0 截斷 | 同 | 平手 |
| Index 死鏈 | **0**（3,739 條 md link） | 169（刻意保留基線） | **上游** |
| 副本 provenance | `status: archived` + `archived-date` + **`duplicate-of: <canonical>`** | 只有 `status: archived` | **上游** |
| 分類差異（3 檔 ID-drift） | 歸檔 + duplicate-of | 各自歸檔到 live 目錄 | **上游** |
| 根因診斷 | 同一結論 | 同 | 平手 |

→ **稽核後判定上游全面更優 → close PR #30**（附稽核說明）、刪 remote branch 與 2 個 worktree、
**不 reconcile**（上游已達成同樣目標，合併只會製造衝突與第二份近似筆記）。

### ✅ Phase 3 — Skill 副本收斂（上游吸收）
- 吸收上游 run 58/59/60 三份 session ref → canonical references **175 → 179**
- SKILL.md 附錄吸收上游三段 + 本輪條目 → **1,496 → 1,512 行**
- `12-16d`（本機 run 55）**保留**：上游已刪，但本機 `12-17e` 正文引用 → 刪會造 dead link（MMMM 主機事實）
- 5 副本 md5 全等 **`9e4d6402`**（1,512 行）；references 179 × 3 棵樹 + Agent root mirror 38 + openclaw root 7

### ✅ Phase 4 — 記憶三軌 / Cron / Backup
- `P0-core.md` canonical ↔ Agent repo **IDENTICAL**（md5 `ab3f10a6`）
- `P2-30days.md` **IDENTICAL**（md5 `1e301a99`）
- `P1-90days.md` canonical 1,965 B vs repo 2,916 B → **Pattern MMMM 並陳沿續**（不覆寫）
- handoffs：Agent repo 65 檔 vs OpenClaw workspace 691 檔（repo-only 35 檔為歷史補回，維持不動）
- **cron output cleanup**：−17 檔 / 584.6 KB
- **backup**：7 份（上限 7），最新 `hermes-backup-20261218_000032.tar.gz`（116 MB）

### ✅ 本輪實際修改
| 位置 | 修改 | Commit / 狀態 |
|---|---|---|
| Canonical skill | 吸收上游 3 份 session ref + 附錄；新增本輪 `12-18g` | （不進 git） |
| Agent repo | 同上 + 本輪修正（Pattern BBBBBB） | `27b3bb9f8c` → **已 push** |
| OpenClaw workspace | 同上（path-limited） | `c011888` → **已 push** |
| Vault | PR #30 → 稽核後 **closed**，branch 與 worktree 已清除 | 上游 `ae7fa369e` 為最終狀態 |

## Source Chain

```bash
# ── Phase 0：canonical self-check ──
python3 ~/.hermes/skills/neat-freak/scripts/sync-check.py        # RESULT: CLEAN / exit 0
python3 ~/.hermes/skills/neat-freak/scripts/skill-index-check.py # OVERALL: ✓ ALL CLEAN (769)
/usr/bin/python3 ~/.hermes/skills/neat-freak/scripts/rrr-purpose-check.py  # checked=769 mismatches=0
python3 ~/.hermes/skills/neat-freak/scripts/skill-collision-check.py     # AMBIGUOUS groups: 0
/usr/bin/python3 ~/.hermes/skills/neat-freak/scripts/mojibake-repair.py  # scanned 14335 md files, found 0

# ── Phase 1：PR 真相 + 衝突預演 ──
gh pr list --state all --limit 10 --json number,state,mergedAt,headRefName
git merge-tree --write-tree --name-only origin/main origin/wip/pigoserver2-news-20261217  # exit 0 = 零衝突
python3 /tmp/nf_orphan_scan.py    # 18 分支 × 22 remote ref → unique_not_in_any_remote 全 0

# ── Phase 2：x-note 復活路徑分佈追蹤 ──
for rev in f1d26cf0a edad41cb3 2819d4b2e 9f0bd7351 743f27240 cf5d20de2; do
  git -c core.quotePath=false ls-tree -r --name-only $rev | grep -c "2026-12-16_x-note"
done
# → 42 → 42 → 42 → 42 → 86 → 86   (inbox: 42 → 0 → 42 → 42 → 43 → 43)
git show --name-status 2ce6eae4e | grep -c "2026-12-16_x-note"   # → 44 個 A（新增，非 move）

# ── Phase 2：分類判定 ──
python3 /tmp/nf_dedup.json 分類腳本
# → DUP 23（source_url 相同 19 + ID-drift twin 4）／NEW 20
# → INBOX-RICHER 11 / FILED-RICHER 5 / ~same 3（兩份來自不同生成批次，非 byte-identical）

# ── Phase 2.5：本機處置（isolated worktree，PR #30）──
git worktree add --detach /tmp/nf-20261218 origin/main
python3 /tmp/nf_file_notes.py     # DUP→archive 23、NEW→dest 20
python3 /tmp/nf_update_index4.py   # index re-point 24、移除重複列 19
python3 /tmp/nf_fix_twins.py       # 4 檔 ID-drift twin 改判為 filed
python3 /tmp/nf_idx_final.py       # 目的地 index + 2 MOC 併入既有 section（不重複開 section）
git commit  → 43 renames (R094–R100)，零 add/delete，56 files / +171 / −43
gh pr create → #30

# ── Phase 2.5：上游搶跑稽核 ──
git fetch origin                      # origin/main cf5d20de2 → ae7fa369e
git diff --name-status HEAD..origin/main -- skills/neat-freak/ neat-freak/   # 上游 tree 缺本機 4 份 ref（MMMM）
git ls-tree --name-only origin/main:04-Archive/inbox-dedup-2026-12-19/  # 22 檔
# → 稽核：43 檔全在 origin/main、body 相似度 ≥0.85、0 截斷、index 死鏈 0（vs 本分支 169）
gh pr close 30 --comment "<稽核表>"
git push origin --delete wip/pigoserver2-neatfreak-20261218
git worktree remove /tmp/nf-20261218 /tmp/nf_base --force

# ── Phase 4：健康度 ──
python3 ~/.hermes/skills/neat-freak/scripts/cron-output-cleanup.py
# → Total files removed: 17 (freed 584.6 KB)
md5sum ~/.hermes/memory/P0-core.md ~/Documents/Agent/memory/P0-core.md   # ab3f10a6 全等
```

**輸出摘要**：開盤確認 PR #23/#26/#28/#29 已合併、三個 open PR 零衝突且無 merge-back damage →
體檢發現 **x-note 檔案復活型 merge-back damage（第 4 變體）**（43 + 43 = 86 檔）→
本機完成完整處置（43 rename／零刪除／無損驗證）並開 PR #30 → **上游同時間搶先落地** →
逐項稽核上游結果（完整性／無損性／索引死鏈／provenance／分類）→ **上游全面更優 → 關閉本機 PR、不 reconcile** →
吸收上游 run 58/59/60 → references 175→179、SKILL.md 1,496→1,512 行、5 副本 md5 全等 `9e4d6402` →
記憶 P0/P2 IDENTICAL、P1=MMMM 沿續；cron output −17 檔；backup 7 份。

## Decision Needed

1. **🟡 3 個 open PR 是否合併** —— 全部 MERGEABLE / CLEAN / CI 3-4 綠：
   - **PR #24**（+102/−0）：2026-12-17 新聞摘要筆記 + index 一列。純新增。
   - **PR #25**（+355/−0）：3 篇 arXiv 筆記（12-17 Sage Evolve / SkillRefiner / CoGrow）+ 4 個索引增量。純新增。
   - **PR #27**（+410/−0）：AI Builders Digest 20261217。純新增。
     ⚠️ **PR #27 的 `pr-title-check` FAILURE**：標題 `feat: add AI Builders Digest 20261217`
     的 subject 開頭是小寫 `add`，CI 要求 `^[A-Z].+$`。**改成 `feat: Add AI Builders Digest 20261217` 即可綠**
     （PR #20 同名標題是 `feat: Add ...` 首字母大寫 → 當初就是這樣過的）。
   **本 job 規則不代合併**，等你點頭。**建議合併**（淨效果全是「純新增」）。

2. **🟡 ID-drift twin 的歸屬裁定** —— 上游把 3 檔（amasad billing / sairahul1 GTM / ylecun 把镜头）
   當成同推文的重 capture → 歸檔進 `04-Archive/inbox-dedup-2026-12-19/` 並標 `duplicate-of`；
   本機原本判成「不同 tweet ID → 獨立來源」→ 各自歸檔進 live 目錄。
   上游的理由（diff 證實數據點相同）站得住腳，且歸檔比製造第二份近似筆記乾淨。
   **但 3 檔的 `source_url` 確實不同**（`2132956291178054083` vs `2132883391498600499` 等）。
   若你認為這是抓取器的重複 capture → **維持上游現狀**；若認為是三次不同的推文 → 需從 archive 移出重新歸檔。

3. **🔴 「並發工作互相踩」是系統性風險** —— 本機 16:00 UTC 與上游 00:00 CST（即 16:00 UTC）
   **恰好同一時段**執行，兩邊同時對同一批 x-note 動手。這不是巧合，是排程撞車。
   **建議**：把上游 00:00 CST 的 neat-freak 與本機 16:00 UTC 的錯開 ≥2 小時，
   或兩邊執行前先 `git fetch` + 檢查有無人在同一路徑作業。

4. **🔴 `2ce6eae4e` 的 44 個 `A` 是破口** —— 該 commit 用「新增」而非「移動」把已歸檔檔案灌回 `00-Inbox/`。
   這類「local run outputs」commit 應改為 `git mv` 或先做路徑存在性檢查。
   **建議**在產 PR 的流程加 pre-commit 檢查：新增的檔案若在別處已有同名路徑 → 拒絕。

5. **🟡 Agent repo 仍落後 upstream** —— 本輪只吸收 neat-freak 相關檔案（選擇性 restore），
   未整包 merge Agent repo（歷史原因：會造成 156 檔刪除）。上游 `c242b948cd` 已含
   run 59/60 session ref 與 legacy Readme 移除。

6. **🟢 `00-Inbox` 已歸零** —— 內容筆記 0 篇，僅 index / log / STATUS_ALL 三個基礎設施檔。

## Recommended Default

- **衝突預演**：**預設用 `git merge-tree --write-tree --name-only origin/main origin/<b>`**，
  不 checkout 實測 —— 快、不動主 worktree。⚠️ 必須用 `origin/<b>`（本機 ref 可能被 worktree 佔用）。
- **merge-back damage**：**預設增量套用，不做全文 merge**：
  抽 section（唯一 marker 定位 + assert 筆數）貼到 main 尾端；status 檔用 `git apply --3way` 套增量。
- **重複判定**：**一律用 `source_url`，不要用 basename**。
  basename 相同但 ID 不同 = ID-drift twin，需逐一 diff 內容才能定性。
- **move 類操作**：**必須驗兩端**（`git commit -- <paths>` 漏帶 source deletion → `A` 而非 `R`）。
  本輪驗證方式：`git diff --cached --name-status` 全部應為 `R*`，出現 `A`/`D` 即代表漏搬。
- **開 PR 前**：**必做 `git fetch origin` 再比對 `origin/main`**（本輪 PR 開著時上游搶跑，
  差 30 分鐘）。衝突出現時先問「對方是不是已經做完了」→ 稽核 → 再決定 reconcile 或 close。
- **稽核他方結果的口徑**（本輪實作）：
  ①檔案數守恆 ②body 相似度 ≥0.85 ③`source_url` 全 tree 唯一性
  ④index 死鏈數（對基線）⑤`duplicate-of` 指向是否存在 ⑥副本 provenance 欄位完整度。

## Risks / Do Not Do

- 🚫 **勿刪除 vault 資料** —— 本輪對 Vault 的**實際變更 = 零**（PR #30 關閉，branch/worktree 已清除）；
  最終 vault 狀態由上游 `ae7fa369e` 定義（零刪除，43 檔搬移 + 22 檔副本歸檔）。
- 🚫 **勿盲目 reconcile 衝突** —— 衝突可能是「對方已完成」；先稽核再決定。
  本輪 close 而非 merge 的依據：上游索引死鏈 0（優於本分支 169）、provenance 有 `duplicate-of`（優於本分支）。
- 🚫 **勿直接 push 到 Vault `main`** —— 本機 `.git/hooks/pre-push` 會阻擋（需切 `wip/` 分支 + 開 PR）。
- 🚫 **勿無條件 force push** —— 必須 `--force-with-lease` 且帶 expected old sha。
- 🚫 **勿手改索引 header** —— 必須走 `generate_index_rows.py` → `merge_index.py`。
- 🚫 **勿重複開 `## 2026-12-18` section** —— 目的地 index 已有同日期 section（run 58 建的），
  必須**併入既有 section**，否則造成 run 57 的「重複 section ×2」缺陷。
- 🚫 **勿刪 `_dead-skills/` / `_archived/` / `Unused_Codex_Skills` / `04-Archive/`** —— 未動。
- 🚫 **勿清理 Vault dangling objects 或 stash** —— 未動（stash 仍有 6 筆，皆為他程序 WIP）。
- 🚫 **勿用 `git add -A` commit** —— 本輪全程 path-limited。
- 🚫 **勿刪除其他工作者的變更** —— `DREAMS.md`、`scratch/research-heartbeat/`、
  `memory/dreaming/*`、`memory/2026-12-13-2351.md` 皆排除。
- 🚫 **勿用 `raw.split(b'---', 2)` 掃 frontmatter** —— 會在 block scalar 內的 `---` 處誤切。
- 🚫 **勿用 `git ls-tree` 預設輸出做檔名比對** —— 必須加 `-c core.quotePath=false`。

## Next Action

1. **修 PR #27 標題**（`feat: add` → `feat: Add`）讓 `pr-title-check` 綠，然後合併 #24 / #25 / #27。
2. **排程錯開** —— 上游 00:00 CST 與本機 16:00 UTC 是同一時刻，這是本輪撞車的直接原因。
3. **在 PR Review Gate 加 conflict-marker 掃描 job** —— 延續 run 57 結論（本輪掃描 20,942 檔仍 0 檔真衝突，該防護仍未落地）。
4. **產 PR 的 agent 流程**：push 前先 `git fetch && git merge origin/main`（根治 merge-back damage 三變體），
   並在 commit 前檢查「新增檔案是否已在別處存在同名路徑」（根治第 4 變體：檔案復活）。
5. **下一輪 neat-freak 開盤第一件事仍是查所有 open PR 的 `mergedAt`/`mergeCommit`**，
   第二件事是 `git fetch` 後比對 `origin/main` 是否已有他人搶跑。
6. **裁定 3 檔 ID-drift twin**（見 Decision Needed #2）。
