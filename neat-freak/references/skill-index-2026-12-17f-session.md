# 2026-12-17 16:00 UTC run 57（/home/pigo）— 三 PR 解衝突輪：merge-back damage 三變體、main 內conflict markers、session ref 撞名

Job：`31f0439f-532f-4e3e-8e14-38d4a82aadd1`「neat-freak daily sync」`0 4 * * *` 之 16:00 UTC run。
延續 `skill-index-2026-12-17e-session.md`（第五十六 run，／home/pigo 側，災難救援輪）。

## 結果摘要

| Phase | 狀態 | 備註 |
|---|---|---|
| 1 Vault 開盤 | ✓ | PR #21 已合併；13 分支 × 17 remote ref 全比對 → 孤兒 0 |
| 2 PR 診斷 | ✓ | #23/#24/#25 全 CONFLICTING/DIRTY；實測 merge-tree：#24/#25 零衝突、#23 28 衝突 |
| 3 merge-back damage | ✓ 修復 | 三變體；全部改用增量套用，最終 355 ins / 0 del |
| 4 main 內 conflict markers | ✓ 修復 | 全 vault 掃描僅 2 檔真衝突（AI Builders Digest 雙副本） |
| 5 PR #23 重構 | ✓ | 32 rename = 路徑落差非資料遺失；只抽 digest + MOC section |
| 6 PR 收盤 | ✓ | #23 +60/-10、#24 +102/-0、#25 +355/-0，全 MERGEABLE/CLEAN/4-4 CI 綠 |
| 7 Skill 副本收斂 | ✓ | 5 副本 md5 全等（1,496 行）；references 174 × 3 棵樹；session ref 撞名解（12-17c→12-17e） |
| 8 記憶三軌 / Cron / Backup | ✓ | P0/P2 IDENTICAL、P1=MMMM 沿續；backup 7 份；cron output 291 檔 |

## Phase 1 — Vault 開盤

- **PR #21 已合併**：`gh pr list --state all` → `state=MERGED`、`mergedAt=2026-12-17T13:20:25Z`、merge commit `f1d26cf0a`（45 檔、**0 刪除**）→ 前一輪搶救的 42 篇孤兒已進 main
- **孤兒分支複掃**：13 個本機分支 × 17 個 remote ref 全比對 → `unique_not_in_any_remote = 0`（全部 13 分支 0）
- 主 worktree 狀態：分支 `x-agent/local/2026-12-16-xagent-20261216T2201Z`（無 upstream）、4 modified + 8 untracked，**全部是他程序產物 → 完全未動**
- 另有既存 worktree `~/Documents/Pigo_Obsidian-ubuntu-x`（`wip/ubuntu-x`）—— 本輪必須用它而不是主 worktree（分支已被 worktree 佔用，`git branch -f` 會失敗）

## Phase 2 — 三個 PR 的衝突診斷

| PR | 標題 | 開盤狀態 | 實測 merge-tree |
|---|---|---|---|
| #23 | docs(vault): File December 17 inbox triage | CONFLICTING / DIRTY | **28 衝突**（5 rename/rename + 11 content + 12 相連） |
| #24 | docs(vault): Add December 17 news update | CONFLICTING / DIRTY | **0 衝突** |
| #25 | docs(vault): Add December 17 arXiv notes | CONFLICTING / DIRTY | **0 衝突** |

**診斷教訓**：`mergeable=CONFLICTING` 只說「有衝突」，不說「有多少、什麼型態」。
`git merge-tree --write-tree --name-only origin/main origin/<branch>` 可**不落地**預演衝突檔數（exit 0 = 乾淨）——
比 checkout 實測快且不動主 worktree。⚠️ 必須用 `origin/<branch>`（本機 branch ref 在 worktree 佔用時不存在）。

## Phase 3 — 🔴 新 Pattern YYYYY：merge-back damage 的三種變體

PR #25 與 PR #23 的分支基於舊的 `main`，把**整個檔案的舊版**帶回來覆蓋上游的新版。三種變體：

### 變體 A：`00-Inbox/index.md` 全文回捲
- 分支版 **10,672 行** vs main **5,525 行**
- **重複 frontmatter ×2**（`title: "00-Inbox Index"` 出現兩次）
- **重複 section ×2**（`## 2026-12-13 - x-note (gstack_YT_Skill)` 出現兩次）
- 根因：`git merge` 把分支的「舊檔全文 + 新增尾段」當成一個 blob 拼接

### 變體 B：`LLM-Wiki-Index.md` 全量重寫
- 分支 diff = **18,181 行**（+9,085/−9,096）vs 實際增量只有 **+8 行**

### 變體 C：`.md` frontmatter 被舊版覆寫
- `08-Learning/01_AI-Agent/Agent-Workflow/2026-12-15_x-note_shao__meng_...Sakana-AI-发布.md`
  分支版：`filed-date: "2026-12-17"` / `location: "08-Learning/01_AI-Agent/Agent-Workflow"`
  main 版：`filed-date: 2026-12-16` / `location: "08-Learning/01_AI-Agent/Agent-Workflow/2026-12-15_...md"`
  → 兩者**正文相同**，差異只在 frontmatter 的 `location` 欄位（上游寫完整檔名、分支寫目錄）

### 修法：增量套用（不做全文 merge）
```python
# 1. 從分支版抽出目標 section（唯一定位 marker）
idx = branch.index('## 2026-12-17 - HF Daily Papers')
section = branch[idx:].rstrip('\n')
assert section.count('\n| 26') == 3          # 筆數 sanity check

# 2. 貼到 main 尾端（不碰 main 既有內容）
merged = main.rstrip('\n') + '\n\n' + section + '\n'

# 3. status 檔用 patch 而非 checkout
git diff <merge-base> origin/<branch> -- <status-file> > /tmp/patch
git checkout origin/main -- <status-file>
git apply --3way /tmp/patch
```
**結果：PR #25 最終 7 檔 / 355 insertions / 0 deletions**（原分支是 7 檔 / +5,494 / −9,130）。

## Phase 4 — 🔴 main 裡有未解的 conflict markers 被 commit 進去

開盤掃描發現 `origin/main` 的 `08-Learning/AI-News/AI-Builders-Digest-20261215.md` 與
`10-LLM-Wiki/AI-News/AI-Builders-Digest-20261215.md`（同一份 digest 的兩個路徑副本）
**各自內嵌一組未解的三段式衝突塊**：

```
---
title: AI Builders Digest — 20261215
...
status: filed
<<<<<<<< HEAD:10-LLM-Wiki/AI-News/AI-Builders-Digest-20261215.md
filed-date: 2026-12-16
location: "10-LLM-Wiki/AI-News/AI-Builders-Digest-20261215.md"
========
filed-date: "2026-12-17"
location: "08-Learning/AI-News"
---
>>>>>>> 6745d3216d5bad208049eff97f5aebe7222f40c7:08-Learning/AI-News/AI-Builders-Digest-20261215.md
```

**偵測口徑（重要）**：
- `grep -l "^<<<<<<< "` **抓不到** —— marker 前有 8 個 `<`、後面是路徑不是空格
- 正確 regex：`^\s*<{7,}` / `^\s*>{7,}` / `^\s*={7,}\s*$`
- **真衝突 vs 散文提及**：必須有 `start` → `sep` → `end` 三段且 `sep < end` 才算真衝突
  （`00-Inbox/STATUS_ALL.md` 與 `12-Meta/reports/2026-08-08-audit-wikilinks.md` 裡的 `<<<<<<<` 是**散文描述**，非真衝突）
- **全 vault 掃描結果：只有 2 檔真衝突**（就是那兩個副本）

**解法**：取「`location` 與自身路徑相符」的那一側
（`08-Learning/AI-News` 副本取 `location: "08-Learning/AI-News"` 側、`10-LLM-Wiki` 副本取對應側），
並補上落在另一側的 closing `---` fence。→ 兩份 body 逐位元組相同（44,718 B），淨效果 **−10 行 markers**。

## Phase 5 — PR #23 重構：32 個 rename 是路徑落差，不是資料遺失

PR #23 的 32 個 `git mv` 全部被上游用**不同路徑**獨立實現。驗證（blob + body 三重比對）：

| 類別 | 數量 | 說明 |
|---|---|---|
| body 逐位元組相同 | **31 / 32** | 差異只在 frontmatter `filed-date`/`location` 與 CRLF vs LF |
| 真衝突（digest 兩副本） | 1 / 32 | 已於 Phase 4 修復 |
| **上游完全沒有** | **0** | — |

`location` 欄位甚至指向**完整檔名**（上游寫 `location: "08-Learning/.../2026-12-15_x-note_xxx.md"`，
分支寫 `location: "08-Learning/01_AI-Agent/Agent-Workflow"`）→ 上游版本品質較高。

**PR #23 唯一真正獨有的內容**：`12-Meta/inbox-triage/digest-2026-12-17.md`（1,862 B）+
`12-Meta/inbox-triage/index.md` 的 12-17 section + `11-MOC/AI-Agent-MOC.md` 的 12-17 section。

→ **重構策略**：只抽這三樣，其餘 32 個 rename **全部放棄**（重做會覆寫上游更好的分類），
最終 PR #23 = **5 檔 / +60 / −10**（−10 = 兩份 digest 的 conflict markers）。

**5 個「待決候選」複驗**：digest 裡宣稱保留在 `00-Inbox/` 等 Pigo 決定的 5 篇，
掃描 `origin/main` 發現**上游已全部歸檔**：
- `geminiapp_...LAUNCH-DAYThe-new-Gemini-a` → `08-Learning/03_AI-Product/`
- `trq212_...BREAKINGOpenAI-just-launch` → `08-Learning/03_AI-Product/`
- `yaojingang_...GEO` → `04-Archive/inbox-dedup-2026-12-17/` + `08-Learning/07_Business-Finance/business/`
- `ylecun_...JEPA` → `08-Learning/02_AI-Research/` + `08-Learning/05_Research-Papers/`
- `AI-Engineer_All-Code-Is-Slop-Lauren-Tan` → `08-Learning/01_AI-Agent/Agent-Workflow/`

→ digest 的「5 篇待決」敘述**已過期**，但 digest 本身保留原文（不篡改歷史記錄）。

## Phase 6 — force-with-lease 前的全量 blob 驗證

PR #23 需要 force push（舊分支的 32 個 rename 與新 chain 完全不同）。**force 前必須驗「舊分支沒有獨有內容」**：

```python
# 舊分支 22,341 檔逐一比對新 chain（22,395）與 main（22,294）
# → 5 個候選 blob 不在新 chain/main，但同名路徑下 blob 不同
#   → 逐一 diff 確認：差異只有 frontmatter 3 行（status/filed-date/location）
#   → 確認上游已歸檔（同 basename 在 main 有路徑）→ 0 個真遺失
```
→ 驗證通過才用 `git push --force-with-lease=refs/heads/<b>:<expected-old-sha>`。
**`--force-with-lease` 必須帶 expected old sha**，否則別人的新 commit 會被覆蓋。

## Phase 7 — Skill 副本收斂 + 🔴 新 Pattern ZZZZZ：session ref 撞名

- 上游 `origin/main` 已有 run-55/56/57 附錄（1,488 行）與 `skill-index-2026-12-17d-session.md`（／home/x run 57）
- 本機 5 副本停在 1,485 行、references 172（缺 `12-17d`、多 `12-16d`）
- **🔴 撞名**：本機 run 56 用 `12-17c`、上游 run 56 也用 `12-17c`（兩機同號同名）
  → 參照 run-55 的 `12-16b`→`12-16d` 處置先例，**本機 run 56 改名 `12-17e`**，本輪用 `12-17f`
- 收盤：5 副本 SKILL.md md5 全等 `878d6d93`（**1,496 行**）、references **174** × 3 棵樹
  （canonical / Agent `skills/` / Agent repo-root mirror / OpenClaw `skills/`）
- `sync-check.py` → CLEAN；`skill-index-check.py` → **ALL CLEAN (7/7), 769**

## Phase 8 — 記憶三軌 / 健康度

- `P0-core.md` canonical ↔ Agent repo **IDENTICAL**（md5 `ab3f10a6`）
- `P2-30days.md` **IDENTICAL**（md5 `1e301a99`）
- `P1-90days.md` canonical 1,965 B vs repo 2,916 B → **Pattern MMMM 並陳沿續**（不覆寫）
- **Hermes backup**：7 份（上限 7，符合），最新 `hermes-backup-20261217_000057.tar.gz`（116 MB）
- **cron output**：291 檔 / 6.5 MB；`find -mtime +7` = 3 → 需清理（`cron-output-cleanup.py`）
- **mojibake gate**：20,882 檔 → **0 hits**
- **frontmatter 掃描**：canonical 667 檔 / Agent repo 1,588 檔 → **0 invalid**（run 57 的 10 檔修復已在本機生效）
- **磁碟**：76 GB 可用（64% 使用）

## 本輪實際修改

| 位置 | 修改 | 狀態 |
|---|---|---|
| Vault | PR #24 分支 rebase 到新 main（+102/−0） | **已 push**，MERGEABLE/CLEAN/4-4 CI 綠 |
| Vault | PR #25 分支 merge-back damage 手術（+355/−0） | **已 push**，MERGEABLE/CLEAN/4-4 CI 綠 |
| Vault | PR #23 重構：只抽 digest + MOC section + 修 2 份 conflict markers（+60/−10） | **已 push**（force-with-lease），MERGEABLE/CLEAN/4-4 CI 綠 |
| Agent repo | 吸收上游 run-56/57 附錄 + `12-17d` ref + 本機 run 56→`12-17e` + 本輪 `12-17f` | 待 commit |
| OpenClaw workspace | 同上（path-limited） | 待 commit |
| Canonical skill | `~/.hermes/skills/neat-freak/` 同步（1,496 行 / refs 174） | 不進 git |

## 教訓彙整

1. **PR 狀態 ≠ 內容在 base**（Pattern WWWWW 續）：本輪開盤第一件事就是查 `mergedAt`。
2. **`merge-tree` 可不落地預演衝突**（本輪新用法）：`git merge-tree --write-tree --name-only origin/main origin/<b>`。
3. **merge-back damage 有三種變體**（Pattern YYYYY）：全文回捲 / 全量重寫 / frontmatter 覆寫 → 一律用增量套用。
4. **main 可能帶未解 conflict markers**（本輪新發現）：regex 要 `^\s*<{7,}`，且要區分真衝突與散文提及。
5. **session ref 檔名要有主機欄位**（Pattern ZZZZZ）：`12-17c` 兩機撞名 → 改名 `12-17e`。
6. **force push 前做全量 blob 驗證**：不是「差異看起來對」，而是「舊鏈的每個 blob 都能在 新鏈 ∪ main 找到等價內容」。
