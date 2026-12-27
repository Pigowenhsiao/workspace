# Neat-Freak Run 79 Session Reference — 2026-12-27 16:00 UTC（/home/pigo 側）

<!-- project: github.com/Pigowenhsiao/workspace -->

例行 run（cron `31f0439f-532f-4e3e-8e14-38d4a82aadd1`，neat-freak daily sync）。
**本輪特色：PR #98 因 base 落後 26 commits 而 CONFLICTING → 修復在最新 origin/main 上重做**
＋ **Vault conflict marker 掃描 1 → 0 檔**
＋ **CI gate 新發現：changed file 必須有 `title:` frontmatter（PR #98 也死在同一關）**
＋ **5 副本 SKILL.md 首度出現「canonical 落後、Agent repo 較新」的反向 drift**。

## Phase 0 — Canonical self-check

| 檢查 | 結果 |
|---|---|
| `sync-check.py` | 初始 **DRIFT DETECTED**（canonical + OpenClaw ws 兩副本落後、Agent repo 兩副本較新）→ 修復後 **CLEAN** ✓（5 副本 md5 全等 `4e0c9bec`，207 refs 三樹全 byte-identical） |
| `skill-index-check.py` | rows **843**＝header 843、sectionOff **0**、api 33/198/612 全對、Category 582=582；[3] = **2 dangling 已知**（`_revived` 版，MMMM 主機事實，刻意留 row） |
| `rrr-purpose-check.py` | checked=**841** / mismatches=**0** |
| `skill-collision-check.py` | unique 658 / same-name 4 / identical 4 / **AMBIGUOUS 0** |
| `classify-skill-diff.py` | true_diverge **2**（kaw／x-note）、ws_superset 5、canon_superset 1 |
| mojibake gate | canonical 209/0、Agent repo 212/0、OpenClaw ws skills 209/0、OpenClaw ws memory 1,064/0 |
| frontmatter 可解析性 | canonical **662/0**、Agent repo **2,006/0**、OpenClaw ws **114/0** invalid |
| `cron-output-cleanup.py` | **22 檔 / 821.1 KB** |

## Phase 1 — SKILL.md 3-way union（反向 drift：canonical 落後）

- 🔴 **新觀察：drift 不一定是「canonical 最新」**——本輪 canonical（1,681 行 md5 `1bdec536`）**落後**於 Agent repo
  （1,685 行 md5 `4e0c9bec`，含上游 12-27 附錄＋本機 12-26d 附錄）；OpenClaw ws 兩副本與 canonical 同側落後。
  → **規則：先量測 5 副本 md5 與行數，再決定「來源」是哪一份**，不可預設 canonical 為權威。
- body：上游 `origin/main`（1,653 行 md5 `c539adeb`）與本機**僅 line 441 `打字員隻會` 單字元腐蝕**不同 → 修正後逐 byte 一致
- 上游獨有附錄 **1 段**（`## 附：2026-12-27 06:00 CST run 新增參考`）→ **已吸收**
- 本機獨有附錄 **8 段**（12-21c／12-22c／12-23c／12-23d／12-25c／12-25d／12-26c／12-26d）→ 逐 byte 保留
- 驗證（`/tmp/nf_verify79.py`）：canonical 129 blocks、upstream 122、Agent repo 130 → **canonical blocks 全部逐 byte 存在於 Agent repo**、
  **upstream blocks 全部逐 byte 存在於 Agent repo**、Agent repo 無獨有 block、零真 conflict marker → **Agent repo 那份就是合法的 3-way union**
- 合併後 **1,685 行**，**5 副本 md5 全等 `4e0c9bec`**
- refs：上游 199 / canonical 206 / Agent repo 207 → 上游獨有 1（`skill-index-2026-12-27-session.md`，run 78 已 push）→ **已 restore 到 canonical 與 OpenClaw ws**，三樹各 **207** 檔全 byte-identical

## Phase 2 — 🔴 Vault：PR #98 CONFLICTING，修復在最新 origin/main 重做

- **PR #98（run 78）狀態：`mergeable=CONFLICTING` / `mergeStateStatus=DIRTY`** → base 落後 **26 commits**（`2ff1e31a5` → `e6dde6793`）
- `origin/main` 最新 = **`e6dde6793`**（含 `d29051a0c` merge 22 commits、`b26335c4c` 2 筆 stale link re-point、
  `97fa61d3e` Vault-Tag-Index dead links、`e6dde6793` 04_AI-Engineering-Tools 結構債清理）
- 工作樹 `pigo/publish-local-2026-12-27`（`a08685923`）領先 5 落後 1、3 modified ＋ 3 untracked → **未觸碰**
- 修復在 **isolated worktree**（`/tmp/nf79-vault`，從 `origin/main` 建立）進行 → **不干擾新聞 cron 正在跑的 live tree**

### 2a. 🔴 conflict marker 掃描：1 檔 → 0 檔

- 淺根因：`a4f9a96d0`（Scribe Phase A，normalize 13,408 x-note sections）把 **conflict marker 原樣寫進檔案**：
  外層重複 frontmatter（6 行）＋ `<<<<<<<< HEAD:<舊路徑>`（**8 字元**）＋ HEAD 側 69 行（唯一有 body 的一側）
  ＋ `========` ＋ 另一側 12 行（**只有 frontmatter、沒有 body**）
- `git log -S` 實測：該 marker **只存在於 `a4f9a96d0` 之後的 origin/main**，run-78 的 PR #98 已修但因 base 落後而失效
- 修復（byte-level）：取 HEAD 側 → 丟棄重複外層 frontmatter → `location:` 改成檔案**真實路徑**（path-form）
  → backlink 正規化 `[[00-Inbox/index|index]]`（同批次 19 個 sibling 中 17 個如此）→ **補 `title:`**（CI gate 要求）
- **驗證：結果與污染前版本 `af2c73b66` 逐 byte 相同**（3,458 B / 69 行）→ 零資訊損失
- 全 vault 寬容式掃描（`^<{7,} `）→ **1 → 0 檔**

### 2b. dead wikilink re-point：143 筆

- 範圍：run-78 修過的 9 個 index 檔（其餘 vault 檔案不動）
- 規則：只碰**當下確實死掉**的 link；target 只在**唯一存活**的 .md 檔時才 re-point；
  archive／retired 目錄永不作為 re-point 目標（Pattern SSSS segment-aware）
- 🟡 **新陷阱：`.md` 後綴風格必須沿用原 link**——第一版腳本把 `X.md` 的 target 一律補成 `X.md.md`
  （19 處 `[[…md.md]]` 產生）→ 修正為「原 link 帶 `.md` 才帶、否則不帶」→ **`.md.md` = 0**
- 結果：**143 筆** re-point（8 檔）、**新增死鏈 0**、**零刪除**、CRLF 全保留（`00-Inbox/index.md` 22,212 CRLF 前後相同）
- diff：**9 檔、+145 / −164**

### 2c. 🔴 CI gate 新發現：`title:` 是 changed file 的硬性要求

- `frontmatter-check` workflow 對 **每個 changed .md 檔**要求 frontmatter 內有 `title:` 與 `tags:`（行號式 regex）
- 只查 changed 檔 → vault 內 **1,570 / 2,076** 個 x-note 檔本來就沒 `title:`，但只要不動就不會被查
- **PR #98 也是死在這一關**（frontmatter-check fail + pr-title-check fail）
- 修 `title:` 之後 **5/5 checks 全 pass**（assign-reviewer／epoch-check／frontmatter-check／pr-title-check／vault-size-check）
- `pr-title-check` 另要求 **subject 大寫開頭**（`^[A-Z].+$`）→ PR 標題由 `fix(vault): resolve…` 改為 `fix(vault): Resolve…`

### 2d. 交付

- 分支 `wip/neat-freak-2026-12-27-vault-conflict-fix` → 已 push → **PR #102 已開**（`mergeable=MERGEABLE` / `mergeStateStatus=CLEAN` / 5-5 checks pass）
- **PR #98 已關閉**（留言說明被 #102 取代）——避免兩份同義修復並存

## Phase 3 — 記憶三軌

- `P0-core.md` md5 `ab3f10a6` **IDENTICAL**（hermes 與 Agent repo 雙邊相同）
- `P2-30days.md` md5 `1e301a99` **IDENTICAL**
- `P1-90days.md` = **MMMM 並陳沿續**（hermes `4448516e` vs repo `92436159`）→ 不動

## Phase 4 — Vault 開盤 / cron 狀態 / RSS

- `origin/main` = **`e6dde6793`**；本機分支 `pigo/publish-local-2026-12-27` 領先 5 落後 1 → 工作樹 3 modified ＋ 3 untracked → **未觸碰**
- fsck：1 dangling blob ＋ 多棵 dangling tree ＋ 1 dangling commit（量級與 12-22／12-23 基線相當，**未刪**）；stash 0
- cron 7 job：**`每日新聞摘要 00:00` 又 timeout 一次**（`lastDurationMs=904,478` > `timeoutSeconds=900`，`consecutiveErrors=1`，
  `last phase: model-call-started`）；其餘 job ok（heartbeat-main = skipped 正常）
- **RSS 5 來源全 200**：Verge 32,297 B／0.27 s；HN 16,551 B／4.63 s；CNBC 20,812 B／1.58 s；BBC 19,615 B／2.41 s；thedrive **544,677 B**／1.77 s
- backup：03:00 已跑（`hermes-backup-20261227_000030.tar.gz`，1.05 GB）；備份目錄共 2.3 GB

## Phase 5 — 上游共用 module 複檢（強制項）

- `x-note/bin/curator.py` 432 行、`fetch_timeline.py` 270、`validate_note.py` 382、`write_to_inbox.py` 339、
  `x-agent/scripts/bb_fetch_tweets.py` 435、`fix_broken_wikilinks.py` 103 —— **上游與本機逐 byte 相同**
- AST symbol 集合比對：`curator.py` **仍缺 7 個公開 API**（`CLASSIFICATION_MAP`／`classify_with_llm`／`score_post_with_llm`／
  `validate_note_with_llm`／`_fallback_rule_score`／`_fallback_rule_classify`／`_fallback_validate_note`），
  `bb_fetch_tweets.py` 缺 `fetch_tweets` → **第 7 次拒絕吸收**，本機零變更
- 🟡 **新觀察：上游共用 module 已與本機「同進度」**（逐 byte 相同）→ 這代表**上游已吸收本機版本**，
  早期「上游是另一條血脈、API 蒸發」的判斷在**檔案層面已不再成立**；但 symbol 仍缺 → **缺陷是被複製而非被修復**
  → **規則：byte-identical 不代表健康，仍須 symbol 集合比對**（同 Pattern BBBBBB）

## Source Chain

- 指令/腳本：
  - `python3 ~/.hermes/skills/neat-freak/scripts/sync-check.py`（初始 DRIFT → 最終 **CLEAN**）
  - `python3 ~/.hermes/skills/neat-freak/scripts/skill-index-check.py`（843=843，[3] 2 dangling 已知）
  - `python3 ~/.hermes/skills/neat-freak/scripts/rrr-purpose-check.py`（841/0）
  - `python3 ~/.hermes/skills/neat-freak/scripts/skill-collision-check.py`（658/4/4/AMBIGUOUS 0）
  - `python3 ~/.hermes/skills/neat-freak/scripts/classify-skill-diff.py`（true_diverge 2 / ws_superset 5 / canon_superset 1）
  - `python3 ~/.hermes/skills/neat-freak/scripts/cron-output-cleanup.py`（22 檔 / 821.1 KB）
  - `/tmp/nf_union79.py`（3-way union dry-run）／`/tmp/nf_verify79.py`（Agent repo 版合法性驗證）
  - `/tmp/nf79_vaultfix.py`（byte-level dead-link re-point）／`/tmp/nf79_conflict_fix.py`（conflict 檔解衝突）
  - `/tmp/nf79_deadlink_scan.py`（全 vault 死鏈量測）
  - `git worktree add --detach /tmp/nf79-vault origin/main` → `gh pr create` → **PR #102**
- 輸出摘要（關鍵 log）：
  - `sync-check.py` → `RESULT: CLEAN`（5 副本 md5 `4e0c9bec`，207 refs 三樹全等）
  - conflict marker 掃描 → `1 → 0 檔`
  - dead-link re-point → `143 links re-pointed / 8 files`、`.md.md` 0、新增死鏈 0
  - conflict 檔修復結果 → `result vs pre-corruption af2c73b66: identical = True`
  - `gh pr checks 102` → 5/5 pass

## Decision Needed

1. **Vault PR #102 是否合併** —— 已開但**未合併**（cron 禁令：不直接 merge `main`）。
   https://github.com/Pigowenhsiao/Pigo_Obsidian/pull/102（9 檔、+145/−164）
2. **`每日新聞摘要 00:00` 又 timeout 一次** —— 需裁決：縮小工作量（篇數／來源檔大小）或提高 `timeoutSeconds`
   （run 72 已驗證 `agentTurn` payload 的 900s clamp **不適用**，調高有效）
3. **上游 `curator.py` / `bb_fetch_tweets.py` 的 symbol 蒸發（第 7 輪）** —— 上游檔案已與本機逐 byte 相同卻仍缺 7+1 個公開 API
   → 建議**一次性開 issue 給上游**修，而不是每輪本機補丁
4. **11 個 dead-link target**（run-78 遺留，從未入庫）—— 補抓原始推文入庫，還是移除 link？
5. **Agent repo 與 OpenClaw workspace 的 commit 是否 push** —— 見 Recommended Default。

## Recommended Default

- **Vault**：保持 PR #102 開著不動，由你檢查後在 GitHub 上合併（不要由 cron 直接 merge 到 `main`）。
- **Agent repo / OpenClaw workspace**：commit 已建立，**不 push**（依 cron 禁令「需檢查後再推送」）。兩者皆為純文件同步，檢查後可直接 push。
- **新聞 cron**：預設**維持現狀**（下輪若再 timeout 再提方案），避免在無人核准下改動別的 job 的 payload。
- **11 個 dead-link**：預設**保留 link、不刪**。
- **上游 symbol 蒸發**：預設**維持本機零變更**（本機版本才是可用的）。

## Risks / Do Not Do

- 🚫 **勿刪除 vault 資料** —— 本輪 Vault 變更僅限解衝突＋re-point，**未刪任何 note**。
- 🚫 **勿直接 merge / push Vault `main`** —— 走 PR #102，由你檢查後合併。
- 🚫 **勿用整檔重寫修 vault** —— vault index 檔為 **CRLF/LF 混合體**（`00-Inbox/index.md` 22,212 行 CRLF）。
  一律用 **byte-level** 取代 link target 本身。
- 🚫 **勿用 7 字元 conflict marker regex** —— 本 repo 用 8 字元（`<<<<<<<<`／`>>>>>>>>`）；必須 `^<{7,}` / `^>{7,}`。
- 🚫 **勿無條件補 `.md` 後綴** —— 會產生 `[[…md.md]]`；**沿用原 link 的後綴風格**。
- 🚫 **勿把 vault 內未加 `title:` 的 x-note 檔順手補上** —— 1,570 檔缺 `title:` 屬既有狀態，
  只有 **changed 檔**會被 CI 檢查；大面積補 frontmatter 會製造超大 diff。
- 🚫 **勿吸收上游 `x-note/bin/curator.py` / `x-agent/scripts/bb_fetch_tweets.py`** —— 仍缺 8 個公開 API。
- 🚫 **勿用 `git add -A`** —— 本輪全程 path-limited。
- 🚫 **勿手動 merge 兩個 repo 的分支** —— Agent repo 與 OpenClaw ws 各有本地分支，落後 origin，push 前需人工檢查。

## Next Action

1. 檢查並合併 **Vault PR #102**（https://github.com/Pigowenhsiao/Pigo_Obsidian/pull/102）。
2. 裁決新聞 cron timeout（`每日新聞摘要 00:00`，`timeoutSeconds=900`，本輪再 timeout）。
3. 檢查後 push 兩個 repo 的 commit：
   - Agent repo（`~/Documents/Agent`）：本輪 SKILL.md 5 副本同步＋`12-27` ref restore＋本輪 session ref
   - OpenClaw workspace（`~/.openclaw/workspace`）：本輪 SKILL.md 5 副本同步＋`12-27` ref restore＋本輪 session ref
4. 裁決 11 個 dead-link target（補抓入庫 vs 移除 link）。
5. 下一輪 neat-freak（2026-12-28 00:00 UTC）確認 PR #102 已合併，且 Vault conflict marker 仍為 0。
