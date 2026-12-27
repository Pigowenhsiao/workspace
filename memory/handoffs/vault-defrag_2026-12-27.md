# Cron Handover — Vault Defrag 2026-12-27

<!-- project: github.com/Pigowenhsiao/workspace -->

> 同日兩輪：**20:00 UTC 輪**（主體 defrag，PR #100/#102/#103/#104/#105 合併後在最終回覆階段 timeout）＋ **21:00 UTC 輪**（補跑，收尾 Inbox 歸檔＋SKILL.md 五副本同步）。以下 20:00 輪為原始內容，21:00 輪追加於文末。

---

# ── Round 1 · 20:00 UTC ──

## Goal
對 `/home/pigo/Documents/Pigo_Obsidian` 執行五階段深度整理（defrag）：結構探測 → 分類掃描 → 深度審查與 Low-risk 修復 → 報告輸出 → Git 維護；並對 Vault 與 Agent 兩個 trusted repo 做 git 維護與 push。

基準：`origin/main` tip（**非**本機分支 HEAD）。全部批次修復在獨立 worktree 執行。
本輪：**零刪除、零搬移、零 force push、零正文改寫**。

## Current State
- ✅ Phase 1 結構探測：24,012 檔 md；root 41 目錄 / 24 檔；命名異常 2（`01.1-TEST STUDY/`、`01.2-Functional skill/`）；root staging 2；source-type 殘留 4 處；`10-LLM-Wiki/` legacy 殘留 4 個
- ✅ Phase 2 分類掃描：`source_url` 重複群 **2,858**（8,772 檔）；byte-identical 重複群 **637**（1,513 檔）；unique tags **10,811** / 變體簇 **595**；`00-Inbox/` 8 檔（健康）；frontmatter 實質破損 **2**；無 leading frontmatter 444
- ✅ Phase 3 深度審查 + Low-risk 修復：
  - **420 條索引死鏈重指向**（65 個 index 檔，3,327 行同行替換）→ 可修範圍內 B-moved **1,056 → 0**
  - **57 檔 index frontmatter 補 `title:`**（55 add-title / 1 剝 BOM / 1 補完整 frontmatter）
  - 驗證：非 link 內容變動 **0 檔**；420/420 link 回磁碟驗證存在；刪除/rename **0/0**；EOL 零漂移；frontmatter gate 65 檔零失敗
- ✅ Phase 4 報告輸出：`12-Meta/health-reports/2026-12-27 — Vault Defrag Report.md`（PR #104 merged → `7f5a2de24`）
- ✅ Phase 5 Git 維護：
  - **Vault** `origin/main` = **`8463b92b2`**；本機 `main` == `origin/main`（0/0），working tree 乾淨
  - **Agent** `origin/main` = **`c7ada080ea`**；本機已 reset 對齊上游（0/0）
  - 已合併：Vault PR #100 / #102（既有 pending）、**#103**（本輪修復）、**#104**（本輪報告）、**#105**（pending intake 發布）；Agent **PR #26**
  - 推送：Vault `main` → `Everything up-to-date`；Agent 依 repo 保護規則改推 `wip/pigoserver2-agent-defrag-2026-12-27`（`main` 直推被 hook 拒絕）
  - ⚠️ Agent repo：`agent_skills/` 為 janestreet 外部 clone（含自己的 `.git`），維持 untracked，**未提交**（沿用 12-20 政策）
- ⚠️ **交接清單未落地**：本輪最終回覆階段 timeout（`last phase: model-call-started`），本檔僅存在於磁碟、**未 commit** → 由 21:00 輪補上。

## Source Chain

### 掃描與驗證
```bash
# Phase 1+2 結構 / 分類 census
python3 ~/.hermes/cache/scratch/defrag-20261227/scan12.py

# Phase 3 連結健檢（597 index 檔 / 64,494 條連結）
python3 ~/.hermes/cache/scratch/defrag-20261227/scan3.py     # 連結總量 + 死鏈
python3 ~/.hermes/cache/scratch/defrag-20261227/scan3b.py    # OK / B-moved / B-ambig / B-dead 分類

# Phase 3 修復
python3 ~/.hermes/cache/scratch/defrag-20261227/apply_links.py     # 420 條重指向
python3 ~/.hermes/cache/scratch/defrag-20261227/fix_frontmatter.py # 57 檔 title 補齊

# 驗證（逐檔 HEAD vs worktree 行對行）
python3 ~/.hermes/cache/scratch/defrag-20261227/verify2.py

# frontmatter leading-block 檢查（含負向測試）
python3 ~/.hermes/cache/scratch/defrag-20261227/fm_check.py

# 索引重複結構分析（定位 merge bug）
python3 ~/.hermes/cache/scratch/defrag-20261227/analyze_dup.py 00-Inbox/index.md
python3 ~/.hermes/cache/scratch/defrag-20261227/collapse_check.py 00-Inbox/index.md
python3 ~/.hermes/cache/scratch/defrag-20261227/reconstruct_merge.py
```

### Git 操作日誌

**Repo A — Vault（`/home/pigo/Documents/Pigo_Obsidian`）**
- `git fetch origin --prune` → 基準 `05dce81a0`
- `git worktree add ~/.hermes/cache/scratch/vault-defrag-20261227 -b wip/vault-defrag-2026-12-27 origin/main` → ✅（實體磁碟，避開 `/tmp` tmpfs）
- `git commit` → `a89af1542`（420 條死鏈）
- `gh pr merge 102 --squash` → **MERGED** → `acd33f9b0`（neat-freak run 79）
- `gh pr merge 100 --squash` → **MERGED** → `fda4efec9`（既有 pending publish）
- 檔案重疊檢查：本輪 65 檔 vs PR#100/#102 的 43 檔 → **重疊 0** → `git rebase origin/main` 零衝突 → `56b8f7be6`
- `git commit` → `50a633066`（57 檔 frontmatter title）
- `gh pr create` → **PR #103** → CI 5/5 pass → `gh pr merge 103 --squash` → **MERGED** → `9a6ad1ec7`
- `git push -u origin wip/vault-defrag-2026-12-27` ✅
- `git commit` → `639236216`（本輪 defrag 報告）→ `git rebase origin/main`（前兩 commit 已 upstream，自動 drop）→ push 被 non-ff 拒 → **改推新分支** `wip/vault-defrag-report-2026-12-27`（未 force push）
- `gh pr create` → **PR #104** → CI 5/5 pass → `gh pr merge 104 --squash` → **MERGED** → `7f5a2de24`
- 主工作樹 `pigo/publish-local-2026-12-27` 有 3 份 pending intake 產物 → `git add -A` → `git commit` → `8e2fea73e`
- `git rebase origin/main` → **32 個 add/add 衝突**（前 4 個 commit 內容已由 PR #100 發布）→ `git rebase --abort`
- 逐 commit 比對確認：前 4 commit 為「上游超集」（local-only lines = 0）→ 改走**增量套用**：`git show 8e2fea73e -- <3 index 檔> > /tmp/delta.patch` → `git apply --3way` 於新 worktree（+9 / −0，純新增）→ `git commit` → `1cb706cf8` → `gh pr create` → **PR #105** → CI 5/5 pass → `gh pr merge 105 --squash` → **MERGED** → `8463b92b2`
- `git checkout main` + `git merge --ff-only origin/main` → `8463b92b2`（0/0）→ `git push origin main` → `Everything up-to-date`

**Repo B — Agent（`/home/pigo/Documents/Agent`）**
- `git fetch origin --prune` → 基準 `e8afa88d10`
- `git worktree add ~/.hermes/cache/scratch/agent-defrag-20261227 -b wip/agent-defrag-2026-12-27 origin/main` → ✅
- SKILL.md 3-way union（base=origin/main, local=PR#24 branch）→ 修掉上游回歸的 `打字員隻會` → `打字員只會`；保留上游 12-27b 附錄；吸收本機 8 段獨有附錄；附錄 **123 → 131**；兩側零行遺失
- 還原 9 份 session ref：8 份（12-21c/22c/23c/23d/25c/25d/26c/26d，逐 byte 驗證）＋ 1 份本機 12-27b → **改名 12-27d**（上游 `/home/x` 已佔 12-27b，依 c/d 後綴慣例兩版並存）
- `git commit` → `acd4276be0`（11 檔，+1,367 / −2）
- `git push -u origin wip/agent-defrag-2026-12-27` ✅ → `gh pr create` → **PR #26** → CI 12/12 pass → `gh pr merge 26 --squash` → **MERGED** → `c7ada080ea`
- 主工作樹 `main`：`git pull origin main --rebase` → SKILL.md 內容衝突 → abort → 逐行比對確認 local `main` 的 SKILL.md 行**全部**存在於上游（0 遺失）、refs 亦全數存在上游 → `git branch backup/pre-defrag-2026-12-27 main` + `git reset --hard origin/main` → `c7ada080ea`
- `git add -A` → 觸發 embedded repo 警告（`agent_skills/`）→ `git rm --cached -f` + `git reset` → 維持 untracked
- `git push origin main` → **被 repo hook 拒絕**（"本機分支為 main，請切到 wip/<machine-slug>"）→ `git checkout -b wip/pigoserver2-agent-defrag-2026-12-27` → `git push -u origin wip/pigoserver2-agent-defrag-2026-12-27` ✅（0/0，與 origin/main 同點）

### 驗證輸出摘要
```
索引層（597 index 檔 / 64,494 連結）:
  修復前 OK 27,854 | B-moved 1,056 | B-ambig 339 | B-dead 1,310
  修復後 OK 27,938 | B-moved   597（退役區）| B-ambig 329 | B-dead 1,308
  可修範圍內 B-moved: 1,056 → 0 ✅
420 條修復後 link 回磁碟驗證: 420/420 存在 ✅
逐檔 body 逐行比對: 非 link 內容變動 0 檔 ✅（frontmatter 外正文完整保留）
frontmatter gate 複驗（65 檔）: 0 失敗 ✅
刪除 / rename: 0 / 0 ✅  EOL 漂移: 0 ✅
Vault CI: 5/5 pass（PR #103/#104/#105）
Agent CI: 12/12 pass（PR #26）；SKILL.md markdownlint = 167 errors，與三個基線版本完全相同（零新增）
Vault origin/main: 8463b92b2
Agent origin/main: c7ada080ea
```

## Decision Needed

1. **🔴 `00-Inbox/index.md` 三份重複（33,295 行 → 應為 ~6,728 行）** — 根因已定位到 commit `ebc57f5d9`（merge `origin/main` into windows 分支時把整份檔案追加，形成 3 份副本）。實測：1,192 個 `##` 區塊只有 **251 個唯一**；155 個重複 6 次、79 個重複 3 次；copy1 vs copy2 僅 2 區塊不同、copy1 vs copy3 有 395 區塊不同（copy3 較舊）；**first-occurrence 收斂 lossless**。建議保留 copy1 + copy2 獨有的 6 區塊，縮到 ~6,728 行（−80%）。**需 Pigo 確認 copy2 的 6 個獨有區塊不是 copy3 的複本**。

2. **🟡 LLM-Wiki-Index 五份分岔仍無唯一權威（連續第 6 輪）** — `08-Learning/99_Maintenance/status/LLM-Wiki-Index.md` 已達 **12.4 MB / 93,979 行**，是 root 份（136 KB）的 **90 倍**。兩個 writer 同寫、分歧持續擴大。需指定唯一權威 + 其餘轉 redirect stub。

3. **🟡 B-ambig 329 條 / B-dead 1,308 條待裁決** — B-ambig 需指定 canonical 側（同 basename 多實體）；B-dead 需決定保留死鏈（資訊）vs 移除列（噪音）。分布：`00-Inbox/index.md`（287 dead / 8 ambig）、`12-Meta/index.md`（237 dead / 62 ambig）、`08-Learning/01_AI-Agent/Agent-Workflow/index.md`（75 dead）。

4. **🟡 tag 體系失控** — 10,811 unique / 595 變體簇。需三步：定規範（小寫 kebab）→ 批次 normalise 腳本 → intake pipeline 加正規化。屬架構決策。

5. **🟡 `source_url` 重複群 2,858**（8,772 檔）— 較 12-20 的 2,523 再增 335。與第 2 條一起處理可一次收斂數千檔。

6. **🟡 frontmatter 實質破損 2 檔** — `08-Learning/08_Creative-Applications/2026-06-19_MrLarus_Prompt-Create-a-clean-premium-logo.md`（`title:` value 含未引號換行 → YAML 解析會爆，需 `title: >-` 折疊語法）、`04-Archive/root-folder-retirements/2026-05-18/memory/tasks/2026-05.md`（退役區 fence 不閉合）。歸 Medium-risk，本輪未動。

7. **🟡 Vault CI gate 對「被觸及的舊檔」整批爆紅** — 全庫 597 個 index.md 只有 67 個有 `title:`。本輪已借機補 57 檔，剩餘 500 檔待補。**建議逐輪順手補，而非放寬 workflow**（放寬＝永久允許漂移）。

8. **🟢 命名異常目錄 2 個** — `01.1-TEST STUDY/`、`01.2-Functional skill/`；12-26 已定案 MIGRATION（需逐篇分類），本輪未動。

9. **🟢 Agent repo 保護規則** — `git push origin main` 被 hook 拒絕（須先切 `wip/<machine-slug>`）。本輪改推 `wip/pigoserver2-agent-defrag-2026-12-27`。**需確認此為長期政策**，否則每輪都需多開一個 wip 分支。

## Recommended Default
發生衝突時**保留兩版、標記需 review**，不做覆寫或丟棄。本輪實際採用的預設：
- **守門未通過的連結寧可保留死鏈也不改**（死鏈是資訊，「改錯指向」是更大破壞）
- **基準一律用 `origin/main` tip**，不用本機分支 HEAD
- 上游與本機做同類工作時**先稽核對方結果**：逐檔比對「local-only lines = 0」即判定對方已做過 → 改走增量套用，不做全量 rebase
- **跨主機 ref 檔名撞名 → 依 c/d 後綴慣例改名並存，不覆寫任一方**
- **CI 紅不等於改動錯了**：有時是碰到長期欠債 → 補欠債，不改規則

## Risks / Do Not Do
- 🚫 禁止刪除 vault 檔案（本輪刪除/rename = 0/0）
- 🚫 禁止 force push / 強制覆寫 remote（本輪非 ff 拒絕時改推新分支，未 force）
- 🚫 禁止跳過 conflict review（rebase 衝突 → abort，改走增量套用；未用 `--skip`、未用 `--theirs` 覆蓋）
- 🚫 禁止在共享 repo 上用 `git add -A` 吸收他人未完成工作（`agent_skills/` 已 unstage；vault 的 pending intake 僅取 delta）
- 🚫 禁止以本機分支 HEAD 為基準做批次修復（本機分支落後 34 commits 且含 78 個上游沒有的檔案）
- 🚫 禁止把大型 repo 的 worktree 或備份放 `/tmp`（tmpfs 7.5G / 已用 80%）→ 一律放 `~/.hermes/cache/scratch/`
- 🚫 禁止把第三方 clone 當 submodule 提交（`agent_skills/` 維持 untracked）
- 🚫 禁止在正文裡「順手」改寫 frontmatter value 語意（例如把未引號換行的 `title:` 改成折疊語法）→ 屬 Medium-risk，需裁決

## Next Action

1. **Pigo 裁決 `00-Inbox/index.md` 三份重複** → 下輪執行 copy1 + copy2 獨有區塊合併（縮 ~80%）
2. **Pigo 指定 LLM-Wiki-Index 唯一權威** → 下輪其餘轉 redirect stub（status/ 份 12.4MB 是主要包袱）
3. **Pigo 裁決 B-ambig canonical 側** → 可批次處理（329 條）
4. **Pigo 確認 Agent repo 直推 main 的政策**（本輪改用 wip 分支）
5. 觀察 tag 變體簇與 `source_url` 重複群是否隨 P2/P3 收斂而下降
6. 12-26 的 MIGRATION 兩根（`X-Notes` 111 篇、`01.1-TEST STUDY` 26 篇）仍待逐篇分類
7. **本輪 3 個新 Pattern（AAAA / BBBB / CCCC）寫入 neat-freak SKILL.md**（見下方附記）

---

## 附記 — Round 1 的 3 個新 Pattern（尚未入 SKILL.md，待寫入）

### Pattern AAAA：索引檔的「體積暴增」要先歸因到 git 層，不是整理層
本輪若照往例只看「重複行 84.5%」就去刪重複，會在**不知道成因**的情況下動核心索引。正確順序：
1. 先量 block 結構（重複區塊數 vs 唯一區塊數）
2. 再 `git log --follow` 追檔案歷史
3. **對每個候選 commit 跑 `git show <rev>:<file>` 比較 block 結構**
4. 只有確認「同一 commit 內就含 3 份副本」→ 才是 merge bug；若是「多次 append 造成重複區塊」→ 才是整理問題

實測命中 `ebc57f5d9`：`git show ebc57f5d9 -- 00-Inbox/index.md` 顯示 **+11,062 / −1 行** → 一眼就是整份追加。

**通則**：**數字異常先找成因 commit，再定修復方式。** 否則你會把 bug 症狀當成常態去「整理」。

### Pattern BBBB：自製 basename 索引的 key 必須與查詢端**同一正規化層級**
第一版掃描器把 basename 索引建成 `foo.md`，查詢端卻先剝掉 `.md` 再查 → **永遠查不到** → 1,056 條真實可修的 B-moved 全被誤判為 B-dead。

實測：修正 key 層級後，**B-moved 從 0 → 1,056**（第一版 100% 漏判）。

**通則**：**索引的 key 與查詢的 key 必須由同一個正規化函式產出**；寫完索引後一定要用「已知存在的項目」做正向測試。
> 這是 12-20 Pattern WWWW 的姊妹陷阱：WWWW 是「剝前綴的順序」，BBBB 是「索引與查詢的正規化層級不一致」。兩者都會讓掃描器**系統性地**報錯。

### Pattern CCCC：CI gate 的 frontmatter 規定會在「觸及舊檔」時整批爆紅
`frontmatter-check` 對**任何被修改的 .md 檔**要求 `title:` + `tags:`。全庫 597 個 index.md 只有 **67 個有 `title:`** → 一旦批次觸及其中 55 個，CI 全紅。

**正確做法**：把 CI gate 當成**免費的全庫 metadata census**。觸及一檔就補一檔（順手治理），而不是改 workflow 放寬規則——放寬規則等於永久允許 metadata 漂移。

**通則**：**CI 紅 ≠ 你的改動錯了**，有時是「你碰到了長期欠債」。修欠債比改規則誠實。

---

# ── Round 2 · 21:00 UTC（補跑）──

## Goal
接續 Round 1 未收尾的三件事：①Inbox 重複副本歸檔 ②neat-freak SKILL.md 五副本漂移修復 ③前輪報告事實錯誤修正（Inbox census 基準過期）。同樣以五階段執行，基準 `origin/main` tip = `8463b92b2`。
本輪：**零刪除、零 force push、零正文改寫**（14 個 `git mv` 進 `04-Archive/`，內容全保留）。

## Current State
- ✅ **Phase 1 結構探測**：24,056 檔 md；root 42 目錄 / 24 檔；命名異常 2；root staging 2；source-type 殘留 4 處；`10-LLM-Wiki/` legacy 殘留 4 個；`00-Inbox/` **33 檔**（歸檔後）
- ✅ **Phase 2 分類掃描**：unique tags **8,130** / 變體簇 **295**；無 leading frontmatter **444**；frontmatter 實質破損 **2**；索引層連結 OK 30,046 / ambig 9,205 / dead 1,729
  - ⚠️ 與 Round 1 數字**口徑不同不可直接相減**（見 §Pattern DDDD / EEEE）
- ✅ **Phase 3 深度審查 + Low-risk 修復**：
  - **14 檔 Inbox 重複副本歸檔**（`git mv` → `04-Archive/inbox-dedup-2026-12-27/`），canonical filed 版一檔未動
  - **1 條索引連結 re-point**（`00-Inbox/index.md` → `[[08-Learning/AI-News/2026-12-26_News-Update]]`）
  - **neat-freak SKILL.md 五副本漂移修復**（3-way union + 跨主機撞名改名）→ 5 副本 md5 全等 `b684459f`
  - 驗證：連結回歸 **OK 30,046 / ambig 9,205 / dead 1,729（與修復前完全一致）**；CRLF 22,236 前後相同；刪除/rename **0/14**；附錄 body 遺失 **0/130**；refs 失效 **0**；`sync-check.py` **CLEAN**
- ✅ **Phase 4 報告輸出**：`12-Meta/health-reports/2026-12-27 — Vault Defrag Report (21:00 UTC).md`
- ✅ **Phase 5 Git 維護**：
  - **Vault**：`8463b92b2` → **`3c620128e`**，已 push 到 `origin/main`
  - **Agent**：commit `15a7e5b54d` → **PR #27 MERGED** → `origin/main` = **`8798519f6b`**；本機 `main` 已 FF 對齊（0/0）
  - ⚠️ `agent_skills/` 維持 untracked，**未提交**（沿用 12-20 政策）
- ✅ **交接清單**：本檔（Round 1 ＋ Round 2 合併落地）

## Source Chain

### 掃描與驗證
```bash
# Phase 1+2 結構 / 分類 census（os.walk vault，排除工具目錄）
python3 - <<'PY'
PY

# Phase 3 索引層連結 census（594 index 檔）
#   key 正規化：os.path.basename(p)[:-3]  ← 不可用 splitext（檔名內含點會被切錯，見 Pattern BBBB）
#   結果：OK 30,046 | B-ambig 9,205 | B-dead 1,729

# Phase 3 Inbox 配對比對（去 frontmatter 後做字元級 body 比對 + rating/status 比對）
#   12 對有 filed 副本 → FILED-LONGER 4 / ~EQUAL 7 / INBOX-LONGER 1

# Phase 3 索引連結修正（byte-level 取代，禁止整檔重寫）
python3 - <<'PY'
p='00-Inbox/index.md'
b=open(p,'rb').read()
b2=b.replace(b'[[00-Inbox/2026-12-26_News-Update]]', b'[[08-Learning/AI-News/2026-12-26_News-Update]]')
open(p,'wb').write(b2)   # CRLF 前後皆 22,236
PY

# Phase 3 SKILL.md 五副本 3-way union（附錄 body 逐 byte 保留，尾端 newline 以 rstrip 比對）
python3 - <<'PY'
#   HDR = re.compile(r'(?m)^(## 附：[^\n]*)$')
#   跨主機撞名：local 12-27b → 改名 12-27d（正文引用同步改名），上游 /home/x 保留 12-27b
PY

# 驗證
python3 /home/pigo/.hermes/skills/neat-freak/scripts/sync-check.py    # → CLEAN
python3 /home/pigo/.hermes/skills/neat-freak/scripts/skill-index-check.py  # [3] 2 dangling = 既有，非本輪造成
```

### Git 操作日誌

**Repo A — Vault（`/home/pigo/Documents/Pigo_Obsidian`）**
- `git pull origin main --rebase` → `Already up to date`（基準 `8463b92b2`）
- `git add -A` → 14 R + 1 M + 1 新檔
- `git commit -m "Weekly defrag 2026-12-27 (21:00 UTC): archive 14 duplicate Inbox copies + re-point 1 index link + defrag report"` → **`3c620128e`**（16 files changed, 222 insertions, 1 deletion；全部 rename 100% → 內容零改動）
- `git push origin main` → `8463b92b2..3c620128e  main -> main` ✅

**Repo B — Agent（`/home/pigo/Documents/Agent`）**
- `git pull origin main --rebase` → `Already up to date`（本機 `main` == `origin/main` == `c7ada080ea`）
- `git add -A` → ⚠️ embedded repo 警告（`agent_skills/`）→ `git rm --cached -f agent_skills` + `git reset` → 維持 untracked
- 分支：`wip/pigoserver2-agent-defrag-2026-12-27`（本機 `main` 直推被 `pre-push` hook 拒絕）
- `git add skills/neat-freak/SKILL.md neat-freak/SKILL.md` → `git commit` → **`15a7e5b54d`**（2 files, +40/−50）
- `git push -u origin wip/pigoserver2-agent-defrag-2026-12-27` ✅
- `gh pr create -R Pigowenhsiao/Agent --base main --head wip/pigoserver2-agent-defrag-2026-12-27` → **PR #27**（MERGEABLE）
- CI 13 項全綠 → `gh pr merge 27 --squash` → **MERGED** → **`8798519f6b`**
- `git checkout main` + `git merge --ff-only origin/main` → `8798519f6b`（0/0）
- `git push origin main` → **被 hook 拒絕**（本機分支為 main）；但 local == origin/main（0/0），**無需推新內容** → 狀態已收斂

### 驗證輸出摘要
```
索引層（594 index 檔）:
  修復前 OK 30,046 | ambig 9,205 | dead 1,729
  修復後 OK 30,046 | ambig 9,205 | dead 1,729     ← 零回歸
Inbox 歸檔:      14 檔 git mv → 04-Archive/inbox-dedup-2026-12-27/   canonical 0 檔被覆寫
指向被歸檔檔的連結: 0
CRLF 守恆:       00-Inbox/index.md 22,236 → 22,236, diff = 1 行
刪除 / rename:   0 / 14（全部 100% rename，git revert 可整體回滾）
SKILL.md 5 副本:  md5 全等 b684459f（1,694 行）
附錄 body 遺失:  0 / 130
refs 失效:       0
sync-check.py:    CLEAN
frontmatter gate: 15 個 changed .md 檔 0 失敗
Vault origin/main: 3c620128e
Agent origin/main: 8798519f6b
```

## Decision Needed

1. **🔴 `00-Inbox/index.md` 三份重複（33,310 行 → 應為 ~6,728 行）** — 根因 commit `ebc57f5d9`。實測：1,194 個 `##` 區塊只有 **251 個唯一**；155 個重複 6 次、81 個重複 3 次、6 個重複 2 次、9 個唯一；**first-occurrence 收斂 lossless**。建議保留 copy1（最新，含 12-27 條目）+ copy2 獨有區塊 → 縮到 ~6,728 行（−80%）。**需 Pigo 確認 copy2 的獨有區塊不是 copy3 的複本。**（連續第 2 輪未動）

2. **🟡 LLM-Wiki-Index 五份分岔仍無唯一權威（連續第 6 輪）** — `08-Learning/99_Maintenance/status/LLM-Wiki-Index.md` 已達 **12.4 MB / 93,979 行**，是 root 份（136 KB）的 **90 倍**。需指定唯一權威 + 其餘轉 redirect stub。

3. **🟡 B-ambig 9,205 條 / B-dead 1,729 條待裁決** — B-ambig 需指定 canonical 側；B-dead 需決定保留死鏈（資訊）vs 移除列（噪音）。本輪口徑含 path-qualified link target 且未排除退役區，與 Round 1 數字不可直接比較。

4. **🟡 tag 體系仍失控（8,130 unique / 295 變體簇）** — 需三步：定規範（小寫 kebab）→ 批次 normalise 腳本 → intake pipeline 加正規化。屬架構決策。

5. **🟡 30 檔 Inbox 未歸檔筆記（無 filed 副本）** — 12-25 / 12-26 / 12-27 三批 x-note + youtube 尚無對應 filed 版。`12-Meta/states/sorter.md` 記錄 12-27 run 5 明確點名「00-Inbox 殘留 01coder / futuretldr 兩篇未指定去向」→ **這是 triage 產能問題，非本輪可安全自動化**。建議提高 triage 頻率或讓 x-agent 在 ingest 時依 rating 分流。

6. **🟡 frontmatter 實質破損 2 檔** — `08-Learning/08_Creative-Applications/2026-06-19_MrLarus_Prompt-Create-a-clean-premium-logo.md`（`title:` value 含未引號換行 → YAML 解析器會爆）、`04-Archive/root-folder-retirements/2026-05-18/memory/tasks/2026-05.md`（退役區 fence 不閉合）。歸 Medium-risk，本輪未動。

7. **🟡 Vault CI gate 對「被觸及的舊檔」整批爆紅** — 全庫 594 個 index.md 只有少數有 `title:`。Round 1 補 57 檔、Round 2 15 個 changed 檔全通過。**建議逐輪順手補，而非放寬 workflow**。

8. **🟢 命名異常目錄 2 個** — `01.1-TEST STUDY/`、`01.2-Functional skill/`；12-26 已定案 MIGRATION，本輪未動。

9. **🟢 Agent repo 保護規則** — `git push origin main` 被 hook 拒絕（須先切 `wip/<machine-slug>`）。**需確認此為長期政策**，否則每輪都需多開一個 wip 分支。

10. **🟢 `docs/Skill_Index.md` 2 條 dangling 已知** — `skills/goal-style-workflow/SKILL.md`、`skills/hermes-agent-self-evolution-executor/SKILL.md` 在磁碟不存在。**Round 1 就已存在，本輪未觸及**（`git diff` 確認 Skill_Index 未改動）。

## Recommended Default
發生衝突時**保留兩版、標記需 review**，不做覆寫或丟棄。兩輪實際採用的預設：
- **基準一律用 `origin/main` tip**，不用本機分支 HEAD；且 **census 的基準必須等於修補的基準**（見 Pattern DDDD）
- **守門未通過的連結寧可保留死鏈也不改**
- **跨主機 ref 撞名 → 依 c/d 後綴慣例改名並存，不覆寫任一方；且改名須連正文引用一起改**
- **含中文檔名的 repo 計數一律用 `-c core.quotepath=false` 或 `-z`**
- **批次修補 vault 一律 byte-level 取代，禁止整檔重寫**
- **CI 紅不等於改動錯了** → 補欠債，不改規則

## Risks / Do Not Do
- 🚫 禁止刪除 vault 檔案（Round 1 刪除/rename = 0/0；Round 2 = 0/14）
- 🚫 禁止 force push / 強制覆寫 remote
- 🚫 禁止跳過 conflict review（未用 `--skip`、未用 `--theirs` 覆蓋）
- 🚫 禁止在共享 repo 上用 `git add -A` 吸收他人未完成工作（`agent_skills/` 已 unstage）
- 🚫 禁止以本機分支 HEAD 為基準做批次修復
- 🚫 禁止把大型 repo 的 worktree 或備份放 `/tmp` → 一律放 `~/.hermes/cache/scratch/`
- 🚫 禁止把第三方 clone 當 submodule 提交（`agent_skills/` 維持 untracked）
- 🚫 禁止在正文裡「順手」改寫 frontmatter value 語意 → 屬 Medium-risk，需裁決
- 🚫 禁止把「過期的健康數字」當現況（Pattern DDDD）
- 🚫 禁止在同一日期的交接檔覆寫另一輪的內容 → 兩輪合併落地

## Next Action

1. **Pigo 裁決 `00-Inbox/index.md` 三份重複** → 下輪執行 copy1 + copy2 獨有區塊合併（縮 ~80%）
2. **Pigo 指定 LLM-Wiki-Index 唯一權威** → 下輪其餘轉 redirect stub（status/ 份 12.4MB 是主要包袱）
3. **Pigo 裁決 B-ambig canonical 側** → 可批次處理
4. **Pigo 確認 Agent repo 直推 main 的政策**（本輪改用 wip 分支 + PR）
5. **提高 triage 頻率**（30 檔待歸檔，`sorter.md` 已點名 2 篇無去向）
6. 12-26 的 MIGRATION 兩根（`X-Notes` 111 篇、`01.1-TEST STUDY` 26 篇）仍待逐篇分類
7. **兩輪共 6 個新 Pattern（AAAA / BBBB / CCCC / DDDD / EEEE / FFFF）寫入 neat-freak SKILL.md**

---

## 附記 — Round 2 的 3 個新 Pattern（尚未入 SKILL.md，待寫入）

### Pattern DDDD：掃描基準與工作樹會脫節 —— census 必須在「修正後的基準」上重跑

Round 1 Phase 1 報「`00-Inbox/` md = **8**（健康，遠低於 30 筆警戒線）」，但工作樹實測 **45 檔**。根因不是數錯，是**基準過期**：
- 該輪以 `origin/main` tip `05dce81a0` 為基準 → 該 commit 的 `00-Inbox` 確實只有 **8** 檔
- 但 PR #100（`fda4efec9`）在**同一輪稍後**把 37 檔 pending intake 產物推進 Inbox → `00-Inbox` 暴增到 45
- census 與修補**各自鎖不同 commit**，報告卻寫在一起 → 讀者以為 Inbox 是 8

**通則**：**同一輪內，census 的基準必須等於修補的基準。** 若中途有其他 PR 併入，census 要么在收尾時於**最新基準**重跑一次，要么在報告裡明寫「此數字為 X commit 的快照，基準於 Y 改變」。

> 這是 Pattern AAAA（數字異常先找成因 commit）的姊妹題：AAAA 處理「數字異常」，DDDD 處理「數字沒異常但過期」——**過期的健康數字比明顯的壞數字更危險**，因為它會讓人停止警覺。

### Pattern EEEE：`git ls-tree` 的路徑引號化會靜默吃掉中文字元檔名

Round 2 比對 Inbox 數量時，`git ls-tree -r --name-only HEAD -- 00-Inbox | grep -c '\.md$'` 回傳 **27**，而 `git ls-files` 回傳 **47**。差異來自 `core.quotepath` 預設為 `true`：中文檔名被轉成 `"...\350\247\206\351\242\225..."` 的八進位跳脫形式。

**通則**：**任何以 `grep '\.md$'` 為基礎的檔案計數，必須用 `-c core.quotepath=false` 或 `-z`**；否則中文 vault 的計數會**系統性地偏低**，而且偏低多少取決於檔名內容 —— 看起來像正常值，不會觸發警覺。

> 與 Pattern BBBB（索引 key 與查詢 key 必須同一正規化層級）同族：BBBB 是「正規化層級不一致」，EEEE 是「**轉碼層級不一致**」。兩者都讓掃描器系統性報錯。

### Pattern FFFF：跨主機撞名的正解是「改名不覆寫」，但改名對象必須連正文引用一起改

Round 2 `skill-index-2026-12-27b-session.md` 在兩台主機同名不同內容。若照 12-25 先例把本機那份改名為 `12-27d`，**只改檔名不改正文**會留下一個指向不存在檔案的連結 —— SKILL.md 附錄正文裡就寫著 `references/skill-index-2026-12-27b-session.md`。

**通則**：**改名一個被引用的檔案時，必須同時改：①檔名 ②所有指向它的引用文字 ③索引裡的條目。** 驗收要跑「所有 `references/*` 連結零失效」，不能只看 `ls`。

> 12-25 先例只記了「改名不覆寫」；本輪補上後半段 —— **改名有連帶責任**。
