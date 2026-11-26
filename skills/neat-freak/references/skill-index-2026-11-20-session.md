# neat-freak session — 2026-11-20 18:00 CST（第二十五 run）

## Phase 1 — Vault Git Health（核心事件）

**跨端 taxonomy 冲突（HHHH-1119 再現，但方向反轉）**：
- 本機 12:00 cron（commit `1963af283`）把 202 檔從 00-Inbox 按 **X-Notes/{handle}** 落位（沿用 inbox-check skill 的舊 routing table）。
- mac 端同日 03:36/05:15 UTC（`765aed30f`、`9325e60cd`）把**同一批檔案**按**內容主題**落位至 `08-Learning/*`、`04-Archive/2026/`。
- `12-Meta/vault-structure.md` 明載裁決：**X-Notes 已於 2026-10-31 退役**（418 篇已遷入 08-Learning；不再建立作者導向目錄）→ **本機 12:00 run 才是違規方**，mac 端符合 taxonomy。

**處置（合併裁決）**：
1. `git merge -s ours origin/main` 建立以遠端樹為基底的重合併（先建 backup branch 後刪）。
2. `git checkout origin/main -- .` 採納遠端全樹 → 驗證本地相對遠端 0 個独有檔案（`--diff-filter=A origin/main HEAD` = 0）。
3. 移除本地搬入 X-Notes 的 195 份重複副本；抽查樣本（0xChonsy）確認兩端 body 僅 `location:` 欄位不同 → 零內容遺失。
4. 本地 neat-freak 的 12:00 session 記錄與本次 merge 裁決重新 append 進 `00-Inbox/STATUS_ALL.md` / `log.md`。
5. Key 掃描（`nf_keyscan_20261120.sh`，逐 blob 對 live sk- token）：hits=0 → FF-safe push `9325e60cd..2cf2c0849`。
6. dangling tree 2 筆（merge-tree dry-run 產物 `60b6ee30` + stash 殘留 `e662e1b7`）→ `reflog expire + gc --prune=now` 全清，`fsck --full` 無輸出。

**根因（上呈 Pigo）**：
- `~/.hermes/skills/inbox-check/SKILL.md` 的 routing table 仍寫 `X-Notes/{handle}/` — **skill 內路由規則落後 vault 2026-10-31 退役裁決**。本機與 mac 端都照舊路由，只是 mac 端後來改用了 content-first。
- 遠端樹仍有 470 檔 `X-Notes/` 存量未被 mac 端清理。
- **两端 triage 路由規則各自為政，vault-structure.md 的裁決沒有回流到任何 ingest skill**。这是 HHHH-1119 ping-pong 的第三次實證。
- 已修：inbox-check SKILL.md routing 改為 content-first（兩棵樹同步）。

## Phase 2 — Memory Sync
- P0-core.md: byte-identical ✓
- P1-90days / P2-30days: `~/.hermes/memory/`（2026-11-20 09:13 檢視版，已刪失效條目 himalaya/xurl/mail-triage）為超集 → 單向同步 → Agent repo commit + push。

## Phase 3 — Skills Consistency
- sync-check.py CLEAN（含 content consistency + repo-root copy）
- skill-index-check.py 7 項全綠（760 三口徑一致）
- RRR 語意補測：purpose mismatches = 0
- 三副本 SKILL.md md5 全等（`6f481acb…`）
- canonical↔workspace frontmatter invalid = 0（856 + 1578 檔）
- cron-declared skills：1/1 可解析（本次 registry 只剩 6 jobs，多数舊 job 已移除）
- `skill-collision-check.py`：83 組 AMBIG（多為上游 bundle fork / 歷史快照，現行 cron 全可解析 → 留未處理，與 11-19 run 狀態一致）

## Phase 4 — Cron Output Retention
全部目錄 < 500（最大 fb1b5c5151aa = 50，MV 監控 job），無需清理。

## Phase 5 — Hermes Backup
排程 `89c411611e6d` 今日 03:00 已跑（`hermes_2026-11-20_030039.tar.gz` 486MB），抽查 `tar -tzf`：4 個 `.env` + config/auth 全在 → Pattern WWW 修復持續有效。

## 教訓沉澱
1. **taxonomy 裁決的權威源是 vault 內的 `12-Meta/vault-structure.md`，不是任何 skill 的 routing table** — 每次 triage 前應先 grep vault-structure.md 對目標目錄的裁決。
2. merge 前必須先 `git merge-tree --write-tree` dry-run 量衝突數；434 筆 rename/rename 時 `-X theirs` 無效，正確武器是 `-s ours` + checkout theirs tree + 重新 append 本地独有 session 記錄。
3. `git diff --diff-filter=A origin/main HEAD` = 0 是「本地無独有檔案」的最快證明，決定能否安全採納遠端樹。
