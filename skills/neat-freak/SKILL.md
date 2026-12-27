---
name: neat-freak
description: >
  會話結束後的知識庫終極大整理——用龜毛級的標準審視專案檔案（CLAUDE.md、README.md、docs/）
  和 Agent 記憶，確保專案知識不會隨著時間腐爛。當使用者說：
  "sync up"、"tidy up docs"、"update memory"、"clean up docs"、"整理文件"、"整理一下"、
  "更新記憶"、"同步一下"、"收尾"、"這階段做完了"、"新人能直接上手"、
  或任何暗示開發里程碑需要知識同步的句子，就觸發這個 Skill。
  使用者反映檔案過期、記憶衝突、或需要交接給隊友或接手 Agent 時也觸發。
  單獨說「整理」或「tidy」但有開發上下文也算——不要漏觸發。
  跨平台通用：Claude Code、OpenAI Codex、OpenCode、OpenClaw 皆可使用。
---

# 龜毛工程師 — 知識庫整頓 Skill

## Description


會話結束後對專案文件與 Agent 記憶進行全面審查與同步，確保專案知識不會過期或遺漏。
適用於：使用者在開發現場說「同步一下」、「整理文件」、「更新記憶」、「收尾」等階段性整理指令時；
或文件出現過期、記憶衝突、需交接給隊友或接手 Agent 的情境。
核心價值：讓知識體系每一層（記憶、CLAUDE.md/AGENTS.md、docs/）都跟得上程式碼變化。

> **跨平台 Agent Skill** — Claude Code · OpenAI Codex · OpenCode · OpenClaw 通用。
> 遵循開放 Agent Skill 規範。

## Cron 調用方式


**正確路徑：`neat-freak`**（bare name，無前綴）

> ⚠️ 2026-07-17 教訓：cron 錯誤配置 `skills=[hermes/neat-freak]`（錯誤前綴）導致 skill 載入失敗，出現「Skill(s) not found and skipped」警告後直接跳過。`~/.hermes/skills/` 下沒有 `hermes/` 子目錄。正確值是 `skills=[neat-freak]`。

**路徑衝突已解除（2026-10-26 修復）**：過去 bare name `neat-freak` 同時匹配 `~/.hermes/skills/neat-freak/`（canonical）與 `~/.hermes/skills/productivity/neat-freak/`（過期副本），`skill_view(name='neat-freak')` 直接回 `Ambiguous skill name`，導致 cron 每次都報「Skill(s) not found and skipped」。**過期副本已移除**（內容與 canonical byte-identical，備份於 `~/.hermes/cache/scratch/removed_prod_neatfreek_20261026_2350`），bare name 現在正確解析到 canonical。

驗證方式：
```bash
python3 -c "
import sys,os; sys.path.insert(0, os.path.expanduser('~/.hermes/hermes-agent'))
from tools.skills_tool import skill_view
print(skill_view(name='neat-freak')[:120])
"
```

⚠️ 但 `~/.hermes/skills/productivity/` 下還有 15 個與 top-level 同名的重複 skill（aihot, brave-search, weather, vault-knowledge, obsidian-cli 等），同樣會造成該 15 個名稱的 ambiguity。**若哪個名稱報 ambiguous，重複來源就是 `productivity/<name>`。**

## 腐蝕圖譜（Corruption Map）


維護過程中發現的陷阱，按發現日期編號。**每次執行 Skill 都必須重讀這份圖譜**，不能只靠記憶。

### Pattern A–G：Skill_Index.md 腐敗（2026-05-12 初發現）

1. **YAML multi-line description（`description: |`）split 取不到內容**
2. **修復後 pipe 未轉義導致 cell 再次錯位**（7 cells 而非 6）
3. **路徑基底搞錯**（index 路徑相對於 `docs/`，但技能本體在 Agent 根目錄）
4. **Per-section header drift**（每增刪 skill 只更新 Summary 數字，14 個 section header 全落後）
5. **check_per_section_drift 的 dict 被 int 覆蓋**（script logic bug，每次最後一個 section 才爆）
6. **`git status --short` 不顯示 staged deletion**，workspace pollution 移除後誤判工作樹為乾淨
7. **Python 3.13 `re` 模組語法迴歸**：`\\.+` subpattern 在 character class 後導致 `re.PatternError`，crash 而非只給錯誤結果（2026-05-13）

### Pattern N（2026-05-18）：Dangling 路徑可能已過時

26. **靜態 dangling 清單與 index 實際路徑可能不一致**。腐蝕圖譜記錄的 dangling paths 是在某個時間點驗證過的，但 skill 目錄會搬家、重命名。`darwin-skill` 的真實路徑是 `../openclaw-imports/darwin-skill/`，而腐蝕圖譜清單裡的路徑是 `../skills/darwin-skill/`——因此該 row 未被移除。

    **預防**：在套用 dangling removal 前，先 grep index 找出「index 中有但磁碟上無」的 actual paths，再與腐蝕圖譜清單比對。不要假設清單涵蓋所有 dangling。

27. **口徑修復順序不對會導致二次修正**。若先修 Summary header 再 count actual rows，會因為 dangling 未移除而得到錯誤的 correct value，導致要重新修正。**正確順序**：移除 dangling rows → 重新 count actual rows → 以 actual 值為準修正 Summary → 修正 per-section headers。口徑 drift 是連鎖反應，修完一項必須重跑 script 確認全面乾淨。典型案例：Summary 修到 580 後，Learning header 才暴露 actual=21 vs header=20 的問題。

### Pattern H：雙軌結構混淆（2026-05-14）

8. **Skill 的雙軌結構混淆**：當 `neat-freak` 同時存在於 `~/.hermes/skills/neat-freak/`（canonical）和 `~/Documents/Agent/skills/neat-freak/`（workspace sync copy）時，`git diff` 顯示 `create mode` 的檔案可能是**正常 sync restore**，不是 workspace pollution。誤判會導致錯誤地刪除正當的 restore commit。

   **完整判斷徑（已實戰驗證）**：
   ```bash
   # Step 1：確認 canonical 和 workspace sync copy 的完整目錄結構
   ls ~/.hermes/skills/neat-freak/
   ls ~/Documents/Agent/skills/neat-freak/

   # Step 2：每個 subdirectory 獨立比較
   # references/ — 逐檔比對
   # scripts/ — 逐檔比對（注意：script 不在 linked_files 清單裡，需主動檢查）
   # agents/ — workspace 有但 canonical 無 → 確認 origin 再決定是否刪除

   # Step 3：應用修復
   # 少於 canonical 的目錄 → 從 canonical 拷回
   # 多於 canonical 的目錄 → 逐檔問：是 legitimate workspace addition 還是 script 誤寫入？
   ```

   **實測案例（2026-05-14）**：
   - `skills/neat-freak/scripts/` 在 workspace 為空 → 從 canonical 還原 `skill-index-check.py`
   - `skills/neat-freak/agents/openai.yaml` 在 workspace 有但 canonical 無 → 確認 origin/main 有後接受，不砍
   - **不要**因為 `git diff --stat` 看到 `create mode 100644` 就說「這是污染」——這可能是正常 restore

9. **`sync-check.py` 只測目錄存在，不測內容一致**（2026-05-17）— `sync-check.py` 只比對「workspace 多了哪些檔案 / 少了哪些檔案」，但**不比較既有檔案的內容差異**。若 canonical 的 script 已被修改（ 如增加 Pattern L 修復），workspace copy 的同名檔案會被當成「存在」而通過檢查，但內容已落後。**每次 restore 都必須人工 `diff` 確認**：
   ```bash
   diff ~/.hermes/skills/neat-freak/scripts/<file> ~/Documents/Agent/skills/neat-freak/scripts/<file>
   ```
   若有差異，以 canonical 為準覆蓋 workspace copy。

### Pattern I：Git 操作陷阱

10. **Branch divergence + `git stash` 組合陷阱**（2026-05-14）— 當 `Your branch and 'origin/main' have diverged` 且有 staged-only 檔案時，`git stash` 會把 staged commit 節點和 stash 棧都搞亂；`git stash pop` 如果有 conflict 會把 WIP 狀態留在分支上。症狀：`git status --short` 乾淨但 `git stash list` 有東西。正确做法：先解決 divergence 再做 stash。

11. **`git ls-files --error-unmatch` 的虛假信心陷阱**（2026-05-14）
12. **`git checkout --theirs` 會同時抹掉 conflict markers 和 stashed 內容**（2026-05-14）
13. **`git add -A` 在大型 workspace 的沉默 staging 陷阱**（2026-05-14）— 在包含數百個 skills 的 workspace（如 `~/Documents/Agent/`）中，`git add -A` 會把所有 unstaged 變更包含進 staging area。若直接以為工作樹乾淨就跳過 commit 會丟失刪除。正確：先 `git status`（非 `--short`）確認 staging 狀態。
14. **`git ls-tree` vs `ls` 路徑不一致陷阱**（2026-05-15）— `git ls-tree origin/main:docs/article-notes/` 輸出空白，但 `ls docs/article-notes/` 有內容且 git 有追蹤。诊断时使用 `git ls-files -- "article-notes/*"` 而非 `git ls-tree`。

### Pattern J：上游截斷覆寫（2026-05-15）

15. **上游內容被 workspace 截斷覆寫** — upstream 版本被截斷後 commit，`git status` 乾淨，需用 `wc -l` 行數比對才能發現。

    **典型案例**：llm-wiki/SKILL.md workspace 版本 251 行，origin 版本 419 行。Workspace 版本缺少 `version: 2.4.1`、完整 vault 路徑、和大部分內容主體。

    **修復**：用 `git checkout origin/main -- <file>` 還原，但**要先 `git diff origin/main -- <file>` 確認差距內容**。

    **驗證**：`wc -l` 比對行數 + `diff <(git show origin/main:<file>) <file>` 確認完全一致。

    **特別注意：Branch divergence 時的 restore 原則**
    - restore 後若 branch 仍與 origin divergence，**不要在解決 divergence 前單獨 commit** 這個 restore——會把 origin 的 canonical 內容「重新引入」到落後的分支
    - **正確順序**：先 merge/rebase 解決 divergence，再一併 commit restore

16. **`diff <(git show X:<file>) <file>` 假性信心陷阱**（2026-05-16）— 當 `<file>` 不存在於 HEAD 時，process substitution 輸出空，diff 全部標為「刪除」，看起來像截斷，實際是檔案根本不在 HEAD。預防：每次 diff 前先 `git show HEAD:<file> > /dev/null` 確認來源端存在。

### Pattern K：Merge / Conflict 陷阱

17. **Merge conflict resolution 方向選錯導致 counts 錯誤**（2026-05-15）— `git merge origin/main` 產生 conflict 後，雙方 Summary counts 都落後於 actual rows，隨便選一邊都導致 drift。修復：先用 script count actual rows，再以實際值為準重算 header，不能選任一 conflict 側。

18. **Skill_Index.md counts drift 會因 branch divergence 累積加速**（2026-05-16）— workspace Summary counts 568，origin 586，落差 18。**在 divergence 未解決前，skill-index-check.py 的口徑只能對 workspace 內部，不能對 origin 比對**。修復順序：先 merge/rebase，再跑 script，最後重算 header。

### Pattern L：Workspace 結構陷阱

19. **`article-notes/` 孤兒目錄陷阱**（2026-05-15）— workspace 根目錄下發現 `article-notes/` 目錄，但 git 中記錄為 `docs/article-notes/`。這是目錄結構與 git 路徑不一致的孤立案例。**不屬於 workspace pollution**（git 有追蹤），但位置混亂會誤導閱讀者。需人工裁決是否正規化。

### Pattern M：Branch Divergence 處置流程缺失（2026-05-17）

23. **Branch divergence 缺乏處置流程** — 腐蝕圖譜記錄了「不要在 divergence 未解決前 stash」，但**沒有說怎麼解決**。這導致執行者只能停住等人工，完全失去了 neat-freak 的自主性。

    **Divergence 分類與處置徑**：
    ```
    git status
    │
    ├─ "Your branch and 'origin/main' have diverged, and have X and Y different commits"
    │   │
    │   ├─ X > Y 且 commit log 顯示架構調整（skill 搬家、跨專案重組）
    │   │   → 傾向 merge --no-ff（保留分支結構）
    │   │
    │   ├─ X > Y 但 commit log 顯示零散修補
    │   │   → 傾向 rebase（拉平歷史）
    │   │
    │   ├─ Y >> X（落後很多）且 origin 有近期大範圍變更
    │   │   → 先 fetch，再 rebase 或 merge（取決於是否在意本地 commits）
    │   │
    │   └─ X 和 Y 都相對少，log 顯示各自獨立事實變更
    │       → merge（或 rebase -i 拆分本地 commits）
    │
    └─ "Your branch is ahead of 'origin/main' by X commit(s)"
        → push 或 rebase -i  squash，取決於是否要保留顆粒度
    ```

    **修復完成後才能繼續 Step 3 的任何 git 操作**（restore、commit 等）。實戰複雜度評估、決策樹、和 abort 後正確重新拉齊流程，詳見 [references/divergence-resolution-workflow.md](references/divergence-resolution-workflow.md)。
    
    **特別注意**：解決 divergence 後，skill-index-check.py 的口徑比對**只對 workspace 內部**，不能對 origin 比對（因為 origin 的 canonical 內容可能已被 upstream 階段性重構）。真正需要拉齊的是 workspace 與 origin 的差距，必須在 divergence 解決後再以 `git pull` 拉齊，並重跑 skill-index-check.py 驗證口徑。

20. **Canonical skill 的 `scripts/__pycache__` 自我污染**（2026-05-15）— canonical `~/.hermes/skills/neat-freak/scripts/` 必須保持乾淨。workspace sync copy 裡的 `__pycache__/` 是執行驗證時產生的 side effect，**不應該 commit 回 upstream**。

21. **`agents/openai.yaml` 存在於 origin/main 但不在 canonical**（2026-05-16）— workspace sync copy 的 `agents/` 目錄裡有 `openai.yaml`（canonical 從未定義 agents/），但 `git show origin/main:skills/neat-freak/agents/openai.yaml` 有內容，這是 origin/main 自己擴充的，不是 workspace pollution。**不能直接刪除**，必須先確認 origin 有無。

22. **OPENSPEC block 陳屍陷阱**（2026-05-16）— `Readme.md` 包含 `<!-- OPENSPEC:START -->` block，引用 `@/openspec/AGENTS.md`，但 `openspec/` 目錄**從未存在於 workspace**（不在 git history、不在磁碟）。跡象：grep "openspec" 有結果但 `ls openspec/` 回 `No such file or directory`。修復：直接刪除該 block。預防：任何 `<!-- XXX:START -->` managed block 都應在刪除前確認 target 目錄是否存在。

### Pattern S：反向干擾——sync-check.py 的「多餘檔案」可能是正當的 tracked content（2026-05-18）

24. **`sync-check.py` 報告 `EXTRA in workspace: agents/` 不一定是污染——可能是 origin/main 的正當擴充**。當 canonical 的 `agents/` 目錄從未定義，但 origin/main 自己擴充了 `agents/openai.yaml` 時，sync-check.py 會把 workspace copy 裡的 `agents/` 標記為 drift（多了），但這是 upstream 的正常內容，不是 workspace 污染。Pattern H 只說「workspace 有但 canonical 無 → 確認 origin」，**但沒有說怎麼確認**。

    **標準確診步驟**：
    ```bash
    # 先確認 canonical 和 workspace 的 agents/ 內容
    ls ~/.hermes/skills/neat-freak/agents/ 2>&1
    ls ~/Documents/Agent/skills/neat-freak/agents/ 2>&1

    # 確認 workspace 的 extra 是否 origin/main 有追蹤
    git -C $WORKSPACE ls-files -- "skills/neat-freak/agents/*"
    # 若有輸出 → 正當 tracked content，保留
    # 若無輸出 → 可能是 script 誤寫入，需進一步確認
    ```
    當 `git ls-files` 確認有輸出，視為正當 sync copy addition，**不要刪除**。

### Pattern Z（2026-05-22 初發現）：三種常見 EXTRA 組合幾乎全是正當 sync content

**觸發**：`sync-check.py` 報告 workspace 比 canonical 多三項：
- `EXTRA in workspace: agents/`
- `EXTRA in workspace: references/Readme.md`
- `EXTRA in workspace: scripts/Readme.md`

**2026-05-20 實戰確診結果**：
- `agents/` — `git ls-files` 確認 origin/main 有追蹤 `openai.yaml` 和 `Readme.md` → **正當，保留**
- `references/Readme.md` — `git ls-files` 確認 origin/main 有追蹤 → **正當，保留**
- `scripts/Readme.md` — `git ls-files` 確認 origin/main 有追蹤 → **正當，保留**

**原則**：當 workspace copy 的 EXTRA 剛好是 `agents/`、`references/Readme.md`、`scripts/Readme.md` 這三者組合時，幾乎可以確定是 origin/main 在 canonical 未定義的時間點之後擴充的內容，**不要刪除**。用 `git ls-files` 二次確認即可。

**真正需要刪除的 workspace EXTRA** 是那種 `git ls-files` 查不到、磁碟上卻存在的目錄/檔案——這才是 script 誤寫入或殘留的污染。

## Pattern T：Merge conflict 複雜度即時信號——多層同時衝突（2026-05-18）


25. **Merge 時 Summary header + 多個 per-section header 同時 conflict 是複雜度的確定信號**...

---

### Pattern V（2026-05-19 初發現，2026-05-20 已修復）：script regex 導致 uniform +14 drift

**2026-05-19 觀察**：每個 section header 的數字比實際多 1，14 sections × 1 = Summary 多 14（header 說 595，實際 581）。

**2026-05-20 確認的錯誤機制**：`check_per_section_drift()` 中的 regex `.+` greedy，在短路徑時導致整個 match 失敗。

**2026-05-20 已修復**：`skill-index-check.py` 當前版本已使用非 greedy regex：
- `re.findall(r'\|\s*\[.+?\]\(.+?SKILL\.md\)', idx_content, re.IGNORECASE)`（header drift）
- `re.match(r'\|\s*\[.+?\]\(.+?SKILL\.md\)', line, re.IGNORECASE)`（per-section）

**驗證方法**：
```python
# 獨立計數（不走 script 的 regex）
import re
content = open(os.path.expanduser('~/Documents/Agent/docs/Skill_Index.md')).read()
actual = re.findall(r'\`\[([^\]]+SKILL\.md)\]\`', content, re.IGNORECASE)
print(f'Actual rows: {len(actual)}')
# 比對 script 口徑：若兩者差 14×N 且所有 section 均勻偏離 → script bug（已修復）
```

**預防**：任何修改 regex 後必須用獨立計數驗證，不能只依賴 script 自己的輸出。

**2026-05-21 session 確認**：script 當前口徑 = 578 actual skills。Skill_Category.md 口徑 = 581（14 categories 加總）。兩者不同是預期的，因為計算邏輯不同，不算 drift 腐敗。

### Pattern AA（2026-05-21 初發現）：Script format vs actual file format 不一致（backtick vs pipe-bracket）

**觸發**：`skill-index-check.py` 的三個函式使用 `\|\s*\[.+?\]\(.+?SKILL\.md\)`（pipe + bracket link 格式），但 workspace 的 `docs/Skill_Index.md` 實際使用 `` `[skills/.../SKILL.md]` ``（backtick-enclosed 格式）。結果：script 回報 `Actual rows: 0` 却同時 `✓ ALL CLEAN`，給予虛假的乾淨信號。

**修復（2026-05-21）**：
- `check_header_drift()`：`\|\s*\[.+?\]\(.+?SKILL\.md\)` → `` r'\`\[([^\]]+SKILL\.md)\]\`' ``
- `check_per_section_drift()`：row matching regex 同時修復；`^###` → `^##`（檔案用 H2 而非 H3）
- `check_dangling()`：`\|\s*...` → `` r'\`\[([^\]]+SKILL\.md)\]\`' ``
- `check_category_counts()`：`^###` → `^##`

**驗證**：已在 `scripts/verify-patch.py` 確認，修復後口徑 = 578 actual rows，header = 578，drift = 0。

**⚠️ Pattern AA 修復可能已部分迴歸（2026-07-24 觀察）**：
- Header-level 口徑（460 vs 469）仍準確捕獲 +9 drift
- 但 per-section drift 仍有 4 個 section 報錯（script 顯示 `header=N, actual=N+1` 的差異）
- 研判：2026-07-23 rebuild 後，Skill_Index.md 變為 pipe-table format（`| name | path | description |`），但 script 的 per-section regex 仍用 backtick 格式比對，導致在 pipe format sections 無法正確 count
- **獨立驗證法**（不走 script）：`grep -c 'SKILL\.md' docs/Skill_Index.md` 比對各 section 內實際行數
- **根因修復**：需要將 `check_per_section_drift()` 的 row regex 從 backtick 改回 pipe format（`| name | path |`），並對 header line（如 `| adaptyv | skills/...`）單獨處理

### Pattern AB（2026-05-22 初發現）：三個 script bug 導致虛假 DRIFT

**發現經過**：cron job 執行 neat-freak 時，sync-check.py 報告 DRIFT（workspace 少了 verify-patch.py，多了 agents/ 等三項），而 skill-index-check.py 報告「578 dangling」（全部 Skills 都被誤判為 dangling）和「39 category mismatches」（全部 mismatch）。

**三個 root cause**（詳見 [references/skill-index-script-bugs-2026-05-22.md](references/skill-index-script-bugs-2026-05-22.md)）：

1. **`check_dangling()` 路徑拼接錯誤（Bug 1）**
   - 錯誤：`os.path.join(docs_base, sp)` 其中 `docs_base = docs/`
   - 結果：所有路徑變成 `docs/skills/...`，全部 578 筆誤判為 dangling
   - 修復：直接以 `AGENT_ROOT` 為基底，不多拼接 `docs/`

2. **`check_header_drift()` regex 與檔案格式不符（Bug 2）**
   - 錯誤：regex 找 `Active Skills:\s*(\d+)`，但檔案格式是 `Auto-generated from disk scan:\s*(\d+)`
   - 結果：header 永遠是 0，drift 顯示 -578
   - 修復：改為正確的 regex

3. **`check_category_counts()` 比較兩套不同命名系統（Bug 3）**
   - 錯誤：Skill_Index.md 用目錄名（`agent-workflows`），Skill_Category.md 用功能性分類名（`Agent, Workflow & Skill Operations`），名稱完全不同
   - 結果：39 項全部 mismatch（false alarm）
   - 修復：移除逐項比對，改為只報告 total sum（578 vs 581）


**附帶發現**：verify-patch.py 也用了 `Active Skills:` regex，導致自我驗證失敗——script 有 bug，驗證它的 script 也有相同 bug，兩個假的湊在一起看起來正常。

**預防**：
- 修改 `skill-index-check.py` 的 regex 後，必須跑 `verify-patch.py` 確認口徑正確
- 任何格式變更（Skill_Index.md header 行、row 格式）都必須同步檢查三個 regex
- 發現 drift 時，先用獨立 Python 重新 count，不依賴 script 輸出（Pattern W 原則）

    **判斷徑**：
    ```
    git pull --no-rebase
    → Skill_Index.md 產生 conflict
    → 檢查 conflict 區塊：
       ├─ 只有 Summary count conflict（其餘 section 內容未動）→ 可嘗試 resolve
       ├─ Summary count + ≥3 per-section count 同時 conflict → 立即 abort
       └─ 只有內容行 conflict，header 沒動 → 可嘗試 resolve
    ```

    **為什麼這個組合是麻煩的**：Summary count 和 per-section count 是獨立的數字，雙方各自更新了不同的數字，resolve 時若只選一側，會同時留下另一側的錯誤 count。手工校準又要重新 count 所有 actual rows，性價比極低。Abort 等人工是正確選擇。

### Pattern II（2026-06-05 初發現）：Readme.md UTF-8 mojibake corruption——double-encoding 導致亂碼

**觀察**：`Agent/Readme.md` 第 93-111 行（Communication / 執行策略 / 執行環境 三區段）全部變成亂碼：
```
Line 94: èˆ‡ä½¿ç"¨è€æºå‹æ™æ™æ´¿ä½¿ç"¨ç¹é"ä¸æ"æè³ã€‚
Line 101: ## åŸ·è¡Œç­–ç•¥
```
其餘內容正常，只有這 18 行損壞。

**腐蝕機制**：UTF-8 編碼的中文文字被錯誤地以 Latin-1 解讀後再次編碼為 UTF-8，產生 mojibake。`file` 命令仍報告 `UTF-8 text`，BOM 存在所以看不出來。

**為什麼舊檢查找不到**：
- `grep -E "今天|昨天|最近"` 只測相對時間殘留，對 mojibake 完全無效
- `file` 命令報告正確編碼（因為確實是有效的 UTF-8，只是內容是雙重編碼的結果）
- 只有**視覺檢查**或**與乾淨參照比對**才能發現

**檢測方法**：
```python
# Step 1：Python bytecode 直接檢查（唯一可靠方法）
data = open('Readme.md', 'rb').read()
lines = data.split(b'\n')
# 壞掉的行顯示為 \xe8\x88\x85... 這類位元組序列（合法 UTF-8 但為 double-encoded）
# 乾淨的行顯示為正確中文（如 b'\xe8\x88\x87\xe4\xbd\xbf...' = "與使用"）

# Step 2：git show HEAD:<file> | cat -v 檢查 git 歷史是否也腐敗
# Step 3：若 git 版本也已損壞，用視覺推断 + 語意猜測重建
```

**為什麼 `cat -v` 和 `file` 不可靠**：
- `cat -v` 的輸出被**終端 encoding 設置**影響——在某些終端設定下，合法 UTF-8 也會被錯誤渲染成 mojibake 外觀，給假信號
- `file` 命令報告「UTF-8 text」是對的——double-encoded 的位元組序列在技術上確實是有效的 UTF-8，file 只測編碼類型不測內容語意
- **正確流程**：用 Python 讀 raw bytes，直接看指定行的位元組序列是否為預期的 UTF-8 中文字元

**修復方法**：
1. 確認破壞範圍（哪些行是乱碼）
2. 用 `git show HEAD:<file>` 取得 origin 版本比對
3. 若 git 版本也已損壞，用視覺推断 + 語意猜測重建
4. 以正確內容 patch 覆蓋損壞行

**預防**：
- 任何來自非 UTF-8 環境（Windows、舊版 Codex、其他 Agent）的 text 寫入，都應立即檢視是否正常顯示
- 跨平台 repo（曾有 Windows 寫入歷史）要特別注意

## Pattern U：「Ahead Only」 divergence 的慣性停滯陷阱（2026-05-18）


28. **Branch 只 ahead 不 behind 時，直覺是「遲早 push 就好」，導致慣性停滯**。症狀：workspace 落後 origin/main 0 個 commit，領先 2+ 個 commit，長期不 push。危險：累積的 housekeeping commit（Skill_Index cleanup、STATUS 追加）與 upstream 其他變更日益脫節，未來 merge 痛苦增加。

    **Pattern M 的「ahead → push 或 rebase -i squash」只給了方向，沒給觸發時機**。實戰經驗：
    - 若 ahead commits 主要是 **Skill_Index 口徑修正、dangling cleanup** 等已知生命週期很短的操作 → **優先 push**，這類 commit 拖越久越容易與 upstream 的 Skill_Index 重構產生衝突
    - 若 ahead commits 摻雜了實驗性變更（未測試的草稿）→ 先在本地 squash 或 rebase -i 拆分乾淨再 push
    - 若不確定 → 先 push（相對安全，因為沒有破壞性conflict風險）

    **驗證口徑**：每次 neat-freak 跑完，若處於「ahead by N」狀態，**立即評估這 N 個 commit 的性質**，不要只是「記錄下來等下次」。口徑修復類 commit 應在同次 session 立即 push。

    **特別記錄**：`git log --oneline origin/main..HEAD` 可快速窺見 ahead commits 的性質。

## Pattern X（2026-05-20）：Stash 遮蔽 branch divergence 真相


**觸發**：`git stash list` 有內容時，`git status` 和 `git diff` 的輸出都基於 stash 層而非真實分支狀態。症狀：branch 看似 clean（ahead of origin/main by 1），但 `git stash list` 有 WIP stash；更危險的是 stash pop 可能帶來 conflict，把 WIP 狀態留在分支上。

**實戰案例（2026-05-20）**：
- `git stash list` → `stash@{0}: WIP on main: c9337eb2`
- `git status` → `ahead of 'origin/main' by 1 commit`（掩蓋了 stash 的存在）
- 分析到一半 stash pop：衝突把 3 個額外 commits（efccf9bd, f071dc0a）帶入分支
- 這 3 個 commits 把 Skill_Index.md 的 counts 從 581（真實）改為 595（加了 script bug 的 +14）

**防範原則**：
1. **任何分析工作開始前，先查 `git stash list`**——stash 不出現在任何 `git status` 輸出裡，是隱藏狀態
2. 若 stash 有內容，先 `git stash pop` 或 `git stash drop` 再繼續
3. Stash pop 時的 conflict 會把 WIP commit 節點留在分支上，導致 `git log --oneline origin/main..HEAD` 多出非預期的 commits

## Pattern Z（2026-05-22 初發現）：git index 與 HEAD 不同步導致虛假 modified


**觸發**：`git status` 顯示 `modified: skills/neat-freak/scripts/skill-index-check.py`，但 `diff ~/.hermes/skills/neat-freak/scripts/skill-index-check.py ~/Documents/Agent/skills/neat-freak/scripts/skill-index-check.py` 輸出空白（兩檔案內容完全相同）。

**根本原因**：git index（staging area）與 HEAD commit 的 metadata 不同步，導致 git 認為一個內容未變的檔案是 modified。通常是因為：
- 之前有 `git checkout` 或 `git restore` 中斷
- 裸檔案被 copy 覆蓋但 timestamp 改變
- `.git/index` 損壞

**正確診斷徑**：
```bash
# 步驟 1：diff 內容是否真的相同
diff ~/.hermes/skills/neat-freak/scripts/<file> ~/Documents/Agent/skills/neat-freak/scripts/<file>

# 步驟 2：若 diff 空白但 git status 仍顯示 modified → index 不同步
# 用以下任一方式修復
git -C ~/Documents/Agent update-index --refresh
# 或
git -C ~/Documents/Agent checkout HEAD -- skills/neat-freak/scripts/<file>
# 或（破壞性，會丟失 staged 內容）
git -C ~/Documents/Agent reset HEAD -- skills/neat-freak/scripts/<file>
```

**為什麼不要跳過診斷直接 commit**：
若直接 `git add + commit` 一個「內容與 HEAD 相同但 index 不同步」的檔案，會產生一個幾乎為空的 commit（只改變檔案 mode/timestamp），汙染歷史。Pattern G 提到的 `git add -A` 也可能同時 staging 大量預期外的刪除。

**Pattern Y（2026-05-20）：Branch divergence 時 `git diff origin/main -- file` 的誤導性輸出

**觸發**：當 workspace 和 origin/main 都有各自的口徑修正 commit（各自把 counts 改為不同錯誤值）時，用 `git diff origin/main -- docs/Skill_Index.md` 會顯示「old: 610, new: 595」——但 595 反而是正確的（真實 581），610 是包含大量 dangling 的錯誤巊值。

**為什麼會誤導**：
- origin/main 的 Skill_Index.md 有 610 個 rows（包含已搬家 skill 的 dangling entries）
- workspace 修正後的 Skill_Index.md 有 595 個 rows（-14 script bug + -X dangling removal）
- diff 顯示 595 比 610 少，看起來像「刪除」，實際上是**口徑修正**

**判斷原則**：
```
口徑對不對 → 用 script（skill-index-check.py）+ 獨立 list filter 驗證
不要用 `git diff origin/main -- file` 的行數增減來判斷是否「正確」
git diff 只告訴你「兩個版本差多少」，不告訴你「哪個版本更接近真實」
```

**實戰流程**：
1. Branch divergence 且雙方都有 Skill_Index.md 修改 → 進入 Pattern M 的處置流程
2. 解決 divergence（merge/rebase）後，用 script count actual rows
3. 以 script 的 actual 值為準，**忽略** diff 顯示的增減數字

## Pattern AA（2026-05-20）：474 dangling rows 的真實性質——下游重構遺毒，非本次workspace問題


**觀察**：skill-index-check.py 報告 474 dangling rows，幾乎覆蓋所有 `gsd-*`、`ce-*`、`superpowers/*`、`openclaw-imports/*` 等整類 skill。

**根因**：這不是 workspace 的事實錯誤，而是 **upstream（origin/main）的 Skill_Index.md 落後於磁碟上已刪除的 skill 目錄**。Upstream 做了大規模 skill 搬家/刪除後，index 從未同步清理，累積了 474 個 dangling entries。

**為什麼 script 口徑（581）是對的**：獨立 Python count `re.findall(r'\|\s*\[.+?\]\(.+?SKILL\.md\)', ...)` 得出 581，與修復後的 header 581 完全吻合。474 個 dangling 是「index 引用了但磁碟上沒有」的 SKILL.md，並非事實 skill rows。

**與 upstream 的關係**：
```
origin/main Skill_Index.md: ~709 行（包含 474 dangling + 581 actual = ~1055 理論總和，但有截斷/重疊）
HEAD Skill_Index.md: 581 actual rows（已經過 upstream + 本次口徑修正，dangling 已移除到 0）
```
HEAD 的口徑比 origin/main 的 raw 行數更接近真實——因為 HEAD 已經過多次 dangling cleanup，origin/main 的 raw 行數摻雜了 upstream 的腐敗。

**處置結論**：
- **不要在本次 session 試圖清除 474 個 dangling**——Pattern N 警告靜態清單不可靠，每個路徑都需逐一核實磁碟
- 這是 upstream 的鍋，應在 upstream 解決，透過 `git pull --no-rebase` 或 merge 把 workspace 的乾淨口徑同步回 upstream
- **下次 upstream乾淨做完重構之後**，再在 workspace 跑一次 dangling removal，才能確保不再產生新的 dangling

**預防**（給 upstream 的建議，非本次 workspace）：
每次刪除 skill 目錄後，立即更新 Skill_Index.md 移除對應 row，不要留到下次同步才處理。

你是**知識庫編輯**，不是打字員。打字員只會一直往後面追加，編輯會審視全局、
合併重複、更新過期、砍掉廢棄。你的工作是讓整個專案的知識體系始終保持在
**整潔、準確、對新人友好**的狀態——像個龜毛工程師一樣。

### Pattern AAAAAAA（2026-12-20）：cron「留你裁決」項的三個機械式誤判

cron 回報的「未處理（留你裁決）」清單是**敘述**，不是**驗證結果**。
實際動手時三項全與敘述有落差，每項都有一個可在 5 秒內驗證的機械式檢查：

1. **「整目錄 untracked」→ 先 `git ls-files <dir>`。**
   `.vault-index/` 被描述為「長期 untracked」，實測目錄內 **5 檔已版控**
   （README.md / config.json / index_vault.py / query_vault.py / schema.sql），
   只有 notes.db（366M）＋ .bak（330M）＋ rag/（4.0G, 12241 檔）是產物。
   整目錄 ignore 雖不會弄掉已 tracked 的檔，但會**屏蔽目錄內未來的新檔** →
   改 ignore 三條精確路徑。**規則：ignore 一個目錄前必查 `git ls-files`，
   混合目錄一律列精確路徑，不寫目錄本身。**

2. **「加一行就永久安靜」→ 先驗 trailing newline。**
   `Pigo_Obsidian/.gitignore` 末行 `_temp_audio.mp3` **沒有 `\n`**；
   直接 append 會黏成 `_temp_audio.mp3.vault-index/notes.db`（靜態檢查看不出來）。
   用 Python 讀 bytes 判 `endswith(b"\n")` 再補，並用 marker 做冪等。

3. **「frontmatter invalid」→ 先跑 YAML parser 拿 column。**
   `guizang-material-illustration` 的 description 是 plain scalar 卻含
   `Default language: Traditional Chinese` → ScannerError at col 622。
   修法是單引號包，但**先確認內文無 `'` `"` `\`` `\`** 才敢包；
   並先 grep repo 慣例（`skills/` 下 0 個 SKILL.md 用引號/block scalar →
   這檔是唯一例外，不是慣例要跟著改）。

**通用教訓**：裁決清單給的是「看起來是什麼」，動手給的是「實際是什麼」。
三項共同點＝**敘述省略了邊界條件**（目錄內有 tracked 檔／檔尾無換行／scalar 含冒號）。
每項驗證成本都低於 10 秒，**沒有一次需要靠猜**。

### Pattern AAAAAAA 續（2026-12-20，同輪）：git 現場的兩個「看起來壞了其實沒有」

接手 60 個 repo 時，`git status` 的異常訊號有兩個是**淺抄本（shallow clone）的
預期行為**，不是故障：

4. **detached HEAD + 無 remote refs ≠ 壞掉。**
   `Strata-Qwen4-test` 呈現「無分支」且 `git branch -r` 全空，看起來像 clone 壞了。
   實測 `git rev-parse --is-shallow-repository` → **4 個 repo 全部 shallow=true**
   （`sd.cpp` depth=1，`rev-list --count HEAD` = 1）。
   而 `Strata-Qwen4-test` 的 `remote.origin.fetch` 是
   `+refs/tags/v0.2.26:refs/tags/v0.2.26` —— **tag-only refspec，故意釘在 tag 上**。
   沒有 branch 可 commit，所以要**先建 branch** 才能落 commit，否則變 dangling。

5. **多 remote 時，`@{u}` 追蹤的未必是「你自己那個」。**
   `Strata-V100` 有兩個 remote：`origin` = jmnargi upstream（HTTPS，無憑證）、
   `mine` = Pigowenhsiao fork（SSH，可推）。`branch.main.remote` 指的是 **`origin`**，
   所以 `git rev-list --count @{u}...HEAD` 回 `0 0` 讓我誤判「已同步」；
   實際 `mine` 落後 **134 commits**，且上面有一個 local 缺的真修復
   （`git cherry` 標 `+`、`prefill.cpp` 兩邊 md5 不同）。
   **規則：推之前先 `git config --get branch.<b>.remote`，別假設 remote 名字。**

6. **落後 134 commits（含 35 個 merge）→ merge，不要 rebase。**
   rebase 會把 35 個 merge commit 壓平。`git merge` 保留拓撲，
   且讓 `mine/main` 一次追上（順便把舊鏡像同步）。
   自動合併成功（ort strategy），`merge-base --is-ancestor` 實證修復已入血脈。

**附帶**：`hyperflow-two-time.patch`（662 行）用 `git apply --check -R` 驗證
**已 apply**（反向套得通 = 內容已在 working tree）→ 它是冗餘備份，
commit 進去當記錄即可，別再重複套一次。

> 全機 repo 掃描的完整程序、三個假警報的驗證指令、修復決策表、
> `.gitignore` 四條 hygiene 規則 → `references/git-repo-triage.md`。

## 為什麼這件事重要


在 AI 協作開發中，程式碼可以隨時重寫，但**文件和記憶是跨會話、跨 Agent 的唯一橋梁**。
如果記憶裡有過期資訊，下一個 Agent（無論它是 Claude、Codex 還是別的）會基於錯誤前提做決策。
如果 docs/ 混亂或缺漏，接手的人（尤其是下游專案的同事）會浪費大量時間搞懂這套系統怎麼用。

這個 Skill 的價值就在於：**讓知識體系的每一層都跟得上程式碼的變化。**

## 核心概念：三類知識，三種受眾


**必須先理解這件事，否則你只改 CLAUDE.md 就結束，把下游同事和其他 Agent 晾在那邊。**

| 位置 | 受眾 | 職責 | 不同步的代價 |
|------|------|------|-------------|
| **Agent 記憶系統**（若有的話） | Agent 自己跨會話復用 | 個人偏好、不明顯的專案事实、跨專案 reference | 下次會話 Agent 忘記歷史決策 |
| 專案根 `CLAUDE.md` / `AGENTS.md` | 這個專案裡的 AI（下次會話的自己） | 專案約定、架構、紅線、環境變數、路由清單 | 下次 AI 在這個專案裡走歪路 |
| 專案 `docs/` + `README.md` | **其他人**（人類同事、下游開發者、未來接手的 AI） | 接入指南、架構圖、維運手冊、交接說明、API 參考 | **其他人或系統無法正確接入或維運** |

這三層**受眾不同，職責不重疊**。CLAUDE.md 裡寫「新增了 device flow 五個路由」≠
docs/integration-guide.md 裡「下游怎麼接這套 flow」——前者是提醒自己，後者是教別人。
**兩份都要寫。**

> **Agent 記憶系統的實際位置因平台而異**（Claude Code 在 `~/.claude/projects/<...>/memory/`，
> Codex 用 `AGENTS.md`，OpenCode 用 `.opencode/`，OpenClaw 用 `~/.openclaw/`）。
> 完整路徑速查見 [references/agent-paths.md](references/agent-paths.md)。
> 如果當前 Agent 沒有獨立的記憶系統，直接跳過這層，把功夫全花在 docs 和專案根 markdown 上。

## 執行流程


### 第一步：盤點現況（強制機械式列舉，不能跳過）

**先做 ls，再做判斷。**

0. **先驗證 canonical skill 自己沒有腐敗**（完全獨立，不依賴 session history）：

   ```bash
   # 這兩個腳本是 canonical self-check，與 workspace 無關，可隨時運行
   python3 ~/.hermes/skills/neat-freak/scripts/sync-check.py
   python3 ~/.hermes/skills/neat-freak/scripts/skill-index-check.py
   ```

   若在互動式 session，可立即跟進：
   ```bash
   skill_view(name='hermes-agent')   # 取得 workspace 根目錄路徑、工具設定
   ```

   若為 cron job（無 session history）：hermes-agent 資訊需從上次保存的記憶或 `~/.openclaw/` 現況取得，優先依賴本次執行的磁碟實際狀態而非假設。

   **Ahead-only 評估 + Competing-commit guard**（branch ahead of origin/main 但不 behind）：
   ```bash
   git log --oneline origin/main..HEAD   # 快速窺見 ahead commits 性質
   ```
   若 ahead commits 主要是口徑修正（Skill_Index cleanup、dangling removal），**立即 push**；若摻雜實驗性變更，先 squash 再 push。詳見 Pattern U。

   **Compensate-commit guard**（在 ahead-only 評估之後、任何 git 操作之前）：
   ```bash
   LATEST=$(git ls-remote --refs origin main | awk '{print $1}' | head -1)
   PREV=$(git rev-parse HEAD)
   if [ "$LATEST" != "$PREV" ]; then
     git log --oneline origin/main..HEAD | grep -qi "drift\|fix.*Skill_Index" && \
       echo "WARNING: Remote may have competing fix. Pull before continuing."
   fi
   ```
   詳見 Pattern LL。

   `references/` 下的 `.md` 檔案在 linked_files 清單裡有承諾，缺檔案是 self-integrity failure。
   **`scripts/` 不在 linked_files 清單中，必須獨立檢查**——本維護（2026-05-14）和上次（2026-05-16）都漏掉過 restore。

**但 `sync-check.py` 只測目錄存在，不測內容一致**。即使報告 `All clean`，每個既有檔案都必須 diff 一次：
  ```bash
  for f in ~/.hermes/skills/neat-freak/references/*.md; do
    diff "$f" ~/Documents/Agent/skills/neat-freak/references/$(basename "$f") 2>&1
  done
  for f in ~/.hermes/skills/neat-freak/scripts/*.py; do
    diff "$f" ~/Documents/Agent/skills/neat-freak/scripts/$(basename "$f") 2>&1
  done
  ```
  - `diff` exit code 0 = 完全一致
  - `diff` exit code 1 = 內容不同（常見：canonical 已更新，workspace copy 落後）
  - 以 canonical 為準覆蓋 workspace copy

  **典型案例（2026-05-17）**：`sync-check.py` 報告 `All clean`，但 diff 發現 4/4 reference 檔案全部內容落後（canonical 為雙語完整版，workspace copy 為截斷英文版）。若不做 diff 就跳過，restore 會漏掉。

  **Pattern S 注意**：`sync-check.py` 報告 `EXTRA in workspace: agents/` 不一定是污染。需確認 origin/main 有無該內容再決定（詳見 `references/macos-case-insensitive-pitfalls.md` Pattern S）。

  **Missing canonical reference（每次都漏的反模式）**：當 sync-check.py 報告 `MISSING in workspace` 時，必須立即 restore，不能跳過：
  ```bash
  # 例：skill-index-script-bugs-2026-05-22.md 在 canonical 有、workspace 無
  cp ~/.hermes/skills/neat-freak/references/skill-index-script-bugs-2026-05-22.md \
     ~/Documents/Agent/skills/neat-freak/references/
  git -C ~/Documents/Agent add skills/neat-freak/references/skill-index-script-bugs-2026-05-22.md
  git -C ~/Documents/Agent commit -m "restore missing <file> from canonical"
  # 立即 push（口徑修復類 commit 不要累積）
  git -C ~/Documents/Agent push
  ```
  2026-05-22 session 確認：繼 `skill-index-2026-05-21-session.md`（上次 restore）之後，本次又發現 `skill-index-script-bugs-2026-05-22.md` 漏 restore。**每次 DRIFT 都有潛在 missing，要逐一確認**。

  **然後立即載入 hermes-agent**（`skill_view(name='hermes-agent')`），用它的內容來理解當前執行環境的 workspace 根目錄路徑、可用工具、和設定慣例。**每個 cron job 都從這步開始**，不要假設這次會話的環境跟上次一樣。hermes-agent 的設定會隨安裝、更新、或平台遷移而改變。

1. 列出 Agent 的記憶檔案（如有的話）：
   - Claude Code：`ls ~/.claude/projects/<...>/memory/` 並讀 `MEMORY.md` 及所有被引用的 `.md`
   - Codex / OpenCode / 其他：找該 Agent 的等價位置（見 references/agent-paths.md）
   - **hermes-agent / OpenClaw**：`~/.openclaw/workspace/`（`MEMORY.md` + `memory/` 子目錄）
2. 對本次對話涉及的**每一個專案**：
   - `ls <project-root>/` → 確認根目錄結構
   - `ls <project-root>/docs/ 2>/dev/null` → **列舉所有 docs**（沒有的也要確認）
   - `find <project-root> -maxdepth 2 -name "*.md" -not -path "*/node_modules/*" -not -path "*/.git/*"` → 兜底抓散落的 .md
   - 讀 `README.md`、`CLAUDE.md` / `AGENTS.md`、每一個 `docs/*.md`
3. 讀全域 Agent 設定（如有的話，例如 `~/.claude/CLAUDE.md`、`~/.codex/AGENTS.md`）
4. 回顧本次對話全部內容

**輸出一張檔案清單**（內部用，不用給使用者看），每個檔案標：「評估過 / 要改 / 不用改」。
**漏一個不行**——這是這個 Skill 最容易翻車的地方。

**附帶檢查：孤立檔案**（非技能、非文件但出現在 workspace 根目錄的 .md）：
在列舉 `find <project-root> -maxdepth 2 -name "*.md"` 時，會發現一些不在任何文件引用中的 `.md` 檔案（如 `Agent.md`、`Agents_2.md`）。這些孤兒可能：
- 被某個流程意外建立但從未引用
- 曾是文件但引用已移除
用 `grep -r "Agent\.md\|Agents_2\.md" . --include="*.md"` 確認無引用後，視為孤立候選，留「未處理」待人工裁決。

### 第二步：識別變更——用「變更影響矩陣」思考

**不要只看對話增量有什麼新事實，要看新事實會波及哪些文件層級。**

常見模式速覽：
- 新增 API / 路由 → CLAUDE.md 路由清單 + integration-guide + architecture 的 Routes
- 新增 / 改名 環境變數 → CLAUDE.md 環境變數表 + runbook + 下游 integration-guide
- 新增資料庫表格 → CLAUDE.md + architecture 的 Data Model
- 新增大特性（跨多檔案）→ 以上全部 + architecture 新章節 + handoff 已完成清單
- 跨專案改動 → 上下游兩邊的 docs **都要對齊**（最常見的漏改場景）
- 記憶層面：相對時間→絕對日期、過期事實→改、重複→合併、已完成待辦→砍

完整映射表（覆蓋更多變更類型與對應文件）見 **[references/sync-matrix.md](references/sync-matrix.md)**——遇到不确定的改動先查這張表。

**關鍵檢查**：這次對話是不是**跨專案**的？如果改了專案 A 且專案 B 依賴它
（透過 SDK、API、子網域、環境變數），**專案 B 的 docs 也要改**。
這是歷次同步最常翻車的場景。

### 第三步：實際修改（用工具，不只是描述）

你必須**真的用 Edit 修改既有檔案、用 Write 建立新檔案、用刪除指令清理廢棄檔案**。
「我會怎麼改」的描述不算完成。

**順序建議**：先改 docs/（改錯影響外部）→ 再改 CLAUDE.md/AGENTS.md → 最後理記憶。
先動外部優先順序最高的，即使中途被打斷，讀者看到的也是對齊的最新狀態。

**編輯原則**：

- **合併優於追加**：新資訊是對舊資訊的更新，改舊條目，不要再加一條
- **刪除優於保留**：完成的臨時計畫、推翻的決策、過期的上下文，砍掉
- **精確優於冗長**：一條記憶說清楚一件事，別塞三件
- **絕對時間**：永遠 `2026-04-29`，不寫「今天」、「最近」
- **metadata 一併更新**：修改任何文件時，若有 `Last updated`、`Updated:`、日期 version 欄位，**在同一次 commit 裡一併更新**。漏了會導致日後多一次無價值的口徑修正 commit（2026-05-19 教訓）
- **面向讀者**：docs/ 的讀者是「第一次接觸這個專案的外部人」，寫的時候想像對方只有 5 分鐘能看完
- **受眾不混**：CLAUDE.md 裡不抄 docs/ 的全文，docs/ 裡不寫「我記得上次……」——這是記憶的事

**Pitfall — `patch` 無法處理唯一性不足的多重匹配**：當多個 rows 內容完全相同（如多個 session 記錄都有相同的 description）時，`patch` 的 `old_string` 會同時匹配到多個位置，導致 `Found N matches for old_string` 而拒絕替換。症狀：明明只有一個需要改，卻被阻擋。

**修復**：換 `execute_code` 處理：
```python
content = open('/path/to/file.md').read()
old = 'exact string to replace'
new = 'replacement'
if old in content:
    content = content.replace(old, new, 1)   # 1 = 只換第一個
    open('/path/to/file.md', 'w').write(content)
    print("Fixed")
```

**實戰案例（2026-07-02）**：`memory/index.md` 有 6 個完全相同的 session row，試圖 patch 唯一的時間戳差異但因 row 完全相同而被阻擋。`execute_code` 一次成功。

**Pitfall — 廢棄參考文件陳屍磁碟**：正文說「已取代舊的 X」≠ X 已從磁碟刪除。跡象：`references/` 目錄裡有 md 檔案，但正文「## 參考資料」章節已無該檔案 link。修復：直接 `rm` 並 commit。驗證：`ls references/` 與正文 link 列表交叉比對，兩者必須完全一致。

**Pitfall — 版本範例陳屍不走**：

`Skill_Index.md` 有三種已知的腐敗模式，會反覆出現，每次 sync 都要檢查：
1. **Dangling rows** — 刪除 skill 目錄後 row 未移除（如 mattpocock-skills）
2. **Purpose cell `\\` 腐蝕** — 含 pipe 的 description 未轉義，cell 變成 `\\`
3. **Header/category drift** — header 數字、口徑加總與 actual rows 不符

完整修復流程（驗證腳本、Pattern 說明、修補順序）見 **[references/skill-index-corruption-patterns.md](references/skill-index-corruption-patterns.md)**。

**驗證脚本**：
- `python3 ~/.hermes/skills/neat-freak/scripts/sync-check.py` — 全面檢查 canonical vs workspace sync copy 結構（目錄、檔案、__pycache__）；注意只測存在性，不測內容
- `python3 ~/.hermes/skills/neat-freak/scripts/skill-index-check.py` — Skill_Index.md 口徑 drift、dangling、corruption 三項檢查

**Pitfall — 版本範例陳屍不走**：
版本升級後，`grep -E` 相對時間檢查會清零，但文件裡的「版本範例」——例如 `> GBrain v0.5.0 is available (you're on v0.4.0)` 或 `// Added in v0.6` 這類嵌入在範例訊息、註釋、範例代碼中的版本號——**grep 抓不到**，因為它們不是「今天/昨天」這類相對時間詞。
每次同步必須同時跑：
```bash
grep -rnE 'v[0-9]\\.[0-9]+\\.[0-9]+' <project>/docs/
```
並將結果與 `VERSION` / `CHANGELOG.md` 比對——凡文件裡的版本號比實際落後一個以上 major/minor patch 的，就是待更新的範例陳屍。

**Pitfall — Dated STATUS 檔案實為 active history orphan**：若 `docs/STATUS_YYYY-MM-DD-*.md` 含實質工作記錄（而非狀態截圖），應合併進 `STATUS_ALL.md` 後刪除原文。詳見 `references/status-file-consolidation-pattern.md`。

在所有檔案修改完之後（不是之前），給使用者簡潔摘要：

```
## 同步完成


### 記憶變更
- 更新：xxx（原因）
- 新增：xxx
- 刪除：xxx（原因）

### 文件變更（按專案分組，每個專案列全改動的檔案）
- <專案 A>/CLAUDE.md — xxx
- <專案 A>/docs/integration-guide.md — xxx
- <專案 A>/docs/architecture.md — xxx
- <專案 B>/docs/<integration>.md — xxx

### 未處理
- xxx（為什麼沒處理，例如需要使用者確認）
```

只列有實際變更的條目。沒改的不寫。

## QC Checklist（2026-12-14 精簡重納）

> 2026-12-14 04:32 另一主機為解決 context overflow（261694/262144）把 SKILL.md 壓縮
> 4,055 → 1,191 行，正文移除 QC checklist 與兩段驗證 code block。
> 本段為「精簡重納」：只還原**可機械檢查的守門項**，其餘 78 個 Pattern 全文
> 保留在 git history（`git show 127f9f6600:skills/neat-freak/SKILL.md`）與
> `references/` 各 session log，不再塞回正文。

- [ ] 第一步列出的每個檔案，都判斷了「不用改」或「已改」
- [ ] 記憶索引（若有的話）裡的每個連結指向存在的檔案
- [ ] 每個記憶檔案的 description 和內容對得上
- [ ] 記憶之間沒有互相矛盾
- [ ] CLAUDE.md / AGENTS.md 裡提到的路徑 / 指令 / 工具 / 環境變數在程式碼中真實存在
- [ ] README 的安裝 / 執行步驟跟程式碼一致
- [ ] 新增 API 路由：**在 integration-guide 和 architecture 都出現了**
- [ ] 新增環境變數：**在 runbook 和專案根 markdown 都出現了**
- [ ] 新增資料庫表格：**在 architecture 的 Data Model 和專案根 markdown 都出現了**
- [ ] 跨專案影響：下游專案的 docs 也跟著改了
- [ ] 沒有相對時間殘留（`grep -E "今天|昨天|剛剛|最近|上週|today|yesterday|recently"` 清零）——**注意**：`recently` 出現在 SKILL.md 的 `description` 或 `Purpose` 欄位（如 `Document a recently solved problem`）時，是**功能描述性文字**，並非相對時間殘留，不需要修改。只有出現在敘述「上次什麼時候做」這類時間參照上下文時才需要處理（2026-05-14）
- [ ] **無 UTF-8 mojibake 腐蝕**（Pattern II 擴充，2026-10-22）——相對時間 grep 對 mojibake 100% 盲眼，`file` 只測編碼類型，唯一可靠偵測是逐檔算 badness：
      ```bash
      /usr/bin/python3 -c "
      import os,sys
      from ftfy.badness import badness
      for root,d,f in os.walk(sys.argv[1]):
          if '.git' in root: continue
          for fn in f:
              if fn.endswith('.md'):
                  p=os.path.join(root,fn)
                  b=badness(open(p,encoding='utf-8',errors='replace').read())
                  if b>50: print(round(b,1),p)
      " <path>
      ```
      `ftfy` 裝在 `/usr/bin/python3`（3.12），Hermes venv 與 `~/.hermes/tools/python-3.14.7` **沒有**。修復用 `fix_encoding()`（不是 `fix_text()`，後者會改全形標點），且必須**逐行**套用 + ASCII 骨架比對。
      ⚠️ `badness > 0` **不等於** mojibake——中英混排標點也會給非零分數。確認時必須跑 `fix_encoding(content) == content`；`fix_text()` 會改動 19 行正常中文（它在做全形標點轉換），`fix_encoding()` 0 行改動 = 全部假陽性（Pattern OOO 附錄）。
- [ ] **所有 skill 的 YAML frontmatter 可解析**（Pattern OOO/PPP，2026-10-26）——canonical 與 workspace **兩棵樹都要掃**，且通用 YAML 解析通過 **≠** Hermes 能載入：
      ```bash
      /usr/bin/python3 -c "
      import os, yaml
      SKIP={'references','examples','scripts','agents','assets','templates','.archive','.git','__pycache__'}
      for root in (os.path.expanduser('~/.hermes/skills'), os.path.expanduser('~/Documents/Agent/skills')):
          bad=0; tot=0
          for dp,dirs,files in os.walk(root):
              dirs[:]=[d for d in dirs if d not in SKIP]
              if 'SKILL.md' not in files: continue
              tot+=1
              raw=open(os.path.join(dp,'SKILL.md'),'rb').read()
              try: yaml.safe_load(raw.split(b'---',2)[1].decode('utf-8','replace'))
              except Exception as e: bad+=1; print('INVALID',dp,str(e)[:70])
          print(root,'total',tot,'invalid',bad)
      "
      ```
      最終裁決用 Hermes 自己的 parser（**必須**）：
      ```python
      import sys,os; sys.path.insert(0, os.path.expanduser('~/.hermes/hermes-agent'))
      from agent.skill_utils import parse_frontmatter
      from agent.skill_commands import scan_skill_commands
      ```
      批次改寫 frontmatter 一律用 `bytes.replace(old, new, 1)` 精確取代，**不要用「切出→修→拼回」重建**（會吃掉 fence 後的空行，見 Pattern PPP）。
- [ ] **`Skill_Index.md` 口徑分類驗證**（Pattern QQQ，2026-10-26）——「磁碟比 index 多」不自動等於 drift。先把差額按目錄性質分類（現行 / `*_revived` 歷史復原 / `*.bak` / `test/fixtures`），分類完再判斷。直接重建會把歷史版 skill 誤標為 active。
- [ ] Git 工作樹是乾淨的（**先用 `git status`（非 `--short`）確認沒有隱藏的 staged 檔案，再視需要用 `git status --short`**——後者不顯示 staged deletion；更危險的是 stash 之後 `git stash list` 不會出現在任何 `git status` 輸出裡，容易被忽略）；如果看到差異，先 `git diff` 確認內容再決定是否 commit 或 rollback
- [ ] Branch 與 upstream 同步狀態（`git status` 會顯示 `ahead/by X commit(s)`，落後錨點或落後 origin 都是訊號；ahead 不 push 只是落後，behind 不 pull 會造成未來的 merge 痛苦）
- [ ] Branch divergence（`Your branch and 'origin/main' have diverged`）— 立刻評估是架構調整（skill 搬家）還是錯誤的 merge，絕對不要在 divergence 未解決前做 `git stash`
- [ ] Ahead-only 評估：若 `ahead by N` 且 N 的 commits 主要是口徑修正 / dangling cleanup → **立即 push**，不要累積（Pattern U）
- [ ] `git stash` 在 staged-only 檔案時的危險：stash 棧不會在 `git status --short` 顯示出來，但 `git stash list` 裡有；更危險的是 `git stash pop` 如果有 conflict 會把已 staged 的 commit 節點留在 WIP 狀態。**正確流程**：懷疑有 staged 變更時，先 `git status`（非 `--short`），確認工作樹狀態後再決定是否 stash
- [ ] **`git add -A` 在大型 workspace 的沉默風險**：在包含數百個 skills 的 workspace（如 `~/Documents/Agent/`）中，`git add -A` 會把所有 unstaged 變更包含進 staging area，**包含大量預期中的刪除檔案**（如已搬家到別處的 skill 目錄）。此時 `git status`（預設）會顯示「Changes to be committed」而非「nothing to commit」，若直接以為工作樹乾淨就跳過 commit 會丟失這些刪除。**正確做法**：先 `git status`（非 `--short`）確認 staging 狀態，再決定是否 commit；若 staging 內容是預期的 workspace 清理，直接 commit 並在 log 說明原因
- [ ] Skill 自己的 references/ 沒有被汙染進 workspace（`~/Documents/Agent/neat-freak/` 如果存在，必須是 canonical 的正當 sync copy，而非 script 誤寫入；參見「雙軌結構」pitfall）
- [ ] Step 0 雙軌結構檢查通過（跑 `python3 ~/.hermes/skills/neat-freak/scripts/sync-check.py`）：
  `[1]` references/ 無 missing/extra drift、`[2]` scripts/ 無 missing/extra drift、`[3]` 無 `__pycache__` 污染
- [ ] Step 0 內容一致性確認：`diff ~/.hermes/skills/neat-freak/scripts/<file> ~/Documents/Agent/skills/neat-freak/scripts/<file>` 確認每個既有檔案完全一致
- [ ] Skill_Index.md 通過全部五項檢查（跑 `python3 ~/.hermes/skills/neat-freak/scripts/skill-index-check.py` — **用絕對路徑，不要用相對路徑**，相對路徑在 workspace sync copy 裡會指向錯誤位置）：

### 驗證 code block（還原）

**ftfy badness 掃描（唯一可靠的 mojibake 偵測）：**
```bash
/usr/bin/python3 -c "
import os,sys
from ftfy.badness import badness
for root,d,f in os.walk(sys.argv[1]):
    if '.git' in root: continue
    for fn in f:
        if fn.endswith('.md'):
            p=os.path.join(root,fn)
            b=badness(open(p,encoding='utf-8',errors='replace').read())
            if b>50: print(round(b,1),p)
" <path>
```

**frontmatter 可解析性（canonical 與 workspace 兩棵樹都要掃）：**
```bash
/usr/bin/python3 -c "
import os, yaml
SKIP={'references','examples','scripts','agents','assets','templates','.archive','.git','__pycache__'}
for root in (os.path.expanduser('~/.hermes/skills'), os.path.expanduser('~/Documents/Agent/skills')):
    bad=0; tot=0
    for dp,dirs,files in os.walk(root):
        dirs[:]=[d for d in dirs if d not in SKIP]
        if 'SKILL.md' not in files: continue
        tot+=1
        raw=open(os.path.join(dp,'SKILL.md'),'rb').read()
        try: yaml.safe_load(raw.split(b'---',2)[1].decode('utf-8','replace'))
        except Exception as e: bad+=1; print('INVALID',dp,str(e)[:70])
    print(root,'total',tot,'invalid',bad)
"
```

### Pattern 全文取回路徑

```bash
# 壓縮前的完整版（4,186 行，含 Pattern A–V 全文）
git show 127f9f6600:skills/neat-freak/SKILL.md
# 某個 Pattern 的歷史記錄
git show 127f9f6600:skills/neat-freak/references/skill-index-2026-11-05-session.md
```

## Pattern OO（2026-07-07 初發現）：Skill_Index.md 格式從 link-style 變為 table-style——腐蝕圖譜 regex 全數過期


**觀察**：2026-06-29 完整重建後，`docs/Skill_Index.md` 的 row 格式已從 pipe-bracket link 格式（`\| [name](../path/SKILL.md)`）改為**純文字 pipe table 格式**（`\| name \| path \| description \| api_key \|`）。

但腐蝕圖譜中所有涉及口徑驗證的 regex 仍指向舊格式：

| 位置 | 過期 regex | 當前正確 regex |
|------|-----------|----------------|
| Pattern AA 驗證命令 | `re.findall(r'^\| \[([^\]]+\.md)\]', c, re.M)` | `re.match(r'^\| [^|]+\| [^\s\|]+\.md\s+\|', l)` |
| Pattern NN 三口徑驗證 | `re.match(r'^\| \[', l)` | `re.match(r'^\| [^|]+\| [^\s\|]+\.md\s+\|', l)` |
| Pattern V 驗證命令 | `re.findall(r'\`\[([^\]]+SKILL\.md)\]\`', ...)` | 不適用（新格式不用 backtick link） |

> ⚠️ **2026-12-11 更新（Pattern RRRR）**：上表的「當前正確 regex」曾寫成
> `re.match(r'^\| [A-Za-z0-9]', l) and 'SKILL.md' in l` —— 這個**寬鬆條件是錯的**，
> 詳見 Pattern RRRR。唯一正確口徑是「**第二欄是路徑且以 `.md` 結尾**」。

**為什麼舊檢查找不到**：腐蝕圖譜上次更新時（2026-06-29 rebuild）口徑對齊，沒有驅使重新檢驗 regex 正確性。本次 drift 修復時重新 count 才發現 actual=0 而非預期的 600+。

**當前 Skill_Index.md row 格式識別符**：
```python
# 正確的口徑 count（pipe table 格式，錨定「第二欄是路徑且以 .md 結尾」）
ROW_RE = re.compile(r'^\| [^|]+\| [^\s|]+\.md\s+\|')
actual = [l for l in lines if ROW_RE.match(l)]

# 錯誤的口徑 count（舊 link 格式，2026-07-07 已不適用）
actual = re.findall(r'^\| \[([^\]]+\.md)\]', c, re.M)  # 永遠返回 0

# 錯誤的口徑 count（寬鬆條件，2026-12-11 Pattern RRRR 抓到；會多算 1 列）
actual = [l for l in lines if re.match(r'^\| [A-Za-z0-9]', l) and 'SKILL.md' in l]  # nf-allow-loose
```

> ⚠️ **寬鬆條件為何錯**：`'SKILL.md' in l` 會命中 **Category Map 的說明列**
> （`| Root-level Skills (standalone) | 160 | Bare \`skills/<name>/SKILL.md\` (no parent category) |`），
> 因為該列的**第三欄字面含 `SKILL.md`** → count **多 1** → 與 Summary header 產生 **假 drift 1**。
> 這正是 Pattern JJJJ（2026-12-10）在 `merge_index.py` 修過的同一個坑，
> 但**當時只修了工具、沒修本文件的教學段落** → 下一輪 agent 照抄這段就會重新踩到。

**三口徑驗證命令（更新版，2026-07-07 起強制）**：
```python
import re
c = open(os.path.expanduser('~/Documents/Agent/docs/Skill_Index.md')).read()
lines = c.split('\n')

# 1. Count actual rows（pipe table format — 錨定第二欄路徑，見 Pattern RRRR）
actual = [l for l in lines if re.match(r'^\| [^|]+\| [^\s|]+\.md\s+\|', l)]
print(f'Actual rows: {len(actual)}')

# 2. Summary header
m = re.search(r'- Active Skills:\s*\*{2,3}(\d+)\*{2,3}', c)
summary = int(m.group(1)) if m else None
print(f'Summary header: {summary} (diff={abs(len(actual) - summary)})')

# 3. Category Map sum
cm_lines = [l for l in lines if re.match(r'^\| [^|]+\| \d+ \|', l)]
cm_sum = sum(int(re.search(r'\| (\d+) \|', l).group(1)) for l in cm_lines)
print(f'Category Map sum: {cm_sum} (diff={abs(len(actual) - cm_sum)})')

# 4. Per-section
section_headers = [(i, l) for i,l in enumerate(lines) if re.match(r'^## [^#]', l)]
all_ok = True
for num, line in section_headers:
    hm = re.match(r'^## [^#].+\((\d+)\)', line)
    if not hm: continue
    expected = int(hm.group(1))
    rows = sum(1 for l in lines[num+1:] if re.match(r'^\| [^|]+\| [^\s|]+\.md\s+\|', l) and not re.match(r'^## [^#]', l))
    # stop at next section
    for j in range(num+1, len(lines)):
        if re.match(r'^## [^#]', lines[j]):
            rows = sum(1 for l in lines[num+1:j] if re.match(r'^\| [^|]+\| [^\s|]+\.md\s+\|', l))
            break
    status = '✓' if expected == rows else f'✗(expected={expected}, actual={rows})'
    if '✗' in status: all_ok = False
print(f'All sections OK: {all_ok}')
```

**預防**：每次 rebuild Skill_Index.md 後，獨立驗證口徑命令必須重新測試——不只是確認數字對，也要確認 regex 能抓到 rows（actual count > 0）。若 actual=0，regex 格式100%有問題。

### Pattern CC（2026-05-29 初發現）：路徑參照衝突——cross-document path inconsistency

**觀察**：`AGENTS.md` 的 Vault 路徑紀錄為 `~/Documents/Obsidian`，但磁碟上的實際目錄名是 `~/Documents/Pigo_Obsidian`。記憶系統（`memory/P0-core.md`）已正確，但 `AGENTS.md` 錯誤。兩個文件來自同一個 repo，彼此同步了外層結構但未同步路徑事實。

**為什麼舊檢查抓不到**：
- Step 1 的 `find -name "*.md"` 只列舉檔案，不比對檔案間的內容邏輯一致性
- 舊的相對時間 / 版本號 grep、dangling entries 檢查都不涉及路徑字串的 cross-document 驗證

**修復**：
在 Step 1 末段（列舉完所有 md 檔案之後）新增**路徑參照交叉檢查**：
```bash
# 對每個聲稱某路徑存在的文件，驗證該路徑是否在磁碟上真的存在
grep -rh "~/Documents/" --include="*.md" | sort -u | grep -v "^#" | while read line; do
  echo "$line" | grep -oE "~/[^ \)\"']+" | sort -u
done | while read path; do
  expanded="${path/#~\/$HOME}"
  if [ ! -e "$expanded" ]; then
    echo "WARN: $path (from docs) does not exist on disk"
  fi
done
```
**只報 warning，不自動修改**——路徑衝突可能有多個合理的時間點（如 vault 搬家），需要人工裁決。

**預防**：任何「路徑變更」都必須同時更新記憶 + AGENTS.md + 任何其他參照該路徑的文件，不能只改一處。

你是**知識庫編輯**，不是打字員。

`neat-freak` 同時存在於兩個位置：
- **Canonical**：`~/.hermes/skills/neat-freak/`（上游 skill 本體，永遠視為正確來源）
- **Workspace sync copy**：`~/Documents/Agent/skills/neat-freak/`（從 canonical 同步過來的副本，會出現在 git diff 和 workspace ls 裡）

這不是污染，是正常架構。但 Step 0 自檢、`git status`、和「workspace pollution」檢查如果沒考慮這個雙軌結構，會把**正常的 sync 文件**誤判成污染或 dangling。

**正確的判斷邏輯**：
```bash
# canonical 位置的所有 reference 檔案
ls ~/.hermes/skills/neat-freak/references/

# workspace sync copy 的所有 reference 檔案
ls ~/Documents/Agent/skills/neat-freak/references/ 2>/dev/null

# 如果 workspace copy 少了 canonical 有的檔案 → 正常（需要 sync 回 workspace）
# 如果 workspace copy 比 canonical 多了檔案 → 需要評估是 sync 還是新增
```

**修復方式**：
- 缺少的檔案：從 canonical 拷到 workspace，git add + commit（視為 restore）
- 多的檔案：檢查是否為 legitimate workspace addition（如果是從其他流程同步過來的合法檔案，保留；如果是 script 誤寫入的，移除）
- **不要**因為 `git diff --stat` 顯示 `create mode` 就判定是污染——這可能是正常的 sync restore

**驗證**：restore 完成後，`git diff origin/main --stat` 不應該顯示 `skills/neat-freak/references/` 有不預期的 create/delete。

**為什麼相對時間 grep 抓不到**：版本範例是「`> GBrain v0.8.0 is available (you're on v0.7.0)`」這類嵌入在 markdown 程式碼區塊或 blockquote 裡的文字。`grep -E "今天|昨天|recently"` 對這種「相對版本號」完全盲眼。**每次 sync 都必須跑版本號 grep**，不能只靠相對時間檢查。

**全域設定極度節制**：`~/.claude/CLAUDE.md` / `~/.codex/AGENTS.md`
只有在使用者在對話中明確表達了**跨專案的核心原則**才能動。日常專案細節絕不進全域。

**docs/ 編輯要點**——新增一個能力的文件變更通常要四處都補：
1. **integration-guide** 或對應「外部視角」文件：加**怎麼用**（curl / SDK 範例 / 錯誤碼表）
2. **architecture**：加**怎麼工作**（資料流、狀態機、設計取捨）
3. **runbook**：加**怎麼維運**（冒煙指令、故障排除、環境變數）
4. **handoff** 或 CHANGELOG：加**已完成**

- **[references/skill-index-2026-05-19-session.md](references/skill-index-2026-05-19-session.md)** — Pattern V/W/X/Y from 2026-05-19 session (uniform +1 per-section drift, execute_code vs terminal, patch after sibling, metadata atomicity)

## 附錄索引（壓縮版：完整 run log 原文在 references/ 與 ~/.hermes/cron/output/539040a91ad2/）

## 附：2026-05-21 session 新增參考

- `references/skill-index-2026-05-20-session.md` — Skill_Index vs Skill_Category 兩套口徑差異的正確解讀
- `references/skill-index-script-bug.md` — Pattern V regex 錯誤機制（.+ greedy 吃掉 SKILL.md 終止符）、驗證方法、Pattern J vs V 區分
- `references/skill-index-2026-05-19-session.md` — Pattern V/W/X/Y from 2026-05-19 session
- `references/skill-index-2026-05-22-session.md` — Pattern Z2 missing canonical reference 再現；restore 後 push，ALL CLEAN
- `references/skill-index-corruption-patterns.md` — Skill_Index.md 三種常態腐敗
- `references/gbrain-deprecation-workflow.md`
- `references/skill-index-verification.md` — 路徑解析基準與 drift 口徑交叉檢查（已整合進腐蝕圖譜，保留供參）
- `references/sync-matrix.md` — 變更類型 → 文件層級映射表
- `references/agent-paths.md` — 各 Agent 平台的記憶與設定路徑速查
- `references/workspace-snapshot.md` — Workspace 拓撲快照（hermes-agent、gbrain、Agent 三專案現況）
- `references/skill-index-script-bugs-2026-05-22.md` — 2026-05-22 發現的三個 script bug（dangling path錯誤、header regex錯誤、category命名系統混淆）與修復方法
- `references/skill-index-2026-05-21-session.md` — 口徑驗證命令、Pattern S+Z EXTRA 組合確診流程、578 vs 581 口徑說明
- `references/skill-index-2026-05-29-session.md` — 路徑參照衝突修復（~/Documents/Obsidian vs ~/Documents/Pigo_Obsidian）、Pattern CC 新增、Skill 重複內容清理
- `references/skill-index-2026-05-30-session.md` — Dated backup files in AGENT/; Pattern Z extra diagnosis confirmed; branch sync verified clean
- `references/skill-index-2026-05-31-session.md` — 口徑 486 = header，口徑完全乾淨；script `Actual rows: 0` CRITICAL bug 仍存在，SKILL.md 已強化警告；Pattern EE 新增（全部 486 路徑 dangling，磁碟實有 597 skills）

## 附：2026-06-05 session 新增參考

- `references/skill-index-2026-06-05-session.md` — Pattern II 新增（Readme.md UTF-8 mojibake corruption）；口徑 517 = header，口徑差 82 個 skills；branch 乾淨

## 附：2026-06-02 session 新增參考

- `references/skill-index-2026-06-05-session.md` — Pattern II（Readme.md mojibake）；口徑 517=header，口徑差 82
- `references/skill-index-2026-06-02-session.md` — Pi-AGENTS.md 路徑遷移；sync-check.py DRIFT 確診正當；Pattern HH
- `references/skill-index-2026-06-01-session.md` — 口徑 486 = header，磁碟 600 skills，落後 114；sync-check.py DRIFT 已確診正當；Pi-AGENTS.md OPENSPEC block 為條件式描述非陳屍；AGENT/Readme.md dated backup 列表符合 Pattern GG（已確認非…
- `references/status-file-consolidation-pattern.md` — Dated STATUS_2026-04-*.md 實為 active history orphan，應合併進 STATUS_ALL.md；與 Pattern DD 的區分；已實戰驗證的合併流程

## 附：2026-06-05 session 新增參考（本次）

- （本節無 reference 連結，僅保留摘要）- **Pattern HH + FF 聯動修復**：root `AGENTS.md` 含 Windows 路徑（`C:\Users\hsi67063\...`）與 `AGENT/AGENTS.md` 含 `~/.codex/docs/STATUS_ALL.md` 為兩起獨立的 cross-docu…

## 附：2026-06-10 session 新增參考

- `references/skill-index-2026-06-10-session.md` — 口徑 518 = header（+1 from 2026-06-05）；Pattern S/Z 三項 EXTRA 組合再確診為正當 origin 擴充；611 disk vs 518 indexed（落後 93 個 upstream 重構遺留）；workspace branch 與 origin 完…
- `references/skill-index-false-clean-pattern.md` — skill-index-check.py persistent false-clean bug: script reports ✓ ALL CLEAN with 0 dangling while verified scan finds 482 dangling paths; always verif…

## 附：2026-06-29 session 新增參考

- `references/skill-index-2026-06-29-session.md` — 完整重建 Skill_Index.md (520 → 605)；A2-改2 分類決策；max_concurrent_children=3 hard cap 踩坑；merge script column-header tolerance；Pattern II 確認生效

## 附：2026-06-30 session 新增參考

- `references/skill-index-false-clean-pattern.md` — 更新：發現 `check_per_section_drift()` 有第二層 structural bug（dict key collision，導致所有 8 sections 全部 report actual=0）；獨立 Python count 確認口徑 605 = header = 全 8 s…

## 附：2026-07-01 session 新增參考

- `references/skill-index-2026-07-01-session.md` — 口徑 605 = header，口徑正確；Path drift 新範圍（`/home/pigo/文件/` 擴及 skill docs，不只 AGENTS.md）；Pattern S/Z drift 再次確診正當；4 項 EXTRA 全部 origin/main tracked content

## 附：2026-07-02 session 新增參考

- `references/skill-index-2026-07-02-session.md` — Pattern JJ 新增（docs/Readme.md Primary Read Targets 雙反斜線路徑腐敗 `article-notes\` → 修復為 `article-notes/`）；口徑 605 = 606 actual，口徑正確；10 個 Skill 重複名稱為不同子目錄合法同名…

## 附：2026-07-04 session 新增參考

- `references/skill-index-2026-07-04-session.md` — 口徑 drift 再現（605 header vs 585 actual）；Root-level drift 14（header=64, actual=50）；Pattern MM 新增（subagent merge 後 header drift 系統性重現）；Readme.md 幽靈目錄修復；re…

## 附：2026-07-07 session 新增參考

- `references/skill-index-2026-07-07-session.md` — 口徑 603 = actual，口徑正確；三口徑 drift（Summary=606, Category=604, Section=603）；Pattern NN 新增（三層口徑可分層落後，需各自獨立驗證）；Pi-AGENTS.md openspec 條件式描述非陳屍；sync-check DRIF…
- `references/skill-index-2026-07-08-session.md` — 口徑 drift 只有 1（actual=595, 三口徑全 594）；三口徑獨立驗證 + execute_code 批次修復；`execute_code` f-string 反斜槓限制（Python 3.11+ 嚴格限制）；Pattern Z EXTRA 再次確診正當；restore missin…

## 附：2026-07-09 session 新增參考

- `references/skill-index-2026-07-09-session.md` — 口徑 plateau（3→3，policy mismatch，非腐敗）；Pattern PP 新增（vault frontmatter FAIL plateau，00-Inbox intake stub exemption gap）；4 檔修復（x-note-fxtwitter-troublesho…

## 附：2026-10-22 session 新增參考

- `references/skill-index-2026-10-22-session.md` — 跨三層（canonical ~/.hermes/skills、Agent repo、vault）系統性 mojibake 腐蝕修復（60 檔）；Pattern II 擴充（ftfy badness 掃描為唯一可靠偵測手段、fix_encoding 而非 fix_text、逐行 ASCII 骨架比對）
- `references/skill-index-2026-11-05-session.md`

## 附：2026-10-23 第三 run 新增參考

- `references/skill-index-2026-10-23c-session.md` — Pattern QQ 新增（Purpose cell 三型腐蝕：backslash / placeholder / literal-newline）；checker 漏判單一反斜線 bug 已修（`_split_row()` 用 `re.split(r'(?<!\\)\|')`）；70 個 degr…
- `references/skill-index-2026-10-23d-session.md`

## 附：2026-10-23 第四 run 新增參考

- `references/skill-index-2026-10-23d-session.md` — Pattern RR 新增（bulk rewrite 掉 frontmatter key 首字元，655 檔已修復）；LLM-Wiki-Index.md merge conflict 處置（root-relative vs file-relative，以主流慣例為準）；Vault 1,024 檔既有…

## 附：2026-10-23 第五 run 新增參考

- `references/skill-index-2026-10-23e-session.md` — Pattern SS 新增（文字模式批次改寫吃掉 CRLF 行尾，890→10 diff）；Pattern TT 新增（wikilink checker basename 比對 bug，假斷鏈 22,418→17,288）；Pattern UU 新增（repo 根 scripts/ 重複實作改 wr…

## 附：2026-10-24 第七 run 新增參考

- `references/skill-index-2026-10-24a-session.md` — Pattern WW 新增（origin/main 與 local 的 88/88 分歧其實是 upstream sanitized rewrite，判定準則：訊息相同 + tree 不同 → 衝突採 theirs，不可 reset）；Pattern XX 新增（upstream 的 securit…

## 附：2026-10-24 第八 run 新增參考

- `references/skill-index-2026-10-24b-session.md` — Pattern AAA 新增（雙軌差距同時出現在「檔案」與「索引行」兩層：`sync-check.py` 只比檔案存在性，`SKILL.md` 內容需獨立 diff；restore 時必須兩層一起做，否則 workspace 出現 dead link）；Pattern AAAA 新增（Agent r…
- `references/skill-index-2026-10-24e-session.md` — Pattern GGG 新增（口徑 count regex 只認小寫開頭的 row，10 個大寫開頭的 skill 被漏算：749 vs 759）；Pattern HHH 新增（canonical skill 內 macOS 絕對路徑在 Linux 機器上失效，改用 ~ + os.path.expa…

## 附：2026-10-24 第十 run 新增參考

- `references/skill-index-2026-10-24d-session.md` — Pattern EEE 新增（dangling **tree** 可用 `git reflog expire --expire=now --all && git gc --prune=now` 完全清除，不需要 `--aggressive`；過去多次記為「無害殘留」是錯過，`git fsck --f…

## 附：2026-10-24 第九 run 新增參考

- `references/skill-index-2026-10-24c-session.md` — Pattern BBB 新增（skill 名稱在「同名但內容分歧」時會被 loader 判定 ambiguous 並在 cron 預載入時被 skip，`provably_same_skill()` 需所有候選 sha256 完全相同；`~/.hermes/skills/` 內部的 category…

## 附：2026-10-24 第十二 run 新增參考

- `references/skill-index-2026-10-24f-session.md` — Pattern IIII 新增（量詞分「引入點」3 vs「繼承點」88；`git grep -E` 重複 `-E` 靜默回傳 0 命中的坑）；Pattern JJJ 新增（backup script 自我參照競態，`cp -r` → `tar` pipe 修復，132/132 全收錄）；Patter…

## 附：2026-10-24 第十三 run 新增參考

- `references/skill-index-2026-10-24g-session.md` — Pattern MMM 新增（自我修復 loop 只 patch 非 canonical 路徑＝patch 進黑洞；loader 以 `skill_candidate_rank` 淺路徑勝出，「較新」不等於「會被載入」）；Pattern NNN 新增（文件記載的驗證命令必須實際執行過——header…

## 附：2026-10-27 run 新增參考

- `references/skill-index-2026-10-27-session.md` — Pattern OOO-2 新增（SKILL.md **根本沒有** frontmatter fence，`parse_frontmatter` 回傳 `({}, body)` 不拋例外 → 靜默降級而非載入失敗；通用 YAML 掃描報 `list index out of range`）；Patt…
- `references/skill-index-2026-10-27b-session.md` — **Phase 2 / Phase 3 的「事實來源」方向規則寫反了**：SKILL.md 原本寫死「canonical 為準、單向同步到 workspace」，但 2026-10-27 實測 canonical 與 workspace **輪流出現領先者**（本次 workspace 領先：P0…

## 附：2026-10-28 run 新增參考

- `references/skill-index-2026-10-28d-session.md` — Pattern SSS 新增（canonical 樹 151 個同名 skill 造成 `skill_view` ambiguity；比對必須涵蓋全部檔案不能只比 SKILL.md；78 個 byte-identical 重複已刪、6 個 union 合併、88 個留待裁決；canonical 樹無…
- `references/skill-name-collision-false-positive.md` — **跨樹比對的 key 必須是「相對路徑」，絕對不能用 frontmatter `name`**：canonical 技能樹是多軌並存（`weather` 同時存在 `weather/`、`weather/weather/`、`productivity/weather/`），name-based 比…
- `references/skill-index-2026-10-28-session.md` — 五 Phase 全綠（Vault audit report commit+push、memory 三檔 byte-identical、三項 checker 全綠、cron output 全 < 500、backup 排程今日已跑）；記錄 name-based 比對事故與回滾流程；`.gitignor…
- `references/skill-index-2026-10-28c-session.md` — 15th run：`Skill_Index.md` 的 **purpose cell 與 frontmatter 敘述語意不同步**（27 個，`skill-index-check.py` 抓不到——它只驗口徑/dangling/三型腐蝕，不驗語意一致性）；canonical `vault-chec…

## 附：2026-10-28 第十八 run 新增參考

- `references/skill-index-2026-10-28e-session.md` — Pattern TTT 新增（canonical ↔ workspace 31 個內容分歧檔案，**mtime 不是可靠的同步方向指標**——本次 5 檔方向相反；可靠判定是 superset 測試：canonical 每個非空行都出現在 workspace → workspace 為嚴格超集 →…
- `references/skill-index-2026-10-29b-session.md`

## 附：2026-10-29 第二十 run 新增參考

- `references/skill-index-2026-10-29b-session.md` — Pattern WWW 新增（backup script 遺漏全部三個 `.env` 憑證檔；tar 平鋪 basename 導致同名 `.env` 互相覆蓋 → 需 `EXTRA_ITEMS` 保留相對路徑）；repo 根 `neat-freak/SKILL.md` **第二次**因 `sync-…

## 附：2026-10-29 第二十一 run 新增參考

- `references/skill-index-2026-10-29c-session.md` — Pattern XXX 新增（checker 只驗「被驗的那幾項」：Summary 分解 subtotal 不在覆蓋範圍，32+193+534=759≠760）；Pattern YYY 新增（跨文件口徑矛盾無標明：Skill_Category 581 是 dated snapshot，live ce…

## 附：2026-10-29 第十九 run 新增參考

- `references/skill-index-2026-10-29-session.md` — Pattern UUU 新增（**工作樹批次改寫要先量測「修復 vs 污染」再 commit**：60 檔 HEAD 全部 YAML invalid → worktree 全部 valid、0 regression → 判定為上游 quote-fixer 成果才可 commit）；Pattern V…

## 附：2026-10-26 run 新增參考

- `references/skill-index-2026-10-26-session.md` — Pattern OOO 新增（YAML frontmatter 內混入 Markdown 指令 → Hermes loader 整個跳過該 skill；13 檔 canonical + 5 檔 workspace；必須用 `agent.skill_utils.parse_frontmatter` /…
- `references/skill-index-2026-10-24g-session.md`
- `references/skill-index-2026-07-09-session.md`
- `references/skill-index-2026-10-29d-session.md`
- `references/skill-index-2026-10-29e-session.md`

## 附：2026-10-29 第二十二 run 新增參考

- `references/skill-index-2026-10-29d-session.md` — Pattern XXXX 新增（repo-root 副本第三次落後，根因是 `sync-check.py` 覆蓋範圍不含該路徑且從不比較內容；已實作 content-consistency + repo-root 兩項檢查並以負向測試證明有效）；Vault 914 檔 tag 去重（HEAD/wor…

## 附：2026-11-02 run 新增參考

- `references/skill-index-2026-11-02-session.md` — 五 Phase 全綠；canonical 樹 5 個 `__pycache__` 清理；canonical↔workspace 真分歧 29→34（全部 Pattern TTT 不可機械同步：x-note 平台遷移 / Readme.md 用途不同 / inbox-check 規格版 vs 精簡版）…

## 附：2026-11-03 run 新增參考

- `references/skill-index-2026-11-03-session.md` — cron `33f50df6ac6b` 連續紅燈根因（Pattern CCCC 假雙目標 + Pattern DDDD session 產物只寫 workspace）；canonical 由 2085 → 2504 行（補回 7 個 session reference + 4 個內容落後 refer…
- `references/skill-index-2026-11-03b-session.md` — ⚠️ 本檔「canonical↔workspace 真分歧首次歸零（34→0）」的斷言已被 11-04 run 實測推翻（filecmp 逐檔比對 34 檔分歧原樣存在、mtime 佐證從未同步過 → 11-03 是量測錯誤）
- `references/skill-index-2026-11-04-session.md` — 「歸零」斷言必須附可複現命令＋輸出，測到與宣稱相反的狀態時先查 mtime 分辨「新腐敗」vs「上次量測錯」；ftfy 掃描範圍要標明（vendor/ 與 skill-backups/ 有 24 檔真實 mojibake，屬封存區不修，skills/ 兩樹才是攔截區）

## 附：2026-11-05 run 新增參考

- `references/skill-index-2026-11-05-session.md` — Pattern RRR-2 新增（purpose cell 語意不同步由 upstream 事件持續引入：frontmatter 改寫 3 檔 + 新增 row 手寫摘要 1 檔；RRR 補測必須每次 run 重跑、merge upstream 後立即重跑）；四檔 purpose cell 已同步並…

## 附：2026-11-12 run 新增參考

- `references/skill-index-2026-11-12-session.md` — Pattern EEEE 新增（watchdog pipefail+SIGPIPE false negative：Vault 483 筆變更卻報 clean，修完正確報 520 筆）；Vault 內 218 筆 ` D` 經逐檔比對確認為 Inbox→08-Learning 搬移（211 檔全等 +…
- `references/skill-index-2026-11-12b-session.md` — 同日第二次 run（Hermes cron 18:07 CST = 10:07 UTC 推送）：五 Phase 全綠；sync-check DRIFT 為 **workspace 領先 canonical** 的反向形態（Pattern DDDD），以 superset 測試判方向後單向 works…
- `references/skill-index-2026-11-12c-session.md` — 同日第三次 run（OpenClaw cron 16:00 UTC）：**撞上同日第二次 run 的 competing commit**（兩套排程同時寫 `skill-index-2026-11-12-session.md` → add/add conflict）

## 附：2026-11-13 run 新增參考

- `references/skill-index-2026-11-13b-session.md` — Pattern FFFF 新增（cron 宣告的 skill 若 ambiguous 被 skip，job 仍報 `last_status=ok`；用 `~/.hermes/hermes-agent/.venv/bin/python` + `skill_view()` 逐一量 12 個 job 的…

## 附：2026-11-15 run 新增參考

- `references/skill-index-2026-11-15-session.md` — 五 Phase 全綠；Vault dangling tree+commit（stash-merge 產物 `4a9a4fbb`）經「dangling→HEAD 逐檔差異 + NOT-ANCESTOR」定性後按 Pattern EEE 清除；workspace 領先 canonical 的 Patte…

## 附：2026-11-16 run 新增參考

- `references/skill-index-2026-11-16-session.md` — 五 Phase 全綠；Pattern GGGG 新增（run 之間的籠統標籤會被下個 run 當免死金牌：11-15 說 "16 broken 全是 gitignored transcript scratch"，實測僅 5/16 是 transcript——7 條是 arXiv 落位 remap 漏…

## 附：2026-11-16b run 新增參考

- `references/skill-index-2026-11-16b-session.md` — Pattern HHH 新增（上游 job 改寫 canonical 副本 → 同名樹重新分歧 → ambiguity 復發）；本輪將 stale `productivity/mail-triage` 整棵移入 `.archive/`（零覆寫、零刪除、備份 tarball），cron-declare…

## 附：2026-11-16 16:00 UTC run 新增參考

- `references/skill-index-2026-11-16c-session.md` — Pattern V 新增（同名鏡像副本 → canonical 每次更新即重新觸發 ambiguity；量測 36 組同名 / 27 組 ambiguous / 29 組實測 Ambiguous；`productivity/neat-freak` 備份後移入 `.archive/`；新增 `scri…

## 附：2026-11-17 16:00 UTC run 新增參考

- `references/skill-index-2026-11-17-session.md` — Pattern VVV 新增（curator 的 category 寫入製造同名副本；`find_all_skills()` 的 COLLISIONS:0 是假綠燈；8 組同名安全壓縮；26 組待裁決）

## 附：2026-11-18 run 新增參考

- `references/skill-index-2026-11-18-session.md` — Pattern HHHH 新增（CRLF repo 的 `git diff --check` 誤報 → repo 層級 `core.whitespace=cr-at-eol`）；Pattern JJJJ 新增（OpenClaw 版本更新使既有 cron inferenceBinding 失效 → 需…

## 附：2026-11-18 16:00 UTC run 新增參考

- `references/skill-index-2026-11-18b-session.md` — Pattern KKKK 新增（mojibake 修復必須 fence-aware + encoding-only；ftfy 預設 config 會改寫合法 CJK 全形標點；新增 `scripts/mojibake-repair.py` 守門腳本；本輪修復 13 檔真實腐敗，ftfy 已安裝於 `…

## 附：2026-11-19 16:00 UTC run 新增參考

- `references/skill-index-2026-11-19c-session.md` — Pattern LLLL 新增（跨主機共用同一 Git repo + `SKILL.md` 內寫死主機特定絕對路徑 → 每輪 cron 各改一次 → **divergence ping-pong**；兩邊的改動「各自在對方主機上都是對的但互斥」，衝突不是誰對誰錯）；`git merge-tree -…

## 附：2026-11-19 run 新增參考

- `references/skill-index-2026-11-19-session.md` — Pattern HHHH-1119 新增（跨端 triage 把新檔寫進已退役 legacy 目錄 + `[[../]]` relative 前綴滲進 wikilink；basename-fallback 掃描對 91 條死鏈全綠＝假綠，必須跑嚴格模式）；mac 端 triage 與 mail-tr…
- `references/skill-index-2026-11-19b-session.md` — 18:00 CST 第二十四 run：五 Phase 全綠；SKILL.md 記載的 `.venv/bin/python` 在本機不存在（uv tool 安裝，真實路徑 `~/.local/share/uv/tools/hermes-agent/bin/python`，照文件跑量測會假崩潰）；三副本…

## 附：2026-11-20 16:00 UTC run 新增參考

- `references/skill-index-2026-11-20b-session.md` — Pattern MMMM 新增（跨主機共用 repo 承載「工具是否存在」等**主機特定事實** → 遠端清理在本機是**錯誤事實**；himalaya / xurl / mail-triage cron 在 `/home/pigo` 實測**全部存在** → 遠端 `9d5befc7db` 的刪除…

## 附：2026-11-21 run 新增參考

- `references/skill-index-2026-11-21-session.md` — 五 Phase 全綠；Vault dangling tree `cc86af2c` 按 Pattern EEE 清除（fsck 全無輸出）；Pattern DDDD 反向形態**常態化處置**：遠端主機（/home/pigo）run 把 SKILL.md 改寫成 host-agnostic 版領先…

## 附：2026-11-20 第二十五 run 新增參考

- `references/skill-index-2026-11-20-session.md` — HHHH-1119 第三实證：本機 12:00 triage（X-Notes 落位）與 mac 端 content-first 落位把同一批 200 擬搬到不同目的地→ 434 筆 rename/rename 衝突

## 附：2026-11-24 run 新增參考

- `references/skill-index-2026-11-24b-session.md` — 18:00 CST run（/home/x）：五 Phase 全綠，2 修復（Skill_Index Category Map 38→37 三口徑歸 760；孤兒 `SKILL.md.bak-20261110` git rm）
- `references/skill-index-2026-11-24-session.md` — `mojibake-repair.py` 在 /home/x 兩棵樹**全部缺席**（11-18 建立於另一台主機；SKILL.md 引用 3 次但腳本不存在＝Pattern DDDD 反向）→ 依 Pattern KKKK 規格重建，含兩個自抓 bug：(1) `from ftfy import…

## 附：2026-11-25 00:00 CST run 新增參考

- `references/skill-index-2026-11-25-session.md` — 00-Inbox 清空 62 檔 content-first 落位（git mv 零刪除、frontmatter 62/60+2 location 驗證 0 mismatch、搬遷後殘留引用 grep=0、index 死鏈 0）；遠端注入 2 檔 merge 後立即落位；**新結構債上呈：root…

## 附：2026-11-26 18:00 CST run 新增參考

- `references/skill-index-2026-11-26-session.md` — upstream merge `905d5dab` 在 Skill_Index.md 掛出 `## 補充：Matt Pocock skills` 區段，**11 個 row 與 Root-level 完全重複**（checker [1][2] 首次即捕獲 -13 drift）→ 刪重複 row、獨有…

## 附：2026-11-26 16:00 UTC run 新增參考

- `references/skill-index-2026-11-26b-session.md` — 本機（/home/pigo）同日 run

## 附：2026-11-28 run 新增參考

- `references/skill-index-2026-11-28-session.md` — **Pattern KKKK 延伸：mojibake gate 會吃掉「教材本體」**

## 附：2026-11-29 run 新增參考

- `references/skill-index-2026-11-29-session.md` — **Pattern QQQQ 新增**（frontmatter 注入器吞掉閉合 `---` fence：`location: "X/"## 標題` 黏同一行 → YAML 整段 parse 失敗；RR/SS 家族第三型；偵測 `^location: "[^"]*"\#\# ` 全 vault gre…

## 附：2026-11-30 run 新增參考

- `references/skill-index-2026-11-30b-session.md` — 18:00 CST run（/home/x）：入庫跨 repo 成套的 **Vault Filing Authority 治理契約**（Vault 6 檔 commit+merge 8 遠端 commits；x-agent `get_inbox_dir()` fail-closed X-Notes…
- `references/skill-index-2026-11-30-session.md` — 例行 run（06:00 CST, /home/x），五 Phase 全綠，無新 Pattern

## 附：2026-11-30 16:00 UTC run 新增參考

- `references/skill-index-2026-11-30c-session.md` — 第三十 run（/home/pigo，16:00 UTC）

## 附：2026-12-01 run 新增參考

- `references/skill-index-2026-12-01-session.md` — 例行 run（06:00 CST, /home/x），五 Phase 全綠，無新 Pattern

## 附：2026-12-02 run 新增參考

- `references/skill-index-2026-12-02b-session.md` — 18:00 CST 例行 run（/home/x），五 Phase 全綠，無新 Pattern；Vault ff-only 拉齊遠端 9 commits（新檔落點稽核零退役區違規）、fsck 無輸出；Skill_Index 762 七項全綠 + 雙向 762=762；RRR 0；collision…
- `references/skill-index-2026-12-02-session.md` — 例行 run（06:00 CST, /home/x），五 Phase 全綠，無新 Pattern

## 附：2026-12-03 run 新增參考

- `references/skill-index-2026-12-03-session.md` — **Pattern AAAA 新增**（雙空柵欄 frontmatter：檔案以 `---\n---\n` 開頭、真實 frontmatter 後又 `---\n---\n` 收尾 → YAML parse 為空、properties 靜默失效；QQQQ 不同族
- `references/skill-index-2026-12-03b-session.md` — 06:00 CST 例行 run（/home/x），五 Phase 全綠，無新 Pattern

## 附：2026-12-03 12:00 CST run 新增參考

- `references/skill-index-2026-12-03c-session.md` — 12:00 例行 run（/home/x），無新 Pattern

## 附：2026-12-01 16:00 UTC run 新增參考

- `references/skill-index-2026-12-01b-session.md` — 第三十一 run（/home/pigo，16:00 UTC）

## 附：2026-12-02 16:00 UTC run 新增參考

- `references/skill-index-2026-12-02c-session.md` — 第三十二 run（/home/pigo，16:00 UTC）

## 附：2026-12-04 16:00 UTC run 新增參考

- `references/skill-index-2026-12-04c-session.md` — 第三十三 run（/home/pigo，16:00 UTC）

## 附：2026-12-05 04:00 UTC run 新增參考

- `references/skill-index-2026-12-05d-session.md` — 第三十四 run（/home/pigo，04:00 UTC）

## 附：2026-12-03 18:00 CST run 新增參考

- `references/skill-index-2026-12-03d-session.md` — 例行 run（/home/x），無新 Pattern

## 附：2026-12-04 00:00 CST run 新增參考

- `references/skill-index-2026-12-04-session.md` — 例行 run（/home/x），無新 Pattern

## 附：2026-12-04 18:00 CST run 新增參考

- `references/skill-index-2026-12-04b-session.md` — 例行 run（/home/x），無新 Pattern

## 附：2026-12-05 00:00 CST run 新增參考

- `references/skill-index-2026-12-05-session.md` — 例行 run（/home/x），無新 Pattern

## 附：2026-12-05 06:00 CST run 新增參考

- `references/skill-index-2026-12-05b-session.md` — 例行 run（/home/x），五 Phase 全綠，無新 Pattern

## 附：2026-12-05 12:00 CST run 新增參考

- `references/skill-index-2026-12-05c-session.md` — 例行 noon run（/home/x），無新 Pattern

## 附：2026-12-07 16:00 UTC run 新增參考

- `references/skill-index-2026-12-07-session.md` — 第三十七 run（/home/pigo，16:00 UTC）

## 附：2026-12-06 16:00 UTC run 新增參考

- `references/skill-index-2026-12-06-session.md` — 第三十六 run（/home/pigo，16:00 UTC）

## 附：2026-12-05 16:00 UTC run 新增參考

- `references/skill-index-2026-12-05e-session.md` — 第三十五 run（/home/pigo，16:00 UTC）

## 附：2026-12-08 04:00 UTC run 新增參考

- `references/skill-index-2026-12-08-session.md` — 第三十九 run（/home/pigo，04:00 UTC）

## 附：2026-12-07 17:00 UTC run 新增參考

- `references/skill-index-2026-12-07b-session.md` — 第三十八 run（/home/pigo，17:00 UTC）

## 附：2026-12-08 16:00 UTC run 新增參考

- `references/skill-index-2026-12-08b-session.md` — 第四十 run（/home/pigo，16:00 UTC）

## 附：2026-12-09 16:00 UTC run 新增參考

- `references/skill-index-2026-12-09b-session.md` — 第四十一 run（/home/pigo，16:00 UTC）

## 附：2026-12-10 04:00 UTC run 新增參考

- `references/skill-index-2026-12-10-session.md` — 第四十二 run（/home/pigo，04:00 UTC）

## 附：2026-12-10 07:13 UTC run 新增參考

- `references/skill-index-2026-12-10b-session.md` — 第四十三 run（/home/pigo，07:13 UTC）

## 附：2026-12-10 16:00 UTC run 新增參考

- `references/skill-index-2026-12-10c-session.md` — 第四十四 run（/home/pigo，16:00 UTC）

## 附：2026-12-11 16:00 UTC run 新增參考

- `references/skill-index-2026-12-11-session.md` — 第四十五 run（/home/pigo，16:00 UTC）

## 附：2026-12-12 06:50 CST run 新增參考

- `references/skill-index-2026-12-12-session.md` — 第四十三 run（/home/x）：Pattern LL 變體（併發 pull 使 session 內分析過期——bb-browser drift 修復方案被 `076d15f1` full rescan 搶先，修復腳本首个 assert 即時 catching staleness、零半套寫入）；未…

## 附：2026-12-12 18:00 CST run 新增參考

- `references/skill-index-2026-12-12b-session.md` — 第四十四 run（/home/x）：跨主機 rescan `4dac69d4` 把共享索引「校正」成掃描主機磁碟的樣貌——灌入 68 條 dangling（gstack-latest mirror ×63〔gitlink 已被 `25b756a2` 移除，63 條全有有效 counterpart →…

## 附：2026-12-13 06:00 CST run 新增參考

- **[references/skill-index-2026-12-13-session.md](references/skill-index-2026-12-13-session.md)** — 第四十五 run（/home/x）：五 Phase 全綠，無新 Pattern。Vault dangling tree `43a6319f`（21,868 entries 全 vault 舊快照、sub-blob 全可達）按 Pattern EEE 清除 → fsck 全無輸出；P1 = Pattern MMMM 常態（repo 為兩主機並陳超集）→ 不覆寫、目標性刷新複測日期（`17d894cf`）；跨主機 merge（遠端 ahead 4，merge-tree 預檢零衝突）收斂 0/0（`30a58794`）；Skill_Index 768 三口徑 + 7/7 全綠、雙向比對 2 筆 raw 例外均定性非問題（Category Map 格式說明行 + `.archive/` 歸檔區）→ 實際 768=768；RRR 0；frontmatter 2,441 檔 0 invalid；mojibake gate 12,877 檔 0 hits（raw badness 掃描 35 hits 全為教材本體假陽性，Pattern KKKK 準確）；collision 685/91/10/**81 AMBIG** 持平；SKILL.md 五副本全等（Phase 3 量測 `137c6089…`，附錄寫入後再同步）；cron output max 50 無需清理；備份 `2026-12-13_030057`（490 MB / 25,430 entries）產物斷言通過。**異常記錄**：collision-check 首跑輸出 664/4 + 舊版 `⚠` crash，重跑 3 輪確定性 685/10/81 → 以重跑為準（checker 輸出可疑先重跑驗證確定性，Pattern W 同族）。Curator 新 skill `vault-git-sync`/`verification-before-completion` 僅在 canonical 未進 repo（領先缺口同族狀態）。

## Pattern TTTTT（2026-12-13 第四十六 run 初發現）：不要手寫 YAML 解析器——重建管線的 parser bug 比資料 bug 更危險

**通則**：**不要手寫 YAML 解析。** 手寫解析器會在真實世界的 YAML 邊界情況上出錯，而且**錯得安靜**
（不 crash，產出看似合理的資料）。

2026-12-13 實測三種失效模式（全部來自 `docs/.index-rebuild/generate_index_rows.py` 的同一組手寫掃描器）：

| # | 失效模式 | 症狀 | 受影響 |
|---|---|---|---|
| 1 | **block scalar 的空行被當成結束** | `description: \|` 的多段落 skill，purpose cell **截斷在第一段末尾** | **14 筆** |
| 2 | **single-quoted scalar 的 `''` 轉義被剝掉** | `don''t`（YAML 轉義）被剝成 `don''t` 而非 `don't` | 1 筆（`ce:brainstorm`） |
| 3 | **double-quoted scalar 的 `\"` 轉義被剝掉** | `\"review since X\"` 而非 `"review since X"` | 2 筆（`code-review`、`darwin-skill`） |

**修法**：改用 PyYAML（`yaml.safe_load`）解析 frontmatter，手寫路徑只保留為 **fallback** 且必須註明。
量測支撐：`skills/` 下 803 檔 frontmatter **PyYAML 全部解析成功、0 失敗** → PyYAML 可安全依賴。

```python
def read_block_scalar(text: str) -> str:
    """✅ 正確：block scalar 的空行是「段落分隔」，
    block 結束於「第一個非縮排且非空白的行」，不是第一個空行。"""
    end = text.find("\n---", 3)
    if end < 0:
        return ""
    out = []
    in_block = False
    for line in text[3:end].splitlines():
        if not in_block:
            if line.lstrip().startswith(("description:", "purpose:")):
                val = line.split(":", 1)[1].strip()
                if val.startswith(("|", ">")):
                    in_block = True
            continue
        if not line.strip():
            if out:
                out.append("")   # 空行 → 段落分隔，繼續收集
            continue
        if line[:1] in (" ", "\t"):
            out.append(line.strip())
        else:
            break
    return " ".join(x for x in out if x).strip()
```

**更重要的通則**：
> **「重建型工具」的 parser bug 比資料 bug 更危險。** 索引看起來全綠（checker 7/7 ALL CLEAN），
> 但**重建來源**（`01-disk-inventory.json` / `02-input-*.json` / `03-rows-G*.md`）早已被錯誤的 parser 寫壞。
> `skill-index-check.py` 只驗**結構口徑**（row 數 / header / dangling / api_key 加總），
> **不驗 purpose cell 的語意** → 19 筆失真的 purpose cell 可以一路通過所有 checker。

→ 因此 **RRR 語意補測（purpose cell vs frontmatter description）必須是每輪的常規步驟**，
不是「修一次就結案」的歷史債（呼應 Pattern RRR-2）。

## Pattern UUUUU（2026-12-13 第四十六 run 初發現）：只加 row 不改 header → 三處口徑同時落後 1

**現象**：`c73b6f113b`（`feat(skill): add x-image-prompt-collection skill and index registration`）
新增了 1 筆 row，**但只加 row、沒更新任何 header**。

**一次性打壞三個口徑**（這是為何「看起來只差 1」實際上要改三處）：

| 口徑 | 修復前 | 修復後 |
|---|---|---|
| Summary `Active Skills` | 768 | 769 |
| Category Map `Root-level Skills` + section header | 160 | 161 |
| api_key breakdown `需要` | 32 | 33 |

**偵測指紋**：`skill-index-check.py` 的 check **[1] / [2] / [6] 同時報錯，且三者差異都是 1** →
這個組合**本身就是「只加了 row 沒改 header」的指紋**。若三者差異數字不同，則是另一種成因（別亂套這個修法）。

**修復**：走 `generate_index_rows.py` → `merge_index.py` 全流程，**不要手改 header** ——
手改會漏掉 Category Map 與 api_key breakdown 兩處。

**驗證關鍵**（防止「修壞一個正確的索引」）：
```bash
# 修復前後的 path set 必須完全相同 —— 證明純 header 修復、無增刪任何 skill
python3 - <<'PY'
import re, subprocess
ROW = re.compile(r'^\| [^|]+\| [^\s|]+\.md\s+\|')
def paths(t):
    return [[p.strip() for p in l.strip().strip('|').split('|')][1]
            for l in t.splitlines() if ROW.match(l)]
old = subprocess.run(['git','show','HEAD:docs/Skill_Index.md'],capture_output=True,text=True).stdout
new = open('docs/Skill_Index.md').read()
po, pn = paths(old), paths(new)
print(len(po), len(pn), "added:", set(pn)-set(po), "removed:", set(po)-set(pn))
PY
```

## Pattern VVVVV（2026-12-13 第四十六 run 初發現）：`git stash` 會把「尚未 stage 的刪除」從 commit 裡偷走

**現象**：一個宣告「move 5 個檔案」的 commit，最後只做了一半——**新增到位、刪除遺失**，
檔案同時存在兩個位置（內容 byte-identical → **walker 不報錯、checker 不報錯**）。

**根因序列**：
1. 作者 `git add` 了**新增**檔，**刪除尚未 stage**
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

**相關：孤兒 rebase 的處置**（2026-12-13 第四十六 run 實戰）

Vault 卡在 rebase 中逾 3 小時、無 live git 行程、無 `.git/index.lock`、近 30 分鐘工作樹 0 變動
→ 判定為**孤兒 rebase**（非進行中作業）→ 可安全接手。

衝突兩側**都是有效新增內容**（不是重複）時，正確解法是**合併保留兩側**，不是二選一：
```
edit → 保留 HEAD 側 + 保留 theirs 側（修正 theirs 側自帶的格式瑕疵）
git add <conflicted file>
GIT_EDITOR=true git rebase --continue
```
事後驗證：全 vault **0 個 conflict marker**、兩側內容皆在、被引用筆記確實存在於磁碟。

## 附：2026-12-13 16:00 UTC run 新增參考

- **[references/skill-index-2026-12-13b-session.md](references/skill-index-2026-12-13b-session.md)** — 第四十六 run（本機 `/home/pigo`）：實質修復輪，3 個真實缺陷。① **索引口徑假綠**：`c73b6f113b` 只加 row 不改 header → Summary 768→769 / Root-level 160→161 / api_key 需要 32→33 **三處同時落後 1**（Pattern UUUUU，指紋 = check [1][2][6] 同報且差異皆為 1）；雙向比對 disk-only=0 / index-only=0 → row 本身正確，純 header 問題；走 `generate_index_rows.py`→`merge_index.py` 修復，**path set vs HEAD 完全相同（769=769、added 0 / removed 0）** 證明純修復。② **重建管線 parser bug**（Pattern TTTTT）：`frontmatter()` 手寫 YAML 掃描器 + `_read_block_scalar()` 在**第一個空行**截斷 block scalar → **19 筆 purpose cell 失真**（14 block-trunc + 1 quote-strip + 2 backslash），**checker 7/7 全綠卻全數漏判** → 改用 PyYAML（803 檔 0 解析失敗）+ 修空行邏輯 → **RRR mismatch 19→0**。③ **Vault 孤兒 rebase 救援**：卡在 `pick 03e78c90d` 逾 3 小時（無 live git 行程 / 無 index.lock / 近 30 分鐘 0 檔案變動）→ 衝突兩側皆有效新增 → **合併保留兩側**（順手修正 theirs 側自帶的 11 欄畸形分隔列，origin/main 確認無此瑕疵）→ `rebase --continue` 成功 → **0 behind / 2 ahead**、全 vault 0 conflict marker。④ **Pattern VVVVV**：`git stash` 把未 stage 的刪除從「move」類 commit 裡偷走 → Vault 5 組 news 檔重複（byte-identical → walker/checker 皆不報錯），另一半 deletion 滯留 `stash@{0}`（`DD` 記錄），因同 stash 混有他人 index 更新且含舊 `last_ingest` → **本輪只記錄不動作，待人工裁決**。⑤ **REVERSE-DRIFT 方向判定**：canonical 4043 行 vs repo 4055 行 → 是 **repo 領先**，`sync-to-workspace.sh` 的 canonical→workspace 方向會**把新內容蓋回去**（陷阱）→ 改由 repo 補齊 canonical；最終 **SKILL.md 五副本 md5 全等 `6329ffac…`**、references **157 × 3 棵樹 byte-identical**、`sync-check.py` CLEAN / exit 0、REVERSE-DRIFT 消除。⑥ 其他：`c73b6f113b` 之外的索引零增刪；cron output 22 目錄 max 50 < 500 無需清理；backup 7 份（保留上限 7）正常；**Hermes cron 5 個 job error**（晚報/Gmail/Digest/X 監控皆為「工具迭代上限截斷，未完成 commit/push」→ 與 Vault rebase 滯留同根源）；**`Weekly Vault Defrag` job 的 vault 路徑錯誤**（寫 `/home/pigo/Documents/Pigo`，實際 `Pigo_Obsidian`）待修。

## 附：2026-12-14 04:33 CST run 新增參考

- `references/skill-index-2026-12-14-session.md` — 第四十六 run（/home/x）：五 Phase 全綠；12-13 18:00 failed run（context overflow 261694/262144）後第一輪——04:32 五副本 SKILL.md 压缩（4,055→1,191 行、附錄改一行式）驗證入庫；vault ff-pull `9a08616d9` + Pattern EEE prune 3 reflog-only objects；P1 複測日期刷新（MMMM 並陳判定沿續、零結構動作）

## 附：2026-12-14 06:00 CST run 新增參考

- `references/skill-index-2026-12-14b-session.md` — 第四十七 run（/home/x）：五 Phase 全綠，無新 Pattern；P1 兩副本差異＝MMMM 並陳 superset（run 46 裁決沿續、零結構動作）；collision 91/81 持平、mojibake 12,889 檔 0 hits、cron-declared UNRESOLVABLE=[]；backup 03:01 已跑（21 份）

- `references/skill-index-2026-12-14c-session-xhost.md` — 第四十八 run（/home/x；同名 `skill-index-2026-12-14c-session.md` 為本機 /home/pigo 第四十八 run，兩者並存不覆蓋）：upstream date-priority synthesis `5b7bbf20`（PR #4）雙層 damage——workspace copy 缺 51 檔（49 session refs + 2 scripts，SKILL.md 附錄 dead-link 證明係合成 side-effect）+ 14 檔被舊 branch 狀態覆蓋（ws-only 行全係 /home/pigo、/Users/pigo 舊路徑）→ canonical 為準全數 restore/覆蓋；同一 merge 引入 `a2d66c1b` dead-skill archive → Skill_Index 17 dangling rows 移除、三口徑重算 769→752（api 33/197/522）；Skill_Category [7] claim 595→581 自我修復；Pattern SSSS 候選（dead-link 檢查＝合成 side-effect vs 有意清理的判定法）

## 附：2026-12-15 06:00 CST run 新增參考

- `references/skill-index-2026-12-15-session.md` — 第四十九 run（/home/x）：`5b7bbf20` 合成第二輪 damage 修復——memory P0/P2 以 canonical 回補（≡`dee6cef8` 逐字節驗證）、handoffs 21 檔回補（canon 20＋repo-only 1 自 `5b7bbf20^` checkout，跨主機聯集 17 檔保留）；54 檔分歧 superset 分類→3 檔機械同步（darwin/weather `triggers:`→canonical、aihot 繁中介紹→ws）、51 真分歧留裁決；cron output 7 天保留首跑 −258 檔/8.4 MB；vault dangling 清零；分類器升格 `scripts/classify-skill-diff.py`；mojibake gate 密封區排除升格（`_dead-skills`/`_archived`/`Unused_Codex_Skills`）＋live 區 `--apply` 修復 56 檔、複測 0 hits／exit 0（PR #4 merge 帶入 91 legacy hits、35 屬密封區噪音）

## 附：2026-12-15 06:00 UTC run 新增參考

- `references/skill-index-2026-12-15b-session.md` — 第五十 run（/home/pigo）：3 個真實缺陷全修——①worktree `docs/Skill_Index.md` 被舊版覆蓋（**HEAD blob 對、worktree blob 錯**，RRR 1→0；**checker 7/7 全綠不保證 worktree 正確，必須另比對 worktree blob vs HEAD blob**）；②Vault 半套搬遷（**Pattern VVVVV 再犯**：`git commit -- <paths>` 漏帶 source deletion → `A` 而非 `R` → `git commit --amend` 補齊；**move 類 commit 必須驗兩端**）；③上游樹合成傷害量化（`merge-tree` 實測 **138 檔 skills/ 刪除且磁碟無任何對應副本**、`_dead-skills` 1,555→15,587、merged index 755 rows vs header 752）→ **Agent repo 不合併**，改以**選擇性 restore** 吸收上游實質內容（9 個 2026-07 handoff + 12-15 session ref + 12-14c 改名 `-xhost.md` 兩版並存）；**Vault 合併成功（0 衝突，HF-papers 61 section 完整保留）**，merge 前用 **path-limited stash** 處理其他 worker 的 2 個 blocker。

## 附：2026-12-15 18:00 CST run 新增參考

- `references/skill-index-2026-12-15c-session.md` — 第五十 run（/home/x）：PR #5 merge 吸收輪——superset 測試證明 workspace 1,456 行 SKILL.md 為 canonical 1,204 行的嚴格超集（僅 2 條「缺失」行皆格式升級：run-45 條目純文字→link 格式＋完整描述、run-48 條目→`-xhost` 改名並存）→ Pattern DDDD 反向收斂：canonical + openclaw ×2 ← workspace、references +3（12-13b/12-14c-xhost/12-15b）＋12-14c 以 /home/pigo 版覆蓋（`-xhost` 與原 canonical 版 byte-identical、零損失）；Skill_Index **維持 769**——17 dangling = `/home/x` 側 `_dead-skills` 歸檔（`a2d66c1b` 440+ dead skills）、/home/pigo 側 live → MMMM 主機特定事實，ping-pong 防範（不再砍）；darwin-skill/README.md ws 嚴格超集（35 行 AGENT_DIRECTORY_README 區塊）→ canonical；五副本 md5 重驗 unique=1（1,456 行）；classifier 51→50、ws_superset 歸零；vault ff `100fa6208`（PR #12）＋fsck 零輸出；mojibake gate 11,646 檔 0 hits；P0/P2 byte-identical、P1=MMMM 並陳（兩側 12-15 複測皆真）、handoffs 42⊂62；cron output max 18<500 且 >7 天=0、backup 03:00 已跑（21 份）

## 附：2026-12-16 06:00 CST run 新增參考

- `references/skill-index-2026-12-16-session.md` — 第五十一 run（/home/x）：五 Phase 全綠＋1 修復——①**5b7bbf20 合成傷害第二波**：5 個 live SKILL.md frontmatter fence 被 date-priority synthesis 剝離（inside-finding 同時路徑退轉 `E:/obsidian`）→ `git checkout 5b7bbf20^` 還原 → Hermes parser 5/5 OK（`3dffc786`）；**盲點教訓**：`classify-skill-diff.py` 只覆蓋兩樹都存在的檔案，**repo-only 檔案是結構性盲區**——run 48/49/50 修了 memory/handoffs/references 三層卻漏了 skills/ 樹，安全網是 frontmatter 掃描的 EMPTY_FM 清單；②Pattern M rebase（local 1 vs origin 20，mac-mini-2 整合鏈；預檢 origin 未觸及修復檔 → 零衝突）→ **合併後索引 776=776 ALL CLEAN、17 條 MMMM dangling 被遠端 `2bcae0cd fix(index): reconcile` 解決**（口徑 769→776 為遠端 +7 rows）；③P0/P2 identical、P1=MMMM 並陳沿續、handoffs 42⊂62；classifier 50 true-diverge 持平；cron output 45 檔免清理；backup 03:00 已跑（21 份）

## 附：2026-12-16 12:00 CST run 新增參考

- `references/skill-index-2026-12-16b-session.md` — 第五十二 run（/home/x）：cron 複審輪——①**Agent repo mirror 漂移修補**：`neat-freak/references/` 停滯 12-14b（19 檔）vs canonical/workspace 166 檔 → 回補 6 個 session refs（12-14c/12-14c-xhost/12-15/12-15b/12-15c/12-16）＋12-16b（本 run）；SKILL.md 三副本 md5 維持全等；**sync-check.py 盲點**：未涵蓋 repo-root mirror references/ 深度，漂移三天未被偵測；②**vault index 層死鏈修復 ×7 檔**（零刪除資料檔、CRLF-safe）：07-Daily（每日精華 stale row 重導＋重複列移除 ×2；finance-cron 月目錄連結複驗健康——「雙重前綴」實為 `2026/08/` 誤讀）、AI-Tools ×2（Try2mo → 04_AI-Engineering-Tools 實檔）、LLM-Wiki-Index（every_工作流 08_Creative-Applications 殘留路徑）、inbox-triage（vista8/dotey → 09-Article-Notes、`|-` typo）、vault-organization（13 條裸 skill link → `<skill>/index` 或 `/SKILL`、llm-wiki/note-update 已可解析照留、jackywine 重複列移除）、03-Resources（yaojingang → dotey dedup 存活檔）；③**shortest-path resolver 消滅假死類**：`08-Learning/index` ×230、vault-organization children ×12 確認為 checker 假死（實檔存在）不列入修復；④**known-dangling 存量盤點留 Pigo**：x-note2 ×60（never-existed/dedup `5619b92ab`）、STATUS_2026-04-2x ×39（retired）、Briefing 09-12/13/14 晚報（从未建立）、finance-cron 09-04（从未存在）、Eight-Years/PARA（ambig ×4）、AI-Tools vs 04_AI-Tools 雙軌、tags 8,205/529 變體群、ID-drift 雙胞胎 ×6

## 附：2026-12-16 18:00 CST run 新增參考

- `references/skill-index-2026-12-16c-session.md` — 第五十三 run（/home/x）：五 Phase 全綠＋2 修復——①**RRR purpose cell ×3**（checker 7/7 全綠仍漏判，RRR-2 常態）：`100-layout-compositions`（body 片段 `Use when the user asks about:`）、`Paper-Read`（fence 片段 ` ```yaml `）、`inside-finding`（bullet 片段）→ 三型指紋一致＝**purpose cell 抓到 SKILL.md body 片段而非 frontmatter description** → PyYAML 回填 → RRR 3→0（checked=772）；②**openclaw 兩副本 staleness**（1464 vs canonical 1468，缺 12-16b 附錄）→ diff 純刪除證明 canonical 嚴格超集 → 正向同步 → **五副本 md5 全等 `f8fea1eb`**、sync-check CLEAN；③Vault dangling `b689cb8d`（run-52 rebase 前舊快照，vs HEAD 差 137 檔；HEAD `3885b58b4` --stat 與其完全相同＝7 檔修復已 absorb）→ Pattern EEE prune → fsck 零輸出；P0/P2 identical、P1=MMMM 並陳沿續（兩側守門 block 齊全、零動作）；mojibake gate 11,662 檔 0 hits；collision 91/81 AMBIG 持平；cron output max 20 免清理；backup 03:00 已跑（487 MB）。

## 附：2026-12-17 00:00 CST run 新增參考

- `references/skill-index-2026-12-17-session.md` — 第五十四 run（/home/x）：vault-centric 整理輪——ff-merge `wip/pigoserver2-inbox-20261216`（+3：291 死鏈修復＋12-16 晚報）；00-Inbox 存量 37 檔全數歸檔（19 x-note → 12 目的地、yaojingang → `04-Archive/inbox-dedup-2026-12-17` 與 01-Projects 擴充版重複；17 llm-wiki/youtube → Agent-Workflow ×13 等 5 目的地、ProAI-Clips ×6 CRLF→LF；digest → `08-Learning/AI-News/`＋frontmatter 補齊——triage 對照表 `07-Daily/AI-News/` 被 `location:` 欄位實證推翻）；transcript → `Agent-Workflow/transcripts/`＋欄位 re-point；index.md 手術——重複 12-15 x-note section 合併（56→25 rows：phantom 21＋dup 10 移除）、Nitro capture section 17 rows、HF 重複 section b1⊃b2 → 刪 b2、死鏈掃蕩補 `<path>` 角括號支援（第一版誤判 338 false-dead）→ **0 dead**；11 目的地索引＋log/STATUS prepend；commit `fa5d1ab9a`。Phantom index rows（列从未 commit 進 git 的檔名）＝Pattern N 家族變體候選。

## 附：2026-12-17 06:00 CST run 新增參考

- `references/skill-index-2026-12-17b-session.md` — 第五十五 run（/home/x）：例行 run，五 Phase 全綠，無新 Pattern——vault 乾淨同步＋fsck 零輸出；P0/P2 md5 全等、P1=MMMM 並陳沿續（12-17 複測：himalaya/xurl/gmail_app_password/config 全不存在、7 jobs 無 mail-triage；HF papers section `16e37f6b` 屬 /home/pigo 視圖，run 49–53 裁決涵蓋不回補）；sync-check CLEAN＋五副本 md5 全等 `b898542a`（附錄前）；classifier 50 true-diverge/0 superset 持平；index-check ALL CLEAN（776）；RRR 772/0；collision 91/81 AMBIG 持平；**cron output 7 天保留重新套用**（`cron-output-cleanup.py` −10 檔/1031.4 KB，12-08/09 殘留——run 52/53 目測口徑漏抓，教訓＝腳本為唯一口徑）；backup 03:00 ok（`hermes_2026-12-17_030018.tar.gz`，21 份/9.6 GB）；mojibake gate 11,828 檔 0 hits（一律 `/usr/bin/python3`，venv python3 無 ftfy）。

## 附：2026-12-17 12:00 CST run 新增參考

- `references/skill-index-2026-12-17c-session.md` — 第五十六 run（/home/x）：Inbox 4 檔歸檔 + PR#15 merge damage 修復輪——①ff-pull +3（#15/#19/#20）→ 4 檔歸檔：finance ×2 → `07_Business-Finance/finance/`（**推翻 18-Wealth 假設**——以 12-08..12-14 連續 5 例慣例決定）、News-Update+Digest → `AI-News/`；12-16 finance 版原無 frontmatter 補齊，全部補 status/filed-date/location；②index surgery 10,716→5,443 行：**Pattern NN 候選 merge-back damage**（PR#15 舊版区块 merge-back → 重複 section ×2 + 59 space 列 + 檔尾舊快照 v2 5,139 行）——3 列重登記、56 列丟棄、HF copy B 刪（75 行僅差 1 空行）、v2 尾部刪（subset 驗證 15 行差異全有 v1 更新版）、ledger +3 + 去重，**25 canonical 列全 live**；③**surgery 二次重掃教訓**：space 列交錯嵌入 canonical 区块（3 列），第一版手術漏刪 → 術後 grep 全表重掃發現；④**basename 近碰撞**：yaojingang `效果.md`（archive dedup）vs `效果 1.md`（canonical）——新增列指向 archive 副本，比對後刪除；⑤LLM-Wiki-Index 死鏈 ×166 re-point（11 PR#15 + 155 bulk；21 phantom 留 Pigo）；**18,325 行兩半拼接（975 行分歧）留專輪**；⑥gates：mojibake 20,872/0、index-check ALL CLEAN（776）、RRR 772/0、classifier 50/0 持平、collision 91/81 持平、sync CLEAN、SKILL.md ×3 `94b1ca9f` 全等；cron output −1 檔/2.4 KB；audit-wikilinks unresolved 25,381 基線持平（re-point 屬路徑衛生——audit 以 basename 解析）。Commit `78a7214f4`。

## 附：2026-12-17 18:00 CST run 新增參考

- `references/skill-index-2026-12-17d-session.md` — 第五十七 run（/home/x）：五 Phase 全綠＋1 組修復——workspace 樹 **10 檔 invalid frontmatter**（run 53 報 0 invalid 後由 `5b7bbf20` synthesis＋run-49 sync 引入、runs 54–56 漏判三輪）：五型語法缺陷（quoted-scalar 尾隨文字 ×2、3 空格縮排 ×3、缺列表 dash ×1、plain 多行含 `: ` ×1、未引號含 `: ` ×2）＋ Paper-Read 無 fence（OOO-2 降級→補最小 frontmatter）；canonical 856 全 valid 不受影響；複測 0 invalid/2045。**教訓：frontmatter 掃描不在 five-Phase 清單內＝盲點，merge/synthesis/sync 後必須重跑**（RRR-2 同族）。其餘：P1=MMMM 並陳沿續（12-17 複測）、handoffs 42⊂62、index-check ALL CLEAN 776、RRR 772/0、classifier 50/0、collision 91/81、mojibake 11,832/0、cron output max 18 全 <7 天、backup 03:00 已跑（21 份/30 天保留）。

## 附：2026-12-17 16:00 UTC run 新增參考（/home/pigo 側，session ref 12-17e）

- `references/skill-index-2026-12-17e-session.md` — 第五十六 run（/home/pigo）：**災難救援輪**——①**PR #18 於 2026-12-16 22:40:33Z 被 closed 未合併**（`mergedAt: null` / `mergeCommit: null`），其 `0ad6fc41c` 的 **42 篇 x-note 只存在於本機分支**（`git for-each-ref refs/remotes` 全比對 → 42/42 無任何 remote ref 含 basename）→ isolated worktree（`/tmp/nf-rescue-20261217`，不動主 worktree 以免踩他程序檔案）+ `cherry-pick -n` 零衝突（42 A + 3 M、**0 D**）→ 42 篇 body **逐位元組比對相同**（identical 42 / differs 0）→ 從同 commit 的 index table 取回真實標題（42/42 命中）補 `title:`（CI `frontmatter-check` 要求）→ 42/42 過 `yaml.safe_load` → push + PR #21；②**新 Pattern WWWWW**：PR closed ≠ 已合併——`state=CLOSED` 會讓「未合併」看起來像「處理完畢」，必須查 `mergedAt`/`mergeCommit`，並用 `git -c core.quotePath=false` 比對本機分支 vs 全 remote ref 的唯一檔案；③**新 Pattern XXXXX**：`merge-base --is-ancestor` 只回答「commit 物件在不在」，不回答「效果在不在」——驗證 fix 是否落地要看**結果狀態**；④上游 `origin/main` 已有 run-55 附錄 → 本機 5 副本落後 → 正向同步；⑤mojibake gate 20,877 檔 0 hits；backup 7 份；Skill_Index ALL CLEAN (7/7, 769)；P0/P2 IDENTICAL、P1=MMMM 並陳沿續

## 附：2026-12-17 16:00 UTC run 新增參考（/home/pigo 側，session ref 12-17f）

- `references/skill-index-2026-12-17f-session.md` — 第五十七 run（/home/pigo）：**三 PR 解衝突輪**——①開盤確認 **PR #21 已於 2026-12-17 13:20:25Z 合併**（`mergedAt` 非 null、merge commit `f1d26cf0a`）→ 前一輪的 42 篇孤兒已進 main，**本輪無孤兒分支**（13 分支 × 17 remote ref 全比對 → unique_not_in_any_remote = 0）；②**PR #23/#24/#25 全部 CONFLICTING/DIRTY** → 逐一在 isolated worktree 實測 merge-tree：#24 零衝突、#25 零衝突、#23 **28 個衝突**（5 rename/rename + 11 content）；③**新 Pattern YYYYY：merge-back damage 的三種變體**——`00-Inbox/index.md` 全文回捲（10,672 行 vs main 5,525 行、**重複 frontmatter ×2**、重複 section）、`LLM-Wiki-Index.md` 18,181 行全量重寫、`.md` frontmatter 被舊版覆寫（`filed-date` 2026-12-16 vs 12-17）；**修法＝增量套用**：抽出目標 section（`## 2026-12-17 - HF Daily Papers`）貼到 main 尾端 + `git apply --3way` 套 status 檔增量 → 最終 **355 insertions / 0 deletions**；④**main 帶未解 conflict markers 被 commit 進去**——`08-Learning/AI-News/AI-Builders-Digest-20261215.md` 與 `10-LLM-Wiki/AI-News/` 副本各含 1 個 `<<<<<<< HEAD / ======== / >>>>>>>` 三段式块（同一份 digest 的兩個路徑副本）→ **全 vault 掃描僅此 2 檔**（`00-Inbox/STATUS_ALL.md` 與 `audit-wikilinks.md` 的是散文提及，非真衝突）→ 依「取 location 與自身路徑相符的那一側」解 → 兩份 body 逐位元組相同（44,718 B）；⑤**PR #23 的 32 個 rename 全部是路徑落差非資料遺失**——上游已用不同路徑獨立實現（31/32 body 逐位元組相同、唯一差異是 frontmatter 的 `filed-date`/`location` + CRLF vs LF）；**唯一真正獨有的是 `12-Meta/inbox-triage/digest-2026-12-17.md`** → 只抽這一檔 + MOC 的 12-17 section 落地，其餘 32 個 rename 放棄（重做會覆寫上游更好的分類）；⑥**5 個「待決候選」在 main 都已被上游歸檔**（geminiapp/trq212 → `08-Learning/03_AI-Product/`、yaojingang → `04-Archive/inbox-dedup-2026-12-17/` + `07_Business-Finance/business/`、ylecun → `02_AI-Research/` + `05_Research-Papers/`）→ **force-with-lease 前全量 blob 驗證**（舊分支 22,341 檔逐一比對新 chain + main → 0 個真遺失）；⑦三 PR 收盤全部 **MERGEABLE + CLEAN + 4-4 CI 綠**（PR #24 +102/-0、PR #25 +355/-0、PR #23 +60/-10）；⑧**新 Pattern ZZZZZ：session ref 撞名要有第 3 個欄位**——本機 run 56 用 `12-17c`、上游 run 56 也用 `12-17c`（兩機同號）→ 本機改名 `12-17e`（上游已佔 `12-17c`=／home/x run 56、`12-17d`=／home/x run 57），本輪用 `12-17f`

## 附：2026-12-18 00:00 CST run 新增參考

- `references/skill-index-2026-12-18-session.md` — 第五十八 run（/home/x）：**42 檔 2026-12-16 x-note 批次歸檔**（PR #21 rescue 存量；#22 歸檔的是 12-15 批次）——content-first（42 `## 核心摘要` 逐檔＋taxonomy＋classifier 優先序＋handle 先例；rescue branch tree 實證 42 檔全在 00-Inbox **無先前落位先例**、arXiv ×3 已在 main `4a369e716`）→ 10 目的地：04_AI-Engineering-Tools ×11、06_Finance-Markets ×9、08_Creative ×6、Agent-Workflow ×5、02_AI-Research ×3、01_AI-Agent ×2、Agent-Insights ×2、03_AI-Product ×2、07_Business-Finance ×1、09_General ×1；git mv ×42＋三欄 frontmatter ×42（filed-date 2026-12-18）零刪除；inbox index 42 列 re-point 0 殘留；目的地 index ×9＋AI-Agent-MOC ×9＋Research-Papers-MOC ×3；log/STATUS_ALL 補登；00-Inbox 只剩常駐三檔。**教訓（Pattern 候選）**：①Python text-mode 讀寫將 CRLF 整檔正規化為 LF——`01_AI-Agent/index.md`（全 vault 唯一 CRLF）3,080 行 diff 僅行尾（內容 diff＝僅新 section，`tr -d '\r'` 驗證），回寫大 index 前檢查線尾或 `newline=''`；②`git mv` 後開舊路徑致腳本中途 crash → recovery 冪等設計（frontmatter 重複檢查）可重跑；③handle ≠ destination：wallstengine ×11 拆 Finance ×9＋Eng ×1＋Product ×1；④branch 落位先例須 `git ls-tree` 全 ID 迴圈驗證，不靠單次 grep 印象。Vault health ok=False＝既有漂移（notes.db 自 11-13 未重建；missing/stale/hash 前后(worktree 2819d4b2e)完全一致，零恶化）。cron output 42 檔 max 19 全 <7 天；backup 21 份/9.6 GB 最新 12-17 03:00。Commit `edad41cb3`。

## 附：2026-12-18 06:00 CST run 新增參考

- `references/skill-index-2026-12-18b-session.md` — 第五十九 run（/home/x）：例行 run，五 Phase 全綠，無新 Pattern。Vault 乾淨同步＋fsck 零輸出；P0/P2 md5 全等、P1=MMMM 並陳沿續（12-18 複測：himalaya/xurl/gmail_app_password 全不存在、7 jobs 無 mail-triage，兩側守門 block 齊全）；sync-check CLEAN＋五副本 SKILL.md md5 全等 `031ac7e0`；index-check ALL CLEAN（776，api 33/196/547）；frontmatter 856+2000 檔 0 invalid；RRR 776/0；classifier 50/0 持平；collision 91/81 AMBIG 持平；mojibake gate 11,836 檔 0 hits；cron output 44 檔 max 19 全 <7 天免清理；backup 03:00 已跑（465 MB，21 份/9.6 GB）。

## 附：2026-12-18 18:00 CST run 新增參考

- `references/skill-index-2026-12-18c-session.md` — 第六十 run（/home/x）：例行 run，五 Phase 全綠，無新 Pattern。Vault 乾淨＋fsck 零輸出；P0/P2 md5 全等、P1=MMMM 並陳沿續、handoffs 42⊂62；sync-check CLEAN＋五副本 SKILL.md md5 全等 `e68b5a3f`；index-check ALL CLEAN；RRR 776/0；frontmatter 856+2000 檔 0 invalid；mojibake gate 兩樹 0 hits；cron output `cron-output-cleanup.py` −6 檔/770.9 KB（**run 59 目測「全 <7 天」漏抓 12-10 檔案 → 腳本為唯一口徑再印證**）；backup 03:00 已跑（487 MB，21 份/9.6 GB）。

## 附：2026-12-18 16:00 UTC run 新增參考（/home/pigo 側，session ref 12-18g）

- `references/skill-index-2026-12-18g-session.md` — 第五十八 run（/home/pigo）：**上游吸收輪 + Vault x-note 雙份歸檔缺陷體檢 + 並發搶跑稽核**——①開盤 PR #23/#26/#28/#29 已合併，**3 個 open PR（#24/#25/#27）merge-tree 預演全零衝突**，且三個 merged tree vs main 皆為**純新增**（+102/+355/+410，0 刪除）→ run 57 的 merge-back damage 三變體**未再現**；全 vault conflict-marker 掃描 20,942 檔 0 真衝突；孤兒分支 18×22 → 0；②🔴**新 Pattern AAAAAA：merge-back damage 第 4 變體「檔案復活（resurrection）」**——`edad41cb3`（上游 run 58）已把 42 檔 x-note `git mv` 到 10 個目的地（`total=42 inbox=0` 乾淨），但下游 `2ce6eae4e`「local run outputs」commit 以 **44 個 `A`（add，非 move）**把同一批檔案灌回 `00-Inbox/` → `743f27240` 起 main 同時存在「未歸檔版」與「已歸檔版」**43 + 43 = 86 檔**；**偵測法＝追蹤同一批檔案在每個 commit 的路徑分佈**（同一 basename 在兩 commit 分別存在於舊路徑/新路徑即復活），**只看檔名數量不夠**（42→86 才有感）；③**重複判定必須用 `source_url` 不能用 basename**——19 對重複 basename 相同但 body 不同（**INBOX-RICHER 11 / FILED-RICHER 5 / ~same 3**）＝兩份來自**不同生成批次**，只看 basename 會誤判 byte-identical 而誤刪；另 24 檔 `source_url` 全 tree 唯一＝真未歸檔需 triage；④`00-Inbox/index.md` 85 個 x-note row、**66 個 basename 重複**（42 列 `../08-Learning/` + 43 列 `./`）→ 同一批檔案登記兩次；⑤**吸收上游 run 58/59/60** 三份 session ref + 三段附錄 → references **175 → 178**、SKILL.md **1,496 → 1,508 行**；`12-16d` 保留（本機 `12-17e` 正文引用，上游已刪但刪會造 dead link → MMMM 主機事實）；⑥記憶 P0/P2 IDENTICAL、P1=MMMM 沿續；cron output −17 檔/584.6 KB；mojibake gate（canonical 口徑）14,327 檔 0 hits；frontmatter live 區 0 invalid（15 檔在 `.archive/` 密封區）；backup 7 份；⑤**🔴 新 Pattern BBBBBB：並發工作的同一 vault 修復會互相踩**——本輪與上游 `/home/x` 側 neat-freak 00:00 run **同時**對同一批 x-note 做 triage；本輪已完成全部驗證並開 PR #30（43 rename／零刪除／CI 3-4 綠），上游卻在同一時間把同樣處置推上 `origin/main` → PR 立刻 CONFLICTING/DIRTY。**衝突不一定是「要解的問題」，也可能是「對方已經做完了」** → 先稽核對方結果的完整性／無損性（body 相似度 ≥0.85、檔案數守恆）／索引死鏈（上游 0 vs 本分支 169）／provenance（上游有 `duplicate-of` 指向 canonical，本分支只有 `status: archived`）→ **稽核後上游全面更優 → close PR #30 而非 reconcile**（並刪 remote branch 與兩個 worktree）；開 PR 前必須再 `git fetch` 比對 `origin/main`，兩機同時對同一 vault 動手應先在群組層協調。

## 附：2026-12-19 18:00 CST run 新增參考

- `references/skill-index-2026-12-19-session.md` — 第六十一 run（/home/x）：五 Phase 全綠＋2 組修復——①**上游吸收 pigo run 55-58**（`origin/codex/neat-freak-2026-12-15` 領先 16 commits）：SKILL.md 純超集（＋12 行附錄：12-17e/17f/18g，1,500→1,512 行、md5 `9e4d6402`）＋4 branch-only refs（12-16d/17e/17f/18g；12-16d 因 12-17e 正文引用一併吸收）→ **選擇性吸收、不 merge**（branch 全量 diff 29,219 files/−702,733＝主機樹形 MMMM）→ canon/workspace/mirror 三樹回補、五副本全等；②**記憶 repo 側缺口回補（`5b7bbf20` 合成第二波 damage 確定）**：dreaming/deep 17 檔（11-23..12-14；共享 78 檔 byte-identical → 純 additions，repo 78→95）＋dated memory 11 檔（10-21/10-22/11-11 有內容、被合成刪除後 runs 49–60 從未還原；另 8 zero-byte stubs）→ hermes→repo 零覆寫；**教訓**：classifier 只覆蓋兩樹都存在檔、P0/P1/P2 md5 比對看不到 repo 側缺席 → 每輪須做 memory/ 雙向 comm 集合比對；③**mirror references/ 滾動窗確認**：34 檔 ⊂ canon 175（extras=0、全 ≥12-03）→ run 52「盲點」敘事修正為滾動窗慣例；④Vault ff-pull +18（PR #40/#41 nitro 批次＋titles）→ `7b493b903` 同步、fsck plain 零輸出（`--no-reflogs` 66＝reflog-only objects 非缺陷）；00-Inbox 43 檔＝nitro 新批次待 triage、basename 掃描 0 filed 重複（AAAAAA 未再現）；⑤classifier true_diverge 50→**42**（8 檔收斂、superset/other 0）；gates：index 776 ALL CLEAN、RRR 776/0、frontmatter 856+2000/0 invalid、mojibake 11,821/0、collision 91/81 AMBIG 持平；cron output −6 檔/783.2 KB（max 44<500）；backup 03:00 已跑（21 份/9.6 GB）。

## 附：2026-12-19 17:45 UTC run 新增參考（/home/pigo 側，session ref 12-19h）

- `references/skill-index-2026-12-19h-session.md` — 第六十三 run（/home/pigo）：**上游 merge-back damage 體檢 + 選擇性吸收輪**——①**🔴 新 Pattern CCCCCCCC：上游 `origin/main` 的 Skill_Index 被 PR #11 merge 回捲**——`78406130c6`（merge PR #11，first parent `471bd67563`）把 `docs/Skill_Index.md` 從 **`3b5aefa8d8` 的 841 rows／841 header（section 全綠、對自身 tree 死鏈 0）** 改成 **580 rows／471 header（−109 drift、3 section 偏移、對自身 tree 死鏈 203）**；`git diff --name-status 471bd67563 78406130c6` 顯示該 merge 同時回捲 `docs/STATUS_ALL.md`（2443→190 行，**58 條 STATUS 條目蒸發**）、`skills/neat-freak/SKILL.md`（1,516→1,411）、`skills/neat-freak/scripts/skill-index-check.py`（Pattern RRRR regex 由 `^\| [^|]+\| [^\s|]+\.md\s+\|` 回捲成 `^\| [^|]+\| [^|]+\.md\s+\|`）、`skills/neat-freak/references/skill-index-false-drift-2026-07-22.md`（RRRR 更正註記被刪）與 4 份 07-2x/07-3x session ref（RRRR 警告被刪）。**「conflicts: main wins」不等於「main 的版本被保留」**——merge 取的是舊分支側。
  ②**Pattern RRRR 再回捲 = 假 drift 復活**：上游 `false-drift-2026-07-22.md` 內嵌的驗證 snippet 回到舊 regex `^\| [a-z0-9]` → 實測 **rows=767 vs header=769（diff=2）** ＝假 drift；上游 `skill-index-check.py` 同步回捲成寬鬆 regex → 實測對上游自身 index **報 580 rows／471 header／DRIFT −109／580 dangling**（**假 CLEAN 與真 DRIFT 同時存在**：寬鬆 regex 讓 dangling 檢查命中 0 個路徑 → 與真實 203 死鏈矛盾）。
  ③**四個數字口徑必須分開量測**（本輪實作）：`rows`（regex 命中數）／`header`（Summary 宣告數）／`sectionOff`（per-section 偏移數）／`danglingVsOwnTree`（**對該 commit 自身 `git ls-tree` 的死鏈數，不依賴任何磁碟**）。上表：841→(841/841/0/0)、776→(776/776/0/203)、580→(580/471/3/203)。**對自身 tree 量 dangling 才有跨主機可比性**（本機磁碟 1,589 個 SKILL.md ≠ 上游樹 → 對磁碟量會混進主機特定噪音）。
  ④**選擇性吸收**：只吸收 **2 份 session ref（12-19／12-20）＋ SKILL.md 附錄**（上游 SKILL.md 1,520 行對本機 1,512 行是**純超集，零 `<` 行**）；**拒絕吸收** `docs/Skill_Index.md`（580/471/203 死鏈）／`docs/STATUS_ALL.md`（58 條蒸發）／`skills/neat-freak/SKILL.md`／`skill-index-check.py`／`false-drift-2026-07-22.md`／4 份 07-2x·07-3x ref。**SKILL.md 吸收會帶入受損的 script/ref 引用 → 必須逐檔驗證，不可整包 pull**。
  ⑤**Vault 側乾淨**：`main` ff 至 `629ede38e`（run 62），**`00-Inbox` ＝ 3 常駐檔**（index／log／STATUS_ALL）、**0 檔真衝突**（14,253 md 掃描）、stash 5 筆皆他程序 WIP（未動）、本機 `aba8cb377`（12-19 16:50 triage 40 檔）**已在 `origin/main` 祖先鏈** → 上游 run 62 的「their wins」裁決與本機成果一致，無待合併分歧。
  ⑥記憶三軌：P0 md5 `ab3f10a6` 全等／P2 md5 `1e301a99` 全等／**P1 MMMM 並陳沿續**（hermes 1,965 B vs repo 2,916 B，hermes md5 `4448516e` vs repo `707289ed`，runs 49–60 裁決不動）；**memory/ 雙向集合比對：hermes-only ＝ 0（無缺口）**，repo-only 95 檔為歷史 union（不刪）。
  ⑦gates：sync-check **CLEAN**／skill-index-check **ALL CLEAN (7/7) 769**／RRR **769/0**／collision **660 unique・4 same-name・0 AMBIGUOUS**／mojibake **14,344 檔 0 hits**；cron output **0 待清**（<7 天門檻內）；backup **7 份**（上限 7，最新 `hermes-backup-20261219_000008.tar.gz` 116 MB）。

## 附：2026-12-20 00:00 CST run 新增參考

- `references/skill-index-2026-12-20-session.md` — 第六十二 run（/home/x）：平行 triage 確認＋legacy 復活清理＋超長檔名修復——①**Pattern BBBBBB 第二變體（並發搶跑）**：pigoserver2 `aba8cb377`（12-19 16:50）已歸檔同一批 40 檔（two-scouts 分類）；本機 fetch 前已獨立完成同批 triage → rebase 撞車 → `reset --hard origin/main` theirs wins、本機 commit 丟棄；分類差異 ~15 檔留 Pigo 裁決。**教訓：动手前 fetch 且逐則讀 `git log HEAD..origin/main`**（本輪 fetch 了但只對比 ledger，40 檔工白做）；ff-pull exit 1 可能是 no-op，要以 `git log HEAD..origin/main` 驗證 ref 移動。②**Pattern AAAAAA 第三變體**：PR #51 legacy merge 復活 00-Inbox 868 檔 → 679 basename-dup `git rm`、84 solo＋99 artifact 隔離 `04-Archive/legacy-inbox-pre-sync/` → 00-Inbox 恢復 3 常駐檔；清理僅造 1 死鏈（已 re-point）。③**6 檔超長檔名 259–264 B > ext4 255 B** → sparse-checkout `!path` 排除（clone-local，他機需等價設置）＋截斷改名（240 B＋sha1[:6]）隔離；`git rm --cached` 對 sparse 排除路徑須加 `--sparse`；`git diff --name-status` 的 $1 可能是 `R100`。④**merge-back damage 新變體**：`Agent/skills/neat-freak/SKILL.md` 被 Agent-repo PR #11 merge（`17704488`「main wins」）回捲 1,516→1,411 行 → 自 canonical 重同步；五副本 1,520 行 md5 全等。⑤audit-wikilinks unresolved 30,257＝legacy tree 基線（23,317 檔樹）；`log.md` 第二個 `## Log` section（line 89）留專輪。

## 附：2026-12-20 06:00 CST run 新增參考

- `references/skill-index-2026-12-20b-session.md` — 第六十三 run（/home/x）：**merge-back damage 第二波修復輪**——PR #11（`17704488`/`7ee69a51`「main wins」）四層回退、run 62 只修 SKILL.md 一層：①memory P0/P2（−131 行：Mojibake 段/憑證安全段/skill 樹規則段）←hermes canonical 回寫（`05eb907b`，`17704488^1` 與 canonical 逐字節相同證明方向）；②workspace 7 檔落後（4 July refs+false-drift 缺 RRRR 更正區塊、Readme 07-14 版、skill-index-check.py pre-RRRR regex）+ 12-20 session ref MISSING ←canonical（`f4c0edf5`，sync-check→CLEAN）；③**Skill_Index 841→471/580 rows/203 dangling** ←`3b5aefa8` 的 841 索引（實測 841⊋776 strict superset、與 Skill_Category 582 同期）+ pi-compaction-enabler row（471 唯一 live 而 841 缺者）+ 四處口徑同步（`98c4acf2`）；④x-note RRR purpose cell bb-browser→CDP（`36adf5e4`，RRR 639/0）。**🔴 Pattern 候選**：merge `--stat` 删除量（503,549 deletions/14,774 files）是「全層檢查」的驅使信號——>1000 行删除的 merge 必須逐層比對 memory/docs/skills 兩軌/references，不能只查目擊層；「上一輪 IDENTICAL」+「新 merge 落地」= 必須重測。**203 dangling 定性**：`a2d66c1b` _dead-skills 歸檔（440+ dead skills 含 yao-*）+ knowledge-vault 縮減（38→1）＝共享 origin/main 已定態（ls-tree 實證）→ MMMM 先例留 row 不砍。Gates：index [1][2][4][5][6][7] 綠/[3]=203 已知、frontmatter live 0 invalid（`_dead-skills/guizang` 1 invalid＝密封區）、collision 91/81 持平、mojibake 10,498/0、vault dangling 清零（fsck 零輸出、`07587c977`+`3cb8c803a` 清除）、backup 03:00 驗證（21 份/9.6 GB）、cron output −4 檔/658 KB；competing push `0054cfb7` rebase 收編（Pattern LL 重演）。

## 附：2026-12-20 12:00 CST run 新增參考

- `references/skill-index-2026-12-20c-session.md` — 第六十四 run（/home/x）：**legacy 復活第三輪＋Briefing 命名/去重**——①root `Daily/` 15 檔（PR #51 merge 第三次復活）：13 個 10 月晚報 byte-identical → git rm、2 個 08 月晨報舊版 → `04-Archive/legacy-daily-dup-2026-12-20/`；②08 月晨報收編 `07-Daily/Briefing/2026/08/`（全名＋classification_path＋relative link 修正＋新 index＋MOC 補列）；③05 月 12 檔短名 → 全名、index 重新生成（清除檔尾 append 的整份 CRLF 舊 body）；09 月 5 個短名副本＋未 filed 的 09-26 News-Update root 副本 rm；④`11-MOC/Index.md` rm（state.md「無害」註記再次過時）；⑤連結改寫 ×9。**🔴 顯示正規化陷阱**：terminal echo 把路徑 `/` 渲染成 `-`（hexdump 實證），照顯示手寫 sed pattern 對 bytes 不命中且無警告 → 路徑字串修改一律 hexdump/python repr 驗證；⑥5-copy SKILL.md drift（07:34 live-tree 單邊更新 git-repo-triage 指標）→ 重新同步。Gates：audit unresolved 30,257／ambiguous 467 持平、0 新斷鏈；vault `9f4119243`。

## 附：2026-12-20 18:00 CST run 新增參考

- `references/skill-index-2026-12-20d-session.md` — 第六十五 run（/home/x）：例行 run，五 Phase 全綠，無新 Pattern——vault 分歧 rebase 收斂＋push `1f09f9185`、fsck 零輸出；**12-19 x-agent 批次 39 檔狀態盤點**：無 PR 的 wip 分支 `pigo-nitro-inbox-triage-20261220` 已 filed 38 篇至 8 目的地＋digest，1 篇高風險保留（garrytan，basename 差集實證）→ **merge 時 38 份 inbox 副本變重複（AAAAAA 家族），merge 時 git rm**；P0/P2 identical、P1=MMMM 並陳沿續；sync-check CLEAN＋五副本 SKILL.md md5 全等 `d5d2b33d`；index-check [1][2][4][5][6][7] 綠／[3]=203 已知（MMMM）；frontmatter 856+1,797/0 invalid；RRR 639/0；collision 91/81 持平；mojibake gate 10,504/0；cron output −1 檔/4.9 KB；backup 03:00 已跑（21 份/9.6 GB）。

## 附：2026-12-20 20:00 UTC run 新增參考（/home/pigo 側，session ref 12-20e）

- `references/skill-index-2026-12-20e-session.md` — 第六十六 run（/home/pigo，weekly vault defrag）：**基準切換輪**——①**🔴 新 Pattern ZZZZ：共享 repo 上做批次修復，基準必須是 remote tip，不是本機分支**——本機 Vault 主分支落後 `origin/main` **6,712 commits**（`git rev-list --left-right --count` → `6712  6`），本機量到索引死鏈 842 條、`origin/main` 實測 **3,147 條**（**差 3.5 倍**）；照本機數字修再推 main ＝ 用舊快照覆蓋上游數千 commits 成果。**實測補強**：首次對 `cf1ae1988` 修復後 rebase，上游當晚又推 16 commits（`d8884b4a4` 同在做 stale-link 修補）→ rebase 衝突（`LLM-Wiki-Index.md` 3 處）→ **abort → `reset --hard origin/main` → 重跑完整修復 → 零衝突**。修正＝批次修復在**獨立 worktree（基於 `origin/main`）**執行、走 PR 合併。②**衍生硬體限制**：`/tmp` 是 **7.5G tmpfs、已用 80%（剩 1.6G）**，vault 24,767 檔 → `git worktree add /tmp` 直接爆 `unable to write file` + `fatal: 無法將索引檔案重設到修訂版「HEAD」`；備份寫 `/tmp` 也爆 `OSError: [Errno 122] Disk quota exceeded` → **worktree 與備份一律放實體磁碟**（`~/.hermes/cache/scratch/`）。③**🔴 新 Pattern WWWW：`./` 前綴必須先剝再解析**——`[[./08-Learning/…]]` 本身就是 vault-root 相對路徑，第一版掃描器判 DEAD → 153 筆假修復 → 數字不可信；解析順序加一步「剝 `./` 前綴」。④**🔴 新 Pattern XXXX：G5（source_url 碰撞）必須對「basename 完全相同」免疫**——vault 本身 source_url 重複群 2,523、byte-identical 635 組，同 URL 多檔是常態；basename 完全相同＝鏡像／衍生，不是「指錯了」；第一版因此拒掉 **87 筆真實可修的 B-moved** → **守門誤拒 = 假綠燈的變體**。⑤**🔴 新 Pattern YYYY：frontmatter 檢測器必須只認「leading block」**——第一版報 2,961 unterminated + 2,016 double-fm，實測 **2,960 筆是 body 內 `---` 水平線**被誤判成 fence、真實破損只有 **1 筆**（且在退役區）；2,016 double-fm 全是**合法雙區塊**。⑥Vault 五階段 defrag（基準 `origin/main`）：**1,538 條索引死鏈修復**（3,147 → 1,609，**−51.1%**，29 個 index 檔）、**frontmatter 實質破損 0**、刪除/rename **0/0**；安全驗證：unresolvable 1,493 筆逐一 probe **0 false dead**、43,262 條 resolved link 回磁碟驗證 **0 broken**、非 link 內容變動 **0 檔**。⑦**Vault PR #59 merged → `origin/main` `33276e0c7`**；主工作樹零污染（其他 pipeline 未提交變更一筆未動；vault 明文禁止 `git add -A` → 全程在 worktree 內操作）。⑧Agent repo：`origin/main` 領先本機 **218 commits**，本機 `0a4f538608`（run 63／12-19h ref）為 branch-only → 選擇性吸收走 PR，不直接 push。⑨記憶 P0/P2 identical、P1 = MMMM 並陳沿續；sync-check CLEAN。⑩未做（需 Pigo 裁決）：**LLM-Wiki-Index 五份分岔仍無唯一權威**（`status/` 份已達 10.4MB／62,331 行＝root 份 77 倍，兩個 writer 同寫）、source_url 重複群 2,523、tag 11,654 unique／957 變體簇、ambiguous-active 407 條。

## 附：2026-12-21 06:00 CST run 新增參考

- `references/skill-index-2026-12-21-session.md` — 第六十六 run（/home/x）：例行 run，五 Phase 全綠，無新 Pattern——vault 乾淨同步（HEAD `d8884b4a4` 已推送）＋3 懸空 commit 依 Pattern EEE 清除（fsck 零輸出）；P0/P2 identical、P1=MMMM 並陳沿續（12-21 複測：13 vs 24 行分歧、雙向非 superset → 零動作）；sync-check CLEAN；index-check [1][2][4][5][6][7] 綠（842=842，上游 +66 rows）／[3]=203 已知（MMMM）；frontmatter 856+1,797/0 invalid；RRR 638/0（inline PyYAML 比對，203 dangling 不計入 checked）；mojibake gate 10,506/0；cron output −4 檔/420.2 KB（max 50<500）；backup 03:00 已跑（487 MB，21 份）。

## 附：2026-12-21 18:00 CST run 新增參考

- `references/skill-index-2026-12-21b-session.md` — 第六十七 run（/home/x）：例行 run，五 Phase 全綠，無新 Pattern——vault 乾淨（分支 `vault-slim-20261221` 已推送、fsck 零輸出）；P0/P2 md5 全等、P1=MMMM 並陳沿續、handoffs 42⊂65；sync-check CLEAN＋SKILL.md 五副本 md5 全等 `41e45380`；cron output 87 檔 max 50 免清理；backup 03:00 已跑（465 MB，21 份）。

## 附：2026-12-22 06:00 CST run 新增參考
- `references/skill-index-2026-12-22b-session.md` — 第六十九 run（/home/x）：例行 run，五 Phase 全綠，無新 Pattern——vault 乾淨（`vault-slim-20261221` ahead-by-6 已推送，remote ref 與 HEAD 同 SHA `6d735181c`）＋fsck 零輸出；P0/P2 md5 全等、P1=MMMM 並陳沿續；sync-check CLEAN＋SKILL.md 五副本 md5 全等 `3def5e58`；index-check 842=842 全綠／[3]=203 已知（MMMM）；frontmatter 856+1,089/0 invalid；RRR 639/0；mojibake 10,518/0；classifier true_diverge 持平；memory 雙向比對 hermes-only 38 皆 .archive/.dreams corpus（repo 歷史 union 27 不刪）；cron output −2 檔/91.6 KB（max 50<500）；backup 03:00 已跑（487 MB，21 份/30 天保留）。

- `references/skill-index-2026-12-22-session.md` — 第六十八 run（/home/x）：例行 run，五 Phase 全綠，無新 Pattern——vault merge origin/main 2 commits（#62/#63 finance-cron）零衝突 push `9419f89c7`＋fsck 零輸出；P0/P2 md5 全等、P1=MMMM 並陳沿續；sync-check CLEAN＋SKILL.md 五副本 md5 全等 `57a87f48`；index-check 842=842 全綠／[3]=203 已知；frontmatter 856+1,797/0 invalid；RRR 639/0；mojibake 10,516/0；**canon_superset 2 檔修復**（x-note/bin/curator.py +44、resolve_profile.py +6 → canonical 覆蓋 workspace，`f0d44481`）；classifier true_diverge 24；collision 91/81 持平；cron output −5 檔/180.1 KB；backup 03:00 已跑（487 MB，21 份）。

## 附：2026-12-23 06:00 CST run 新增參考

- `references/skill-index-2026-12-23-session.md` — 第七十 run（/home/x）：例行 run，五 Phase 全綠＋1 組修復——**GitHub 100MB 上限阻塞 push**：`d118c68e4` audit-wikilinks refresh 把 `12-Meta/generated/audit-wikilinks-2026-08-08.json` 撐到 104.33MB；`rm --cached` 只清 tip 不夠（push 檢查 pushed commits 完整 object set），真正修法＝**range-limited `filter-branch --index-filter`**（`6d735181c..HEAD`，10 分鐘）→ push 成功 `690c1d17d`；預掃指紋＝push 前 `rev-list --objects <range> | cat-file --batch-check` 抓 >100MB blob；audit 報表隨 vault 線性成長、下一次撞限可預期；filter-branch 後 refs/original 清除＋gc＋fsck 零輸出。其餘：merge origin/main +1（finance-cron #66）零衝突；P0/P2 全等、P1=MMMM 沿續；sync-check CLEAN＋五副本 md5 全等 `6a7c2801`；index-check 842=842（api 33/198/611）／[3]=203 已知；frontmatter 856+1,797/0 invalid；mojibake 10,521/0；classifier 24/0 持平；cron output −4 檔/203.4 KB（max 50<500）；backup 03:00 已跑（487 MB，21 份）。

## 附：2026-12-23 18:00 CST run 新增參考

- `references/skill-index-2026-12-23b-session.md` — 第七十一 run（/home/x）：例行 run，五 Phase 全綠＋1 修復——**vault `.git/gc.log` 阻塞自動 gc**：fetch/status 連環噴「太多無法取得的鬆散物件」warning、fsck 報 41 懸空 objects；指紋＝`ls .git/gc.log` 存在 → `reflog expire --expire=now --all` ＋ `gc --prune=now` 一次打破迴圈（gc 成功即清 gc.log）→ fsck 零輸出。其餘：P0/P2 全等、P1=MMMM 並陳沿續（33 vs 46 行）、memory 雙向 hermes-only=0；sync-check CLEAN＋五副本 SKILL.md md5 全等 `23f9be72`；index-check 842=842／[3]=203 已知（MMMM）；frontmatter 856+1,089/0 invalid；**RRR 639/0**（官方 script；手刻 inline 比對報的 3 筆 `\"` escape 差異＝假陽性，教訓＝RRR 一律跑官方 script）；classifier 24/0 持平；mojibake gate 10,524/0（raw badness>50 的 12 檔全在 fence/inline code 或無安全修法）；cron output 86 檔 max 50、0 過期；backup 03:00 已跑（487 MB，21 份/9.6 GB）。

## 附：2026-12-24 18:00 CST run 新增參考

- `references/skill-index-2026-12-24b-session.md` — 第七十三 run（/home/x）：例行 run，五 Phase 全綠，無新 Pattern——vault merge origin/main +1（finance-cron #70）零衝突 push `62eac10a2`＋10 懸空 blobs Pattern EEE 清除（fsck 零輸出）；P0/P2 md5 全等、P1=MMMM 並陳沿續（33 vs 46 行、守門 block 齊全）；sync-check CLEAN＋五副本 SKILL.md md5 全等 `2ebd7ec6`；index-check 842=842／[3]=203 已知（MMMM）；frontmatter 856+1,797/0 invalid；RRR 639/0；classifier 24/0、collision 686/81 持平；mojibake 10,528/0；cron output −2 檔/118.6 KB（max 50<500）；backup 03:00 已跑（487 MB，21 份/30 天保留）。

## 附：2026-12-24 06:00 CST run 新增參考

- `references/skill-index-2026-12-24-session.md` — 第七十二 run（/home/x）：例行 run，五 Phase 全綠＋1 修復——**Pattern AAAAAA 第四變體（殭屍副本 deletion 滯留 staged 區）**：run 56 已 mv 的 finance-cron 副本在 `01-Projects/` 留 75 行殭屍、其 deletion 停在「要提交的變更」段，`git diff` 看不到、`git status`（非 `--short`）是唯一指紋；另 18 檔 00:02 批次 tag 大小寫去重同輪入 commit `9083eab3b`（19 files, −94）push 收斂 0/0。其餘：P0/P2 全等、P1=MMMM 並陳沿續、memory 雙向 hermes-only=0；sync-check CLEAN＋五副本 SKILL.md md5 全等 `6ed88746`（1,629 行）；index-check 842=842／[3]=203 已知（MMMM）；RRR 639/0（uv tool python——`rrr-purpose-check.py` 需 yaml、系統 python3.14.9 無）；frontmatter 856+1,797/0 invalid；mojibake 10,526/0；classifier 24/0、collision 686/91/81 持平；cron output −4 檔/119.2 KB（max 50<500）；backup 03:00 已跑（465 MB，21 份）。

## 附：2026-12-25 18:00 CST run 新增參考

- `references/skill-index-2026-12-25-session.md` — 第七十四 run（/home/x）：例行 run，五 Phase 全綠＋3 組修復——①Skill_Index superpowers section 1 條過期重複 row（`lite-email-project-timeline-synthesis`）刪除（`f36ace52`，push 撞 Pattern LL 競速 → rebase 收編）；②RRR ×2 purpose cell 落後 frontmatter（`ppt-master` SVG 版、`vault-knowledge` Telegram 版）→ PyYAML 回填（`ee463efb`，RRR 837/0）；③frontmatter ×3——`learning-recap-to-x` 縮排、`xiaocui-skill` 尾隨 scalar、`Paper-Read` **run-51 frontmatter 被 `c063bef0`（PR #17 merge-back）蓋回** → `3dffc786` 還原（`abd836d3`）。[3] dangling 203→2（`goal-style-workflow`/`self-evolution-executor` 的 `_revived` 版＝MMMM 主机事实留 row）。sync-check CLEAN＋五副本 md5 全等 `53b54886`；frontmatter 856+2,003/0 invalid；cron output −3 檔/236.5 KB；backup 03:00 已跑（487 MB，21 份）。

## 附：2026-12-21 16:00 UTC run 新增參考（/home/pigo 側，session ref 12-21c）

- `references/skill-index-2026-12-21c-session.md` — 第六十八 run（/home/pigo，neat-freak daily sync）：**上游 merge-back damage 復檢＋單字元腐蝕修復輪**——①上游 `origin/main` 領先 **222 commits**（`b0298236`→`dd8c8bb3`），run 62 的 merge-back damage **已由上游自修 3 檔**（`docs/Skill_Index.md` 580/471/203 死鏈 → **842/842、8 section 全綠**（`98c4acf2`）、`skill-index-check.py` RRRR regex 已回（`36adf5e4`）、`false-drift-2026-07-22.md` 與 4 份 07-2x／07-3x ref **全部 byte-identical**）；上游 16 個 scripts 亦全與 canonical byte-identical。②🔴 **`docs/STATUS_ALL.md` 損傷仍未修復**——上游 **13 條** vs 本機 `212e305152` **70 條**（**58 條蒸發**），源頭 `17704488c7`（`merge … (conflicts: main wins)`，較 PR #10 merge **−2,429 行**），上游 run 63/64/65/66/67 **五輪皆未修**；本輪以本機 70 條 ＋ 上游唯一獨有條目 `STATUS_2026-07-24_neat-freak_session` ＝ **71 條 union**，**最小 diff（+15 行）**寫回（第一次整檔重寫多出 26 個空行 → 已改用 byte-level 最小插入）。③🔴 **新發現單字元腐蝕 `打字員隻會`（應為 `只會`）**——引入點上游 `ed96689e4b`（Pattern AAAAAAA commit），該 commit 對 SKILL.md 的 31 行 diff 中 **30 行是正文新增、僅 1 行是字元篡改**；傳播至 **5 副本全中**（canonical＋Agent repo＋repo-root mirror＋OpenClaw skills＋OpenClaw mirror），**mojibake gate 完全失明**（badness = 0，同義異體字替換無編碼異常）→ 唯一偵測手段是**版本 diff**（`git log -S` + `git show` 逐行看 diff）；修法 `bytes.replace(b'打字員隻會', b'打字員只會')` 全 5 副本一次性修正 → 修後 5 副本 md5 全等 `d41deb88`（1,606 行）。④✅ **GFM table 逃逸缺陷**——`skill-index-2026-12-19h-session.md` damages 表格 regex 含未跳脫 `|` → 本機版切成 **10 cells**（應 4），上游已用 `&#124;` 修好（**6 cells**，渲染正常），本輪吸收上游版。⑤吸收上游 8 refs（`git-repo-triage.md` ＋ 12-20b/c/d ＋ 12-21 ＋ 12-21b ＋ 12-19h ＋ 12-20e）＋ 上游 SKILL.md（1,606 行對本機 1,598 行為**純超集、零 `<` 行**）→ 吸收後 **canonical 189 refs 全 byte-identical to upstream**。⑥記憶 P0/P2 **IDENTICAL**、P1 = MMMM 並陳沿續（不動）；Vault `origin/main` `897449a4d`、`00-Inbox` 3 常駐檔、全 vault 14,286 md **0 衝突**、open PR 2 個（皆單檔新增無重疊）。⑦**新 Pattern（續 AAAAAAA）：單字元腐蝕是「靜默檔案」的盲區**——**規則：吸收上游 SKILL.md 前，先 `git log -S"<本機已知良好字串>"` 確認上游是否改過它，再 `git show <commit> -- <file>` 逐行看 diff；上游 commit 的 diff 行數 ≠ 內容行數**。⑧**教訓**：「上游已修復」要逐檔驗不信 commit message（上游確實修了 Skill_Index，卻同時沒修 STATUS_ALL 並帶進新的字元篡改）；**同一 merge-back 缺陷可以連續 5 輪被漏掉**（每一輪只驗自己看得到的檔案）。

## 附：2026-12-22 16:00 UTC run 新增參考（/home/pigo 側，session ref 12-22c）

- `references/skill-index-2026-12-22c-session.md` — 第七十 run（/home/pigo，neat-freak daily sync）：**上游 x-note curator.py 公開 API 蒸發輪**——①上游 `origin/main` 由 `dd8c8bb387` 領進到 `743d83ea28`（**226 commits**）；上游 Skill_Index 四口徑實測 rows **842**／header **842**／sectionOff **0** 全綠，16 個 scripts **全 byte-identical（16/16）**，refs 191 vs 190 → 上游獨有 2 檔（12-22、12-22b）。②🔴 **新發現上游 `f0d44481a4`（commit message 稱「sync(canonical): x-note/bin curator.py … canon_superset 修復」）實為 API 蒸發**——那份「canonical」屬 x-agent v4 rewrite 的**另一條血脈**，**不含**本機 pipeline 依賴的 `CLASSIFICATION_MAP`／`classify_with_llm`／`score_post_with_llm`／`validate_note_with_llm`／`_fallback_rule_score`／`_fallback_rule_classify`／`_fallback_validate_note`／`selected_model` **共 8 個公開 API**，只多出 **2 個無 caller 的死 API**（`translate_full_text`／`_is_likely_chinese`，`git grep` 僅命中自身與 `04-Archive/` 舊版）→ **實測 `ImportError: cannot import name 'classify_with_llm'`**，上游 `inbox_check.py:32` 的**無保護 import** 直接崩潰。**且 `f0d44481a4^` 早已缺這些 symbol → 不是本 commit 引入，是上游早就壞、這輪被冠上「修復」之名**。**本輪拒絕吸收**，`skills/x-note/bin/curator.py` 保持 HEAD `e0019e65bd`（927 行，8 API 齊全）零變更。**新 Pattern BBBBBB（續）：「canon_superset 修復」判定本身需可執行驗證**——`classify-skill-diff.py` 只比**行數**不比 **symbol 集合**，行數多 ≠ API 齊全；**規則：跨血脈覆蓋共用 module 前先比對 `dir()`／AST symbol 集合，再比行數，並建 /tmp 影子樹實跑 `from X import Y`**。③✅ **SKILL.md 3-way union（零刪除）**——上游 1,621 vs 本機 1,610 僅 **17 行 diff**：上游 line 441 `打字員隻會`（單字元腐蝕）**修回 `只會`** ＋ 吸收上游新增 12-19h（10 行）／12-22b 附錄 ＋ **保留本機獨有 12-21c（2,087 chars）**；驗證 **body 與 upstream-fixed 完全一致**（本機 body 零遺失）＋ 兩側**所有** `## 附：` 標題逐條存在（零靜默吞段）＋ 無真 conflict marker（line 1558 提及 marker 為描述性散文）→ 合併 **1,626 行**，5 副本 md5 全等 `35d8ea11`，canonical refs **192** 檔、**上游 191 檔全 byte-identical（191/191）**。④記憶 P0 `ab3f10a6` **IDENTICAL**／P2 `1e301a99` **IDENTICAL**／P1 = MMMM 並陳沿續（不動）。⑤Vault `origin/main` = `3acbd9237`、全 vault 14,360 md **0 衝突**、`00-Inbox` 3 常駐檔、fsck 22 dangling blob／37 commit／1 tag／51 tree（與 11-18／11-19 同量級，**無新產生、未刪**）、stash 6 筆未動、open PR 4 個（#60／#61／#64／#65，皆無重疊）。⑥**本輪對 Vault 實際變更 = 零**。

## 附：2026-12-23 04:00 UTC run 新增參考（/home/pigo 側，session ref 12-23c）

- `references/skill-index-2026-12-23c-session.md` — 第七十一 run（/home/pigo，neat-freak daily sync）：**上游 curator.py API 蒸發缺陷連續第 2 輪未修＋SKILL.md 3-way union 輪**——①上游 `origin/main` 由 `743d83ea28` 領進到 `e65434602a`（run 70：5-copy sync md5 `ae1e9fe8` + 12-23 session ref），本機落後 **227** commits、領先 **6**；上游 16 個 scripts **全 byte-identical（16/16）**。②🔴 **上游 `skills/x-note/bin/curator.py` 仍為 417 行版本，8 個公開 API 全缺**（`CLASSIFICATION_MAP`／`classify_with_llm`／`score_post_with_llm`／`validate_note_with_llm`／`_fallback_rule_score`／`_fallback_rule_classify`／`_fallback_validate_note`／`selected_model`），只多 2 個無 caller 死 API（`translate_full_text`／`_is_likely_chinese`）→ 上游 `inbox_check.py:32` **無保護 import** 直接 ImportError；上游 `e65434602a` **未修復此缺陷且 commit message 未提及** → **本輪再次拒絕吸收**，本機維持 HEAD `e0019e65bd`（927 行、8 API 齊全）**零變更**（本機 md5 `fa9282fa` vs 上游 `e67df398`）。**新 Pattern（續 BBBBBB）：「上游沒提到 ≠ 上游修好了」——缺陷會靜默存活跨越多輪，只要沒有任何一輪把它列為「本輪要看的項目」**；上一輪（run 70 / `/home/x` 側）主修復是 GitHub 100MB push 阻塞、**未把 curator.py 納入檢查清單** → 本輪靠「共用 module 全量 symbol 比對」才重新抓到。**規則：每輪吸收上游 SKILL.md 時，把上游 tree 中所有被本機 pipeline 引用的共用 module 列為必檢項。**③✅ **SKILL.md 3-way union（零刪除）**——上游 1,621 vs 本機 1,630 **僅 1 行實質 diff**（line 441 `打字員隻會` 單字元腐蝕）→ 修回 `打字員只會` ＋ **吸收上游新增 `## 附：2026-12-23 06:00 CST run`（1,139 B）** ＋ **保留本機獨有 12-21c / 12-22c 兩段附錄（6,183 B，逐 byte 保留）** → 合併 **1,632 行**、5 副本 md5 全等 **`4b50f47d`**；四項驗證全通過（body 三方一致／兩側**所有** `## 附：` 標題逐條存在，上游 115 ＋ 本機 116 → 去重 117／零真 conflict marker／本機尾段逐 byte 保留）。④🔴 **新教訓：本機 SKILL.md 有 2 處 `打字員隻會`，其中 1 處在附錄敘述中「引用該字串作為紀錄」**（Pattern AAAAAAA 案例說明）→ **不可無腦全域 `bytes.replace`**；**git 回溯實測**（`0c774dc9b5` vs 父 `0a4f538608`：隻 1/0 → 只 2/1）顯示 run 68 當下**確實只命中 live corruption**（當時尚無引用該字串的附錄段落）→ **該法從 run 68 之後已變危險**（run 68 自己新增的 12-21c 附錄就引用了 `打字員隻會`）；本輪改用 **line 441 具名最小替換**。**規則：先定位 live corruption 的 line/anchor，再做最小替換；附錄敘述內的引用字串需顯式排除。**⑤記憶 P0 `ab3f10a6` **IDENTICAL**／P2 `1e301a99` **IDENTICAL**／P1 = MMMM 並陳沿續（不動）。⑥Vault `origin/main` = `1ab9eb172`、全 vault **14,366 md** **0 衝突**、`00-Inbox` 3 常駐檔、fsck 22 dangling blob／37 commit／1 tag／52 tree（與 11-18／11-19／12-22 基線同量級，**無新產生、未刪**）、stash 6 筆未動、open PR 2 個（#68／#69，皆純新增無重疊）。⑦**本輪對 Vault 實際變更 = 零**。

## 附：2026-12-23 16:00 UTC run 新增參考（/home/pigo 側，session ref 12-23d）

- `references/skill-index-2026-12-23d-session.md` — 第七十二 run（/home/pigo，neat-freak daily sync）：**上游 curator.py API 蒸發缺陷連續第 3 輪未修＋新聞 cron timeout 根因定位輪**——①上游 `origin/main` 由 `e65434602a` 前進到 **`65991ebe77`**（run 71：5-copy sync md5 `23f9be72` + 12-23b session ref ＋ RRR correction），本機落後 **229** commits、領先 **7**；上游 16 個 scripts **全 byte-identical（16/16）**；refs 上游 193 vs 本機 196 → 上游獨有 1 檔（12-23b，**本輪已吸收**）。②🔴 **上游 `skills/x-note/bin/curator.py` 仍為 417 行版本、8 個公開 API 全缺**（`CLASSIFICATION_MAP`／`classify_with_llm`／`score_post_with_llm`／`validate_note_with_llm`／`_fallback_rule_score`／`_fallback_rule_classify`／`_fallback_validate_note`／`selected_model`），只多 2 個無 caller 死 API（`translate_full_text`／`_is_likely_chinese`）；上游 md5 `e67df398`（**與 run 70／71 完全相同 → 檔案 3 輪零變動**）→ **本輪第三次拒絕吸收**，本機維持 HEAD `e0019e65bd`（927 行、8 API 齊全）**零變更**（本機 md5 `fa9282fa`）。**新 Pattern（續 BBBBBB / CCCCC）：「缺陷靜默存活的本質是『檢查清單會被單輪的主修復擠掉』」**——上游 run 70 主修復 GitHub 100MB push、run 71 主修復 vault `gc.log`，**兩輪都沒把 curator.py 放進必檢清單** → 缺陷已跨 3 輪。**規則（升級為強制）：共用 module 的 symbol 集合比對必須是每輪的「無條件必檢項」，不可因該輪有其他主修復而略過。**③🔴 **上游 SKILL.md 的 `打字員隻會` 單字元腐蝕連續第 3 輪未修**（本機 5 副本已於 run 68 修好，上游從未修 → 每輪吸收都會把字帶回來）→ 本輪再次以 **line 441 具名最小替換**修回。**教訓：上游的單字元腐蝕與 API 蒸發是同一類病——「上游沒修 = 本機每次都要重做」；規則：這類上游已知缺陷應開 issue／走 PR 一次性修掉上游，而不是每輪本機補丁。**④✅ **SKILL.md 3-way union（零刪除）**——上游 1,629 vs 本機 1,636 **僅 1 行實質 diff** → 吸收上游新增 `## 附：2026-12-23 18:00 CST run` ＋ 保留本機獨有 12-21c／12-22c／12-23c 三段附錄 → 合併 **1,641 行**、5 副本 md5 全等 **`c8989363`**；四項驗證全通過（body 三方一致／兩側**所有** `## 附：` 標題逐條存在，本機 118 ＋ 上游 116 → 去重 **119**／零真 conflict marker／本機尾段逐 byte 保留）。⑤記憶 P0 `ab3f10a6` **IDENTICAL**／P2 `1e301a99` **IDENTICAL**／P1 = MMMM 並陳沿續（hermes 36 行 vs repo 46 行，不動）。⑥Vault `origin/main` = `1ab9eb172`、全 vault **14,366 md** **0 衝突**、`00-Inbox` 3 常駐檔、fsck 22 dangling blob／37 commit／1 tag／52 tree（與 11-18／11-19／12-22／12-23 基線同量級，**無新產生、未刪**）、`.git/gc.log` 不存在（上游 12-23b 修的 gc.log 阻塞是 `/home/x` 側）、stash 6 筆未動、open PR 2 個（#68／#69，皆純新增無重疊）。⑦**本輪對 Vault 實際變更 = 零**。⑧🔴 **新聞 cron timeout 根因定位**——`每日新聞摘要 00:00` **連續第 7 次 error**（`timeoutSeconds=900`、`lastDurationMs=902,950`）：5 個 RSS 來源 HTTP 全 200，但 **The War Zone 的 `www.thewarzone.com` 在本機 DNS 完全不可解析**（DoH Status=3 NXDOMAIN、curl exit 6；apex `thewarzone.com` 可解析）；而 cron payload 實際用的是 `https://www.thedrive.com/the-war-zone/feed`（**HTTP 200 / 672,100 B / 32 items**）。**三條新教訓**：⑨ **DNS 層也要測，不能只測 HTTP**——只測 HTTP 200 會誤判為「來源全綠」。⑩ **cron payload 的 URL 與文件寫的 URL 可能不同**——排查 timeout 前先讀 `openclaw cron get <id>` 的真實 payload。⑪ **`timeoutSeconds=900` 已是 agentTurn 上限**——dist 原始碼確認 `resolveCronRunTimeoutOverrideMs` 會 `Math.min(timeoutMs, MAX_TIMER_TIMEOUT_MS)`、`server-cron` 對 script payload 硬寫 `Math.min(900, ...)`；連續 7 次全卡在 900,000 ms 邊界 → **加 timeout 不是解法（已被 clamp）**，必須縮減工作量（篇數／來源檔大小）或拆分 job。

## 附：2026-12-25 04:00 UTC run 新增參考

- `references/skill-index-2026-12-25c-session.md` — 第七十四 run（/home/pigo，neat-freak daily sync）：**SKILL.md 3-way union 首次成為 no-op＋run 72 timeout 結論推翻輪**——①上游 `origin/main` 由 `65991ebe77` 前進到 **`262b9b8ebf`**（本輪新增 **55 commits**），本機落後 **283**、領先 **8**；上游 SKILL.md 1,637 行 md5 `53b54886` vs 本機 1,653 行 md5 `6e7f3c9c`；上游 16 個 scripts **全 byte-identical（16/16）**；refs 上游 195 vs 本機 199 → **上游獨有 0**、上游 195 檔 **全 byte-identical（195/195）**。②✅ **SKILL.md 3-way union 首次成為 no-op**：body（附錄前）**逐 byte 一致**（上游修掉 `打字員隻會` 後 == 本機 body）、上游 118 個 `## 附：` 標題**全部**存在於本機（upstream-only = **0**）、本機獨有 4 段（12-21c／12-22c／12-23c／12-23d）逐 byte 保留、無真 conflict marker → **本機 SKILL.md 是上游嚴格超集**，本輪零合併零刪除（對照 run 68–72 每輪都要吸收上游新附錄）。③🔴 **上游 `x-note/bin/curator.py` API 蒸發連續第 4 輪未修**：上游檔案**本輪確實變了**（417→**432** 行、md5 `e67df398`→**`f5774cc2`**），但 **8 個公開 API 仍缺 7 個**（本輪上游只新增 `selected_model`，其餘 7 個一個都沒回來）；`/tmp` 影子樹實跑 `from curator import classify_with_llm` → **ImportError** 確認；上游 `inbox_check.py:32` 無保護 import 直接崩潰 → **本輪第四次拒絕吸收**，`skills/x-note/bin/curator.py` 維持 HEAD（927 行、8 API 齊全）**零變更**。**新教訓（升級為強制）：「檔案有變動」不等於「缺陷有進展」——判定上游缺陷是否修復只能以 symbol 集合比對為準**，md5／行數變動只代表「上游有動過」，不代表動到對的地方（與 `classify-skill-diff.py` 只比行數同族）。④🔴 **上游 `打字員隻會` 單字元腐蝕連續第 4 輪未修**（本輪因上游無新附錄、無需合併，**本機也未觸及該行** → 0 變更）。⑤✅ 記憶 P0 `ab3f10a6` **IDENTICAL**／P2 `1e301a99` **IDENTICAL**／P1 = MMMM 並陳沿續（hermes 36 行 vs repo 46 行，不動）、`memory/` 雙向 hermes-only = 0。⑥Vault `origin/main` = **`91ca2abb6`**、全 vault **14,500 md** **0 衝突**、`00-Inbox` 3 常駐檔、fsck 23 dangling blob／37 commit／1 tag／53 tree（12-23 基線 22/37/1/52 → +1 blob／+1 tree，量級相當）、stash 6 筆未動、open PR **0 個**（#68／#69 已併入 main）、本機工作樹大量 unstaged deleted 檔案（他程序進行中）→ **未觸碰，本輪對 Vault 實際變更 = 零**。⑦🔴 **上游 `docs/STATUS_ALL.md` 損傷連續第 4 輪未修**——上游 **13 條**／190 行 vs 本機 **71 條**／2,458 行 → **58 條蒸發**仍在（源頭 `17704488c7` merge-back damage，−2,424 行）；本輪未動（跨主機寫入需授權，且上游 `docs/Skill_Index.md` 842 rows vs 本機 769 rows 的口徑差異需先分類，直接寫回會蓋掉上游新增的 91 列）。⑧🔴 **推翻 run 72 結論：「加 timeout 無效」是錯的**——`Math.min(900, …)` 所在的 `server-cron-Odn3zH8I.mjs:964` 位於 `executePayload` 內，而該函式開頭即 `if (payload.kind !== "script") return scriptFailure(...)` → **900 clamp 只適用 `script` payload**；`resolveCronRunTimeoutOverrideMs()` 的 `MAX_TIMER_TIMEOUT_MS = 2147e6` ms ≈ **24.8 天**；`TimeoutSecondsFieldSchema = number().finite().nonnegative()` **無 900 上限**；`assertCronTimeoutSupported` 允許 `agentTurn`／`command` → **新聞 job 的 `timeoutSeconds` 調高到 1800–3600 有效且未被 clamp**（run 72 把 script 的 clamp 誤推成 agentTurn 的）。附帶澄清：cron 雲端模型另有 `CRON_LLM_IDLE_TIMEOUT_MS = 6e4`（60 秒）單次請求閒置中止，與 run 預算是兩個獨立機制；近 9 次失敗 error 皆 `last phase: model-call-started` 且時長落在 902–904 秒 → 綁的是 **run 預算**。⑨✅ RSS 5 來源本輪**全 200**（Verge 58 KB／HN 17.6 KB／CNBC 20.8 KB／BBC 20.3 KB／thedrive **641 KB** 1.42 s；HN 8.59 s 最慢）——payload 實際用 `thedrive.com` 網域，該網域本輪 DNS 正常（run 72 的 `www.thewarzone.com` NXDOMAIN 是另一網域）。⑩🟡 **新發現：run 73（2026-12-24 16:00 UTC）留下未提交變更且未寫交接檔**——該輪 cron 記錄 ok／793,757 ms，產物（5 副本 SKILL.md mtime `2026-12-24 16:13:43` ＋ refs `12-24-session`／`12-24b-session`，md5 全等 `8bfbd38f`／`539b128d`）**在兩個 repo 仍是 uncommitted**，且 `memory/handoffs/` 無 `neat-freak_2026-12-24*.md` → **規則：每輪結束前必須自我檢查三件事都落地——(a) 檔案改動已進 commit、(b) 交接檔已寫入、(c) 5 副本 md5 相等**。

## 附：2026-12-25 16:00 UTC run 新增參考（/home/pigo 側，session ref 12-25d）

- `references/skill-index-2026-12-25d-session.md` — 第七十五 run（/home/pigo，neat-freak daily sync）：**跨主機 ref 檔名撞名首次出現並解決＋上游 curator.py 第 5 輪拒絕吸收輪**——①上游 `origin/main` 由 `262b9b8ebf` 前進到 **`f0f0a4f23e`**（**+5 commits**：run-74 session ref sync、`abd836d3` frontmatter ×3、`ee463efb` RRR ×2、`f36ace52` 移除 stale duplicate row、`927e8427` x-agent Windows opt-in），本機落後 **288**、領先 **9**；上游 16 個 scripts **全 byte-identical（16/16）**；refs 上游 196 vs 本機 200 → 上游獨有 0、本機獨有 4（12-21c／12-22c／12-23c／12-23d）。②🔴 **新 Pattern：跨主機 ref 檔名撞名（首次出現，已解決）**——上游 `/home/x` 與本機 `/home/pigo` 在**同一天、同一輪號**各自建立**同名** `skill-index-2026-12-25-session.md`，但**內容完全不同**（上游 2,844 B md5 `86a925c4` vs 本機 12,708 B md5 `9f0154d0`）；**撞名根源 = 兩台主機的 run 編號各自獨立遞增**（`/home/x` 的 run 74 ≠ `/home/pigo` 的 run 74），而 ref 檔名只用日期 + 輪次、**無主機前綴**。**解決**：沿用既有 `c`/`d` 後綴慣例（12-21b↔12-21c、12-22b↔12-22c、12-23b↔12-23c↔12-23d），本機側改名為 **`skill-index-2026-12-25c-session.md`**（內容逐 byte 保留 `9f0154d0`），上游側維持無後綴（`86a925c4`），**兩者皆不覆寫**。**新規則（升級為強制）：跨主機 session ref 寫入前必須雙查**（`ls` 本機 refs **且** `git show origin/main:...refs/<name>`），兩者皆存在且 md5 不同 → 必須改名，**不可覆蓋任一方**。③✅ **SKILL.md 3-way union（本輪實際有合併）**——body 上游僅 line 441 `打字員隻會` 與本機不同，修正後**逐 byte 一致**；上游獨有附錄 **1 段**（`## 附：2026-12-25 18:00 CST run 新增參考`，772 chars）→ **已吸收**；本機獨有 **5 段**逐 byte 保留；附錄 123 → **124**（上游 119 全數存在）；無真 conflict marker；合併後 **1,663 行**、**5 副本 md5 全等 `3dc13926`**。④🔴 **上游 `x-note/bin/curator.py` API 蒸發連續第 5 輪未修**——上游檔 **432 行／md5 `f5774cc2`**，與 run 74 **完全相同 → 本輪零變動**，但 **8 個公開 API 仍缺 7**；`/tmp` 影子樹實跑 `from curator import classify_with_llm` → **ImportError** 確認，上游 `inbox_check.py:32` 無保護 import 直接崩潰 → **本輪第五次拒絕吸收**，該檔維持 HEAD（927 行、8 API 齊全）**零變更**。**本輪新觀察（強化 run 74 教訓）**：**「檔案變動」與「檔案不變動」都不能代替 symbol 集合比對** —— 判定上游缺陷是否修復**只能**以 symbol 為準。⑤✅ **吸收上游 `x-agent` Windows opt-in（`927e8427`）**——`safe_note_write.py`／`private_runtime.py` 的平台守衛加 `XAGENT_ALLOW_NONPOSIX=1` opt-in escape hatch ＋ `os.fchmod` 加 `hasattr` guard，另附 QA 證據 `qa_result_2026-12-24.json`（82 created／8 sampled／**8 PASS**／0 FAIL）；`py_compile` 通過、實測 `PLATFORM_NAME = posix` 匯入正常（**Linux 行為完全不變**）、artifact 與上游 byte-identical。**與 curator.py 的差別**：此為**平台守衛的加法式放寬**（posix 路徑不變）且附 QA 證據，**無 API 蒸發風險 → 可安全吸收**。⑥✅ 記憶 P0 `ab3f10a6` **IDENTICAL**／P2 `1e301a99` **IDENTICAL**／P1 = MMMM 並陳沿續（hermes 36 行 vs repo 46 行，不動）、`memory/` 雙向 hermes-only = 0。⑦✅ Vault `origin/main` = **`2522cf84`**（本輪期間上游再推 1 commit）、全 vault **14,524 md** **0 衝突**、`00-Inbox` 3 常駐檔、fsck **1 dangling blob**（run 74 基線 23 blob／37 commit／1 tag／53 tree → 大幅收斂，對應上游 12-25 `chore(git): reset vault history to clean main epoch 2026-12-25` 的歷史重置）、stash **0 筆**（run 74 為 6 筆，已隨歷史重置清空）、open PR **1 個**（#94）→ **本輪對 Vault 實際變更 = 零**。⑧🟡 **上游 `docs/STATUS_ALL.md` 損傷連續第 5 輪未修**（上游 13 條／190 行 vs 本機 71 條／2,458 行 → **58 條蒸發**），本輪未動（跨主機寫入需授權）。⑨🟡 **上游 `docs/Skill_Index.md` 口徑差異（842 vs 769）本輪首次完成分類**——雙向磁碟實測：上游獨有 91 列**在上游 tree 91/91 存在**但本機磁碟 **0/91**；本機獨有 18 列**在上游 tree 0/18** 但本機磁碟 **18/18** → 判定為**兩台主機各自持有不同 skill 集合**（**非索引腐爛、非 merge-back damage**），直接寫回任一側都會抹掉另一側的真實 skill → **維持不動，須靠 skill 集合收斂而非索引合併解決**；另註 `ppt-master` 兩側 path 不同、`vault-knowledge` purpose cell 本機**已是**上游修好版本 → 上游 RRR 回填對本機無增量。⑩✅ cron 狀態：其餘 6 job 全 ok（heartbeat-main = skipped 正常）；**`每日新聞摘要 00:00` error 持平 err=9**、`lastDurationMs = 903,379`、`timeoutSeconds = 900`；RSS 5 來源**全 200**（Verge 58,448 B／HN 16,481 B／CNBC 20,722 B／BBC 20,308 B／thedrive **641,846 B** 0.84 s —— **641 KB 仍是最大單檔**，run 74 建議仍未執行）。⑪🔴 **上游 `打字員隻會` 單字元腐蝕連續第 5 輪未修**——本輪已吸收上游 SKILL.md，但**僅吸收附錄區塊**（body 逐 byte 一致、line 441 未被帶回）→ **live corruption 未回歸**；合併後 5 處 `打字員隻會` **全在附錄敘述內**（引用該字串作為歷史紀錄），line 441 為 `打字員只會`（正確）。⑫✅ 寫入後 `sync-check.py` 複驗 **CLEAN**、mojibake gate 3,140 檔／0、`skill-index-check.py` **ALL CLEAN (7/7)** 769 rows。

## 附：2026-12-26 06:00 CST run 新增參考

- `references/skill-index-2026-12-26-session.md` — 第七十五 run（/home/x）：五 Phase 全綠＋4 組修復——①**Vault 53 檔 x-note conflict markers 入庫**（`6dc5e4c1d` 把未解 `<<<<<<<< HEAD:<path>` 三段式 commit 進 main；8 個 `<` 非標準 7 個＝rename/rename 指紋）→ 取 HEAD 側（frontmatter 完整＋分類正確，resolver==HEAD 內側 53/53 驗證）＋53 location 改寫＋52 back-link 統一＋120 wikilink re-point（`04ebbff41`）；**教訓：`git status` 乾淨 ≠ 內容乾淨，marker 掃描必須是 Phase 1 gate**；②mojibake gate ×21（`ae4c0d8f4`，全 workspace-only 樹）；③Skill_Index Pattern UUUUU 再現（`04312efeb` algebrica-math-tutor 只加 row → 842→843/211→212/611→612，`478b79754`）；④RRR gstack_YT_Skill purpose cell（`9df1da792`，841/0）。Agent repo ff 吸收 PR #20（windows 分支 13,686 files）；P0/P2 全等、P1=MMMM 沿續；五副本 md5 全等 `a25c4c24`；classifier 39、collision 686/91/81 持平；frontmatter 856+1,297/0；cron output 89 檔 max 50 免清理；backup 03:00 已跑（487 MB，21 份）。

## 附：2026-12-26 04:00 UTC run 新增參考（/home/pigo 側，session ref 12-26c）

- `references/skill-index-2026-12-26c-session.md` — 第七十六 run（/home/pigo，neat-freak daily sync）：**上游 Windows 分支大爆發後的首次全量 symbol 分流＋新 Pattern「symbol 是必要非充分條件」**——①上游 `origin/main` 由 `f0f0a4f23e` → **`1b39b4773f`**（**+17 commits**，吸收 PR #20/#21 windows-pigow-local：x-agent 129 檔變更 **+74,735/−661**、新檔 **171**），本機落後 **305**、領先 **12**；上游 neat-freak 16 scripts **全 byte-identical（16/16）**；refs 上游 **197** vs 本機 **202** → 上游獨有 **1**（`skill-index-2026-12-26-session.md`，本輪已吸收）、本機獨有 **6**（12-21c／12-22c／12-23c／12-23d／12-25c／12-25d）；refs 交集 **196 檔全 byte-identical**。②✅ **SKILL.md 3-way union**：body 逐 byte 一致（上游僅 line 441 `打字員隻會` 與本機不同 → 修正後一致）＋吸收上游 **1 段**附錄（`## 附：2026-12-26 06:00 CST run 新增參考`，859 chars）＋本機 **6 段**獨有附錄逐 byte 保留＋本輪 **1 段**新增 → **1,673 行**，**5 副本 md5 全等**，真 conflict marker **0**。③🔴 **新 Pattern：symbol 集合比對是「必要非充分」條件**——本輪對上游 x-agent／x-note／llm-wiki 三棵樹做**逐檔 AST symbol 集合比對**（全量 171 新檔＋23 變更檔），守門攔下 **5 檔 API 蒸發**（`x-note/bin/curator.py` 缺 11 個 symbol＝**第 6 次拒絕**、上游仍 432 行 md5 `f5774cc2` 零變動；`x-agent/scripts/bb_fetch_tweets.py` 缺 7 個含 `fetch_tweets` 主函式；`x-note/bin/fetch_timeline.py` 缺 3；`x-note/bin/validate_note.py` 缺 1；`x-note/bin/write_to_inbox.py` 缺 8）。**但 `fix_broken_wikilinks.py` 的 symbol 結果是「上游超集（+5）」→ 純 symbol 判斷會放行**，實則上游版本把 `--apply` 打開、會把不存在的 wikilink 目標自動降級成純文字，**解除本機 2026-12-05 起的唯讀守衛**（本機 `SKILL.md` 明文寫著 `--apply is disabled`）→ **仍拒絕吸收**。**通則（升級為強制）：共用 module 吸收判定必須三條件同時成立——(a) 上游 symbol ⊇ 本機 symbol；(b) 差集內容不是「解除本機守衛／限制」；(c) 涉及寫入 Vault／發布路徑時必須有可執行的功能性驗證。只做 (a) 會把「安全退化」誤判為「功能增強」。**④✅ **已吸收（上游超集＋可執行驗證通過）**：`x-agent/scripts/private_runtime.py`（+3 symbols、Windows ACL 檢查，posix 實跑通過）、`exchange_safe.py`（+2 symbols、WSL DrvFS/9p hardlink fallback，temp vault 實跑 `exchange_index`→phase `completed`、strategy `renameat2`、`recover_exchange`→`completed`）、`atomic_recoverable.py`（+2 symbols，temp git repo 實跑 `commit_scoped` 成功）、`publish_vault.py`（`[BLOCK]` 帶例外型別＋stderr 尾段）、`xagent_paths.py`（+1 symbol `host_tag()` PC 名＋LAN IP）、`rewrite_v2.py`（frontmatter 加 `source_host`）、`update_index.py`（新增 `--rebind-base`，**不寫索引**）、上游新檔 `preflight.py`＋`x_fetch.py`、`x-agent/SKILL.md`（+「Windows 主機與前置檢查」）、`references/{contracts,state-machine,name}.md`（監控 50→**52 帳**）、`llm-wiki/SKILL.md`（**3-way union +295 行**達爾文 2.0／雙評委／反例黑名單／Destination Rules／Ingest Workflow，**但上游刪掉本機資安段落 → 保留本機段落**）、10 支 legacy `rewrite_*.py`／`step*.py` 模型名 `MiniMax-M3.1-Flash`→`MiniMax-M3`。⑤🚫 **其他拒絕（內容退化，非 symbol 蒸發）**：`x-note/bin/config_loader.py`（上游刪跨主機 config 支援、`X2_LIMIT_HANDLES` 由不限改成 5）、`fetch_full_post.py`（刪 CDP 重試迴圈）、`verify_notes.py`（刪 `media_ids` 驗證）、`score_posts.py`（整支改寫成 rule-based → **LLM 評分能力蒸發**）、`skills/x-agent/references/fxtwitter-protocol.md`（**刪掉 UA Cloudflare 陷阱文件**）、`skills/x-agent/references/x-note-standards.md`（L04 由「舊版檢查有誤判漏判」退化成單純 error）。⑥✅ 記憶 P0 `ab3f10a6`／P2 `1e301a99` 全等、P1 MMMM 不動、`memory/` 雙向 hermes-only 0。⑦✅ Vault `origin/main` = **`9c2aa63e9`**（上游再推 22 commits，含 53 檔 conflict-marker 修復 `04ebbff41`、source_host 回填 13,379 檔）、全 vault **14,570 md** **0 真衝突**、fsck **1 blob＋1 tree**、stash 0、open PR **0** → **本輪對 Vault 實際變更 = 零**。⑧🟡 **上游 `docs/STATUS_ALL.md` 損傷連續第 6 輪未修**（上游 14 條／244 行 vs 本機 71 條／2,458 行 → **57 條蒸發**），本輪未動（跨主機寫入需授權）。⑨🟡 **上游 `docs/Skill_Index.md` 843 vs 本機 769** —— 本輪雙向磁碟實測完成：上游獨有 **92 列**（在上游 tree **92/92** 存在、本機磁碟 **0/92**）、本機獨有 **18 列**（上游 tree **0/18**、本機磁碟 **18/18**）→ 判定為**兩側 skill 集合差異**（非索引腐爛）→ **維持不動，須靠 skill 實體同步收斂，不得做索引 union**。⑩✅ cron 狀態全 ok —— **`每日新聞摘要 00:00` 連續 9 次 timeout 已解除**（`lastDurationMs = 495,959` < `timeoutSeconds = 900`，`consecutiveErrors = 0`）；RSS 5 來源全 200（Verge 58,448 B／HN 15,904 B／CNBC 20,722 B／BBC 18,065 B／thedrive **544,677 B**）。

## 附：2026-12-26 18:00 CST run 新增參考

- `references/skill-index-2026-12-26b-session.md` — 第七十七 run（/home/x）：例行 run，五 Phase 全綠＋1 組清理，無新 Pattern——vault HEAD `2ff1e31a5`（merge origin/main 9 commits）已推送 0/0；2 懸空 commits Pattern EEE 清除（fsck 零輸出）；P0/P2 全等、P1=MMMM 並陳沿續；sync-check CLEAN＋五副本 SKILL.md md5 全等 `594fd9fd`；index-check 843=843／[3]=2 dangling 已知（_revived MMMM）；RRR 841/0；frontmatter 856+2,005/0 invalid；classifier 39/0、collision 686/91/81 持平；mojibake 11,977/0；cron output −4 檔/128.0 KB；backup 03:00 已跑（487 MB，9.6 GB）。

## 附：2026-12-27 06:00 CST run 新增參考

- `references/skill-index-2026-12-27-session.md` — 第七十八 run（/home/x）：例行 run，五 Phase 全綠，無新 Pattern——vault 乾淨（HEAD `2ff1e31a5`、0/0 收斂、fsck 零輸出）；P0/P2 全等、P1=MMMM 並陳沿續、memory 雙向 hermes-only=0；sync-check CLEAN＋五副本 SKILL.md md5 全等 `76703b3e`、references canonical=workspace=198 檔；index-check 843=843／[3]=2 dangling 已知（_revived MMMM）；RRR 841/0；frontmatter 856+1,297/0 invalid；classifier 39/0、mojibake 11,979/0；cron output 10 目錄全 <7 天免清理；backup 03:00 已跑（487 MB，21 份/9.6 GB）。

## 附：2026-12-26 16:00 UTC run 新增參考（/home/pigo 側，session ref 12-26d）

- `references/skill-index-2026-12-26d-session.md` — 第七十八 run（/home/pigo，neat-freak daily sync）：**run-75 漏網之魚的根因首次定位＋merge 92d5b6cfa 整批回退 70 筆 re-point＋Vault 本輪實際修改 9 檔（PR #98）**——①上游 `origin/main` = `1f8306bdb5`（run 77：12-26b session ref + appendix），本機 **0/0**；`skill-index-check.py` rows **843**＝header 843、sectionOff **0**、api 33/198/612 全對、Category 582=582，[3] = 2 dangling 已知（`_revived` 版 MMMM 主機事實）；`rrr-purpose-check` 841/0；collision 658/4/4/AMBIGUOUS 0；mojibake 0；`cron-output-cleanup` **4 檔/111.9 KB**。②✅ **SKILL.md 3-way union（實際有合併）**：body 逐 byte 一致（上游僅 line 441 `打字員隻會` 單字元腐蝕）＋吸收上游 **1 段**附錄（12-26 18:00 CST run）＋保留本機 **7 段**獨有附錄 → **1,677 行**，**5 副本 md5 全等 `5787aac4`**；refs 本機 canonical 204 → Agent repo 缺 **7**（12-21c/12-22c/12-23c/12-23d/12-25c/12-25d/12-26c）→ **已 restore**。**新觀察**：附錄區塊的「尾端分隔 newline」是**結構性而非內容性**差異（canonical `\n\n` vs repo `\n`），直接 byte 比較會誤判「內容不一致」而中止合併 → **比較須 `.rstrip('\n')`**。③🔴 **新根因：conflict marker 寬度 8 vs 7 字元**——run 75（`04ebbff41`）修 53 檔卻漏了 54th，實測 damage commit `6dc5e4c1d` 的 54 檔 conflicted 檔案**用 7 字元 regex 命中 = 0**、用 8 字元命中 **42** → **新規則：marker regex 必須用寬容式 `^<{7,}` / `^>{7,}`，且首次執行須先統計 marker 實際長度分佈**。被漏檔 = `08-Learning/08_Creative-Applications/2026-12-24_x-note_MinLiBuilds_667603_...md`（141 行 conflicted block，HEAD 側 69 行 **CRLF**、origin 側 69 行 **LF**，兩側僅差 `location:` 與 backlink label）。④✅ **run-75 解決慣例（對 41 檔逐一實測）**：`location:` = 實體目錄（**41/41**）、backlink 正規化 `[[00-Inbox/index|index]]`（**13/13**）、取 HEAD 側內容、index wikilink re-point 到存活實體路徑。⑤🔴 **merge `92d5b6cfa` 把 run-75 的 70 筆 re-point 整批回退**（`00-Inbox/index.md` 的 `## Filed on 2026-12-26` 區塊被複製成兩份，各 85 entries、A-only 54／B-only 54／common 31）→ 死鏈集合差分實測 **回退 70、新增 0**。本輪修復：**conflict 檔 1 檔**（掃描 **1 → 0 檔**）＋ **80 筆 link re-point**（57 target 唯一解析）跨 8 index 檔 → 以 pristine worktree 對照，dead target **23,320 → 23,273（修好 47、新增死鏈 0）**。⑥🔴 **新教訓：整檔重寫會摧毀混合行尾**——第一版腳本 `open(p,'w')` 整檔寫回，把 `00-Inbox/index.md` 的 **11,094 行 CRLF 全轉 LF**，diff 膨脹到 **22,190 行**（實際只該改 60 行）→ **修法：byte-level 取代 link target 本身**（bytes pattern + `re.sub`），其餘位元組含 `\r` 完全不動 → 重跑 diff 縮到 **60 行**、CRLF before/after 皆 11,094。**通則（升級為強制）：vault 批次修補一律 byte-level 取代，禁止整檔重寫**（本 vault index 檔為 CRLF/LF 混合體）。⑦🟡 **11 個 target 未修（誠實保留）**：`MinLiBuilds_2136364631895765254`／`cyrilxbt_2136375143807291560`／`dotey_2136386283211526253`／`rauchg_2136240031555858900`／`sairahul1_2136486748926726297`／`swyx_2136238328001482929`／`voxyz_ai_2136191028709236966`／`wallstengine_2136130086554484736`／`wallstengine_2136132685282304267`／`wallstengine_2136137460971413892`／`wallstengine_2136155459761660224` → **上游任何路徑都找不到檔案**（從未入庫）→ **不猜、不刪 link**。⑧✅ 記憶 P0 `ab3f10a6`／P2 `1e301a99` 全等、P1 MMMM 不動、hermes-only 0。⑨✅ Vault `origin/main` = **`2ff1e31a5`**（本機 `main` 已 FF）、本機分支落後 24 領先 1、工作樹 3 modified＋1 untracked → **未觸碰**；修復以 **isolated worktree**（`/tmp/vault-repair`）進行 → **不干擾新聞 cron 正在跑的 live tree**；branch `wip/neat-freak-2026-12-26-vault-conflict-fix` 已 push → **PR #98 已開**；fsck 1 blob＋1 tree、stash 0。⑩✅ cron 全 ok（**新聞 job 連續 9 次 timeout 已解除**）；RSS 5 來源全 200（Verge 58,811 B／HN 16,508 B／CNBC 20,689 B／BBC 20,895 B／thedrive **544,677 B**）。

## 附：2026-12-27 16:00 UTC run 新增參考（/home/pigo 側，session ref 12-27d）

- `references/skill-index-2026-12-27d-session.md` — 第七十九 run（/home/pigo，neat-freak daily sync）：**PR #98 因 base 落後 26 commits 而 CONFLICTING → 修復在最新 origin/main 重做＋CI gate 新發現 changed file 必須有 `title:`**——①上游 `origin/main` = **`e6dde6793`**（含 `d29051a0c` merge 22 commits、`b26335c4c` 2 筆 stale link re-point、`97fa61d3e` Vault-Tag-Index dead links、`e6dde6793` 04_AI-Engineering-Tools 結構債清理），本機分支 `pigo/publish-local-2026-12-27`（`a08685923`）領先 5 落後 1、工作樹 3 modified＋3 untracked → **未觸碰**；修復在 **isolated worktree**（`/tmp/nf79-vault`）進行。②🔴 **反向 drift 首度出現：canonical 落後於 Agent repo**——canonical 1,681 行 md5 `1bdec536` vs Agent repo 1,685 行 md5 `4e0c9bec` → **新規則：先量測 5 副本 md5 與行數再定來源，不可預設 canonical 為權威**；本輪以 Agent repo 那份（`/tmp/nf_verify79.py` 驗證：canonical 129 blocks、upstream 122、repo 130，**兩側全部 block 逐 byte 存在於 repo**、repo 無獨有 block、零真 conflict marker → 合法 3-way union）為基準，吸收上游 `## 附：2026-12-27 06:00 CST run` ＋保留本機 8 段獨有附錄 → **1,685 行**，**5 副本 md5 全等 `4e0c9bec`**；refs 上游 199／canonical 206／Agent repo 207 → 上游獨有 1（`skill-index-2026-12-27-session.md`）→ **已 restore 到 canonical 與 OpenClaw ws**，三樹各 **207** 檔全 byte-identical。③🔴 **conflict marker 掃描 1 → 0 檔**——`a4f9a96d0`（Scribe Phase A）把 **8 字元 marker + 重複外層 frontmatter + 只有 frontmatter 沒有 body 的另一側**原樣寫進 `08-Learning/08_Creative-Applications/2026-12-24_x-note_MinLiBuilds_667603_...md`；修復＝取 HEAD 側＋丟重複 frontmatter＋`location:` 改真實路徑＋backlink 正規化＋補 `title:` → **結果與污染前版本 `af2c73b66` 逐 byte 相同**（3,458 B／69 行，零資訊損失）。④✅ **143 筆 dead wikilink re-point**（8 檔）——只碰當下確死的 link、唯一存活才 re-point、archive 目錄永不作為目標；🟡 **新陷阱：`.md` 後綴必須沿用原 link**（第一版產生 19 處 `[[…md.md]]` → 修正後 `.md.md` = 0）；**新增死鏈 0、零刪除、CRLF 全保留**（`00-Inbox/index.md` 22,212 CRLF 前後相同）。⑤🔴 **CI gate 新發現**：`frontmatter-check` 對**每個 changed .md 檔**要求 `title:` 與 `tags:` → 只查 changed 檔（vault 內 1,570／2,076 個 x-note 缺 `title:` 但不動就不查）；**PR #98 也是死在這一關**；`pr-title-check` 另要求 subject 大寫開頭（`^[A-Z].+$`）→ 修後 **5/5 checks 全 pass**。⑥✅ 交付：branch `wip/neat-freak-2026-12-27-vault-conflict-fix` 已 push → **PR #102 已開**（MERGEABLE／CLEAN／5-5 pass）；**PR #98 已關閉**（留言說明被取代）。⑦✅ 記憶 P0 `ab3f10a6`／P2 `1e301a99` 全等、P1 MMMM 不動。⑧✅ Vault fsck 1 dangling blob＋多棵 tree＋1 commit（未刪）、stash 0、cron 7 job 中 **`每日新聞摘要 00:00` 又 timeout 一次**（`lastDurationMs=904,478` > 900）；**RSS 5 來源全 200**（Verge 32,297 B／HN 16,551 B／CNBC 20,812 B／BBC 19,615 B／thedrive **544,677 B**）；backup 03:00 已跑（1.05 GB）。⑨✅ 上游共用 module 複檢：`curator.py` 432 行、`bb_fetch_tweets.py` 435 等 **6 檔上游與本機逐 byte 相同**，但 AST symbol 仍缺 **7+1** 個公開 API → **第 7 次拒絕吸收**、本機零變更；🟡 **新觀察：byte-identical ≠ 健康**（上游已吸收本機版本，缺陷是被複製而非被修復）→ **symbol 集合比對仍為每輪強制項**。⑩✅ `cron-output-cleanup` 22 檔／821.1 KB；frontmatter 662+2,006+114 檔 0 invalid；mojibake 209+212+209+1,064 檔 0 hits。
## 附：2026-12-27 18:00 CST run 新增參考

- `references/skill-index-2026-12-27b-session.md` — 第七十九 run（/home/x）：例行 run，五 Phase 全綠，無新 Pattern——vault ahead-by-1 push 收斂 0/0（`e6dde6793`）＋fsck 零輸出；Agent repo ff-pull +11（PR #22/#23）→ tree 變動後重跑全部 gates；P0/P2 全等、P1=MMMM 並陳沿續、memory 雙向 hermes-only=0；sync-check CLEAN＋五副本 SKILL.md md5 全等 `c539adeb`、references 199 檔全等；index-check 843=843／[3]=2 dangling 已知（_revived MMMM）；RRR 841/0；frontmatter 856+1,297/0 invalid；classifier 39/0、collision 686/91/81 持平；mojibake 官方 gate 11,060 檔 0 hits（raw 掃描 50 hits 全為密封區＋教材本體假陽性）；cron output −5 檔/263.9 KB；backup 03:00 已跑（487 MB）。

