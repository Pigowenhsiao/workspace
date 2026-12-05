# neat-freak session reference — 2026-12-05 16:00 UTC（/home/pigo，第三十五 run）

## 一句话

**新 Pattern TTTT-3：跨主機共用 repo 的 merge 衝突，兩台主機的「同名 session reference」必須靠字母後綴分流 —— 而且 SKILL.md 的 `## ` 標題在本檔並非唯一（前綴比對法會靜默吞掉第二份）。**
本輪實際解決 **5 個跨主機 merge 衝突**（SKILL.md ×2 + reference ×3），最終 diff = **6 檔 / 1516 insertions / 0 deletions**，兩台主機的內容全部保留。

---

## 1. Pattern TTTT-3 — 跨主機 merge：同名 reference 靠字母後綴分流

### 症狀

Agent repo 在本輪 fetch 後變成 **20 behind / 2 ahead**：`/home/x` 主機在 12-02～12-05 期間推了 7 份新的 session reference
（`12-02b` / `12-03d` / `12-04b` / `12-05b` / `12-05c` 等）+ 9 段新附錄，
而本機同時有 `12-02-session.md` / `12-04-session.md` / `12-05-session.md` —— **同名、不同內容、不同主機**。

`git merge origin/main` → **5 個衝突**：

```
CONFLICT (content): Merge conflict in neat-freak/SKILL.md
CONFLICT (add/add): Merge conflict in neat-freak/references/skill-index-2026-12-04-session.md
CONFLICT (content): Merge conflict in skills/neat-freak/SKILL.md
CONFLICT (add/add): Merge conflict in skills/neat-freak/references/skill-index-2026-12-04-session.md
CONFLICT (add/add): Merge conflict in skills/neat-freak/references/skill-index-2026-12-05-session.md
```

### 修法（沿用 11-12c / 12-02 已建立的命名機制）

**/home/x 保留原名，/home/pigo 的撞名 run 移到下一個空字母後綴**：

| 檔名 | 擁有者 | 內容首行 |
|---|---|---|
| `skill-index-2026-12-02-session.md` | /home/x | `# 2026-12-02 run（06:00 CST, /home/x）` |
| `skill-index-2026-12-02b-session.md` | /home/x | `# 2026-12-02 18:00 CST run（/home/x）` |
| `skill-index-2026-12-02c-session.md` | /home/pigo | `# neat-freak session — 2026-12-02 16:00 UTC（…本機 /home/pigo）` |
| `skill-index-2026-12-04-session.md` | /home/x | `# neat-freak session — 2026-12-04 00:00 CST run (/home/x)` |
| `skill-index-2026-12-04b-session.md` | /home/x | `# neat-freak session — 2026-12-04 18:00 CST run (/home/x)` |
| `skill-index-2026-12-04c-session.md` | /home/pigo | `# neat-freak session — 2026-12-04 16:00 UTC run (/home/pigo)` |
| `skill-index-2026-12-05-session.md` | /home/x | `# neat-freak session — 2026-12-05 00:00 CST run (/home/x)` |
| `skill-index-2026-12-05b-session.md` | /home/x | `# neat-freak session — 2026-12-05 06:00 CST run (/home/x)` |
| `skill-index-2026-12-05c-session.md` | /home/x | `# neat-freak session — 2026-12-05 12:00 CST run (/home/x)` |
| `skill-index-2026-12-05d-session.md` | /home/pigo | `# neat-freak session reference — 2026-12-05 04:00 UTC（/home/pigo，第三十四 run）` |

> 12-02 是 **git 自己的 rename detection** 處理的（`12-02-session.md` → `12-02c-session.md`），
> 本輪延用同一規則處理 12-04 / 12-05。

### SKILL.md 的解法：block-level union（不是 line-level）

SKILL.md 是 `## ` 標題分隔的 block 結構。兩側**前 440 bytes（preamble）完全相同**，
之後是 141 個（/home/pigo）vs 145 個（/home/x）block。

用 `difflib.SequenceMatcher` 對 **標題序列** 做 opcodes：
- `equal` → 位置配對，內容不同時選「套用本機 rename 後與對側一致」的那一份（自洽者勝）
- `insert` → 對側獨有 block，原位插入
- `delete` → 本機獨有 block，全保留
- `replace` → 兩側都保留，順序為本機在前

結果：**150 blocks，lost_blocks = NONE**，附錄 62 → **71**。

### ⚠️ 三個實作陷阱（本次踩到）

**陷阱 1 — `## ` 標題在本檔並非唯一。**
`## 參考資料`、`## Pattern MM（…）`、`## Pattern KK（…）` 這 3 個標題在**兩側都各出現 2 次**。
第一版 resolver 用 `dict(heading → body)` 建索引 → **第二次出現被靜默吞掉**，merged 少 3 個 block。
修法：**只用位置配對（list index），絕不用 heading→body dict**。

**陷阱 2 — 以 heading 為 key 做 `theirs.index(h)` 會 ValueError。**
`replace` opcode 的兩側標題集合不對稱，remote 的標題不一定出現在 ours 的標題列表裡 → `list.index()` 直接拋錯。
修法：以 `SequenceMatcher` 的 opcodes 邊界為準，不用跨側 index 查找。

**陷阱 3 — 檔名組裝漏了 `.md` → 寫檔被靜默跳過。**
`f'{key}_{base}.ours'` vs 實際檔名 `f'{key}_{base}.md.ours'` → `os.path.exists()` 恆 False →
`ours`/`theirs` 都是空字串 → resolver 以為「兩側都沒有」而跳過整個檔案。
**症狀**：SKILL.md 內的 link 指向 `12-04c` / `12-05d`，但檔案不存在。
修法：**驗證端點必須實測 link 可解析**（本輪驗證：96 條 reference link → MISSING = NONE）。

### 教訓

- 跨主機共用 repo 的 merge 衝突，**必須用「兩邊都保留 + 檔名分流」，不能選一邊丟一邊**。
- 命名分流規則要**跟既有的 11-12c / 12-02 機制一致**，否則三副本會各說各話。
- merge 前必做 safety bundle（`git bundle create … origin/main..HEAD` + `bundle verify`），本輪已備
  `.git/pre-merge-safety-20261205.bundle`（32,688 B，verify 通過）。
- **resolver 自己要先驗**：block 數、lost_blocks、link 可解析性、root copy 與 skills/ copy 一致性，四項全過才算完成。

---

## 2. Vault：04:00 的 commit 被併發 job rebase 後自動收斂

### 觀察

04:00 run 留下 Vault commit `16bbe255e`（未 push）。本輪 16:00 開頭量到 **1 behind / 1 ahead**（分歧），
且 `origin/main` 出現 `cfabba2bd`（noon run，/home/x 主機的 session）。

**關鍵量測（避免誤判）**：
- `git merge-tree --write-tree origin/main HEAD` → **無衝突**（exit 0，單一 tree OID）
- merged tree 內 **7 條 link 修復全數保留**（grep 命中 1/1/1/1/1/2/2）
- 隨後 `0c0aca87f467` 晚報 job 自行執行 `git pull origin main --rebase`：
  reflog 顯示 `rebase (start)` → `rebase (pick)` → `rebase (finish)`，
  我的 commit 從 `16bbe255e` 變成 **`88cf3894d`**

**patch-id 驗證 rebase 沒改內容**：
```
101952674d0d5d843ecd4714bfaec78146c55186  16bbe255e
101952674d0d5d843ecd4714bfaec78146c55186  88cf3894d   ← 相同
```

### 結論

**Vault 分歧由併發 job 自行收斂，本輪不需手動 merge。**
最終 `origin/main...HEAD` = **0/0**，工作樹乾淨（0 changes），stash 2 筆完整保留。

### ⚠️ dangling 數字從 137 → 14 的真相（差異不是資料遺失）

04:00 記錄 137 dangling（28 commit / 77 tree / 32 blob），本輪實測只剩 14。
**逐一驗證 137 個物件仍在磁碟上**（`git cat-file -t` → 137/137 EXISTS）。
`git fsck --unreachable` 實測 **69**（18 blob / 13 commit / 36 tree）。

**成因不是 gc，是 fsck 的分類口徑隨 reachable 集合變動**：
`git fsck` 的 `dangling` 只列「不被任何 ref 或 reflog 觸及」的物件；
`--unreachable` 則列出所有不可達物件（含仍被 reflog 觸及的）。
本輪 fetch 到新的 remote branch（`origin/sync/pigo-2026-12-05`）後，部分原本只由 reflog 支撐的物件
變得可由 ref 觸及 → `dangling` 口徑縮小，**但物件一個都沒少**。

**教訓：dangling 數字不可跨輪直接比較，必須用 `git cat-file -t` 逐一驗證物件仍在。**

---

## 3. 本輪量測值

| 項目 | 04:00 run | 本輪（2026-12-05 16:00 UTC） |
|---|---|---|
| Vault `origin/main...HEAD` | 0/1（未 push） | **0/0**（`88cf3894d` rebase 後已被併發 job push） |
| Vault 分歧 | 無 | 開頭 1/1 → **併發 job 自行 rebase 收斂** |
| Vault 工作樹 | 6 檔 modified + 40+ untracked | **0**（全被併發 job commit） |
| Vault stash | 2 筆 | **2 筆**（`stash@{1}` 資料遺失證據，絕不可 drop） |
| Vault fsck | 0 missing / 137 dangling | **0 missing / 14 dangling**（137 物件全在，見 §2） |
| 磁碟 | 50G avail (77%) | **49G avail (77%)** |
| 記憶三軌 | P0 ✓ / P1 分歧 / P2 ✓ | 同（**P1 分歧 = Pattern MMMM 設計**：repo 副本 2,920 B 是兩主機並陳超集，不覆寫） |
| Agent repo | 0/1 | **0/3**（`2b36f1d7bc` merge，**未 push**） |
| OpenClaw workspace | 0/4 | **0/6**（`811882b` sync，**未 push**） |
| `sync-check.py` | CLEAN ×2 | **CLEAN ×2**（含 repo-root copy 修補後轉綠） |
| SKILL.md md5 ×5 | `3eb80ae2…` | **`468ae8b7…`**（5 份全等，3,516 行） |
| `references/` 份數 | 134 ×3 | **142 ×3**（全等） |
| `vault-link-fix.py` md5 ×4 | `c1b542bb…` | **同** |
| `skill-index-check.py` | ALL CLEAN | **ALL CLEAN**（762 rows / 8 sections / dangling 0 / API key 32+195+535 / Category 582） |
| `skill-collision-check.py` | 656 / 4 / 4 / 0 AMBIG | **同** |
| `mojibake-repair.py` | 15,035 md / 0 hits | **15,070 md / 0 hits** |
| cron output 清理 | 17 檔 / 372.7 KB | **1 檔 / 5.5 KB** |
| 每日備份 | 12-05 tarball ✓ | **同**（`hermes-backup-20261205_000018.tar.gz` / 114,375,084 B / 12,583 筆 / memory 三軌 + `.env`×8 + plugins + kanban.db ✓） |
| 每小時 `33f50df6ac6b` | exit 0 | **exit 0**（3 項警告） |
| Vault 死鏈 | 1（已知無解） | **1**（同一條 `MinLiBuilds_921585`，磁碟上從未存在） |
| Vault mis-link | 0 | **0**（audit STILL LIVE = 0 / date-prefix mismatch = 0） |
| canonical skill | `locked: true` / `state: active` | **同**（Pattern BBBB 防護有效） |

---

## 4. 其他觀察

- **Vault root 殭屍鏡像 `04_AI-Engineering-Tools/`（425 檔）仍在**，resolver 靠 segment 規則避開。本輪不動。
- **`openclaw cron 32b14abf`（Weekly Vault Defrag）error (3x)** — 根因是 minimax Token Plan 402 billing，
  非 vault 問題。下次排程 2026-12-06 20:00 UTC。**需 Pigo 處理額度**。
- **`6688a47a4861`（X 帳號監控）`last_status=error`（streak 1）** — 單次 error，觀察中。
- **`421c65050d13`（Vault Git Sync）`last_run_at` 停在 12-02** — 排程是 interval 720m，實際執行由
  OpenClaw 端 `0c0aca87f467` 等 job 觸發；本輪觀察到它確實在跑（16:16 的 rebase 就是它觸發的）。
- **本輪新增 safety bundle**：`~/Documents/Agent/.git/pre-merge-safety-20261205.bundle`（32,688 B，verify 通過）。
- **SKILL.md 附錄完整性**：71 個 `## 附：` 段落，12-02～12-05 兩主機段落全在。

---

## 5. 新增預防規則

1. **跨主機 merge 衝突用「兩邊都保留 + 檔名字母後綴分流」，不選邊丟邊。** 規則必須跟既有 11-12c / 12-02 機制一致。
2. **SKILL.md 的 block 合併只能用位置配對（list index），不能用 heading→body dict** —— 本檔有 3 個 `## ` 標題重複出現，dict 會靜默吞掉第二份。
3. **resolver 輸出必須四項實測**：block 數對得上、`lost_blocks = NONE`、SKILL.md 內 reference link 全部可解析、root copy 與 `skills/` copy byte-identical。
4. **檔名組裝後要實測檔案存在** —— 本輪漏一個 `.md` 後綴，resolver 以為兩側皆空而整個跳過，症狀是 link 指向不存在的檔。
5. **dangling 數字不可跨輪比較** —— 用 `git cat-file -t` 逐一驗證物件仍在；fsck 的 `dangling` 與 `--unreachable` 是不同口徑。
6. **merge 前做 safety bundle**（`git bundle create … origin/main..HEAD` + `bundle verify`），本輪已建立。
7. **rebase 改寫 commit 後，用 `git patch-id --stable` 比對原 commit 與新 commit**，確認內容未變。
