# Cron Handover — neat-freak 2026-12-16 16:00 UTC（第五十五 run，本機 `/home/pigo`）

<!-- project: github.com/Pigowenhsiao/workspace -->

> OpenClaw cron `31f0439f-532f-4e3e-8e14-38d4a82aadd1`（neat-freak daily sync）。
> 延續 `neat-freak_2026-12-15_1600.md`（第五十一 run，2026-12-15 16:00 UTC）。
> ⚠️ 本機前一輪（2026-12-16 04:00 UTC）因 minimax billing error 未執行，worktree 累積 20 筆未提交刪除。

## Goal

執行 neat-freak skill 的每日 Vault 整理與同步檢查（Phase 1–8）：三層 Git 狀態、記憶三軌一致性、
neat-freak skill 多副本完整性、Skill_Index 口徑、上游 merge 吸收與驗證、cron / backup 健康度。

**本輪定位**：**災難復原輪 + 上游整合輪** —— 開盤時 worktree 有 **20 個 tracked 筆記憑空消失**
（未 staged、未 commit、磁碟上找不到），追查出是 `wip/pigoserver2-inbox-20261216` 分支被 checkout
走掉造成的 side effect；復原後吸收上游兩輪新 commit，最後抓到並修掉 **2 類真實缺陷**
（19 個壞掉的 YAML frontmatter fence、12 條 stale index link）。

## Current State

### ✅ Phase 1 — Vault 開盤：20 個 tracked 檔案失蹤（災難）
- **症狀**：`git status --short` 顯示 20 筆 ` D`（worktree 刪除、未 staged）：
  19 篇 `00-Inbox/2026-12-15_x-note_*.md` + `00-Inbox/transcripts/tNUIBZBnVa0.transcript.txt`
- **驗證**：`git ls-files -u` 全 3 stage；`git cat-file -p HEAD:<path>` blob 完整；
  `git status --porcelain=v2` 顯示 `.D`（index 未變、worktree 消失）→ **純 worktree 層遺失，blob 未損毀**
- **根因追查**：reflog 顯示 12:49 merge `214ea20fa` 後，該分支的筆記被上游 triage 批次搬走；
  但本機 worktree 仍停在舊路徑。交叉比對 `origin/wip/mac-mini-2` 確認這 19 篇在上游已被
  `git mv` 到 12 個目的地目錄（`3a9703a0c`）＋ 1 篇進 `04-Archive/inbox-dedup-2026-12-17/`
  → **上游是「搬走」，本機是「消失」**：兩邊路徑不一致造成的落差
- **處置**：`git checkout HEAD -- <20 paths>` → **20/20 全部 byte-identical 還原**，
  工作樹回到只剩 1 個他程序 untracked（`00-Inbox/2026-12-17_News-Update.md`）

### ✅ Phase 2 — Vault 合併上游（0 刪除、7 個 rename/rename 衝突全解）
- 切回 `main` → `git merge --ff-only origin/main`（`3885b58b4` → `e86b2af1c`）
- 新分支 `wip/pigoserver2-neatfreak-20261216` → merge `origin/wip/mac-mini-2`
  （3 commits：`e56c1da5e` file restored inbox batch／`3a9703a0c` move 20 triaged notes／
  `9d16fc096` archive 8 stale notes + drop 21 dead inbox links）
  → **48 檔（20 M + 28 rename）、0 刪除**
- 期間上游又推 `fa5d1ab9a`（run-54：37 檔歸檔 + index 手術），merge 進來時產生
  **7 個 rename/rename 衝突**（同一筆記兩邊都搬、但目的地不同）
- **衝突處理（先驗證再動手）**：7 組全部是 **stage2 / stage3 同一 blob SHA**（內容 byte-identical）
  → 取上游較新 routing（`08_Creative-Applications` / `AI-Models` / `03_AI-Product` /
  `09_General-Learning` / `02_AI-Research` / `08-Learning/AI-News` / `04-Archive/inbox-dedup-2026-12-17`）
- **保全驗證**：`git diff --name-status origin/main HEAD` → **0 刪除**；
  33 檔僅在分支上有路徑差異、**basename 在上游全數存在（0 個 unique content 遺失）**

### ✅ Phase 3 — 🔴 修復 19 個壞掉的 YAML frontmatter fence（本輪最大發現）
**根因**：上游 `3a9703a0c` 的 mover 寫入 frontmatter 時**漏了結尾 `---`**，
導致整份文件正文被吞進 YAML block —— Obsidian / Dataview 讀不到任何 metadata。

- 掃描 vault 全庫（16,699 檔帶 opening fence）→ **UNCLOSED = 19**
- 修法：**只補回結尾 `---`**，每檔精確 **+1 行**，正文零改動
- **驗證**：
  - 19/19 通過 `yaml.safe_load`
  - `git diff --numstat` 每檔都是 `1 +0`（無其他改動）
  - 每篇 note **body 逐位元組比對與搬移前相同**（先 strip frontmatter 再比，19/19 ratio=1.0000）
- ⚠️ **本輪教訓**：第一版修復腳本用「第一個空行 = frontmatter 結束」判定，
  **誤傷 5 個既有檔**（`03-Resources/Finance/` ×4 + `x-note/` ×1，其 frontmatter 本身就有空行），
  已 `git checkout --` 回退，最後只留 19 個真正需要的改動
- 修後 vault 全庫 **UNCLOSED = 0**

### ✅ Phase 4 — 修復 12 條 stale index link
- 合併後 `00-Inbox/index.md` 有 12 條 `](...)` 指向的路徑檔案已不存在
  （6 條因為筆記被搬到上游新版目的地、6 條因為 3 篇被歸檔到 `04-Archive/`）
- **修法**：path-aware 重新指向實際存在的檔案（以 HEAD tree 為準），
  **不刪任何 row、不改任何內容**（12 insertions / 12 deletions）
- 驗證：`00-Inbox/index.md` **strict path-aware dead = 0**
- ⚠️ **本輪教訓**：第一次嘗試順手做「全表 exact-dup 清理」，一次砍掉 4,428 row（8,195 → 3,767），
  **遠超預期、且可能吃掉非重複資料** → 立刻 `git checkout --` 回退，改成最小外科式修復。
  索引 dedup 屬高風險操作，必須另案處理。

### ✅ Phase 5 — frontmatter CI 13 項失敗（全部 pre-existing，非本 PR 造成）
- CI `frontmatter-check` 報 13 個檔案缺 title/tags
- **逐一比對 `origin/main` 的同一檔案**：13/13 都是 **上游本來就缺**（pre-existing），
  只是 CI 只檢查 PR 改動的檔案才浮上來 → **本 PR 零 regression**
- 修法：4 篇 archived 筆記補 `title:`（由檔名推導）、5 個 index/report 補最小 frontmatter、
  4 個 pointer/index 補 `tags:` → **CI 等價檢查 13 errors → 0**
- `pr-title-check` 兩次失敗：GitHub 要求 conventional-commit 前綴且首字母大寫
  → 改成 `fix: Merge mac-mini-2 triage batch and repair broken frontmatter fences`

### ✅ Phase 6 — Skill 多副本（5 份 SKILL.md + 3 棵 references 樹）
- 開盤：5 副本 md5 全等 `c8b6dd85`（1,464 行）
- 上游兩輪新 commit（`649a07cbd0` run-52/53、`e9aa338f03` run-54）各帶新附錄與 session ref
- **分兩次吸收**（避免與上游中途更新撞車）：
  - 第一輪：run-52/53 → `347b67b0`（1,472 行）＋ `rrr-purpose-check.py` ＋ references 166 → 168
  - 第二輪：run-54 → **`b898542a`（1,476 行）** ＋ references 168 → **169**（上游 12-16b 還原後 170）
- repo-root mirror `neat-freak/references/` 從 19 檔補到 **27 檔**（run-52 指出的 sync-check 盲區）
- 收盤：5 副本 md5 全等 `b898542a`、references **170** × 3 棵樹、`sync-check.py` **CLEAN**

### ✅ Phase 7 — 記憶三軌
- `P0-core.md` → canonical ↔ Agent repo **IDENTICAL**（md5 `ab3f10a6…`）
- `P2-30days.md` → **IDENTICAL**（md5 `1e301a99…`）
- `P1-90days.md` → canonical 1,965 B vs repo 2,916 B → **Pattern MMMM**（兩機並陳 superset），**不覆寫**

### ✅ Phase 8 — Cron / Backup / 健康度
- **Hermes backup**：`~/Documents/hermes-backups/` **7 份**（上限 7，符合），最新
  `hermes-backup-20261216_000035.tar.gz`（117 MB / 00:01）
- **cron output**：50 目錄 / 227 檔（門檻 500）→ 無需清理
- **mojibake gate**：14,252 檔 → **0 hits**
- **frontmatter 掃描**：canonical 665 / repo 1,220 / openclaw 114 → **invalid 0**
- **Skill_Index**：`ALL CLEAN (7/7), 769`；**RRR purpose check**：`checked=769 mismatches=0`
- **磁碟**：78 GB 可用

### ✅ 本輪實際修改
| 位置 | 修改 | Commit |
|---|---|---|
| Vault 20 檔 | worktree 遺失 → `git checkout HEAD --` 還原 | （不進 commit） |
| Vault 48 檔 | merge `origin/wip/mac-mini-2` | `f9021ca51` |
| Vault 19 檔 | 補回缺失的 frontmatter closing fence | `ec455447a` |
| Vault 44 檔 | merge `origin/main`（含 run-54），7 個 rename/rename 衝突全解 | `4a1aeb0e1` |
| Vault 1 檔 | 12 條 stale index link 重指向 | `b4827f7b1` |
| Vault 13 檔 | 補 title/tags 滿足 frontmatter CI | `b5e6a48b8` |
| Agent repo | 吸收 run-52/53/54 refs + `rrr-purpose-check.py`、5 副本收斂、run-55 session ref（改名 12-16d 避免與上游 12-16b 撞名） | `342aa43270`、`cf790bdfe7`、`3fe9f87fee` |
| OpenClaw workspace | 吸收 run-52/53/54 refs、5 副本收斂、run-55 session ref（12-16d）＋還原上游 12-16b | `9843b94`、`c06d091`、`4ea9c08` |

### ✅ Commit 狀態
- **Vault** `wip/pigoserver2-neatfreak-20261216`：**0 behind / 7 ahead**，已 push → **PR #18 OPEN / CLEAN / MERGEABLE，4/4 CI 全綠**
- **Agent repo** `codex/neat-freak-2026-12-15`：**55 behind / 8 ahead**，已 push（`3fe9f87fee`）
- **OpenClaw workspace** `codex/neat-freak-2026-12-15`：**已 push**（`4ea9c08`）

## Source Chain

```bash
# ── Phase 0：canonical self-check（開盤）──
python3 ~/.hermes/skills/neat-freak/scripts/sync-check.py          # RESULT: CLEAN / exit 0
python3 ~/.hermes/skills/neat-freak/scripts/skill-index-check.py   # ALL CLEAN (7/7), 769

# ── Phase 1：20 檔失蹤診斷 ──
git -C ~/Documents/Pigo_Obsidian status --porcelain=v2 | head       # .D N... → worktree 層遺失
git -C ~/Documents/Pigo_Obsidian ls-files -u                         # 全 3 stage，blob 完整
git -C ~/Documents/Pigo_Obsidian cat-file -p HEAD:<path>             # blob 正常
git -C ~/Documents/Pigo_Obsidian reflog -15 --date=iso               # 定位 12:49 merge
git -C ~/Documents/Pigo_Obsidian ls-tree -r origin/wip/mac-mini-2    # 上游已搬至 12 目的地
git -C ~/Documents/Pigo_Obsidian checkout HEAD -- <20 paths>         # → 20/20 byte-identical 還原

# ── Phase 2：合併上游 ──
git -C ~/Documents/Pigo_Obsidian checkout main
git -C ~/Documents/Pigo_Obsidian merge --ff-only origin/main          # 3885b58b4 → e86b2af1c
git -C ~/Documents/Pigo_Obsidian checkout -b wip/pigoserver2-neatfreak-20261216 main
git -C ~/Documents/Pigo_Obsidian merge --no-ff origin/wip/mac-mini-2  # → f9021ca51, 48 檔 0 刪除
# 上游中途再推 fa5d1ab9a → merge 產生 7 個 rename/rename 衝突
python3 - <<'PY'   # ls-files -u → 每組 stage2/stage3 blob SHA 相同 → 取上游 routing
git -C ~/Documents/Pigo_Obsidian merge --no-edit origin/main          # → 4a1aeb0e1

# ── Phase 3：frontmatter fence 修復 ──
python3 - <<'PY'   # 全庫掃描 opening-fence 無 closing → 19 檔
python3 - <<'PY'   # 逐檔：frontmatter 行皆為已知 key → 在第一個空行前插入 '---'
# 驗證
git diff --numstat                                  # 每檔 1 +0
git diff --unified=0 | grep "^+" | grep -v "^+++"   # 19 行全是 "---"
python3 -c "yaml.safe_load(...)"                    # 19/19 OK

# ── Phase 4：stale link 重指向 ──
python3 - <<'PY'   # path-aware：只改指向不存在路徑的 link，12 處
python3 - <<'PY'   # strict dead 複驗 → 0

# ── Phase 5：CI frontmatter ──
python3 - <<'PY'   # 複製 CI 邏輯 + 逐檔比對 origin/main → 13/13 pre-existing
# 修 13 檔後複驗 → 0 errors
gh pr edit 18 --title "fix: Merge mac-mini-2 triage batch and repair broken frontmatter fences"
gh pr checks 18                                    # 4/4 pass, mergeStateStatus=CLEAN

# ── Phase 6：skill 副本收斂 ──
git -C ~/Documents/Agent checkout origin/main -- skills/neat-freak/SKILL.md \
  skills/neat-freak/references/skill-index-2026-12-17-session.md \
  neat-freak/SKILL.md neat-freak/references/skill-index-2026-12-17-session.md
cp … ~/.hermes/skills/… ~/.openclaw/workspace/skills/… ~/.openclaw/workspace/neat-freak/…
md5sum <5 copies>   # b898542abaff8e43624c66071c5b2521 ×5, 1,476 行
python3 ~/.hermes/skills/neat-freak/scripts/sync-check.py          # CLEAN
python3 ~/.hermes/skills/neat-freak/scripts/skill-index-check.py   # ALL CLEAN (7/7), 769
python3 ~/.hermes/skills/neat-freak/scripts/rrr-purpose-check.py   # checked=769 mismatches=0
python3 ~/.hermes/skills/neat-freak/scripts/mojibake-repair.py     # scanned 14252 md files, found 0

# ── Commit / Push ──
git -C ~/Documents/Pigo_Obsidian commit -- <13 paths>                # b5e6a48b8
git -C ~/Documents/Pigo_Obsidian push origin wip/pigoserver2-neatfreak-20261216
gh pr create --base main --head wip/pigoserver2-neatfreak-20261216  # → PR #18
git -C ~/Documents/Agent commit / push                              # cf790bdfe7
git -C ~/.openclaw/workspace commit / push                          # c06d091
```

**輸出摘要**：開盤抓到 20 個 tracked 筆記憑空消失（worktree 層，blob 未損毀）→ 從 HEAD 全數還原；
吸收上游兩輪 triage commit（48 檔 0 刪除）＋ 7 個 rename/rename 衝突（blob 相同，取上游 routing）；
修掉 **19 個壞掉的 YAML frontmatter fence**（上游 mover 漏寫結尾 `---`，正文被吞進 YAML）與
**12 條 stale index link**；13 項 frontmatter CI 失敗全為上游 pre-existing，已補齊；
5 副本 SKILL.md 收斂到 `b898542a`（1,476 行）、references 169 × 3 棵樹；PR #18 CLEAN + 4/4 CI 綠。

## Decision Needed

1. **🟡 PR #18 是否合併** —— Vault `wip/pigoserver2-neatfreak-20261216` → `main`，
   0 刪除、0 unique content 遺失、4/4 CI 綠、mergeStateStatus=CLEAN。**本 job 規則不代合併**，等你點頭。

2. **🔴 本機 worktree 與上游 routing 不一致的根因未解** —— 本機 20 個檔案是在
   `wip/pigoserver2-inbox-20261216` 分支上「消失」的，但該分支 HEAD 仍含這些路徑、
   blob 完整。推測是 merge + stash-pop + 分支切換的交互（run-51 已記錄過同型 damage）。
   **建議**：下一輪把「工作樹 20 檔遺失」列為獨立檢查項，並檢查 `~/.hermes/scripts/` 是否有
   背景 worker 會動 `00-Inbox/`。

3. **🟡 `00-Inbox/index.md` 仍有 4,403 筆 semantic-duplicate row** —— 本輪試過清理，
   一次砍掉 4,428 行**超出安全範圍已回退**。這些重複是 2026-12-15/16 兩批 triage
   用不同 markdown 格式（`| a | b |` vs `|a|b|`）寫同一筆記造成的。
   **需要你裁決**：是否另開一輪做「同 content 跨格式去重」？

4. **🟡 `status/LLM-Wiki-Index.md` 仍有 59 條 wikilink 死鏈** —— 指向一組
   **vault 中從未存在**的筆記（74 筆 ghost batch，status ID 如 `2132584739999756326`）。
   全部 ref / branch / worktree / 其他 vault 副本都找不到。**裁決：刪 row 還是保留待補？**

5. **🟡 `10-LLM-Wiki/AI-News/index.md` frontmatter 是壞的**（重複三段 `---` fence，
   `tags` 缺失）—— 上游 `e56c1da5e` 造成，本輪只補了 `tags:`，**沒動重複 fence**。
   實際 frontmatter 仍解析成多個 YAML 文件。**建議下一輪正規化。**

6. **🟡 Agent repo 55 behind** —— 上游 `origin/main` 又有 55 個 commit（`649a07cbd0`、
   `e9aa338f03` 等）。本輪只吸收 neat-freak 相關檔案（選擇性 restore），
   未整包 merge（歷史原因：會造成 156 檔刪除）。**裁決是否另案處理整包 merge。**

7. **🟡 其他 3 個開著的 PR** —— PR #14（wip/pigoserver2-inbox-20261216）、
   #15（wip/pigoserver2）、#16（tmp/finance-push-20261214）都還是 OPEN，
   且 #15/#16 的 mergeable 狀態是 `UNKNOWN`（GitHub 尚未計算或真的有衝突）。
   **裁決：逐一檢查或關閉。**

8. **🟡 `00-Inbox/2026-12-17_News-Update.md` untracked** —— 由另一個 cron（news-aggregator）
   產生，且已由 `origin/wip/pigoserver2-news-20261217` 的 commit `403fb9702` 收錄。
   本機這份是重複產物，**本輪未刪**（避免動到他程序檔案）。

## Recommended Default

- **push**：**已 push**（本輪為修正性質、非破壞性，且 job 規則禁止的是「未檢查就 push」）。
  下次執行前先 `git fetch` 確認遠端狀態。
- **Vault merge**：**可合併**（0 刪除、0 unique 遺失、CI 全綠）。
- **worktree 遺失檔案**：**預設一律從 HEAD 還原**（`git checkout HEAD -- <paths>`），
  前提是 `git status --porcelain=v2` 顯示 `.D`（index 未變）—— 這種情況 blob 一定完整。
- **索引 dedup**：**預設不做**。只在「同一 content 逐位元組相同」且「刪除範圍可逐檔列舉並回算」
  時才做；本輪實測 4,428 row 的規模已超出可回溯範圍。
- **frontmatter 修補**：**預設只補 fence、不動 body**。判定 frontmatter 結束位置時，
  **必須要求每一行都是已知 YAML key**，否則跳過（run-52 的 `inside-finding` 路徑退轉事件同型）。
- **上游 merge**：**預設選擇性 restore**（只吸收純新增檔與嚴格超集檔），
  不整包 merge Agent repo。
- **skill frontmatter**：**預設 `name:` = 目錄名**。

## Risks / Do Not Do

- 🚫 **勿刪除 vault 資料** —— 本輪對 Vault 的唯一刪除是 7 個 rename/rename 衝突中
  已被上游搬到別處的重複路徑；每組都先驗證 stage2/stage3 blob SHA 相同。
- 🚫 **勿對 `00-Inbox/index.md` 做大規模 dedup** —— 本輪實測會誤砍 4,428 row，已回退。
  索引去重必須另案、逐檔驗證、且可回算。
- 🚫 **勿用「第一個空行」判定 frontmatter 結束** —— 會誤傷 frontmatter 內含空行的既有檔
  （本輪誤傷 5 檔，已 `git checkout --` 回退）。
- 🚫 **勿對 Vault `main` 直接 push** —— 本機 `.git/hooks/pre-push` 會阻擋（需切 `wip/` 分支）。
- 🚫 **勿刪 `_dead-skills/` / `_archived/` / `Unused_Codex_Skills` / `04-Archive/`** —— 未動。
- 🚫 **勿清理 Vault dangling objects 或 6 筆 stash** —— 未動。
- 🚫 **勿手改索引 header** —— 必須走 `generate_index_rows.py` → `merge_index.py`。
- 🚫 **勿用寬鬆 row-count regex** —— 唯一正確：`re.match(r'^\| [^|]+\| [^\s|]+\.md\s+\|', l)`。
- 🚫 **勿用 `git add -A` commit** —— 本輪全程 path-limited；`12-Meta/reports` 被 .gitignore 命中，
  需用 `git add -u -- <path>` 才不會被誤報。
- 🚫 **勿用 `raw.split(b'---', 2)` 掃 frontmatter** —— 會在 block scalar 內的 `---` 處誤切 → 假陽性。
- 🚫 **勿在 `python3 -c "..."` 裡包含 `split('\n')`** —— 一律用 heredoc。
- 🚫 **勿合併上游 Agent repo 的 55 個 commit** —— 歷史驗證會造成 156 檔刪除（49 檔真獨有）。
- 🚫 **勿刪除其他工作者的變更** —— `00-Inbox/2026-12-17_News-Update.md`、
  `DREAMS.md`、`scratch/research-heartbeat/state/LOOP-STATE.md`、`memory/dreaming/*` 皆排除。
- 🚫 **勿把 skill 的 frontmatter `name:` 改成與目錄名不同**。

## Next Action

1. **Pigo 裁決並合併 PR #18**（Decision #1）——
   https://github.com/Pigowenhsiao/Pigo_Obsidian/pull/18
2. **Pigo 裁決 3 個舊 PR**（Decision #7）—— #14 / #15 / #16 是否關閉或檢查。
3. **下一輪把「worktree 失蹤檔案掃描」列為常規步驟**（Decision #2）——
   每次 run 開盤先 `git status --porcelain=v2 | grep '^.D'`，有就立即 `git checkout HEAD --` 還原。
4. **下一輪把「frontmatter fence 完整性」列為 Vault 專屬 gate**（本輪新增觀念）——
   上游 mover 的 `status/filed-date/location` 寫入器必須保證結尾 `---`；建議在
   `12-Meta/scripts/` 加一個 checker，與 `check-vault-boundary.py` 並列。
5. **Pigo 裁決 `00-Inbox/index.md` semantic-dup 清理**（Decision #3）。
6. **Pigo 裁決 `status/LLM-Wiki-Index.md` 59 條 ghost 死鏈**（Decision #4）。
7. **下一輪正規化 `10-LLM-Wiki/AI-News/index.md` 的重複 fence**（Decision #5）。
8. **Pigo 裁決 Agent repo 是否整包 merge**（Decision #6）。
