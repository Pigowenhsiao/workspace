# Skill Index Session — 2026-12-11 16:00 UTC（第四十五 run，本機 `/home/pigo`）

## 摘要

延續 `skill-index-2026-12-10c-session.md`（第四十四 run）。

**本輪定位**：**「修教學文件」輪** —— 索引內容**零修改**（766 rows 不變），
但抓到 **2 個「文件本身壞掉」的真實缺陷**，兩者都是「照文件抄就會出事」的類型。

| 缺陷 | 影響 | 本輪處置 |
|---|---|---|
| **Pattern RRRR** | 文件記載的「口徑驗證命令」count 多 1 → 假 drift | 修正 SKILL.md + 7 個 references |
| **Pattern SSSS-3** | 文件記載的 bash snippet 語法壞掉 → 照抄直接 SyntaxError | 改寫為 heredoc + 修正寬鬆 regex |

## 本輪發現

### ★ Pattern RRRR：文件記載的「口徑驗證命令」本身是錯的 —— 修好了工具卻沒修教學段落

**觸發**：本輪按 Pattern OO 明文要求執行「獨立三口徑驗證」，得到：

```
Actual rows: 767
Summary header: 766 (diff=1)
Category Map sum: 766 (diff=1)
```

→ **假 drift 1**。但同時 `skill-index-check.py` 回報 **ALL CLEAN (7/7)**、`verify-patch.py` 回報 **MATCH**。

**根因**：SKILL.md 的 Pattern OO / AA / NN 三處記載的「當前正確 regex」是：

```python
# ❌ 錯的（2026-12-11 前一直寫在文件裡）
actual = [l for l in lines if re.match(r'^\| [A-Za-z0-9]', l) and 'SKILL.md' in l]
```

這個條件**只要求「整行含 `SKILL.md` 字樣」**，而 **Category Map 的說明列**正是：

```
| Root-level Skills (standalone) | 160 | Bare `skills/<name>/SKILL.md` (no parent category) |
```

它的**第三欄字面含 `SKILL.md`** → 被算成資料列 → **count 多 1**。

**這正是 Pattern JJJJ（2026-12-10 07:13）修過的同一個坑**：
那一輪發現 `merge_index.py` 的 `live_rows` 用同一個寬鬆 regex → 正確的重建被誤判 drift → 只能 `--force` 硬推。
**那一輪修了工具，卻沒修本文件的教學段落。**

**歷史驗證**（本輪用 `git show` 逐個 revision 重算）：

| revision | loose | strict | header | loose drift | strict drift |
|---|---|---|---|---|---|
| `88c3fe876a`（12-09 基準） | 767 | 767 | 767 | 0 | 0 |
| `076d15f1e4`（12-10 04:00） | 767 | 766 | 766 | **1** | 0 |
| `1a15c1da84`（12-10 07:13） | 767 | 766 | 766 | **1** | 0 |
| `HEAD`（本輪前） | 767 | 766 | 766 | **1** | 0 |

→ 寬鬆口徑的假 drift **自 12-10 04:00 起連續存在 3 輪**，
而這 3 輪的 handover 都寫「三口徑 actual 766 = Summary 766 = Category Map 766」——
**那個「766」其實是用正確（strict）口徑算出來的，報告沒錯，但文件教的是錯的那個。**

**為什麼這是真 bug 而不是雜訊**：

1. 照抄文件的人會**信任文件的權威性**，不會去質疑 → 下一輪 agent 看到 767 ≠ 766
   就會去改 Summary header 或加一列 → **把一個正確的索引改錯**。
2. 這是**同型假 drift 的第 4 次**：
   - 2026-07-22（Pattern GGG 延伸）：漏 `'SKILL.md' in l` → 多算 9
   - 2026-10-24（Pattern GGG 延伸）：同型 → 768 vs 759
   - 2026-12-10（Pattern JJJJ）：**工具端** → 767 vs 766
   - **2026-12-11（本輪，RRRR）：文件端** → 767 vs 766
3. **同一個坑在 4 次事件裡分別躲在「教學端」和「工具端」** —— 每次只修被發現的那一處。

**通則（本次最重要的教訓）**：

> **修一個 bug 時，必須同時找出「同一個 bug 的所有載體」** ——
> 工具端（script）、教學端（本文件的 code block）、歷史端（references/ 裡的 session 記錄）。
> 只修工具 = 把 bug 從「每次執行都踩」降級成「每次**照文件抄**才踩」——**後者更陰險**。

**本輪實作**（索引內容零修改）：

- `SKILL.md` Pattern OO：3 處 code block（row 格式識別符 / 三口徑驗證 / per-section count）
  + AA / NN 對照表 2 列 → 全部改為 strict 口徑
- `SKILL.md` Pattern OO：加「寬鬆條件為何錯」警示框
- `SKILL.md` 新增 **Pattern RRRR** 段落
- `references/skill-index-script-bugs-2026-07-13.md`、`skill-index-false-drift-2026-07-22.md`
  （2 處）、`skill-index-2026-12-09b-session.md` → **recipe 直接改正**
- `references/skill-index-corruption-patterns.md`、`skill-index-false-clean-pattern.md`
  → **recipe 直接改正**
- 7 個歷史 session 記錄（`2026-07-07` / `07-08` / `07-23` / `07-24` / `07-27` / `07-30` / `09-23`）
  → **加 2026-12-11 更正 banner**（保留歷史記錄原文，**不改寫過去的 run log**）

**修正後實測**：**actual 766 = Summary 766 = Category Map sum 766**，per-section 8 個全部 ✓，diff = 0。

### ★ Pattern SSSS-3：文件裡的 bash snippet 含真實語法錯誤 —— 照抄會直接 SyntaxError

**觸發**：按 Pattern EEEEE 的「雙向比對（可複用）」段落**逐字執行**，得到：

```
File "<string>", line 3
    lines=open('docs/Skill_Index.md').read().split('
                                                   ^
SyntaxError: unterminated string literal (detected at line 3)
```

**根因**：該段落用 `python3 -c "..."`（雙引號）包一段含 `split('\n')` 的 Python，
`python3 -c` 的引號解析讓 `\n` 變成**真實換行字元** → 未終止字串常數。

**另一個同型缺陷**：該 snippet 還用了**寬鬆 regex**（`'SKILL.md' in l`）→ 即使語法修好，
結果也會多算 Category Map 那一列（Pattern RRRR）。

**修法**：`python3 -c "..."` 改成 **heredoc**（`python3 - <<'PY' … PY`），
heredoc 內**不做任何 shell 引號轉義**。已套用到：
- Pattern EEEEE 雙向比對段落
- Pattern NN「每次驗證口徑的標準流程」段落（該段另含 `\"` 轉義，同樣會壞）

**通則**：

> **文件裡的程式碼片段必須「可執行才算數」**。
> 語法壞掉 → 照抄的人拿到 `SyntaxError`；
> **語法好但邏輯錯 → 照抄的人拿到「看似合理的錯誤數字」** —— 後者更危險。

**預防（已實作）**：新增 `scripts/verify-doc-snippets.py`，把「文件壞掉」變成可機械偵測的事：

```bash
python3 ~/.hermes/skills/neat-freak/scripts/verify-doc-snippets.py
```

它做三件事：
1. 抽出全部 ```python block 做 `compile()` → 分別報 `SYNTAX_ERROR` 與 `FRAGMENT`
2. 抽出含 `python3 -c` 的 bash block 檢查引號結構 → 報 `BASH_QUOTE_HAZARD`
3. 掃描寬鬆 row-count recipe → 報 `LOOSE_ROW_RECIPE`（**Pattern RRRR 的 regression guard**）

本輪實測（修正後）：`85 fenced blocks (30 python) / 3 findings (0 real, 3 fragment)` → **CLEAN**。
3 個 fragment 是「縮排的程式碼摘錄」（非完整程式），**不是錯誤**，分開歸類以免噪音淹沒真問題。

> 附帶修掉 verifier 自身的 2 個 bug：
> ① fence 解析用「找下一個 ```」會把**結束 fence 當成新 block 的起點** → python block 被整批跳過
> （修正前報 `0 python`，修正後報 `30 python`）；
> ② LOOSE_RECIPE 掃描原本掃全文 → 會誤報「刻意展示錯範例」的教學段落；
> 改成**只掃 fenced block 內**，並提供 `nf-allow-loose` 標記逃生門。

## 本輪量測值

### Vault（`~/Documents/Pigo_Obsidian`）
- branch `main`，`origin/main...HEAD` = **0/0**（較上輪 2/0 已同步）。
- 工作樹 **109 untracked + 7 M**（全為併發 job 寫入：x-note 批次 / KAW intake / llm-wiki 分類）。
- stash **3 筆完整保留**（`news-20261207-wip` / `x-agent-20261204-index-wip` / `rebase-wip-20261201-1323`）。
- `LC_ALL=C git fsck --full` → **22 dangling**（14 commit / 6 tree / 3 blob），**missing = 0**（不清理）。
- 磁碟 **77G avail (64%)**。
- **上輪的 2 筆 staged deletion 已落地為 commit `de29d6da1`**（finance-cron 路徑）→
  兩檔在工作樹與 HEAD 都已不存在；內容仍可從 `20935a8fc` 取回（`git cat-file -e` 驗過）。
  **第二筆（SUOHA_AI）全 vault 無第二份** → 刪除是**內容淨損失**，但**無死鏈**
  （全 vault index 均無指向該路徑）。第一筆（Khazix0918）疑似與
  `2026-12-08_x-note_Khazix0918_213012_百倍目標與多模型驗證.md` 同源但 md5 不同 → 需人工裁決。
- 併發寫入者：**2 個 omp 行程** cwd = Vault → 依既有通則**本輪未對 Vault 做任何 commit**。

### Memory 三軌
- `P0-core.md` → canonical ↔ Agent repo **IDENTICAL**（md5 `ab3f10a6…`）。
- `P2-30days.md` → **IDENTICAL**（md5 `1e301a99…`）。
- `P1-90days.md` → canonical 1,965 B / 36 行 vs repo 2,920 B / 46 行
  → **Pattern MMMM 的設計**（repo = 兩主機並陳超集），**本輪不覆寫**。

### Skill 一致性 / 索引口徑
- `sync-check.py` → **CLEAN / exit 0**（含 5 份副本檢查）。
- `skill-index-check.py` → **ALL CLEAN (7/7)** / **766 rows** / 8 sections / api_key **32+197+537**。
- `verify-patch.py` → Summary **MATCH** / Per-section **ALL CLEAN (8 sections)**。
- 獨立三口徑（**修正後 strict 口徑**）→ actual **766** = Summary **766** = Category Map sum **766**。
- `verify-doc-snippets.py`（新）→ **CLEAN**（0 real findings）。
- 雙向比對（**修正後**）→ disk-only **1**（`skills/.archive/frontend-design-2026-12-01/...`，
  屬 archive 區，`generate_index_rows.py` 的 `EXCLUDED_DIRS` 已排除 `.archive` → **非缺口**）
  / index-only **0**。
- SKILL.md **五份** md5 全等 `08d915f2…`；references **152 × 3 棵樹**（內容 byte-identical）。

### 索引重建 round-trip
- 本輪**未重跑**（上輪 12-10c 已驗證 byte-identical；本輪索引零修改 → 重跑無新資訊）。

### Vault 掃描 / cron / backup
- `nf-prefix-repair.py --plan` → **19,717 檔 / 0 needing repair**。
- `vault-link-audit.py` → **A=5**（12-02 歷史爭議）/ **B=0 / C=0**。
- OpenClaw cron：本 job（neat-freak）**上一輪 `last_status=error`** ——
  原因是 **MiniMax token plan 額度用盡（402 billing）**，非 skill/binding 問題（對照 Pattern JJJJ）。
- backup tarball **8 份**，最新 `hermes-backup-20261211_000054.tar.gz`（今日凌晨已產出）。

## 未處理
- **Agent repo 與 OpenClaw workspace 的 commit 尚未 push**（本 job 規則：commit 後待檢查再推）。
- **Vault SUOHA_AI 筆記內容淨損失**（無第二份）→ 需 Pigo 裁決是否從 `20935a8fc` 復原。
- **AMBIG 388**（Agent repo tree）—— 真值，非本輪新增；其中 3 組 active-tree 真碰撞
  （`aihot` / `punk-avatar` / `punk-cover`）已確認**無 cron 綁定** → 實務風險 0。
- `01-disk-inventory.json` 快照仍停在 2026-08-24（架構決策待裁決，stale guard 已上線）。
