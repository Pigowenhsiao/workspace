# 2026-11-19 16:00 UTC run（第二十六 run）— Pattern LLLL：跨主機共用 repo + 主機特定絕對路徑造成的 divergence ping-pong

本次範圍：五 Phase 例行同步 + 一項跨主機結構性腐敗修復。

## Phase 結果

| Phase | 結果 |
|---|---|
| 1 Vault git | 0/0 同步 origin、working tree 全乾淨；`core.whitespace=cr-at-eol` 持續有效；fsck 5 dangling commit + 7 tree（與 11-18 完全相同 → 無新產生、無資料遺失、未刪）；索引補建 scanned 18,012 / changed 159 / created 147 / deleted 0；wikilink 18,197 檔 / 98,645 links / 20,349 斷鏈目標（+3 屬 legacy 債）；supersede 候選 396 筆持平；13 個 active writer → 本 run 不 stage / 不 commit / 不 push |
| 2 Memory | P0/P1/P2 三檔 `cmp` byte-identical；`memory/index.md` 19 條條目 missing = 0 |
| 3 Skills | **Agent repo divergence 0 behind / 3 ahead 已解決**；union merge 保住兩主機所有 Pattern；量測命令全改主機無關 → 實測 `UNRESOLVABLE = []`；skill-index-check 760/760/8 sections/API key 32+193+535 ALL CLEAN；獨立重算 760 一致；sync-check 三副本 CLEAN；mojibake-repair dry-run → repair candidates = 0；26 組同名 skill 仍待裁決 |
| 4 Cron output | 移除 18 檔 / 226.6 KB（含 root 層 4 檔 / 24.2 KB）；複掃 `--dry-run` → 0 檔剩餘 |
| 5 Backup | 維持 14 份輪替（`~/.hermes/workspace-backups` 合計 28G）；本 run 未新增（上一份為 `20261118_162251`） |

## 本輪修復：Pattern LLLL — 跨主機共用同一 Git repo + SKILL.md 內寫死絕對路徑

### 症狀

`~/Documents/Agent` 開頭為 `ahead 1 / behind 4`。`git fetch` 後比對 remote 的 4 個 commit：

```
873203bf89 chore(neat-freak): 2026-11-19 18:00 run — fix dead venv path in SKILL.md measurement cmd
                                  (uv tool install at ~/.local/share/uv/tools/hermes-agent, not .venv;
                                   Pattern HHH family); add 11-19b session ref; three SKILL.md copies re-synced
4ef6869679 x-agent: artifacts 2026-11-18 (fetch/full/score/verify/QA + state)
633f1de1e6 docs(neat-freak): 11-19 session ref final state — link-only strategy ...
3109ef2634 chore(neat-freak): 2026-11-19 run — Pattern HHHH-1119 ...
```

remote commit 訊息裡的 `~/.local/share/uv/tools/hermes-agent` 與 11-19b reference 提到的 `/home/x` → 判定為
**另一台主機**跑同一個 neat-freak cron、推同一個 repo。

### 根因

`SKILL.md` 是跨主機共用的**同一個檔案**，但內容含**主機特定絕對路徑**：

| 位置 | 本機 `/home/pigo` | 另一主機 `/home/x` |
|---|---|---|
| Hermes 安裝 | `~/.hermes/hermes-agent/.venv/` | `~/.local/share/uv/tools/hermes-agent/`（uv tool） |
| SKILL.md 記載的量測命令 | `cd ~/.hermes/hermes-agent && ./.venv/bin/python` | `/home/x/.local/share/uv/tools/hermes-agent/bin/python` |

兩邊跑同一個 skill、推同一個 repo、**各自修改同一批量測命令** → 每輪 cron 各改一次 →
每次 fetch 都看到對方 commit → **branch 持續 divergence**。

**關鍵認知**：這類衝突不是「誰對誰錯」，而是「**兩邊各自在對方主機上都是對的，但互斥**」——
merge 任一方都會破壞另一方主機的量測命令。屬 Pattern U（ahead-only 慣性停滯）的極端形態。

附帶觀察：本機 ahead 的 `41f89fd83b` 與 remote 的 `4ef6869679` **patch-id 完全相同**
（`60aa36dacaa529fa63eba07f7e4115710225ad16`）→ 同一個 x-agent commit 被推了兩次（重複 commit，非內容衝突）。

### 修法

1. **備份（零刪除）**：`~/.hermes/cache/scratch/neat-freak-20261119-backup/`
   - 5 份 SKILL.md 原文（canonical / Agent `skills/` / Agent repo-root / OpenClaw `skills/` / OpenClaw repo-root）
   - `local-worktree.patch`（HEAD vs worktree）、`local-vs-origin.patch`（worktree vs origin/main）
   - `local-untracked-neatfreak.tar.gz`（11-17 / 11-18 / 11-18b 三個 session ref + `mojibake-repair.py`）
2. **非破壞性試算**：`git merge-tree --write-tree HEAD origin/main` → exit 0、**無衝突**（tree `32cc183d4`）。
   → 先試算再實機 merge，不要直接 `git merge` 撞牆。
3. **內容層用 3-way content union，不靠 git 的 whole-file 選擇**：

   ```bash
   git merge-file --ours -p ours.md base.md theirs.md
   ```

   實測：ours 2,954 行 / theirs 2,776 行 / base 2,753 行 → 產 **2,972 行、0 conflict marker**，
   **兩側獨有段落都在**（KKKK + JJJJ 來自 ours；HHHH-1119 來自 theirs）。
4. **⚠️ `git merge-file` 會吃掉檔尾區塊**：theirs 尾端的
   「附：2026-11-19 run 新增參考」在 merge-file 結果裡**整段消失**（只有 diff 才看得出來）。
   → **merge 後必須逐段比對兩側獨有內容**：本輪用 `Pattern *` 標記集合 diff + `## 附：` 清單交叉比對，
   缺的段落手動補回（→ 2,979 行）。**不可只看「無 conflict marker」就當作內容完整。**
5. **路徑正規化（主機無關）**：

   ```bash
   HERMES_PY=$(ls -d ~/.hermes/hermes-agent/.venv/bin/python 2>/dev/null || ls -d ~/.local/share/uv/tools/hermes-agent/bin/python 2>/dev/null)
   "$HERMES_PY" -c "
   import sys,json,os; sys.path.insert(0, os.path.expanduser('~/.hermes/hermes-agent'))
   from tools.skills_tool import skill_view
   d=json.load(open(os.path.expanduser('~/.hermes/cron/jobs.json')))
   ...
   "
   ```

   - `sys.path.insert` 不可寫字面 `~`（Python 不展開）→ 必須 `os.path.expanduser()`
   - 兩種安裝形態都要能跑 → `ls -d A 2>/dev/null || ls -d B` 探測
   - Pattern V 規則 4 同時列出兩種 venv 路徑
   - 歷史敘述段落的 `/home/<user>/` 正規化為 `~`（含 backup log、curator ledger JSON 範例）
6. **merge 衝突解決**：實機 merge 在兩份 SKILL.md 報衝突（兩側改同一批 path 行）→
   以正規化後的聯集版解決 → `git add` → merge commit `0aa40f1bf7`。
7. **同步 11-19 / 11-19b session reference** 到 canonical + Agent + OpenClaw 三棵樹
   （遠端有、本機缺；內容與 origin/main byte-identical）。

### 驗證

- 五份 SKILL.md md5 全等 `bcd5b39618415f3b8efff3e2b1ff6113`
- `verify-skill-frontmatter.sh neat-freak` → `[OK] frontmatter verified: name=neat-freak`
- `skill_view('neat-freak')` → `success: true`
- **改後量測命令逐字實測 → `UNRESOLVABLE = []`**（12 個 cron-declared skill 全通）
- `skill-index-check.py` → `OVERALL: ✓ ALL CLEAN`（760/760、8 sections、API key 32+193+535、Skill_Category 582）
- **獨立重算** Skill_Index.md → section rows 196+110+72+64+37+92+36+153 = **760**（與 script 一致，Pattern W）
- `sync-check.py` → `RESULT: CLEAN`
- `mojibake-repair.py` dry-run → **repair candidates = 0**（Pattern KKKK 守門有效）
- `git rev-list --left-right --count origin/main...HEAD` → **0 / 3**（divergence 已解）

### 教訓

**共用 Git repo 的跨主機 cron，其共用文件不得含主機特定絕對路徑。**
兩邊都「正確」的互斥改動要用 **3-way content union** 處理，並在 merge 後**逐段比對兩側獨有內容**。

## 殘留觀察（未攔截、未處理）

1. **26 組 divergent 同名 skill** — byte-exact superset 測試 0 組可自動壓縮，仍需 Pigo 指定權威版。
2. **curator category 寫入路徑**（Pattern VVV）根因 guard 仍未實作；ledger 顯示 11-17 後無新 category-qualified 寫入。
3. **跨端 vault filing ping-pong**（Pattern HHHH-1119）待 Pigo 裁決唯一 filing authority。
4. **Vault dangling bundle / 21 refs / 5 dangling commits** 仍待裁決（本輪再次驗證無資料遺失）。
5. **20,349 斷鏈 + 396 superseded 候選** — legacy 債，不批次改寫。
6. **本 run 未 commit push** — 依 job 規則；Agent repo 的 union + merge commit 已在本地（0 behind / 3 ahead）。

## 驗證摘要

- sync-check exit 0（三副本 CLEAN）
- skill-index-check ALL CLEAN（760/760/8 sections）
- 獨立重算 760 = script 760
- loader 量測（venv python）：UNRESOLVABLE = []
- mojibake-repair dry-run：repair candidates = 0
- Agent repo divergence：0 behind / 3 ahead
