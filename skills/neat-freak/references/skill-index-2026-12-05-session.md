# neat-freak session reference — 2026-12-05 04:00 UTC（/home/pigo，第三十四 run）

## 一句话

**新 Pattern SSSS：死鏈 resolver 把「archive」用 raw substring 判定 → 把活的 `08-Learning/04_AI-Engineering-Tools/` 誤判為 archive → mtime tiebreak 選到已退役的 root 鏡像。**
另外修掉 **audit 工具兩個假陽性**（substring 比對 + 缺 section 守門），並把「多個 live 候選」從「猜」改成「保留死鏈 + sibling 消歧」。

---

## 1. Pattern SSSS — archive 判定必須用 path segment，不能用 substring

### 症狀

`scripts/vault-link-fix.py` 的 `is_archive()` 用 raw substring 比對 `ARCHIVE_MARKERS`：

```python
ARCHIVE_MARKERS = ('04-Archive/', '04_AI-Engineering-Tools/', 'Skills-Library/', ...)
def is_archive(rel): return any(m in rel for m in ARCHIVE_MARKERS)
```

而 `rel` 是 **vault root 相對路徑**，例如：

```
08-Learning/04_AI-Engineering-Tools/x-note/2026-10-20_x-note_Dogi1313_....md
```

`'04_AI-Engineering-Tools/'` 這個 substring **在這個活的路徑裡面也會出現**（`08-Learning/04_AI-Engineering-Tools/` 的後半段）→ 這個活檔案被判定成 archive。

### 為什麼會變成「指錯檔」

`pick()` 的邏輯是：

```python
active = [c for c in cands if not is_archive(c)]
pool = active or list(cands)          # ← active 空了就退回全部候選
if len(pool) == 1: return pool[0]
pool.sort(key=mtime, reverse=True)    # ← 用 mtime 挑最新的
return pool[0]
```

當**所有**候選都在 `08-Learning/04_AI-Engineering-Tools/` 下時，`active` 恆為空 → `pool` 退回全部 → 落到 **mtime tiebreak** → 選到 **已退役的 root 鏡像** `04_AI-Engineering-Tools/x-note/<file>.md`（425 檔的殭屍鏡像，2026-12-02 由 `a60ba83fb` 之類的整理動作留下）。

**實測（2026-12-05）**：`2026-10-20_x-note_Dogi1313_ELON-FANS-WONT-LIKE-THIS-ONE-B` 這個 stem 在磁碟上有 3 份：

| 路徑 | 性質 | mtime |
|---|---|---|
| `08-Learning/04_AI-Engineering-Tools/x-note/…md` | **活**（現行 canonical 位置） | 2026-11-10 |
| `04_AI-Engineering-Tools/x-note/…md` | **退役 root 鏡像** | 2026-12-02 |
| `04-Archive/xnote-snapshot-2026-10/x-note/…md` | archive | 2026-10-26 |

舊 resolver 的輸出 → `../04_AI-Engineering-Tools/x-note/…md`（**鏡像**，錯的）
修好後 → `../08-Learning/04_AI-Engineering-Tools/x-note/…md`（**活檔**，對的）

**同一個 bug 也誤判 `99-transcripts/`**：`09-Article-Notes/99-transcripts/` 是**活的**逐字稿區（52 個 .md，含 `README.md` 說明它是正式入口），但因為 `'99-transcripts/'` 是 substring，整個目錄被當成 archive。

### 修法（`scripts/vault-link-fix.py`）

1. **archive 判定改為 path segment 精確比對**：
   - `ARCHIVE_SEGMENTS`（集合）：`04-Archive`, `source-retired`, `duplicate-source-retired`,
     `retired-learning-root`, `root-folder-retirements`, `source-digests`, `inbox-dedup`,
     `score-batch`, `title-dup`, `xnotes-unclassified`, `x-note-legacy-2026-06-13`,
     `legacy-root-AI`, `legacy-root-04_AI-Engineering-Tools`, `.claude`, `.codex`
   - `RETIRED_ROOT_ZONES`（**只看第一段**）：`04_AI-Engineering-Tools`, `Skills-Library`,
     `X-Notes`, `CodexDocs`, `Daily`, `AI`, `study`, `PigoVault`, `NousResearch`
     （後者取自 `12-Meta/vault-structure.md` 的「Retired Root Zones」段）
   - `is_archive()` 逐 segment 比對 → `08-Learning/...` 永遠是活的。

2. **多個 live 候選 = 歧義 → 保留死鏈，不猜**：
   舊的 mtime tiebreak 是**猜測**——兩份同名筆記（例：`18-Wealth/Finance/2026-10-21_KAW_索羅斯1997台灣金融風暴.md`
   與 `03-Resources/Finance/2026-10-21_KAW_索羅斯1997台灣金融風暴.md`，uid 相同 `2026-10-21-kaw-soros-taiwan-1997`）
   哪一份較新跟「這條 link 指的是哪一篇」毫無關係。**指錯比死鏈更糟**（這正是 Pattern ZZZ / CCCC 的同一條原則）。
   → `pick()` 改成：候選不唯一就回 `None`。

3. **sibling-link 消歧（新增 `sibling_targets()` / `resolve_sibling()`）**：
   當 basename 有多份活檔時，**索引檔自己通常已經消歧**——同一個檔案裡已經有一條指向其中一份的 **live** 連結。
   讀出該 live 連結 → 目標唯一 → 用它。這是**從檔案裡讀出來的事實**，不是 timestamp 猜測。
   實測：`2026-10-21_KAW_索羅斯1997台灣金融風暴` 在 `00-Inbox/index.md` 內已有
   `[[03-Resources/Finance/…md]]`（live）→ 死鏈的那條正確指向 `03-Resources/Finance/…`（該路徑另有 `03-Resources/Finance/index.md` 登記它，
   inbound 引用 9 處 vs `18-Wealth` 2 處）。

### 本輪實際修掉

Vault commit `16bbe255e`（**1 檔 / 7 insertions / 7 deletions，零內容刪除**）：

| # | 舊 target | 新 target | reason |
|---|---|---|---|
| 1 | `2026-12-01_x-note_flxrnc_fable_motion_playbook.md` | `../03-Resources/002-Media-Production-Workflows/…` | exact |
| 2 | `2026-12-01_KAW_leaf_sanren_Gemini_4_Neon_自動化影片剪輯完整工作流.md` | `../08-Learning/08_Creative-Applications/…` | exact |
| 3 | `2026-12-01_KAW_SuohaAI_LaurenTan_公開分享與職涯機會.md` | `../08-Learning/09_General-Learning/…` | exact |
| 4 | `2026-12-02_KAW_raywang_SEO網站稽核提示詞_2127089162772005122.md` | `../08-Learning/03_Prompt-Context-Engineering/…` | exact |
| 5 | `2026-12-03_KAW_leaf_sanren_Colab雲端GPU實作_2126661354790785099.md` | `../08-Learning/04_AI-Engineering-Tools/…` | exact |
| 6 | `2026-10-20_x-note_Dogi1313_ELON-FANS-WONT-LIKE-THIS-ONE-B` | `../08-Learning/04_AI-Engineering-Tools/x-note/….md` | exact（**舊版指到退役鏡像**） |
| 7 | `2026-10-21_KAW_索羅斯1997台灣金融風暴` | `../03-Resources/Finance/….md` | **sibling-link**（舊版 mtime 猜 `18-Wealth`） |

**驗證**：7/7 目標存在；行數不變（4,499）；重跑 idempotent（0 candidates）；
四個受管索引檔的死鏈 **8 → 1**（剩下那條 `2026-10-31_x-note_MinLiBuilds_921585_…` 在磁碟上從未存在，保留死鏈）。

---

## 2. audit 工具的兩個假陽性（`scratch/vault-link-audit.py`）

12-04 run 的交接說「mis-links 5 / live 5」。本輪實測：**live = 0**。
差異全部來自 audit 工具自己的判定邏輯有洞：

### 假陽性 A — stem substring 比對

```python
stem_new = m['new'].split('/')[-1].replace('.md', '')   # "2026-12-03_News-Update"
if stem_new in txt:                                     # ← substring!
```

`"2026-12-03_News-Update"` 是 **`"2026-12-03_News-Update.md"` 的 substring**，
而後者是**活連結** → 明明 12-02 的誤導已被 `e01b5af84` 刪掉，仍被判為「STILL LIVE」。

### 假陽性 B — 缺 section 守門 + 09-26/09-27 前綴互為 prefix

`0xwast3_anthropic-went-after-the-largest-bacteri` 的 09-26 與 09-27 **同前綴**，
09-26 的 stem 是 09-27 stem 的 prefix → substring 命中。
但兩者是**不同的推文**（status id `2103793322934370742` vs `2104059521219834020`），
且分屬不同 section（`## x-note 2026-09-26` vs `## x-note 2026-09-27`）→ 09-27 那條**本來就對**。

**修法**：
1. 比對**完整 target path**（不是 stem substring）；
2. 加 **section 日期守門**：link 所在 section 的日期必須與**原 stem** 的日期相符
   （不是與 12-02 target 的日期相符——否則合法的 sibling row 會被誤判）。

修完 → **STILL LIVE = 0**，獨立 date-prefix 掃描 = 0。

### 教訓

**audit 工具本身會產生假陽性，必須先驗證工具再採信結論。**
本輪 12-04 交接把「mis-links 5 / live 5」寫成待辦，但實際上 5 筆誤導在 12-04 已全部修好
（`7acffbf77` + `e01b5af84`），剩餘的是工具的噪音。**若不驗工具就照著交接去「修」，
會把已經正確的連結改錯。**

---

## 3. 本輪量測值

| 項目 | 12-04 run | 本輪（2026-12-05） |
|---|---|---|
| Vault `origin/main...HEAD` | 0/1（未 push） | **0/1**（`16bbe255e`，未 push） |
| Vault stash | 2 筆 | **2 筆**（`stash@{0}: x-agent-20261204-index-wip`、`stash@{1}: rebase-wip-20261201-1323`） |
| Vault fsck | 0 missing / 11 dangling | **0 missing / 137 dangling**（28 commit / 77 tree / 32 blob） |
| 磁碟 | 50G avail (77%) | **50G avail (77%)** |
| 記憶三軌 | P0 ✓ / P1 分歧 / P2 ✓ | 同（**P1 分歧 = Pattern MMMM 設計**，repo 為兩主機並陳超集） |
| `sync-check.py` | CLEAN ×2 | **CLEAN ×2**（Agent repo 與 OpenClaw workspace） |
| SKILL.md md5 ×5 | `13d502419c4f9106ca7b0188ed188bf6` | **同**（本輪未改 SKILL.md） |
| `skill-index-check.py` | ALL CLEAN | **ALL CLEAN**（762 rows / 8 sections / dangling 0 / API key 32+195+535 / Category 582） |
| `skill-collision-check.py` | 656 / 4 / 4 / 0 AMBIG | **同** |
| `mojibake-repair.py` | 15,032 md / 0 hits | **15,035 md / 0 hits** |
| cron output 清理 | 18 檔 / 517.5 KB | **17 檔 / 372.7 KB** |
| 每日備份 | 12-04 tarball ✓ | **`hermes-backup-20261205_000018.tar.gz`（114 MB / 12,583 筆 / memory 三軌 + `.env`×6 + plugins + kanban.db）** ✓ |
| 每小時 `33f50df6ac6b` | exit 0 | **exit 0**（3 項警告：reverse-sync drift / Vault 51 筆未 commit / Agent 23 筆未 commit） |
| Agent repo | 0/1 | **0/1**（`9fac49d4cf` 未 push；另有 `skills/x-agent/scripts/link_related_notes.py` 被他 session 改動） |
| OpenClaw workspace | 0/4 | **0/4**（branch `neat-freak-2026-11-30` vs `origin/master`） |
| canonical skill | 已 restore + lock | **存在**，`locked: true`、`state: active`（Pattern BBBB 防護有效） |

---

## 4. 其他觀察

- **`openclaw cron list` 的 `32b14abf`（Weekly Vault Defrag + Git Sync）= error (3x)**，
  錯誤是 **billing**（minimax Token Plan 402）——不是 vault 問題，是模型額度。
  下次排程 2026-12-06 20:00 UTC。**需 Pigo 處理額度**，否則每週 vault defrag 會持續失敗。
- **`reverse-sync-check.py` exit code 2**（FORWARD-DRIFT 340 檔 / REPO-ONLY 105 檔）——這是**已知常態**
  （canonical 端知識庫領先共用 repo），`neat-freak` 本身**不在 drift 清單內**。
- **`SKILL.md` 附錄完整性**：61 個 `## 附：` 段落，12-01 → 12-04 四段全在（12-03 誤刪未復發）。
- **本輪未改 SKILL.md**——因為新 Pattern 的程式碼修補在 `scripts/vault-link-fix.py`，
  而 SKILL.md 的附錄慣例是「run 記錄 + reference 連結」。本檔即為該 reference。

## 5. 新增預防規則

1. **archive / 退役判定必須用 path segment，不能用 raw substring**——`08-Learning/04_AI-Engineering-Tools/`
   裡的檔案是活的，`04_AI-Engineering-Tools/` 根目錄的才是退役鏡像。
2. **同名候選不唯一時，保留死鏈，不要用 mtime 挑**——mtime 與「link 指的是哪一篇」無關。
3. **消歧優先用「同一索引檔裡既有的 live 連結」**——那是檔案裡的事實，不是猜測。
4. **audit / checker 的結論必須先驗證工具本身**——substring 比對、缺 section 守門都會製造假陽性；
   照著假陽性去「修」會把正確的連結改錯。
5. **判定「某筆記不存在」前，用 `git rev-list --all --objects` 反查物件庫**（Pattern YYY 沿用）。
