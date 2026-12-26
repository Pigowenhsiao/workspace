# Neat-Freak Run 78 Session Reference — 2026-12-26 16:00 UTC（/home/pigo 側）

<!-- project: github.com/Pigowenhsiao/workspace -->

例行 run（cron `31f0439f-532f-4e3e-8e14-38d4a82aadd1`，neat-freak daily sync）。
**本輪特色：run-75 的「漏網之魚」根因首次定位——conflict marker 寬度 8 vs 7 字元**
＋ **merge `92d5b6cfa` 把 run-75 的 70 筆 re-point 整批回退**
＋ **Vault 本輪實際修改 = 9 檔（PR #98）**。

## Phase 0 — Canonical self-check

| 檢查 | 結果 |
|---|---|
| `sync-check.py` | 初始 **DRIFT DETECTED**（2 副本 SKILL.md 落後）→ 修復後 **All files byte-identical ✓** |
| `skill-index-check.py` | rows **843**／header **843**／sectionOff **0**／api 33/198/612 全對／Category 自洽 582=582；[3] = **2 dangling 已知**（`goal-style-workflow`、`hermes-agent-self-evolution-executor` → 上游為 `_revived` 版，MMMM 主機事實，維持留 row） |
| `rrr-purpose-check.py` | checked=**841** / mismatches=**0** |
| `skill-collision-check.py` | unique 658 / same-name 4 / identical 4 / **AMBIGUOUS 0** |
| mojibake gate | canonical 207/0、Agent repo 203/0、OpenClaw ws skills 207/0、OpenClaw ws memory 1,062/0、Agent repo docs 180/0 |
| `classify-skill-diff.py` | true_diverge **3**、ws_superset 4、canon_superset 1 |
| `cron-output-cleanup.py` | **4 檔 / 111.9 KB** |

## Phase 1 — SKILL.md 3-way union（實際有合併）

- 上游 `origin/main` = `1f8306bdb5`（run 77：12-26b session ref + appendix），本機 **0/0**（無 divergence）
- body：上游與本機**僅 line 441 `打字員隻會` 單字元腐蝕**不同 → 修正後逐 byte 一致（988 行區段）
- 上游獨有附錄 **1 段**（`## 附：2026-12-26 18:00 CST run 新增參考`）→ **已吸收**
- 本機獨有附錄 **7 段**（12-21c／12-22c／12-23c／12-23d／12-25c／12-25d／12-26c）→ 逐 byte 保留
- 合併後 **1,677 行**，**5 副本 md5 全等 `5787aac4`**
- refs：本機 canonical 204 → Agent repo 缺 **7**（12-21c／12-22c／12-23c／12-23d／12-25c／12-25d／12-26c）→ **已 restore**

> **新觀察（Pattern 續 AAAAAAA 的延伸）**：本輪 union 過程中發現 **附錄區塊的「尾端分隔 newline」是結構性而非內容性差異**——同一段附錄在 canonical 是 `\n\n` 結尾、repo 是 `\n` 結尾。若直接做 byte 比較會誤判為「內容不一致」而中止合併。**修法：比較時用 `.rstrip('\n')`，合併時統一 normalize。**

## Phase 2 — 🔴 **新根因：conflict marker 寬度 8 vs 7 字元**

run 75（`04ebbff41`）修復 53 檔 conflicted x-note，但**漏了 54th**。本輪定位根因：

- 本 repo 的 conflict marker 是 **8 字元**：`<<<<<<<< HEAD:<path>` / `========` / `>>>>>>>> origin/main:<path>`
- run 75 使用的比對式是 **7 字元**（`^<<<<<<< `）
- **實測：damage commit `6dc5e4c1d` 的 54 檔 conflicted 檔案，用 7 字元 regex 命中 = 0 檔；用 8 字元 regex 命中 42 檔**（其餘 12 檔為 quote/多行變體）

→ **規則（升級為強制）：處理 merge damage 時，marker regex 必須用「8 字元 + 可變長度」的寬容式**（如 `^<{7,}` / `^>{7,}`），並以「實際檔案內容」而非「假設寬度」決定；首次執行時必須先統計 marker 實際長度分佈。

### 2.1 被漏掉的檔案

`08-Learning/08_Creative-Applications/2026-12-24_x-note_MinLiBuilds_667603_https--githubcom-limin112-Op.md`
（141 行 conflicted block，HEAD 側 69 行 **CRLF**、origin 側 69 行 **LF**，兩側僅差 `location:` 與 backlink label）

### 2.2 run-75 解決慣例（對 41 檔逐一實測確認）

| 面向 | 慣例 | 驗證 |
|---|---|---|
| 內容 | 取 **HEAD 側**（分類正確） | — |
| `location:` | = 檔案的**實體目錄** | **41/41** |
| backlink label | 正規化為 `[[00-Inbox/index\|index]]` | **13/13** |
| index wikilink | dead → re-point 到**存活的實體路徑** | — |

## Phase 3 — 🔴 **merge `92d5b6cfa` 把 run-75 的 70 筆 re-point 整批回退**

- `92d5b6cfa`（"merge origin/main keeping updated wikilinks and source_host"）把 `00-Inbox/index.md` 的
  `## Filed on 2026-12-26 — 2026-12-24 to 26 batch` 區塊**複製成兩份**（各 85 entries、A-only 54 / B-only 54 / common 31），
  並讓 **70 個 dead wikilink target** 重新指向搬遷前的舊路徑
- 實測 dead-target 集合差分（`04ebbff41` → `92d5b6cfa`）：**回退 70 筆、新增 0 筆**

### 3.1 本輪修復

- **conflict 檔案**（1 檔）：取 HEAD 側、location = 實體目錄、backlink 正規化 → **conflict marker 掃描 1 → 0 檔**
- **dead wikilink**：80 筆 link 重新指向存活路徑（57 個 target 唯一解析）→ 跨 8 個 index 檔
- **驗證**：以 pristine worktree 對照，dead target **23,320 → 23,273（修好 47、新增死鏈 0）**

### 3.2 🔴 **新教訓：整檔重寫會摧毀混合行尾（CRLF/LF）**

第一版 re-point 腳本用 `open(p,'w')` 整檔寫回，把 `00-Inbox/index.md` 的 **11,094 行 CRLF 全部轉成 LF**，
diff 膨脹到 **22,190 行**（實際只該改 60 行）。**修法：byte-level 取代 link target 本身**（`re.sub` 於 bytes pattern），
其餘位元組（含 `\r`）完全不動 → 重跑後 diff 縮到 **60 行**，CRLF 行數 before/after 皆為 11,094。

> **通則（升級為強制）：vault 內的批次修補一律用 byte-level 取代，禁止整檔重寫。**本 vault 的 index 檔是
> CRLF/LF 混合體，`00-Inbox/index.md` 前 11,094 行是 CRLF、後段是 LF——任何整檔 normalize 都會製造上萬行雜訊 diff。

### 3.3 11 個 target 未修（誠實保留）

`MinLiBuilds_2136364631895765254`、`cyrilxbt_2136375143807291560`、`dotey_2136386283211526253`、
`rauchg_2136240031555858900`、`sairahul1_2136486748926726297`、`swyx_2136238328001482929`、
`voxyz_ai_2136191028709236966`、`wallstengine_2136130086554484736`、`wallstengine_2136132685282304267`、
`wallstengine_2136137460971413892`、`wallstengine_2136155459761660224`
→ **上游任何路徑都找不到對應檔案**（從未入庫）→ **不猜、不刪 link**，留待人工裁決。

## Phase 4 — 記憶三軌

- `P0-core.md` md5 `ab3f10a6` **IDENTICAL**
- `P2-30days.md` md5 `1e301a99` **IDENTICAL**
- `P1-90days.md` = **MMMM 並陳沿續**（hermes `4448516e` vs repo `92436159`）→ **不動**
- `memory/` 雙向集合比對：hermes-only = 0

## Phase 5 — Vault（實際變更 = 9 檔）

- `origin/main` = **`2ff1e31a5`**（本機 `main` 已 FF 至此）
- 本機分支 `x-agent/local/2026-12-25-...` 落後 **24**、領先 **1**（`dff4a9ca8`）；工作樹 3 個 modified ＋ 1 個 untracked → **未觸碰**
- 修復以 **isolated worktree**（`/tmp/vault-repair`，基於 `origin/main`）進行 → **不干擾新聞 cron 正在跑的 live tree**
- 修復分支 `wip/neat-freak-2026-12-26-vault-conflict-fix` → 已 push → **PR #98 已開**
- `git fsck --full` → 1 dangling blob + 1 dangling tree；stash 0

## Phase 6 — cron 狀態

| job | 狀態 |
|---|---|
| neat-freak daily sync | ok（本輪） |
| 每日新聞摘要 00:00 | ok（**連續 9 次 timeout 已解除**） |
| heartbeat-main | skipped（正常，`empty-heartbeat-file`） |
| Memory Dreaming Promotion | ok |
| Weekly Vault Defrag + Git Sync | ok |
| 研究心跳 — 每日美股+台股 Loop | ok |
| finance-cron post-market | ok |

**RSS 來源健康檢查（5 來源全 200）**：The Verge 58,811 B / 1.32 s；HN 16,508 B / 1.51 s；CNBC 20,689 B / 1.15 s；BBC 20,895 B / 1.72 s；thedrive **544,677 B** / 3.29 s。

## 本輪實際修改

| 位置 | 修改 |
|---|---|
| Canonical `~/.hermes/skills/neat-freak/SKILL.md` | 1,674 → **1,677 行**，吸收上游 1 段附錄 |
| `references/skill-index-2026-12-26d-session.md` | **新增**（本檔） |
| 其餘 4 副本（`Agent/skills`、`Agent/neat-freak`、ws `skills/neat-freak`、ws `neat-freak`） | resync，**5 副本 md5 全等 `5787aac4`** |
| Agent repo `skills/neat-freak/references/` | **restore 7 檔**（12-21c／12-22c／12-23c／12-23d／12-25c／12-25d／12-26c） |
| OpenClaw ws `skills/neat-freak/references/` | 0（原本已齊） |
| Vault（`~/Documents/Pigo_Obsidian`） | **9 檔**（1 conflicted 檔解衝突＋8 index 檔 80 筆 re-point）→ branch + **PR #98** |
