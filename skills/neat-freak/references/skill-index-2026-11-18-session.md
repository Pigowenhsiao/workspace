# neat-freak Session Reference — 2026-11-18 05:38–06:20 UTC

> OpenClaw cron `31f0439f-532f-4e3e-8e14-38d4a82aadd1`（neat-freak daily sync）當日 run。
> 本 run 的 binding 異常（OpenClaw 2026.11.2 → 2026.11.4 後 `incompatible with recorded inference account`）
> 已由 05:28 的 `cron-failure-diagnosis_2026-11-18.md` 先行處置（6 個 job 改綁 `minimax/MiniMax-M3@minimax:default`），
> 本 run 本身順利開跑，等於 binding 修復的實機驗證。

## Phase 1 — Vault Git

- `~/Documents/Pigo_Obsidian`：`origin/main...HEAD = 0/0`；working tree 全乾淨（`git status --short` = 0 行）。
- 期間發生兩次外部推進（本 run 未 commit）：
  - `546b629bf`（另一 session 的 noon triage：News-Update frontmatter backfill + 每日要聞 index entry）
  - `00968cb33`（mail-triage job：10 篇筆記 + 4 indexes；rebase 後 116 files / +1,949 / −323，push 成功）
- `git fsck --full` → **5 dangling commit + 7 dangling tree**（12 objects）：
  `c75aa024e` / `c2c2623da` / `a0b7fd8b` / `47de2ee2b` / `31f037843`。
  - `git diff --diff-filter=D HEAD a0b7fd8b` → **0 筆刪除**；`c2c2623da` → **0 筆刪除** → 無資料遺失。
  - **全部未刪**（零刪除原則）。
- `.git/neat-freak-dangling-backup-2026-11-11.bundle`（960,750,291 bytes ≈ 917M）+ 21 個
  `refs/neat-freak/dangling-backup/2026-11-11/*` → **未刪**（待裁決）。
- **本 run 定位並記錄 Pattern HHHH**：Vault tracked `.md` 18,098 檔中 **8,214 檔為 CRLF**；
  `git diff --cached --check` 預設把行尾 `\r` 視為 trailing whitespace → Vault Git Sync job（118 檔 staged）
  因此放棄 commit/push。repo 層級 `git config core.whitespace cr-at-eol` 後 check → exit 0。
  受控驗證（temp repo）：預設 exit 2 → `-c core.whitespace=cr-at-eol` exit 0 → repo-local 設定 exit 0。
- Vault 索引補建：`.vault-index/index_vault.py --mode incremental` → scanned 17,865 / changed 315 / created 110 / deleted 0，
  `notes.db` 更新於 2026-11-18T05:45:43Z。
- wikilink 健康：18,050 檔 / 98,198 wikilink / **20,346 個斷鏈目標**（32,165 處引用）→ 較 11-17 baseline 20,348 **下降 2**，
  屬 legacy/MOC 債，非本輪引入；未批次改寫。
- `vault-supersede-audit.py` → scanned 18,057；auto-superseded **0**；**396** 筆需人工判讀（與 11-17 同）。
- Vault 有 active writer（omp worker / bash / ssh，11 個 PID cwd 在 Vault）→ 本 run 不 stage / 不 commit / 不 push。
- 磁碟：217G total / 179G used / **28G avail（87%）**。

## Phase 2 — Memory 三軌

- `~/.hermes/memory/{P0-core,P1-90days,P2-30days}.md` ↔ `~/Documents/Agent/memory/` 對應檔 `cmp` 皆 exit 0（byte identical）。
- `memory/index.md` 19 條條目 → 對應檔案 missing = 0。
- 相對時間 grep：命中皆為歷史紀錄 / handoff 敘述，非新增腐敗。
- **Pattern II 掃描受限**：`ftfy` 在 `/usr/bin/python3`（3.12）、Hermes venv（3.14）、預設 `python3` 全部缺 →
  `from ftfy.badness import badness` 不可用。改用 raw-byte 啟發式 grep（`Ã.` / `Â.` / `â€` / `ðŸ` / `ï»¿`）→ 0 命中。
  長期解：把 `ftfy` 安裝到 `/usr/bin/python3` 的 site-packages，或在 skill 內改用無外部依賴的啟發式。
- `memory/learning/` 17 檔在 Agent repo **沒有對應目錄**（Agent repo 無 `memory/learning/`）→
  workspace 是唯一副本，屬版面差異而非 sync drift；但 AGENTS.md 把這些檔名寫成 Agent repo 來源 → 本 run 已修正為 workspace 路徑。

## Phase 3 — Skill 一致性 / 碰撞

- `sync-check.py`：canonical ↔ Agent **RESULT: CLEAN**；canonical ↔ OpenClaw **RESULT: CLEAN**
  （含內容 byte-identical、repo-root SKILL.md、__pycache__ 三項）。
- `skill-index-check.py` → `OVERALL: ✓ ALL CLEAN`：Actual rows **760** / Header **760** / 8 sections 全對 /
  dangling 0 / purpose 腐蝕 0 / API key 32+193+535 / Skill_Category 582。
  獨立重算（不靠 script 自己的 regex）→ 760 / 760，一致。
- 五份 `SKILL.md` md5 全等 `569ada453697791749229ffb415f6706`（本 run 加 Pattern HHHH/JJJJ 後重新同步並重算）。
- `verify-skill-frontmatter.sh` → `[OK] frontmatter verified: name=neat-freak`。
- **碰撞守門**：`skill-collision-check.py` → 649 unique / 27 same-name groups / 1 identical / **26 ambiguous**。
  - 本 run 對 26 組全跑 **byte-exact superset 測試**（含「只差 `SKILL.md.bak` 且 .bak 與同樹 SKILL.md 同 hash」
    的零資訊陳屍豁免）→ **可安全壓縮 = 0 組**（11-17 的 8 組已收斂，剩餘 26 組皆雙向分歧，需人工指定權威版）。
  - 結論：不再自動搬移任何 skill 樹；搬移前必須先有 authority 裁決。
- cron 宣告的 **12 個 skill 全數可解析**（Hermes venv `skill_view()` → `UNRESOLVABLE = []`）。
- curator ledger 最新：`2026-11-18T02:43Z` curator patch `vault/vault-git-sync`（正常，無新同名樹）；
  11-17 的 `vault/x-note` 同名地雷未再增生。

## Phase 4 — Cron output retention

- `cron-output-cleanup.py` → 移除 **20 檔**、釋放 **353.7 KB**（含 root 層 8 檔）；複掃 `--dry-run` → **0 檔剩餘**。
- 每日 tarball `~/Documents/hermes-backups/hermes-backup-20261118_000028.tar.gz`（2026-11-18 00:00）已涵蓋 cron/。

## Phase 5 — Hermes backup

- `~/.hermes/scripts/hermes-backup.sh` → 建立 `~/.hermes/workspace-backups/20261118_060331`（**2.0G**），
  prune 最舊 `20261023_160521`，維持 **14 份**；`~/.hermes/workspace-backups` 合計 **28G**。

## Cron job 現況（22 jobs）

- 19 `ok` / 2 `error` / 1 `delivery_queued`。
- `421c65050d13` Vault Git Sync：先前因 CRLF trailing-whitespace 誤報卡住；repo 層級 `core.whitespace=cr-at-eol`
  已設定，下一次執行（2026-11-18 15:30 UTC）應可通過。
- `6ca3edf45d2b` 每日 Gmail Ingest：筆記已寫入並於 `00968cb33` push；郵件未刪（24 封新 + 21 封前輪遺留，
  ID 3503–3523）→ 不可逆外部動作，等 2026-11-19 02:00 UTC 的 job 自己處理。
- `0c0aca87f467` 每日精選晚報：`delivery_queued`（非失敗）。

## RTK 效益（rtk gain -a -H）

- 累計：**19,065 cmds / 180.1M in / 13.1M out / 省 167.1M tokens（92.7%）**。
- 本週 11-16→11-22：2,353 cmds / 9.9M in / 589.5K out / **省 9.3M（94.1%）**。
- 本月 2026-11：7,575 cmds / 48.8M in / 1.8M out / **省 47.0M（96.3%）**。
- 今日 11-18：388 cmds / 3.4M in / 61.6K out / **省 3.3M（98.2%）**。

## 本 run 產出（未 commit / 未 push）

1. canonical `~/.hermes/skills/neat-freak/SKILL.md` += Pattern HHHH + Pattern JJJJ。
2. canonical 新增 `references/skill-index-2026-11-18-session.md`（本檔）。
3. 同步到 Agent repo（`skills/neat-freak/` + repo-root `neat-freak/SKILL.md`）與
   OpenClaw workspace（`skills/neat-freak/` + repo-root `neat-freak/SKILL.md`）。
4. `AGENTS.md`：Skill Index 數字 761 → **760**（2 處），learning 引用路徑補成 `memory/learning/`。
5. `MEMORY.md`：新增本 run P1 條目；RTK 累計數字更新至 2026-11-18。
6. `memory/tasks/index.md` + `memory/tasks/2026-11.md`：新增本 run 條目。
7. `memory/handoffs/neat-freak_2026-11-18.md`：交接清單。

## 未處理 / 待裁決

1. 26 組 divergent 同名 skill：superset 測試 0 組可自動壓縮 → 需 Pigo 指定權威版。
2. Pattern VVV 根因：curator 的 category 寫入路徑未加 guard → 同名地雷仍會再生。
3. Vault 917M dangling bundle + 21 refs + 5 dangling commits：已驗無資料遺失，保留待裁決。
4. `openai:default` auth profile 冷卻 20 天 → 需 `/login openai` 才恢復。
5. 全庫 wikilink 20,346 斷鏈、396 筆 superseded 候選：長期 legacy 債，需架構裁決。
6. `ftfy` 未安裝 → Pattern II mojibake 量化掃描降級。
