# 2026-12-12 06:50 CST run（/home/x，第四十三 run）Session Reference

## 結果摘要

| Phase | 狀態 | 關鍵量測 |
|---|---|---|
| 1 Vault Git Health | ✅ | 0/0 對齊、工作樹乾淨、fsck 全無輸出（本輪早段完成；dangling bundle-then-prune 見前段記錄） |
| 2 Memory Sync | ✅ | P0/P2 byte-identical；P1 目標性刷新（Pattern MMMM 守門：repo 副本為跨主機超集，不覆寫）→ 由併發 run commit `a45bbcbf` |
| 3 Skills Consistency | ✅ | Skill_Index 766 七項 ALL CLEAN；sync-check CLEAN（五副本 md5 全等）；RRR 0/766；collision 91 群/81 AMBIG（持平）；mojibake 12,860 檔 0 hits；cron-declared `UNRESOLVABLE=[]` |
| 4 Cron Output | ✅ | 每目錄最大 50 檔（< 500 門檻），總計 295 檔，無需清理 |
| 5 Hermes Backup | ✅ | `hermes_2026-12-12_030012.tar.gz`（489 MB / 25,227 entries）；`.env`×4 + memory 三軌 + plugins 覆蓋斷言通過 |

## 本輪發現

### 1. 併發 pull 使 session 內分析過期（Pattern LL 變體：mid-session invalidation）

本輪早段的 Phase 3 分析建立在 **763 rows / 841 行**的舊 HEAD 狀態上（bb-browser 錯位列挂在
Root-level 段尾、Root-level header 156 vs actual 157、Summary/Category Map 多處 drift），並已准备好
完整修復方案（搬 row + 修 5 處口徑）。執行修復時 `rep1()` assert 失敗——**檔案已在 session 進行中
被併發 run 改寫**：另一個 cron invocation 在 07:10 前後 pull 了 12 個 commits（含 `076d15f1`
full rescan → **766 rows**，bb-browser 已由 rescan 正確放入 engineering 段 line 551、
Root-level header 160、七項全綠），並 commit + push（repo 0/0）。

**教訓**：
1. 同一 repo 有多個 cron invocation 時，**任何「分析→修復」之間都要重測**——修復腳本的第一個
   assert 就是staleness 偵測器（本輪靠 `assert text.count(old)==1` 即時抓到，沒有寫入半套修復）。
2. 重測指令：`git rev-list --left-right --count origin/main...HEAD` + `stat -c '%y' <file>` +
   重跑 checker。不要相信 session 開頭的量測。
3. 被過期-analysis 的修復方案不必留檔——rescan 做得更徹底（766 vs 764、submodule  also 收進分類）。

### 2. 未初始化 submodule → checker 假 dangling（dangling ≠ 刪除）

`skill-index-check.py` [3] 報 `skills/follow-builders/SKILL.md` 1 dangling。實測：
`skills/follow-builders/` **目錄存在但是空的**——它是 git submodule（`461ff3cc` 12-08 註冊，
index row 由 12-08 run 的 Pattern DDDDD「index missed submodule skill」刻意加入）。本機从未
`git submodule update --init` → 目錄空 → SKILL.md 不在磁碟 → 假 dangling。

**修復**：`git submodule update --init skills/follow-builders` → SKILL.md 出現 → 7/7 ALL CLEAN。

**教訓**：報 dangling 時先查 `.gitmodules` / `git submodule status`；空目錄 ≠ skill 被刪。
（`darwin-skill`、`awesome-design-md` 同為 submodule，本輪已初始化狀態正常。）

### 3. Superset 測試的「修改行」盲區（Pattern TTT 補遺）

canonical↔workspace 4 個 content-differ 檔中 3 個通過 raw-line superset 測試（canonical 每個
非空行都在 workspace → workspace 嚴格超集 → 單向同步安全）：
- `SKILL.md`（ws_only=324 行）
- `references/dangling-objects.md`（ws_only=27 行）
- `scripts/sync-check.py`（ws_only=99 行，含 Pattern FFFFF 五副本檢查）

但 `scripts/git-dangling-cleanup.sh` **雙向都 False**（canon_only=2, ws_only=4）——raw-line
superset 測試判為「真分歧」。逐 hunk diff 後實情：workspace 版 = canonical 版 + `LC_ALL=C`
locale 修復（Pattern BBBBB，`3eb142e2`：zh_TW locale 下 git fsck 輸出「懸空」使
`grep -q "dangling"` 假綠燈），只有 2 個 hunks 是**行修改**（非新增）→ 語意上仍是 superset。

**教訓**：raw-line superset 測試看不見「行被修改」——canon_only 很小（≤2 行）且 diff 只顯示
修饰性 hunks 時，應逐 hunk 審查再裁決，不要直接標「真分歧留人工」。

### 4. OpenClaw 第 5 副本在本機建立（Pattern FFFFF 本機化）

新版 `sync-check.py`（workspace 領先版，含 Pattern FFFFF/HHHHH 檢查）要求
`~/.openclaw/workspace/skills/neat-freak/SKILL.md` 與 `~/.openclaw/workspace/neat-freak/SKILL.md`
（repo-root mirror）。本機 `~/.openclaw/workspace/` 存在但**從未建過 neat-freak 副本** →
2 MISSING。從 canonical 補建後五副本 md5 全等 → sync-check CLEAN。

**教訓**：checker 覆蓋範圍擴張（新检查项）會使「本機歷來通過」的狀態轉紅——先確認是本機缺產物
还是 checker 過嚴，本輪屬前者（其他主机的 openclaw 樹有副本）。

### 5. RRR 語意補測：1 → 0

`web-access` 的 purpose cell（「在开始联网操作前，先检查 CDP 模式可用性：」）與 frontmatter
description（「所有联网操作必须通过此 skill 处理…」）不同步 → 以 frontmatter 為準重寫 →
RRR 0/766。其餘 765 rows 語意一致。

### 6. 併發 twin 的「Connection error」交付截斷（Pattern TTTT 姊妹型）

Job `539040a91ad2`（Vault 整潔同步，`0 6,18`）06:00 invocation 的 **agent turn 完成了全部工作**
（含 commit `a45bbcbf`、pull 12 commits、push），但 `_final_response_from_result` 拋
`RuntimeError: Connection error.` → registry 記 `error`、交付物（報告）沒產出。
本輪（06:50 invocation）接手完成交付。**量測層與交付層再次脫節**：工作做了、報告沒出。

### 7. 其他持平量測

- collision：685 unique names / 91 同名稱群 / 10 identical / **81 AMBIG**（與 12-01～12-05 各輪持平）
- curator ledger 末筆：`2026-12-11T22:21Z` category-qualified patch（`media/one-click-music-mv`）→ 未造新同名群
- cron-declared skills（本機 jobs.json 7 jobs）：僅宣告 `neat-freak` → `UNRESOLVABLE=[]`
- cron output：7 個目錄、總 295 檔、最大 50 檔/目錄（retention 已在各 job 內生效）
- canonical 備份：覆寫前 4 檔存於 `~/.hermes/cache/scratch/nf-canonical-backup-20261212-0715/`

## 同步明細（workspace → canonical，17 檔）

**Content differs（4，先備份後覆寫）**：`SKILL.md`、`references/dangling-objects.md`、
`scripts/git-dangling-cleanup.sh`（LC_ALL=C 修復版）、`scripts/sync-check.py`（五副本版）

**EXTRA in workspace（13，補入 canonical）**：
`references/skill-index-2026-12-{04c,05d,05e,06,07,07b,08,08b,09b,10}-session.md`（10 檔）+
`scripts/{crlf_safe,guards,vault-link-fix}.py`（3 檔；SKILL.md 正文有引用，属 Pattern DDDD 反向形態）

**OpenClaw 補建（2）**：`~/.openclaw/workspace/skills/neat-freak/SKILL.md`、
`~/.openclaw/workspace/neat-freak/SKILL.md`

五副本（canonical / Agent workspace / Agent repo-root / OpenClaw ×2）SKILL.md md5 全等。
