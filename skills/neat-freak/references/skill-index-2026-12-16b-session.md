# 2026-12-16 16:00 UTC run（/home/pigo，第五十五 run）

## 結果摘要

| Phase | 狀態 | 備註 |
|-------|------|------|
| 1 Vault 災難復原 | ✓（1 修復） | 20 個 tracked 筆記 worktree 層失蹤 → HEAD 全數還原 |
| 2 Vault 上游合併 | ✓ | 48 檔 0 刪除；7 個 rename/rename 衝突（blob 相同）全解 |
| 3 Frontmatter 修復 | ✓（19 檔） | 上游 mover 漏寫結尾 `---`，正文被吞進 YAML |
| 4 Index link 修復 | ✓（12 條） | path-aware 重指向；strict dead 12 → 0 |
| 5 Frontmatter CI | ✓ | 13 項失敗全為 upstream pre-existing，已補齊 |
| 6 Skill 副本 | ✓ | 5 副本 md5 全等 `b898542a`（1,476 行）、references 169 × 3 樹 |
| 7 記憶三軌 | ✓ | P0/P2 byte-identical；P1 = MMMM 並陳沿續 |
| 8 Cron / Backup | ✓ | backup 7 份（上限 7）；cron output 227 檔；mojibake 0 hits |

## 核心發現 1：20 個 tracked 筆記 worktree 層失蹤

**症狀**：`git status --short` 顯示 20 筆 ` D`（worktree 刪除、未 staged）：
19 篇 `00-Inbox/2026-12-15_x-note_*.md` + `00-Inbox/transcripts/tNUIBZBnVa0.transcript.txt`。

**診斷路徑**：
- `git status --porcelain=v2` → `.D N...`（index 與 HEAD 同 SHA，worktree 消失）
  → **純 worktree 層遺失，blob 未損毀**
- `git ls-files -u` → 全 3 stage、blob SHA 完整
- `git cat-file -p HEAD:<path>` → 內容正常
- reflog → 12:49 merge `214ea20fa` 後該分支被上游 triage 批次搬走
- `git ls-tree -r origin/wip/mac-mini-2` → 上游已 `git mv` 到 12 個目的地
  → **上游是「搬走」、本機是「消失」**，兩邊路徑不一致造成的落差

**修法**：`git checkout HEAD -- <20 paths>` → 20/20 byte-identical 還原。

**Pattern 候選**：「worktree 失蹤檔案」與「merge/stash-pop damage」同型但不同根因。
**安全網**：`git status --porcelain=v2 | grep '^.D'` → 看到就立即 `git checkout HEAD --`，
因為 `.D` 保證 blob 完整、還原零風險。

## 核心發現 2：19 個壞掉的 YAML frontmatter fence（上游 mover 缺陷）

上游 `3a9703a0c`（move 20 triaged notes with filed frontmatter）寫入
`status/filed-date/location` 時**漏了 frontmatter 結尾 `---`**，導致整份文件正文
被吞進 YAML block —— Obsidian / Dataview 讀不到任何 metadata。

- 全庫掃描（16,699 檔帶 opening fence）→ UNCLOSED = 19
- 修法：**只補回結尾 `---`**，每檔精確 **+1 行**，正文零改動
- 驗證：19/19 `yaml.safe_load` OK；`git diff --numstat` 每檔 `1 +0`；
  每篇 note **body 逐位元組比對與搬移前相同**（strip frontmatter 後 ratio = 1.0000）
- 修後全庫 UNCLOSED = 0

**⚠️ 本輪踩坑**：第一版腳本用「第一個空行 = frontmatter 結束」判定，
**誤傷 5 個既有檔**（`03-Resources/Finance/` ×4 + `x-note/` ×1，其 frontmatter 本身含空行），
已 `git checkout --` 回退。
**修正後的判準**：frontmatter 區段的每一行都必須是已知 YAML key，否則跳過該檔。

**⚠️ 另一個踩坑**：順手對 `00-Inbox/index.md` 做「全表 exact-dup 清理」，
一次砍掉 4,428 row（8,195 → 3,767），**遠超可回溯範圍** → 立刻回退，
改成最小外科式修復（只改指向不存在路徑的 link，12 處）。

## 核心發現 3：rename/rename 衝突的正確解法

上游 `fa5d1ab9a`（run-54）在 merge 進行中推上來，與我方 `3a9703a0c` 的搬遷撞到
同一批筆記、但目的地不同 → 7 個 `rename/rename` 衝突（`DD` + `AU`/`UA`）。

**驗證**：逐組讀 `git ls-files -u` → **stage2（ours）與 stage3（theirs）blob SHA 完全相同**
→ 純路徑衝突、內容零差異 → 取上游較新 routing。

**守門**：
- `git diff --name-status origin/main HEAD` → **0 刪除**
- 只在分支上有路徑差異的檔案，**basename 在上游 100% 存在**（0 個 unique content 遺失）

## 上游吸收（Agent repo 選擇性 restore）

上游兩輪新 commit 各帶 neat-freak 附錄與 session ref：
- `649a07cbd0`（run-52/53）→ `347b67b0`（1,472 行）+ `rrr-purpose-check.py`
- `e9aa338f03`（run-54）→ `b898542a`（1,476 行）

分兩次吸收以免與上游中途更新撞車。repo-root mirror `neat-freak/references/`
從 19 檔補到 27 檔（run-52 指出的 sync-check 盲區）。

**收盤**：5 副本 md5 全等 `b898542a`、references **169** × 3 棵樹、
`sync-check.py` CLEAN、`skill-index-check.py` ALL CLEAN (7/7, 769)、
`rrr-purpose-check.py` checked=769 mismatches=0。

## PR

Vault `wip/pigoserver2-neatfreak-20261216` → `main` = **PR #18**，
4/4 CI 全綠（frontmatter / pr-title / vault-size / assign-reviewer），
`mergeStateStatus: CLEAN`、`mergeable: MERGEABLE`。**未合併**（等 Pigo 裁決）。

`pr-title-check` 兩次失敗的教訓：GitHub 要求 **conventional-commit 前綴**（feat/fix/docs/…）
且 subject 首字母大寫 → `fix: Merge mac-mini-2 triage batch and repair broken frontmatter fences`。
