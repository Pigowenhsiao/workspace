# neat-freak session — 2026-12-15 06:00 UTC（本機 `/home/pigo`，第五十 run）

<!-- project: github.com/Pigowenhsiao/workspace -->

實質修復輪。開盤抓到 **3 個真實缺陷**，全部已修：worktree 索引回歸、Vault 半套搬遷、
上游樹合成傷害（138 檔）。並首次量化上游 merge 的**真實代價**後決定**部分合併 Vault、
不合併 Agent**。

## Phase 1 — Vault Git（`~/Documents/Pigo_Obsidian`）

- 開盤：**1 behind / 0 ahead**（遠端 `3bfc10291`，另一主機 12:00 的 Inbox 落位 commit）。
- 工作樹：25 個 ` M` + 2 個 ` D` + 22+ 個 `??`（他人 worker 產物）。
- stash 5 筆（`rebase-wip-briefing-2026-12-13` / `mail-triage-2026-12-13-unstaged` /
  `news-20261207-wip` / `x-agent-20261204-index-wip` / `rebase-wip-20261201-1323`）。
- 無 live git 行程、無 `.git/index.lock` → 可安全操作。

## Phase 2 — Memory 三軌

- `P0-core.md`：canonical ↔ Agent repo **IDENTICAL**（md5 `ab3f10a6…`）
- `P2-30days.md`：**IDENTICAL**（md5 `1e301a99…`）
- `P1-90days.md`：canonical 1,965 B vs repo 2,916 B → **Pattern MMMM**（repo = 兩主機並陳 superset），**不覆寫**
  - 差異只有一行：上游寫 `2026-12-15 本機複測`，我們寫 `2026-12-14 本機複測` → 日期漂移，非內容分歧

## Phase 3 — Skill 多副本

- 開盤 **5 副本 md5 全等 `c0d3c580…`（1,446 行）**（沿用 run-48 的精簡重納版）
- `sync-check.py` → **CLEAN / exit 0**；references 161 → 166（含本輪新增 2 檔）

## Phase 4 — 🔴 缺陷 1：worktree `docs/Skill_Index.md` 索引回歸

- **開盤症狀**：`skill-index-check.py` **ALL CLEAN (7/7)**，但 RRR 語意補測 → **1 mismatch**
- **根因**：`docs/Skill_Index.md` 的 **worktree 版本被舊版覆蓋**（bb-browser purpose cell 退回
  v0.13 舊 description）。**HEAD blob 本身是對的**（run-48 已修）。
- **量測**：`git hash-object docs/Skill_Index.md` = `dd18e1003f` → **匹配 commit `f495c26e89`**
  （run-46 的舊版）；`HEAD` blob = `8d8fab766d`（run-48 修好版）。
- **教訓**：**checker 7/7 全綠不代表 worktree 正確**——`skill-index-check.py` 驗的是「口徑」
  （row 數 / header / dangling / api_key 加總），**不驗 purpose cell 的語意**，也不驗
  「worktree 是否等於 HEAD」。**必須另外比對 worktree blob vs HEAD blob**。
- **修復**：`git checkout HEAD -- docs/Skill_Index.md` → RRR **1 → 0**

## Phase 5 — 🔴 缺陷 2：Vault「半套搬遷」+ index 回歸

- **開盤症狀**：`00-Inbox/index.md` 的 `2026-12-15_News-Update` 指向 `[[00-Inbox/…]]`，
  但該檔已被搬到 `08-Learning/AI-News/` → **死鏈**。
- **上游 commit `3bfc10291` 已做對**：3 檔 `git mv`（R094/R099/R099）＋ frontmatter 補
  `status: filed` / `filed-date` / `location` ＋ index re-point。
- **但本地 worktree 是上游 commit 的「逆向殘留」**：source 標 ` D`、destination 缺失或未追蹤。
- **修復**（與上游對齊）：
  - 3 檔 `git mv` 補齊 → **R094 / R099 / R099**（驗兩端，Pattern VVVVV）
  - 3 檔 frontmatter 補齊 → **byte-identical to upstream**（逐檔 `diff` 驗證）
  - `00-Inbox/index.md` 死鏈 re-point ×1 ＋ 補登 2 條 filing row
  - `08-Learning/07_Business-Finance/finance/index.md` 補回被覆蓋的 2 條 x-note 連結
- **修復後死鏈**：`00-Inbox/index.md` **1 → 0**；finance index **0**；`AI-News/index.md` 40（既有）

### Pattern VVVVV 再犯（第二次，本輪）

第一次 `git commit -- <paths>` 只帶了 destination（`A`），**漏了 source 的 deletion** →
`git show --name-status` 顯示 `A` 而非 `R` → **move 只做了一半**。
**偵測**：`git show --name-status HEAD | grep` 應看到 `R`；只看到 `A` 就是半套。
**修復**：`git commit --amend` 補齊 source 路徑 → 變成 `R094/R099/R099`。
**通則**：**「move」類 commit 必須驗兩端**（`+` 與 `-` 都要在）。

## Phase 6 — 🔴 缺陷 3：上游樹合成傷害量化（Agent repo）

`git merge-tree --write-tree HEAD origin/main`（零風險預演）實測：

| 項目 | 數值 | 判定 |
|---|---|---|
| 合併後新增檔案 | 14,545（skills/ 14,228） | — |
| `_dead-skills/` | 1,555 → **15,587** | ⚠️ 膨脹 10 倍 |
| **skills/ 被刪但磁碟無任何對應副本** | **138 檔** | 🔴 **真實資料遺失** |
| 被刪的 reference 檔 | 105 檔 | 🔴 |
| 合併後 index dangling | 2（`dashiai-ppt`、`follow-builders`） | 🔴 |
| merged index rows / header | 755 / **752** | 🔴 不一致 |
| merged SKILL.md dangling reference | **0** | ✅（比 run-48 的 46 好） |
| upstream `verify-patch.py` AGENT_ROOT | `os.path.join(expanduser("~"),"Documents/Agent")` | ✅ 已修（不再是寫死的 `/Users/pigo`） |
| upstream `skill-index-check.py` dangling regex | `r'^\| [^|]+\| ([^\s\|]+\.md)\s+\|'` | ✅ 已修（含 `\s+`） |

**138 檔遺失明細**：72 檔 `skills/x-agent/*`（`add_missing.py` / `batch_*.txt` / `debug14.py`…）、
52 檔 `skills/agent-workflows/superpowers/*`（含 `diagnosing-superpowers` 全部 prompts/references/templates）、
22 檔 `media-documents`、8 檔 `knowledge-vault`。
這些在 merge-base `77dddce37` 存在，**上游 commit `5b7bbf207d`（「Integrate Agent branches by
latest file date」）用 timestamp 挑檔案的 tree synthesizer 把它們刪了**。

**結論**：**Agent repo 不合併上游**（138 檔真實遺失 + 14,028 檔案膨脹 + index 口徑不一致）。
但**上游帶來的實質新內容改以「選擇性 restore」吸收**：

| 吸收項目 | 來源 | 處置 |
|---|---|---|
| 9 個 handoff（2026-07-16..07-30 + finance-cron ×3） | `origin/main` | `git checkout origin/main --` 直接 restore（**本地從未刪過**，是上游 tree synthesizer 漏帶） |
| `skill-index-2026-12-15-session.md`（run 49, /home/x） | `origin/main` | restore |
| `skill-index-2026-12-14c-session.md`（run 48, /home/x） | `origin/main` | restore 為 **`-xhost.md`**（add/add 撞名：我們的是 /home/pigo 版 207 行，上游是 /home/x 版 50 行 → **兩者並存不覆蓋**） |
| SKILL.md 附錄 2 條 | `origin/main` | 追加到我們的 1,446 行版（**我們的版本是 run-48 精簡重納版，含 24 項 QC checklist，上游的 1,204 行版沒有**） |
| `docs/Skill_Index.md` | — | **不吸收**（上游 752 rows 少了 17 筆真實存在的 skill；我們的 769 才與磁碟一致） |

## Phase 7 — Vault merge（**成功合併，零衝突**）

- 先修好本地 3 檔搬遷 + index，再 `git merge-tree` 預演 → **0 conflicts**
- `git merge origin/main --no-edit` 前，2 個 blocker（`00-Inbox/STATUS_ALL.md` / `00-Inbox/log.md`，
  其他 worker 的 WIP）→ **path-limited stash**（`git stash push -- <2 paths>`）→ merge → `git stash pop`
- **merge 結果**：0 conflict marker、3 檔在正確 destination、**我們的 61 個 HF-papers section 完整保留**
  （merged tree 與我們 worktree 只差 5 個檔案，且**全是新增**，零刪除）
- **stash 棧乾淨**：5 → 5（path-limited stash pop 後數量不變）

### 「公司名稱脫敏」分歧（不裁決，僅記錄）

- Vault worktree 有 `local-only company workspace` 脫敏寫法，來自 **`wip/ubuntu-x` 分支的
  `fa96b4003`**（2026-12-15 05:49）——**不在 HEAD，也不在 origin/main**。
- 我們 HEAD 與 upstream 都仍是 `Lumentum/` 字面。**本輪不裁決**（跨分支脫敏政策是架構決策）。
- Agent repo 端：HEAD `docs/STATUS_ALL.md` 有 2 處 `Lumentum`，origin/main 有 4 處 → 同樣待裁決。

## Phase 8 — Cron / Backup

- **Hermes backup**：`~/Documents/hermes-backups/` **7 份**（上限 7，符合），最新
  `hermes-backup-20261215_000048.tar.gz`（117 MB / 00:01）
- **cron output**：77 目錄 / 341 檔（門檻 500）→ 無需清理
- **磁碟**：正常；全程 `LC_ALL=C`

## 本輪實際修改

| 位置 | 修改 |
|---|---|
| `~/Documents/Agent/docs/Skill_Index.md` | worktree 回歸 → `git checkout HEAD --` 還原（RRR 1 → 0） |
| `~/Documents/Agent/skills/neat-freak/SKILL.md`（+ repo-root + canonical + OpenClaw ×2） | 追加上游 2 條附錄（含 12-14c → `-xhost.md` 改名指向）→ **md5 全等 `a35ddb3d…`（1,452 行）** |
| `~/Documents/Agent/skills/neat-freak/references/` | +2 檔（`12-15-session.md`、`12-14c-session-xhost.md`）→ 164 → 166 |
| `~/Documents/Agent/memory/handoffs/` | +9 檔（上游有、本地從未刪過的 2026-07 handoffs）→ 52 → 61 |
| Vault `00-Inbox/index.md` | 死鏈 re-point ×1 ＋ 補登 2 條 filing row |
| Vault `08-Learning/07_Business-Finance/finance/index.md` | 補回被覆蓋的 2 條 x-note 連結 |
| Vault 3 檔搬遷 | `R094/R099/R099` + frontmatter 補齊 → **byte-identical to upstream** |
| Vault merge | `748e99f50` Merge remote-tracking branch 'origin/main'（**0 衝突**） |
| Agent commit | `e80848d50c` |

## 驗證

```
sync-check.py          → RESULT: CLEAN (exit 0)
skill-index-check.py   → OVERALL: ✓ ALL CLEAN (7/7), 769 rows
verify-patch.py        → Summary: MATCH / Per-section: ALL CLEAN (8)
RRR 語意補測 (769 row) → mismatch 1 → 0
SKILL.md dangling ref  → cited 122, dangling 0
5 副本 SKILL.md         → md5 全等 a35ddb3d… (1,452 行)
frontmatter            → canonical 665 invalid 0 / repo 1,220 invalid 0
mojibake gate          → canonical 164 檔 0 hits / repo 166 檔 0 hits
Vault 死鏈              → 00-Inbox/index.md 1 → 0；finance index 0
Vault merge            → 0 conflicts / 0 conflict markers / stash 5 → 5
```

## 未 push（待檢查）

- **Agent repo** `main`：**22 behind / 4 ahead**（含本輪 `e80848d50c`）
- **Vault** `main`：**0 behind / 2 ahead**（`98b2d9c1a` + merge `748e99f50`）
- **OpenClaw workspace**：檢查中
