# 2026-12-18 16:00 UTC run 58（/home/pigo）— 上游吸收輪 + Vault x-note 雙份歸檔缺陷體檢

Job：`31f0439f-532f-4e3e-8e14-38d4a82aadd1`「neat-freak daily sync」`0 4 * * *` 之 16:00 UTC run。
延續 `skill-index-2026-12-17f-session.md`（第五十七 run，／home/pigo 側，三 PR 解衝突輪）。

## 結果摘要

| Phase | 狀態 | 備註 |
|---|---|---|
| 0 Canonical self-check | ✓ | sync-check CLEAN；index-check ALL CLEAN (7/7), 769；RRR 769/0；collision AMBIG 0 |
| 1 Vault 開盤 | ✓ | PR #23/#26/#28/#29 已合併；3 個 open PR（#24/#25/#27）merge-tree 預演**全零衝突** |
| 2 Vault 深度體檢 | 🔴 發現 | **00-Inbox 43 檔 x-note 與已歸檔副本重複**；全 vault 43 檔 = 19 對重複 + 24 檔未歸檔 |
| 3 Skill 副本收斂 | ✓ | 吸收上游 run 58/59/60 三份 session ref + 三段附錄；references 175 → 178 |
| 4 記憶三軌 | ✓ | P0/P2 IDENTICAL；P1 = Pattern MMMM 並陳沿續 |
| 5 Cron / Backup | ✓ | cron output −17 檔 / 584.6 KB；backup 7 份（上限 7），最新 12-18 00:00 |

## Phase 1 — Vault 開盤

- `gh pr list --state all` → **PR #23/#26/#28/#29 已 MERGED**（`mergedAt` 分別為 12-18 12:56:19Z / 12-17 21:08:09Z / 12-18 13:17:45Z / 12-18 13:51:13Z）
- **仍 open**：#24（+102/−0，12-17 新聞摘要）、#25（+355/−0，12-17 arXiv ×3）、#27（+410/−0，AI Builders Digest 20261217）
- **merge-tree 不落地預演**（`git merge-tree --write-tree --name-only origin/main origin/<branch>`）：三個 PR **全部 exit 0 = 零衝突**
- **關鍵驗證**：三個 PR 的 merged tree vs `origin/main` 皆為**純新增**（PR24 +102/−0、PR25 +355/−0、PR27 +410/−0），
  **merge-back damage 未再現**（run 57 的變體 A/B/C 皆未復發）
- 孤兒分支掃描：18 本機分支 × 22 remote ref → `unique_not_in_any_remote = 0`（全 0）
- 全 vault conflict-marker 三段式掃描（`^\s*<{7,}` / `^\s*>{7,}` / `^\s*={7,}\s*$` + start→sep→end 驗證）：**20,942 檔中 0 檔真衝突**

## Phase 2 — 🔴 新發現：00-Inbox x-note 與已歸檔副本雙份並存

### 症狀
`origin/main` 的 `00-Inbox/` 內有 **43 檔 `2026-12-16_x-note_*.md`**，
但 `edad41cb3`（上游 run 58 的「42 檔 x-note 批次歸檔」）**已把同批檔案 git mv 到 10 個目的地**。
結果：**同一批 43 檔在 main 裡同時存在「00-Inbox 未歸檔版」與「08-Learning 已歸檔版」兩份**。

### 證據鏈
```
f1d26cf0a (PR#21 rescue)     total=42  inbox=42   ← 42 檔全在 00-Inbox
edad41cb3 (run58 filing)      total=42  inbox=0    ← 全部 git mv 到目的地（乾淨）
2819d4b2e (#22 merge)         total=42  inbox=42   ← 被 merge 回捲
9f0bd7351 (PR#23 rebuild)     total=42  inbox=42   ← 仍回捲
743f27240 (PR#28 frontmatter) total=86  inbox=43   ← 回捲的 43 檔 + 已歸檔 43 檔同時存在
cf5d20de2 (HEAD)              total=86  inbox=43
```
`2ce6eae4e`「vault: local run outputs — inbox index entries, ingest log, wiki index, sorter post-it」
**以 44 個 `A`（新增）** 把 43 檔 x-note + index/status 灌回 00-Inbox → **不是 move，是 add**
→ 這是 merge-back damage 的**第四種變體（變體 D：檔案復活 / resurrection）**。

### 精確分類（source_url 為準，全 tree 比對）
- **19 對 = 真重複**：同一 `source_url` 在 `00-Inbox/` 與 `08-Learning/<dest>/` 各有一份
- **4 檔 = ID-drift twin**：basename 與已歸檔副本相同，但 **tweet ID 不同** → 是獨立來源
- **20 檔 = 真未歸檔**：`source_url` 在全 tree 唯一 → 確實需要 triage 落位

**索引現況**：`00-Inbox/index.md` 裡 **85 個 x-note row、66 個 basename 重複**
（42 列指向 `../08-Learning/...` + 43 列指向 `./`）→ **同一批檔案登記兩次**。

### 為什麼這不是 run 57 已修過的「重複 frontmatter」問題
run 57 修的是 `00-Inbox/index.md` 檔內的重複 frontmatter / 重複 section（同一檔內）。
本輪是**跨檔案的檔案復活**：同一批實體在 main 的兩個路徑下各有一份不同內容的檔案。

## Phase 2.5 — ⚠️ 收盤被上游搶跑：兩邊並發做同一件事

本輪在 isolated worktree（`/tmp/nf-20261218`）完成完整處置並開 PR #30
（43 個 rename R094–R100、零新增零刪除、24 檔 canonical frontmatter、
index 0 殘留 `./`、7 目的地 index + 2 MOC 併入既有 section、log/STATUS 更新）。

**但在 PR 開著等我回應時，上游 `ae7fa369e` 同時落地了同一份 triage**
（「docs(vault): inbox triage — file 21, archive 22 dupes, dedup 12-16 x-note indexes」，
由 `/home/x` 側的 neat-freak 00:00 run 執行）。

**逐項稽核上游結果 vs 本分支：**

| 面向 | 上游 `ae7fa369e` | 本分支 PR #30 | 勝出 |
|---|---|---|---|
| 完整性 | 43 檔全數存在於 origin/main，body 相似度 ≥0.85，0 截斷 | 同 | 平手 |
| Index 死鏈 | **0 死鏈**（3,739 條 md link） | 169（刻意保留 `cf5d20de2` 基線） | **上游** |
| 副本 provenance | `status: archived` + `archived-date` + `duplicate-of: <canonical>` | 只有 `status: archived` | **上游** |
| 副本命名 | `04-Archive/inbox-dedup-2026-12-19/` | `...-2026-12-18/` | 平手 |
| 分類差異（3 檔） | ID-drift twin → 歸檔 + duplicate-of | ID-drift twin → 各自歸檔到 live 目錄 | **上游**（保住原檔 + 明確出處，勝過製造第二份近似筆記） |
| 根因診斷 | 同一結論（resurrection 型 merge-back damage） | 同 | 平手 |

→ **上游結果完整、無損、索引衛生更好、provenance 更好** → **關閉 PR #30**（附稽核說明），
刪 remote branch 與兩個 worktree，**不 reconcile**（上游已達成同樣目標，合併只會製造衝突與第二份近似筆記）。

## Phase 3 — Skill 副本收斂

- **吸收上游 run 58/59/60**（`/home/x` 側）：新增 `12-18-session.md`、`12-18b-session.md`、`12-18c-session.md`
  → canonical references **175 → 178**
- SKILL.md 附錄吸收上游三段（`## 附：2026-12-18 00:00 / 06:00 / 18:00 CST run 新增參考`）
  → **1,496 → 1,508 行**（本機 12-17e / 12-17f 兩段保留，未被覆蓋）
- `12-16d`（本機 run 55）**保留**：上游 SKILL.md 已不再引用它（上游刪了該檔），
  但本機 `12-17e-session.md` 正文引用它 → 刪掉會造 dead link → **保留（MMMM 主機事實）**
- 開盤時 5 副本 md5 全等 `878d6d93`（1,496 行）；references 175 × 3 棵樹 + Agent root mirror 34 + openclaw root mirror 3

## Phase 4 — 記憶三軌 / Cron / Backup

- `P0-core.md` canonical ↔ Agent repo **IDENTICAL**（md5 `ab3f10a6`）
- `P2-30days.md` **IDENTICAL**（md5 `1e301a99`）
- `P1-90days.md` canonical 1,965 B vs repo 2,916 B → **Pattern MMMM 並陳沿續**（不覆寫）
- `memory/index.md` 連結檢查 → **0 失效**
- handoffs：Agent repo 65 檔 vs OpenClaw workspace 691 檔（repo ⊄ workspace 的 35 檔為歷史補回，維持不動）
- **cron output cleanup**：−17 檔 / 584.6 KB（root-level −4 檔 / 29.7 KB）
- **mojibake gate**（canonical 工具口徑 `mojibake-repair.py`）：**14,327 檔 → 0 hits, exit 0**
  （註：`ftfy.badness()` 直接掃 SKILL.md 會給 16 分假陽性 —— 該檔含教學用 mojibake 範例與
  `mapping values are not allowed here` 這類 YAML 片段；**canonical gate 才是唯一口徑**）
- **frontmatter gate**：hermes skills 915 檔 → live 區 **0 invalid**（15 檔在 `.archive/` 密封區，非 live）
  openclaw skills 114 檔 → 0 invalid
- **backup**：7 份（上限 7），最新 `hermes-backup-20261218_000032.tar.gz`（116 MB）
- 磁碟：74 GB 可用（65% 使用）

## 教訓（Pattern 候選）

1. **merge-back damage 第 4 變體：檔案復活（resurrection）** —— 前三變體是「舊版全文覆寫新檔」，
   本輪是**在檔案已被 `git mv` 搬走後，又用 `A`（add）把同一批檔案灌回舊路徑**。
   **偵測法**：追蹤同一批檔案的 `git ls-tree <commit>` 路徑分佈，若同一 basename 在兩個
   commit 同時存在於「舊路徑」與「新路徑」，就是復活。**只看檔名數量不夠**（本輪 42 → 86 才有感）。
2. **`git mv` 的效果必須用「路徑分佈」驗證，不是檔名數量** —— `edad41cb3` 的 `42 inbox=0` 是乾淨的；
   真正的破口在下游 `2ce6eae4e` 這個 44 檔 add。**每個中間 commit 都要過這關**。
3. **重複判定要看 `source_url`，不能看 basename** —— 19 對重複的 basename 相同但 body 不同
   （INBOX-RICHER 11 / FILED-RICHER 5），代表兩份來自**不同生成批次**；
   只看 basename 會誤判成 byte-identical 而誤刪。
4. **`ftfy.badness()` 不能單獨當 mojibake 守門** —— canonical `mojibake-repair.py` 有 fence 感知、
   inline-code 排除、`fix_encoding` 逐行比對（CJK 數量上升）三重條件；裸用 `badness()`
   對含教學範例的 SKILL.md 會給 16 分假陽性。

5. **🔴 新 Pattern BBBBBB：並發工作的同一 vault 修復會互相踩** —— 本輪與上游 `/home/x` 側的
   neat-freak 00:00 run **同時**對同一批 x-note 做 triage。兩邊各自開工、各自 commit，
   本輪甚至已完成全部驗證並開出 PR #30（43 rename、零刪除、CI 3/4 綠），
   上游卻在**同一時間**把同樣的處置推上 `origin/main` → PR 立刻變 CONFLICTING/DIRTY。
   **教訓**：
   ①**開 PR 前必須再 `git fetch` 並比對 `origin/main`**（本輪開 PR 前 fetch 是早 30 分鐘的事）；
   ②**衝突不一定是「要解的問題」，也可能是「對方已經做完了」** → 先稽核對方結果的
     完整性／無損性／索引衛生／provenance，再決定 reconcile 還是 close；
   ③本輪稽核發現對方結果在**索引死鏈（0 vs 169）**與**副本 provenance（duplicate-of）**兩項都更好
     → close 而非合併；
   ④**稽核對方的必要腳本**：`source_url` 全 tree 唯一性、body 相似度 ≥0.85、
     檔案數量守恆、index 死鏈數、\`duplicate-of\` 指向是否存在。
   ⑤兩機同時對同一 vault 動手時，**應該先在群組/Slack 層面協調**，不要各自靜默開工。

## 其他量測

- 三個 open PR 的 merged tree vs main 全為純新增，**無 merge-back damage**
- 全 vault conflict marker：20,942 檔中 0 檔真衝突
- 孤兒分支：18 分支 × 22 remote ref → 0
