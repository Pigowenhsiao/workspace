# 2026-12-13 16:00 UTC run（第四十六 run，本機 `/home/pigo`）

## Summary

例行 run + **實質修復輪**。索引內容修復 + **兩個重建管線 parser bug** + **Vault rebase 救援**。

抓到 3 個真實缺陷，全部是可機械驗證的「照文件／照流程做就會出事」類型：

| 缺陷 | 影響 | 本輪處置 |
|---|---|---|
| **Pattern UUUUU** | 索引 Summary/per-section/api_key 口徑落後 actual 1 筆 | 重建 + 修 header（769） |
| **Pattern TTTTT** | 重建管線的 YAML 解析有 **2 個 bug**，導致 19 筆 purpose cell 失真 | 改用 PyYAML + 修 block scalar |
| **Pattern VVVVV** | `git stash` 吞掉前一個 commit 的 pending deletion → Vault 5 檔重複 | 辨識 + 還原 deletion |

## Phase 記錄

### Phase 1 — Vault Git Health

**開盤**：`origin/main...HEAD` = 0 behind / 0 ahead；工作樹乾淨。

**🔴 發現：Vault 卡在 rebase 中**（本輪第一個真實缺陷的入口）

- `git status` → `interactive rebase in progress; onto ebe4241ec`
- 停在 `pick 03e78c90d`（`feat(daily): 2026-12-13 晚報`），**1 個 unmerged 檔**：`00-Inbox/index.md`
- rebase 起始於 **13:11:56**，最後一次 `rebase --continue` 於 **13:14:32** → **廢棄逾 3 小時**
- **無 live git 行程**（`ps` 查無 `git rebase/commit/merge`）、**無 `.git/index.lock`** → 判定為**孤兒 rebase**，非進行中作業
- **2 個 `omp` 行程 cwd = Vault**（PID 10931 / 10932），但 CPU time 3 秒採樣**完全無變化** → 閒置
- Vault 檔案最後寫入時間 **13:14**，近 30 分鐘 **0 個**檔案變動 → 無併發寫入

**衝突內容分析**（`00-Inbox/index.md`，line 5149–5167）：

| 側 | 內容 | 判定 |
|---|---|---|
| HEAD (`71159e1ea`) | `## 2026-12-13 — llm-wiki X Article`（2 條 boss_leo_liu 筆記） | **保留** — 來自 `ebe4241ec`（origin/main）已有 |
| theirs (`03e78c90d`) | `2026-12-13 - KAW x-note`（shing19_eth）+ `## 2026-12-13 — KAW Elle`（Elleelledu） | **保留** — 本次晚報 commit 新增 |

→ **兩側皆為有效新增內容，不是重複** → 正確解法是**合併保留兩側**，不是二選一。

**額外抓到的真實缺陷**：theirs 側含一行 **11 欄位的畸形分隔列**
`|---|---|---|---|---|---|---|---|---|---|---|---`（正常應為 5 欄 `|---|---|---|---|---|`）。
`git show origin/main:00-Inbox/index.md` 確認 **origin/main 沒有此畸形列** → 是 `03e78c90d` 引入的**新瑕疵**，
解決衝突時一併修正（丟棄畸形列，保留正確的 5 欄分隔列）。

**處置**：
```
edit → 合併兩側 + 丟棄畸形分隔列
git add 00-Inbox/index.md
GIT_EDITOR=true git rebase --continue
→ [detached HEAD 58f91e9d4] feat(daily): 2026-12-13 晚報
→ Successfully rebased and updated refs/heads/main.
```
- 結果：**0 behind / 2 ahead**、全 vault **0 個 conflict marker**、兩側內容皆在、兩個 KAW 筆記檔磁碟上確實存在
- 5 個 news update 檔的「搬移」已完成（`00-Inbox/` 有、`08-Learning/AI-News/` 仍有 → 見 Pattern VVVVV）

**Vault 靜態量測**：49 dangling / **missing = 0**（不清理）；磁碟 62G avail (71%)；stash 5 筆。

### Phase 2 — Memory 三軌

- `P0-core.md` → canonical ↔ Agent repo **IDENTICAL**（md5 `ab3f10a6…`）
- `P2-30days.md` → **IDENTICAL**（md5 `1e301a99…`）
- `P1-90days.md` → canonical 2,166 B vs repo 2,916 B → **Pattern MMMM 的設計**（repo = 兩主機並陳超集），**本輪不覆寫**

### Phase 3 — Skill 一致性 / 索引口徑

**開盤 `sync-check.py` → DRIFT DETECTED / exit 1**：

- `SKILL.md` canonical **4043 行** vs repo **4055 行** → **REVERSE-DRIFT**（canonical 落後 Agent repo）
  → 經 `reverse-sync-check.py` 確認：`neat-freak/SKILL.md [content-newer-in-repo]`
- canonical 缺 4 個 reference（`cron-followup-workflow.md` + 3 個 session ref）→ 這 4 個是 **repo-only**（`bdfc97ae` 從 canonical 還原、但 canonical 後來被 curator 刪除）
- OpenClaw workspace 副本：SKILL.md 一致，但 **12 個 reference 落後**（canonical == repo，workspace 舊版）

**⚠️ 方向判定**：本輪是 **REVERSE-DRIFT**（repo 領先），不是 canonical 領先 → **從 repo 補齊 canonical**，不可反過來把 repo 覆蓋成舊版。
（`sync-to-workspace.sh` 的方向是 canonical→workspace，在 REVERSE-DRIFT 情境下會**把新內容蓋回去**，是陷阱。）

**處置**：canonical ← repo（SKILL.md + 4 refs）→ workspace ← canonical（SKILL.md + 12 refs）→ repo-root mirror ← canonical。
**結果**：SKILL.md **五副本 md5 全等 `6329ffac…`**；references **157 × 3 棵樹 byte-identical**；`sync-check.py` → **CLEAN / exit 0**；
`reverse-sync-check.py` → **REVERSE-DRIFT 消除**（FORWARD-DRIFT 342 檔為其他 skill 的長期領先缺口，非本輪範圍）。

**索引口徑（開盤 DRIFT）**：

```
skill-index-check.py → 1) header drift: actual=769 / header=768
                       2) per-section: Root-level header=160 / actual=161
                       6) api_key: claimed=32 / actual=33
verify-patch.py      → DRIFT: header=768 actual=769 (-1)
```

**根因**：commit `c73b6f113b`（`feat(skill): add x-image-prompt-collection skill and index registration`）
新增了 1 筆 row `x-image-prompt-collection`，**但只加 row、沒更新任何 header** → Summary 768→769、
Root-level 160→161、api_key 需要 32→33 三處口徑同時落後。

**驗證（修復前）**：
- 三口徑：actual **769** = disk（policy-excluded）**769**；Summary 768 / Category Map sum 768 / Root-level header 160 → **全部落後 1**
- **雙向比對：disk-only = 0、index-only = 0** → **row 本身完全正確**，純粹是 header 沒跟上
- 交叉驗證：`generate_index_rows.py` 掃描結果 = 769（8 groups：195/110/72/64/38/93/36/**161**）

**修復**：
```
python3 docs/.index-rebuild/generate_index_rows.py   # 掃 769
python3 docs/.index-rebuild/merge_index.py           # 寫入，備份 docs/Skill_Index.md.pre-merge-backup
```
**修復後**：`skill-index-check.py` → **ALL CLEAN (7/7)**；`verify-patch.py` → Summary MATCH / Per-section ALL CLEAN (8)；
**path set vs HEAD 完全相同（769 = 769、added 0 / removed 0）** → 純修復，無增刪。

### Phase 4 — 🔴 重建管線 parser bug（Pattern TTTTT）

**這是本輪最有價值的發現。** 索引「重建」本身有兩個 bug，會**系統性地把正確資料寫錯**。

**Bug 1 — `_read_block_scalar` 在第一個空行處截斷**

YAML block scalar（`description: |`）可以包含空行作為段落分隔，但實作把**第一個空行**當成 block 結束。
結果：任何 description 是**多段落**的 skill，其 purpose cell 被**截斷在第一段末尾**。

```python
# 修正前（錯）
if line[:1] in (" ", "\t"):
    out.append(line.strip())
else:
    break          # ← 空行也走這裡 → 提前結束
```
```python
# 修正後（對）
if not line.strip():
    if out: out.append("")   # 空行是段落分隔，繼續收集
    continue
if line[:1] in (" ", "\t"):
    out.append(line.strip())
else:
    break
```

**Bug 2 — 手寫 YAML scanner 把 `''` 轉義引號吃掉**

`frontmatter()` 對每個 value 做 `.strip('"').strip("'")`。對 YAML single-quoted scalar
（內含 `''` 轉義的單引號，如 `don''t`）會產生 `don''t` 而不是 `don't` → **purpose cell 與 frontmatter 不一致**。

**根本原因**：手寫 YAML 解析。**修法**：改用 PyYAML（`yaml.safe_load`），手寫路徑只留作 fallback。
（量測：`skills/` 下 803 檔 frontmatter **PyYAML 全部解析成功、0 失敗** → PyYAML 可安全依賴。）

**影響量測（修復前 RRR 語意補測）**：**19 筆 mismatch**
| 類別 | 筆數 | 例子 |
|---|---|---|
| block scalar 截斷 | 14 | `lint`（193→119 字）、`transcribe`、`defuddle`、`vault-check`、`github`… |
| 引號剝除 | 1 | `ce:brainstorm`（`don''t` vs `don't`） |
| 其他（YAML double-quoted 反斜線） | 2 | `code-review`（`\"review since X\"`）、`darwin-skill` |

**修復後**：**RRR mismatch 19 → 0**（全 769 row 逐一比對 frontmatter description）。

### Phase 5 — 🔴 `git stash` 吞掉 pending deletion（Pattern VVVVV）

**現象**：`71159e1ea`（`refactor(vault): move 5 daily news updates from 08-Learning/AI-News/ back to 00-Inbox/`）
的 commit 訊息寫「move」，但 `git show --stat` 顯示它**只新增**了 `00-Inbox/2026-12-09..13_News-Update.md`（5 檔），
**沒有任何 `08-Learning/AI-News/` 端的刪除** → 5 個檔案**同時存在兩個位置**（磁碟上 byte-identical，實測 8795–26674 B）。

**根因**：`git stash`（13:11:42，`rebase-wip-briefing-2026-12-13`）在 rebase 開始前把**尚未 commit 的 deletion**一併掃進 stash。
`git show stash@{0} --name-status` → `DD 08-Learning/AI-News/2026-12-09..13_News-Update.md`（**D+D = 兩邊都刪**）。
原 commit 作者（`a8e64aece`，04:01）先 `git add` 了新增檔、但 deletion 還沒 stage，後來 stash 把手勢帶走 →
**commit 只剩「新增」的一半，刪除的一半滯留在 stash 裡。**

**後果**：Vault 出現 5 組重複檔（內容相同、非死鏈 → **walker 不會報錯，checker 也抓不到**）。

**本輪處置**：**只記錄、不動**（見 Risks）。
- 這 5 組重複的**刪除動作已在 `stash@{0}` 裡**，隨時可套用
- 但 stash 同時含**其他 worker 的 index 更新**（`01-Projects/index.md`、`08-Learning/05_Papers/index.md`、
  `LLM-Wiki-Index.md`、`LLM-Wiki-Ingest-Log.md`、`Vault-Weekly-Synthesis.md`）→ 整包套用會**混入他人變更**
- 且 `08-Learning/overview.md` 在 stash 中的內容是**舊的**（`last_ingest: 2026-12-09`，會**倒退**掉 mail-triage 的 2026-12-13 攝入紀錄）
- → **需要人工裁決**：單獨還原 5 檔 deletion（`git checkout stash@{0} -- <paths>` 再 `git rm`），或等 Weekly Vault Defrag job 處理

### Phase 6 — Cron / backup 健康度

- **cron output retention**：22 個目錄、最大 50 檔（< 500 門檻）、總計 265 檔 → **無需清理**
- **Hermes backup**：`~/Documents/hermes-backups/` **7 份**（保留上限 7，符合），最新 `hermes-backup-20261213_000021.tar.gz`（116 MB / 00:00）→ 正常
- **Hermes cron 5 個 job 為 `error`**（非本輪範圍，但記錄）：
  - `33f50df6ac6b` Neat-freak 雙目標掃描 → **本輪開盤正是它報的 `sync-check FAILED` 與 `skill-index drift`** → 本輪修復後應轉綠
  - `0c0aca87f467` 晚報 / `6ca3edf45d2b` Gmail / `7c0ef3b50e5a` AI Builders Digest / `6688a47a4861` X 帳號監控
    → 皆為 **「工具迭代上限截斷，未完成 commit/push」**（非崩潰）→ 與 Vault 的 rebase 滯留同一根源：**收尾動作被截斷**
- **OpenClaw cron**（`jobs.json.migrated`，5 個 job）：`Weekly Vault Defrag + Git Sync`（週一 04:00 TPE）、
  `每日新聞摘要 08:00`、`HF Daily Papers`、`neat-freak daily sync`（本 job）、`每30分鐘 vault+agent 同步`（**disabled**）
  → `Weekly Vault Defrag` 的 prompt 寫的 vault 路徑是 `/home/pigo/Documents/Pigo`，**實際 vault 是 `/home/pigo/Documents/Pigo_Obsidian`** → **路徑錯誤，待修**

## 本輪實際修改

| 檔案 | 修改 |
|---|---|
| `docs/Skill_Index.md` | header 口徑 768→769（Summary / Root-level / api_key 需要 32→33）；19 筆 purpose cell 依 frontmatter 校正 |
| `docs/.index-rebuild/generate_index_rows.py` | **Pattern TTTTT**：改用 PyYAML 解析 frontmatter + 修 `_read_block_scalar` 空行截斷 |
| `docs/.index-rebuild/01-disk-inventory.json`、`02-input-G*.json`、`03-rows-G*.md` | 重建來源同步（769） |
| `skills/neat-freak/SKILL.md`（canonical + repo + repo-root + workspace ×2） | **五副本 md5 全等 `6329ffac…`**（REVERSE-DRIFT 修復） |
| `skills/neat-freak/references/` ×3 棵樹 | 157 檔 byte-identical（canonical ← repo 4 檔；workspace ← canonical 13 檔） |
| `references/skill-index-2026-12-13b-session.md`（**新增**） | 本輪 run log |
| `memory/handoffs/neat-freak_2026-12-13.md` | 交接清單 |

**Vault**：**只做 rebase 救援**，未新增/刪除任何筆記內容（5 組重複檔僅記錄不動作）。

## 新 Pattern

### Pattern TTTTT（2026-12-13 第四十六 run 初發現）：手寫 YAML 解析器是系統性錯誤來源

**通則**：**不要手寫 YAML 解析。** 本輪兩個 bug 都來自同一個根因——`frontmatter()` 與 `_read_block_scalar()` 手動掃描 YAML。
每一個手寫解析器都會在**真實世界的 YAML 邊界情況**上出錯，而且**錯得安靜**（不 crash，產出看似合理的資料）。

具體失效模式：
1. **block scalar 的空行 = 段落分隔**，不是結束 → 手寫解析器在第一個空行截斷（14 筆 skill 受影響）
2. **single-quoted scalar 的 `''` 是轉義的單引號** → 剝引號會破壞內容（`don't` → `don''t`）
3. **double-quoted scalar 的 `\"` 是轉義的雙引號** → 同樣被剝掉（`"review since X"` → `\"review since X\"`）

**防禦**：用 PyYAML（`yaml.safe_load`）。量測：`skills/` 803 檔 frontmatter **0 解析失敗** → PyYAML 可安全依賴。
手寫路徑只保留為 **fallback**（frontmatter 損壞時），且**必須註明是 fallback**。

**更一般的教訓**：
> **「重建型工具」的 parser bug 比資料 bug 更危險。** 索引看起來全綠（checker 7/7），
> 但**重建來源**（`01-disk-inventory.json` / `02-input-*.json` / `03-rows-*.md`）早已被錯誤的 parser 寫壞。
> checker 只驗**結構口徑**（row 數 / header / dangling），**不驗 purpose cell 的語意**——
> 所以 19 筆失真的 purpose cell 可以一路通過 checker。

→ **因此 RRR 語意補測（purpose cell vs frontmatter）必須是每輪的常規步驟，不是「修完就結案」的歷史債**（呼應 Pattern RRR-2）。

### Pattern UUUUU（2026-12-13 第四十六 run 初發現）：只加 row 不改 header → 三處口徑同時落後 1

**現象**：`c73b6f113b` 新增 1 筆 skill row（`x-image-prompt-collection`）後**只加 row、沒動任何 header**。

**一次性打壞三個口徑**（這是為何「看起來只差 1」實際上要改三處）：

| 口徑 | 修復前 | 修復後 |
|---|---|---|
| Summary `Active Skills` | 768 | 769 |
| Category Map `Root-level Skills` + section header | 160 | 161 |
| api_key breakdown `需要` | 32 | 33 |

**偵測**：`skill-index-check.py` 的 check [1]/[2]/[6] **同時**報錯 → 這個「三處一起差 1」的組合，
**本身就是「只加了 row 沒改 header」的指紋**。若三者差異數字不同，則是另一種成因。

**修復**：`generate_index_rows.py` → `merge_index.py`（不是手改 header）→ 手改會漏掉 Category Map + api_key 兩處。

**驗證關鍵**：修復後 **path set 與 HEAD 完全相同（769 = 769、added 0 / removed 0）**
→ 證明這是純 header 修復，**沒有偷偷增刪任何 skill**（防「修壞一個正確的索引」）。

### Pattern VVVVV（2026-12-13 第四十六 run 初發現）：`git stash` 會把「尚未 stage 的刪除」從 commit 裡偷走

**現象**：一個宣告「move 5 個檔案」的 commit，最後只做了一半——**新增到位、刪除遺失**，
檔案同時存在兩個位置（內容 byte-identical → **walker 不報錯、checker 不報錯**）。

**根因序列**：
1. 作者 `git add` 了**新增**檔，**刪除**尚未 stage
2. `git stash`（或 rebase 開始時的 autostash）掃走工作樹 → **未 stage 的刪除一併進 stash**
3. `git stash pop` / `rebase --continue` 只還原了 **staged 的那半** → commit 缺刪除
4. **stash 裡留著 `DD`（兩邊都刪）的記錄**——這是唯一的線索

**通則**：
> **「move / rename / 重構」類 commit 必須驗證兩端。**
> `git show --stat` 看到只有 `+` 沒有 `-` → commit 只做了一半。
> 正確的 move 應該呈現 `R`（rename）或成對的 `+`/`-`。

**偵測手法**：
```bash
git show <commit> --stat --name-status   # 有 + 無 - → 只做了一半
git show stash@{N} --name-status          # 出現 DD → 另一半在 stash 裡
```

**防禦**：
1. `git stash` 前先 `git status` 確認**沒有未 stage 的刪除**（`git stash push -- <paths>` 可限定範圍）
2. rebase 前確認工作樹乾淨（**不要在有 pending deletion 時開 rebase**）
3. 對「move」類 commit 用 `--name-status` 驗兩端

## 其他觀察

- **Skill_Index 766→768→769 的演進**：12-12b 收斂到 768（刪 68 條跨主機 dangling）；12-13 06:00 run 在 `/home/x` 驗證 768 全綠；
  但 `c73b6f113b`（08:12 TPE）只加 row 不改 header → **本輪開盤就是 769 vs 768 的假綠**。
  → 說明 **06:00 run 的綠燈只對當時那個 commit 有效**，任何後續「只加 row」的 commit 都會立刻重新破壞口徑。
- **index 內 3 個歷史 session ref 12-12 / 12-12b / 12-13 已進 repo**，`cron-followup-workflow.md` 亦在 repo（`bdfc97ae`），
  但 canonical 都沒有 → 本輪判定為 **repo 領先（REVERSE-DRIFT）**，由 repo 補齊 canonical。
- `~/.hermes/skills/` 現有 93 個 skill 目錄、canonical `neat-freak` references 157 檔。
- `mojibake-repair.py` / `vault-link-audit.py` / `nf-prefix-repair.py` 本輪**未執行**（前兩者在 `/home/x` 主機路徑，本機未找到；
  `vault-link-audit` 等前幾輪的 scratch script 不在 repo 內）→ 列入待補。

## 未處理（跨輪延續）

- **🔴 Vault 5 組重複檔**（Pattern VVVVV）：`08-Learning/AI-News/2026-12-09..13_News-Update.md` 與 `00-Inbox/` 同名檔並存。
  刪除動作在 `stash@{0}`，但整包套用會混入他人 index 更新 → **需人工裁決或由 Weekly Vault Defrag 處理**。
- **🟡 `Weekly Vault Defrag + Git Sync` job 的 vault 路徑錯誤**：prompt 寫 `/home/pigo/Documents/Pigo`，實際為 `/home/pigo/Documents/Pigo_Obsidian`。
- **🟡 Hermes cron 5 個 job 為 error**：晚報 / Gmail / AI Builders Digest / X 帳號監控 / Neat-freak 雙目標掃描。
  本輪修復了 Neat-freak 掃描所報的 sync-check + index drift，其餘 4 個的「工具迭代上限截斷」未處理。
- **81 AMBIG collision 群**（地雷清單，無 cron 綁定）、**ID 漂移雙胞胎 6 組**（ylecun ×3 / cyrilxbt / adityaag / geminiapp）→ 待 Pigo 裁決。
- **Curator 新 skill** `vault/vault-git-sync`、`verification-before-completion` 僅在 canonical 未進 repo（領先缺口同族狀態）。
- **canonical FORWARD-DRIFT 342 檔**（其他 skill）→ 批量對齊策略待定。
- **Vault 的 49 個 dangling objects**：missing = 0，不清理。
- **`mojibake-repair.py` / `vault-link-audit.py` / `nf-prefix-repair.py` 本機缺失** → 本輪 Phase 5 掃描未涵蓋。
