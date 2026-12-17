# 2026-12-17 04:00 UTC run 56（/home/pigo）— 災難救援輪：PR #18 closed 未合併，42 篇筆記孤兒搶救

Job：`31f0439f-532f-4e3e-8e14-38d4a82aadd1`「neat-freak daily sync」`0 4 * * *` 之 04:00 UTC run。
延續 `skill-index-2026-12-16d-session.md`（第五十五 run，/home/pigo 側）。

## Phase 結果

- **Phase 1 Vault 開盤**：本機分支 `x-agent/local/2026-12-16-xagent-20261216T2201Z`（無 upstream）、
  worktree 4 個 modified（皆為他程序寫入：`00-Inbox/index.md`、1 篇 x-note、`LLM-Wiki-Index.md`、
  `LLM-Wiki-Ingest-Log.md`）+ 8 個 untracked（KAW x-note、3 篇 arXiv、alert-research-heartbeat、
  News-Update、Vault-Weekly-Synthesis）→ **全部未動**（他程序產物）。
- **Phase 2 🔴 本輪最大發現**：**PR #18 於 2026-12-16 22:40:33Z 被 closed 未合併**
  （`mergedAt: null`、`mergeCommit: null`、`mergeStateStatus: CLEAN`）。
  該分支的 `0ad6fc41c`（42 篇 x-note）因此**只存在於本機分支**。
  逐一驗證：`git for-each-ref refs/remotes` 全 ref 比對 → **42/42 basename 只在本機分支**。
- **Phase 3 搶救**：isolated worktree（`/tmp/nf-rescue-20261217`）從 `origin/main` 起手，
  `cherry-pick -n 0ad6fc41c` → **零衝突、42 A + 3 M、0 D**。
- **Phase 4 frontmatter CI**：42 篇原本**全缺 `title:`** → 從同 commit 的 index table
  取回真實標題（**42/42 命中**）→ 補 `title:` → 42/42 通過 `yaml.safe_load`。
- **Phase 5 驗證**：42 篇 **body 逐位元組比對**與來源 commit 相同（body identical 42 / differs 0）；
  42/42 fence 完整；`git diff --name-status` 0 刪除 → **PR #21 MERGEABLE / CLEAN / 4-4 CI 全綠**。
- **Phase 6 Skill 副本**：上游 `origin/main` 已有 run-55 附錄（`12-17b-session.md`），
  本機 5 副本停在 `b898542a`（1,476 行）→ **上游為嚴格超集**（local 是 upstream 前綴）→ 正向同步。
- **Phase 7 記憶三軌**：P0 `ab3f10a6` IDENTICAL、P2 `1e301a99` IDENTICAL、P1 = MMMM 並陳沿續。
- **Phase 8 健康度**：backup 7 份（`hermes-backup-20261217_000057.tar.gz`，116 MB / 00:01）；
  cron output 55 目錄 / 242 檔（>7d = 0，免清理）；mojibake gate 20,877 檔 **0 hits**；
  Skill_Index ALL CLEAN (7/7, 769)；磁碟 76 GB 可用。

## 🔴 Pattern WWWWW（2026-12-17 第五十六 run 初發現）：PR 被 closed 未合併 → 分支內容成為「孤兒資料」

### 現象

PR #18 狀態為 `CLOSED` + `mergedAt: null` + `mergeCommit: null`。
GitHub 網頁上看起來像「已處理完畢」（不再是 OPEN），但**分支上的 commit 從未進入 base**。
對 neat-freak 這種「本地 commit 尚未 push／PR 未合併」的流程，這等於**資料靜態遺失**。

### 為什麼危險

- 分支仍在本地（`refs/heads/x-agent/local/...`），worktree 也在 → 檔案「看起來還在」
- 但 `git for-each-ref refs/remotes` 全比對顯示**沒有任何 remote ref 包含這些檔案**
- 一旦本機分支被 `git checkout`／rebase／刪除（或磁碟故障），**42 篇筆記永久消失**
- 上游若自行做了「同內容但不同路徑」的搬檔，basename 相同 → 容易誤判為「已被吸收」

### 偵測法（機械式，必須每次跑）

```bash
# 1) PR 狀態：mergedAt / mergeCommit 才是真相，state=CLOSED 不代表已合併
gh pr view <N> --json number,state,closedAt,mergedAt,mergeCommit,mergeStateStatus

# 2) 本機分支 vs 所有 remote ref 的「唯一檔案」比對
git diff --name-status origin/main HEAD          # 本機 HEAD 有、main 沒有的
# 對每個候選 basename，確認任何 remote ref 都沒有：
for r in $(git for-each-ref --format='%(refname)' refs/remotes); do
  git cat-file -e "$r:<path>" 2>/dev/null && echo "FOUND in $r"
done
```

**注意**：前一步有 quoting bug 會讓 `git ls-tree` 輸出帶引號、比對失真。
必須用 `git -c core.quotePath=false ls-tree -r --name-only <ref>`。

### 處置（本輪已驗證有效）

1. `git worktree add --detach /tmp/<name> origin/main` — **不動主 worktree**，避免踩到他程序正在寫的檔案
2. `git cherry-pick -n <commit>` — 零衝突時乾淨套用
3. 補 frontmatter（若 CI 要求）—— **值要從同 commit 的索引表抓**，不要用檔名推導
4. 驗證 body **逐位元組**未變（比對 frontmatter 之外的部分）
5. `git push -u origin wip/<name>` + `gh pr create` → 讓 PR 重新有明確出口
6. `gh pr edit --title "fix(...): <大寫開頭>"` —— `pr-title-check` 要求 `subjectPattern: ^[A-Z].+$`（本輪第一次用小寫開頭就 FAIL）

## Pattern XXXXX（2026-12-17 第五十六 run）：前輪 fix commit 未必都已進 main —— 用 patch-id 驗證

本輪想確認 PR #18 內的 fix（`ec455447a` fence 修復、`b4827f7b1` index link、`b5e6a48b8` CI frontmatter）
是否已被上游吸收。`git merge-base --is-ancestor <c> origin/main` 全部回 NO，
但 **實質掃描 origin/main 樹**顯示：unclosed fence = 1（且是 `04-Archive/` 內以 `---` 開頭的
水平線偽陽性，非 frontmatter）、12 個 stale link 的目標檔皆存在 → **上游已用其他路徑修復**。

**教訓**：`is-ancestor` 只回答「這個 commit 物件在不在」，**不回答「效果在不在」**。
驗證 fix 是否落地要看**結果狀態**（重新掃描樹），不是看 commit 血緣。

## 加測

- **origin/main frontmatter 全樹掃描**：20,846 md 中 `missing title` 9,797 / `missing tags` 1,121
  → 這些是**上游長期存量**（含 `.claude/skills/`、`.baoyu-skills/` 等工具目錄），
  CI 只檢查 PR 改動檔案，故未浮上來。**本輪不動**（量級遠超本 job 範圍）。
- **`00-Inbox/index.md` dead link**：origin/main = 1,397 / 本機 HEAD = 1,412 / worktree = 1,413
  → 本機「較少」的 15 條是 `b4827f7b1` 的成果（但該 commit 未進 main），
  **1,397 → 1,412 是上游搬檔造成的落差，不是 regression**。
- **mojibake gate**：一律用 `/usr/bin/python3`（hermes venv 的 `python3` 無 ftfy）。

## 本輪產物

- Vault：`wip/pigoserver2-rescue-20261217` → commit `0f82b2713` → 已 push → **PR #21 OPEN / CLEAN / MERGEABLE / 4-4 CI 綠**
- Skill：canonical 吸收上游 run-55 附錄 + 本輪 run-56 附錄 → 5 副本收斂 → Agent repo + OpenClaw workspace 同步
- Handover：`memory/handoffs/neat-freak_2026-12-17.md`

## 加測補記：孤兒分支是系統性問題（不只 PR #18）

PR #18 事件促使本輪做**全 Vault 分支孤兒掃描**（超出前幾輪範圍，但直接對應同一失效模式）：

```bash
# 對每個本機分支，算「不在任何 remote ref」的內容
remotes=$(git for-each-ref --format='%(refname)' refs/remotes)
allremote=$(for r in $remotes; do git -c core.quotePath=false ls-tree -r --name-only "$r"; done | sort -u)
for b in $(git branch --format='%(refname:short)'); do
  n=$(git -c core.quotePath=false ls-tree -r --name-only "$b" | sort -u | comm -23 - <(echo "$allremote") | wc -l)
  [ "$n" -gt 0 ] && echo "$b: $n 個檔案只在本地"
done
```

**結果**：6 個分支有內容不在任何 remote ref —— `x-agent/local/...`（42 篇 x-note，PR #18 事件）、
`wip/ubuntu-x`（3 篇 arXiv）、`vault-sync-2026-10-13`（1202 檔）、
`tmp/finance-push-20261214`（2 檔）、3 個 `backup/pre-sync-*`（各 6-30 檔）。

**處置**：
- `wip/ubuntu-x` → **fast-forward push**（先驗 `merge-base --is-ancestor origin/<b> <b>`）
- 其餘 5 個 → push 到 `backup/<name>-preserved`（**保留分支、不要合進 main**）
- 收盤複驗：`branches with content NOT in any remote ref: 0`

**內容層驗證**：slug / URL / body-hash 三重比對 → 多數「唯一」其實是**上游搬檔造成的路徑落差**
（同內容、不同檔名），不是真實資料遺失。真正獨有的只有 1 份
`07-Daily/Manufacturing/2026-09-03_finance-cron-summary.md`（已隨分支保存在遠端）。
→ **教訓**：分支差異數量 ≠ 資料遺失數量。判定前必須做內容層比對，否則會誤報大量「遺失」。

**push 紀律**：每次 push 前必驗 fast-forward，**絕不 force push**；backup 分支用
`git push origin <local>:<remote-new-name>` 推到**新** ref，不覆寫既有遠端分支。
