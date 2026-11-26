# neat-freak Session Reference — 2026-11-18 16:00–16:45 UTC

> OpenClaw cron `31f0439f-532f-4e3e-8e14-38d4a82aadd1`（neat-freak daily sync）**當日第二輪**。
> 同日 05:38–06:20 UTC 那輪的產物見 `skill-index-2026-11-18-session.md`（Pattern HHHH / JJJJ）。
> 本輪定位並修復 **Pattern KKKK**：全樹 mojibake（UTF-8 被單位元組 codec 誤讀）真實腐敗。

## Phase 1 — Vault Git

- `~/Documents/Pigo_Obsidian`：`origin/main...HEAD = 0/0`；working tree **全乾淨**（`git status --short` = 0 行，量測前後皆同）。
- `git config --get core.whitespace` → **`cr-at-eol`** → **Pattern HHHH 的修正持續有效**。
- `git fsck --full` → **5 dangling commit + 7 dangling tree**（12 objects），與 05:38 那輪**完全相同**：
  `c75aa024e` / `c2c2623da` / `a0b7fd8b` / `47de2ee2b` / `31f037843`
  → 期間無新 dangling 產生，無資料遺失，**全部未刪**（零刪除原則）。
- `.git/neat-freak-dangling-backup-2026-11-11.bundle`（960,750,291 bytes ≈ 917M）+ **21 個**
  `refs/neat-freak/dangling-backup/2026-11-11/*` → **未刪**（待裁決）。
- **Vault Git Sync job（`421c65050d13`）→ `last_status: ok`** ← **Pattern HHHH 的實機驗證通過**。
  05:38 那輪設定的 repo 層級 `core.whitespace=cr-at-eol` 讓 `git diff --cached --check` exit 0，
  job 在 15:30 UTC 的排程中成功完成 commit/push。
- Vault 索引補建：`.vault-index/index_vault.py --mode incremental` → scanned **17,865** / changed 119 / created 1 / deleted 1，
  `notes.db` 更新於 `2026-11-18T16:05:12Z`。
- wikilink 健康：18,050 檔 / **98,199** wikilink（較 05:38 的 98,198 **+1**）/ **20,346 個斷鏈目標**
  （32,165 處引用）→ 與 11-17 / 05:38 baseline **持平**；屬 legacy/MOC 債，非本輪引入 → 未批次改寫。
- `vault-supersede-audit.py` → scanned 18,057；auto-superseded **0**；**396** 筆需人工判讀（與前兩輪同）。
- Vault 仍有 active writer（`omp` worker / bash / ssh 共 13 個 PID cwd 位於 Vault）→ 本 run **不 stage / 不 commit / 不 push**。
- 磁碟：217G total / 179G used / **28G avail（87%）**。

## Phase 2 — Memory 三軌

- `~/.hermes/memory/{P0-core,P1-90days,P2-30days}.md` ↔ `~/Documents/Agent/memory/` 對應檔 `cmp` 皆 **exit 0**（byte identical）。
- `memory/index.md` 19 條條目 → 對應檔案 **missing = 0**。
- 相對時間 grep 命中皆為歷史紀錄 / handoff 敘述，非新增腐敗。
- **Pattern II 長期解已解除**：`ftfy 6.3.1` 安裝到 `/usr/bin/python3`（3.14）
  （`python3 -m pip install --break-system-packages ftfy`；PEP 668 externally-managed 環境需此旗標）。
  此前 `/usr/bin/python3`、Hermes venv（3.14）、預設 `python3` 全部缺 → 掃描降級為 raw-byte 啟發式 grep。

## Phase 3 — Skill 一致性 / 碰撞治理 / Pattern KKKK 修復

### 一致性（全部綠）

- `sync-check.py`：canonical ↔ Agent **RESULT: CLEAN**；canonical ↔ OpenClaw **RESULT: CLEAN**。
- `skill-index-check.py` → `OVERALL: ✓ ALL CLEAN`：Actual rows **760** / Header **760** / 8 sections 全對 /
  dangling 0 / purpose 腐蝕 0 / API key 32+193+535 / Skill_Category 582。
  **獨立重算**（不靠 script 自己的 regex）→ 760 / 760，兩者一致（Pattern W 原則）。
- 五份 `SKILL.md` md5 全等 `ab2415ead14bbf5f6c4b6886447ef1ad`
  （canonical / Agent `skills/` / Agent repo-root / OpenClaw `skills/` / OpenClaw repo-root）。
- `verify-skill-frontmatter.sh neat-freak` → `[OK] frontmatter verified: name=neat-freak`。
- cron 宣告的 **13 個 skill 全數可解析**（Hermes venv `skill_view()` → `UNRESOLVABLE = []`）。
  （量測陷阱：`skill_view()` 回傳的 JSON 內含 `description` 欄位，若用 `'ambiguous' in str(result)`
  判斷會把正常結果誤判為 BAD —— 必須只看前 400 字元或 `result['success']`。）

### 碰撞守門

- `skill-collision-check.py` → 649 unique / 27 same-name groups / 1 identical / **26 ambiguous**（與前輪同）。
- 本輪重跑 **byte-exact superset 測試**（含「只差 `SKILL.md.bak` 且 .bak 與同樹 SKILL.md 同 hash」的零資訊陳屍豁免）
  → **可安全壓縮 = 0 組**。26 組皆雙向分歧（各有 unique 檔案）→ **停止自動搬移，等 Pigo 指定權威版**。
- curator ledger（529 筆）：最新 `2026-11-18T02:43Z` curator patch `vault/vault-git-sync`（正常路徑，非 category-qualified）；
  本輪量測**無新的 category-qualified curator 寫入**（`vault/x-note` 地雷未再增生）。

### Pattern KKKK（新增）：全樹 mojibake 真實腐敗

- **掃描**：ftfy `badness` 全樹量測 → **112 檔 badness > 0（合計 9,131 點）**。
- **分類**：repair 13 / no-restore 57 / no-improve 33 / skip-intentional 2 / skip-substr 12。
- **修復 13 檔**（合計約 7,900 點 badness 消除，CJK 字數大幅恢復）：

| 檔案 | badness | CJK 恢復 |
|---|---|---|
| `vendor/openclaw-imports/qiaomu-anything-to-notebooklm/README.md` | 2684 → 1399 | 0 → 1,727 |
| `vendor/openclaw-imports/oh-story-claudecode/README.md` | 1386 → 355 | 0 → 1,090 |
| `vendor/openclaw-imports/darwin-skill/README.md` | 971 → 0 | 0 → 806 |
| `vendor/open-imports/yao-open-skills/yao-tutorial-skill/README.md` | 882 → 50 | — |
| `vendor/openclaw-imports/qiaomu-anything-to-notebooklm/feishu-read-mcp/README.md` | 592 → 69 | — |
| `vendor/open-imports/yao-open-skills/yao-tutorial-skill/examples/README.md` | 387 → 0 | — |
| `vendor/openclaw-imports/ai-influence-digest/README.md` | 321 → 9 | — |
| `vendor/openclaw-imports/inbox-triage/SKILL.md` + OpenClaw `skills/inbox-triage/SKILL.md` | 228 → 13 | — |
| `~/.hermes/skills/productivity/inbox-check/SKILL.md` + `.archive/inbox-check/SKILL.md` | 190 → 13 | — |
| `skills/media-documents/baoyu/baoyu-url-to-markdown/.../baoyu-fetch/README.md` | 6 → 0 | — |
| `skills/browser-web-social/research-to-diagram/README.md` | 2 → 0 | — |

- **備份**：`~/.hermes/cache/scratch/mojibake-backup-20261118-1620/`（13 檔，312K）→ **零刪除**。
- **驗證**：frontmatter `name` / `description` 皆可解析；`verify-skill-frontmatter.sh` 對
  `neat-freak` / `inbox-check` 皆 `[OK]`；`skill_view('neat-freak')` → `success: true`；
  修復後 `inbox-triage` 兩處 md5 一致（`ea9c60a6d473339d7e0bd28643263b43`）。
- **新守門腳本**：`~/.hermes/skills/neat-freak/scripts/mojibake-repair.py`（fence-aware + encoding-only）。
- **三層陷阱**（詳見 SKILL.md Pattern KKKK）：
  1. ftfy 預設 config 會改寫**合法 CJK 全形標點** → 必須顯式關掉寬度/引號/連字/正規化。
  2. **刻意存在的 mojibake** 會被修掉而毀語意（Pattern II 教材的 code fence、
     inline code 示範、`test_x_pipeline.py` 的 validator fixture、`web_to_md.py` 的 `mojibake_markers` 列表）。
  3. ftfy `badness` 對 CJK 幾乎無效 → 門檻必須是「badness 下降 **且** CJK 字數恢復」雙條件。

## Phase 4 — Cron output retention

- `cron-output-cleanup.py` → 移除 **4 檔**、釋放 **3.8 KB**（3 個 job：`0c0aca87f467` ×1 / `33f50df6ac6b` ×2 / `421c65050d13` ×1）；
  複掃 `--dry-run` → **0 檔剩餘**。
- 每日 tarball `~/Documents/hermes-backups/hermes-backup-20261118_000028.tar.gz`（2026-11-18 00:00）已涵蓋 cron/。

## Phase 5 — Hermes backup

- `~/.hermes/scripts/hermes-backup.sh` → 建立 `~/.hermes/workspace-backups/20261118_162251`（**2.0G**），
  prune 最舊 `20261024_041245`，維持 **14 份**；`~/.hermes/workspace-backups` 合計 **28G**。

## Cron job 現況（22 jobs）

- **20 `ok` / 2 `error`**（05:38 那輪為 19 ok / 2 error / 1 delivery_queued → `0c0aca87f467` 現為 `error` + `paused`）。
- `421c65050d13`「Vault Git Sync」→ **ok**（Pattern HHHH 修正驗證通過）。
- `6ca3edf45d2b`「每日 Gmail Ingest」→ **error**（沿用）：筆記已寫入並於 `00968cb33` push；
  **郵件未刪**（24 封新 + 21 封前輪遺留，ID 3503–3523）→ 不可逆外部動作，等 2026-11-19 02:00 UTC 由 job 自己處理。
- `0c0aca87f467`「每日精選晚報」→ **error + `state: paused`**：
  `Restart-safe cron worker exited with status 1 after adopting this execution, without writing a durable terminal state; whether side effects ran is unknown.`
  → **需人工檢查**（是否已 paused 是刻意停用，還是 worker 崩潰後自動暫停）。

## 三 repo 狀態（本 run 未 commit、未 push）

- **Vault**：`origin/main...HEAD = 0/0`、working tree 乾淨。
- **Agent repo**：`origin/main...HEAD = 0/0`；working tree **22 筆未提交**。
- **OpenClaw workspace**：`origin/master...HEAD = 0/0`；working tree **18 筆未提交**（8 modified + 10 untracked）。

## 本 run 產出（未 commit / 未 push）

1. canonical `~/.hermes/skills/neat-freak/SKILL.md` += Pattern KKKK（+71 行）。
2. canonical 新增 `scripts/mojibake-repair.py`（守門腳本）。
3. canonical 新增 `references/skill-index-2026-11-18b-session.md`（本檔）。
4. **13 檔 mojibake 修復**（Agent repo 8 檔 + OpenClaw workspace 1 檔 + Hermes canonical 2 檔 + Agent vendor 2 檔）。
5. `ftfy 6.3.1` 安裝於 `/usr/bin/python3`。

## 未處理 / 待裁決

1. **26 組 divergent 同名 skill**：superset 測試 0 組可自動壓縮 → 需 Pigo 指定權威版。
2. **Pattern VVV 根因**：curator 的 category 寫入路徑未加 guard → 同名地雷仍會再生。
3. Vault **917M dangling bundle** + 21 refs + 5 dangling commits：已驗無資料遺失，保留待裁決。
4. **`0c0aca87f467` 晚報 job 現在是 `paused` + `error`** → 需確認是否為刻意停用。
5. `openai:default` auth profile 冷卻 20 天 → 需 `/login openai` 才恢復。
6. 全庫 wikilink **20,346 斷鏈**、**396 筆 superseded 候選**：長期 legacy 債，需架構裁決。
7. **57 檔 no-restore / 33 檔 no-improve**：多為 arXiv 純文字提取物與「刻意存在 mojibake」的教學檔，本輪未動。
8. `ppt-master-v2/scripts/image_backends/backend_gemini.py` 的 box-drawing 字元有 U+FFFD（badness 18）→
   **ftfy 修不了**（不是編碼 mojibake，是抽取階段的替換字元）→ 需重新產生該檔或人工修。
