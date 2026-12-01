<!-- mojibake-exempt: 本檔含 Pattern OOO-3 教材（Å³ / â€" 等刻意保留的 mojibake 範例），mojibake-repair.py 須跳過 -->

# neat-freak session — 2026-11-26 16:00 UTC run（/home/pigo，本機第二十九 run）

> 對應上游 `/home/x` 2026-11-26 18:00 CST run（`references/skill-index-2026-11-26-session.md`）。
> 本 run 與上游同日不同主機，**本 run 為 /home/pigo 端**。

## Phase 1 — Vault Git Health
- `origin/main...HEAD` = 0/0；working tree **完全乾淨**（0 筆變更）。
- `git fsck --full` → **3 dangling commit + 15 dangling tree + 2 dangling blob**（與 11-25 完全相同，未增長）。
  - 3 個 dangling commit 仍為 11-25 當天的 WIP stash 殘留（`dd76d8aacd` / `6eba4dcfcd` / `1a2617f687`）→ 依「零刪除」原則保留。
- `git stash list` → `stash@{0}: autostash` 仍在（**未 drop**）。
- `00-Inbox/` 現有 **5 檔**（`2026-11-25_alert-research-heartbeat.md` + Finance/ + STATUS_ALL.md + index.md + log.md）。
  → 11-24 那批 35 個 `2026-11-24_x-note_*` **已落位**（11-25 00:00 那輪完成，本 run 確認 Inbox 已淨空）。
- **6 個 active writer**（bash ×3、omp ×2、omp daemon、python3）cwd 位於 Vault → 依規範本 run **不 commit Vault**。
- 磁碟：217G total / 150G used / **57G avail（73%）**（較 11-25 的 63G avail 微降，仍安全）。

## Phase 2 — Memory Sync（Pattern MMMM 守門，未覆寫）
- `P0-core.md` → **IDENTICAL**（byte-identical）。
- `P2-30days.md` → **IDENTICAL**。
- `P1-90days.md` → canonical（`~/.hermes/memory/`，本機視角）與 repo 副本**分歧**，這是 Pattern MMMM 的設計：
  repo 副本是「/home/pigo 實測」＋「/home/x 實測」**兩邊並陳的超集**。
  **不以 canonical 覆寫**（會砍掉另一主機事實）。
- 上游 11-26 已在 repo 副本加註「2026-11-26 複測：三檔仍不存在、仍無 mail-triage job」（/home/x 視角）。
- 本機複測（/home/pigo）：`~/.local/bin/himalaya` **EXISTS**、`~/.local/bin/xurl` **EXISTS**、
  `~/gmail_app_password.txt` **EXISTS**、`~/.config/himalaya/config.toml` **EXISTS**；
  `~/.hermes/cron/jobs.json` 含 `mail-triage` **4 處** → 本機事實**仍成立**，無需更新 repo 副本的 /home/pigo 段落。

## Phase 3 — Skills Consistency

### Agent repo 拉齊（本 run 最重要動作）
- 進場時 `origin/main...HEAD` = **8/0**（**落後 8 個 commit**）——上游 `/home/x` 已推 11-26 的成果。
- 上游 delta 166 檔 / +31,096 行，含 `docs/Skill_Index.md`（760→762）、`skills/neat-freak/SKILL.md`（+2 行）、
  新增 `references/skill-index-2026-11-26-session.md`、`memory/P1-90days.md`（/home/x 守門註記刷新）、
  大量 `skills/x-agent/` 產物。
- **衝突預檢（Pattern J/K）**：
  - 12 個 locally-modified tracked 檔 → **與 upstream delta 零重疊** → ff-pull 安全。
  - 6 個 untracked 檔與 upstream 同路徑重疊（`skills/x-agent/artifacts/*2026-11-24.json`）
    → 內容**不同**：本機 verify_report 62 items vs upstream 43 items；本機 xnote_fetch 763 KB vs upstream 183 KB
    → **兩份都是真實產物**，不可覆蓋。
  - 處置：先 `tar` 備份（`~/.hermes/cache/scratch/agent-untracked-conflict-20261126/x-agent-artifacts-2026-11-24.tar.gz`），
    再把本機 6 檔 `mv` 到 `/tmp/untracked-preserve-20261126/`，`git pull --ff-only` 成功（0/0），
    最後以 **`localhost-` 前綴**還原本機版本 → 兩端產物並存，零刪除。
- **Skill_Index.md**：pull 後 `skill-index-check.py` → **OVERALL: ✓ ALL CLEAN**
  （762 rows / 762 header / 8 sections / 需要 32 + 可能需要 195 + 不需要 535 / Skill_Category 582）。
  上游已修好 `## 補充：Matt Pocock skills` 的 11 個重複 row（-13 drift）→ 760→762。

### Skill 副本四棵樹同步
- canonical `~/.hermes/skills/neat-freak/SKILL.md` 落後上游 2 行（11-26 附錄）→ **superset 測試嚴格單向**
  （local-only = 0、origin-only = 2）→ 安全單向補齊。
- 同步後 **5 份 md5 全等 `c7de1d0a5b4df225880207dccfd6c087`**
  （canonical / Agent `skills/` / Agent repo-root / OpenClaw `skills/` / OpenClaw repo-root）。
- **120 個 reference 檔三棵樹 byte-identical**（0 divergent），含新增的 `skill-index-2026-11-26-session.md`。
- `scripts/` 10 檔三棵樹 md5 全等（含本 run 修的 `mojibake-repair.py`）。
- `sync-check.py`（canonical ↔ Agent）→ **RESULT: CLEAN**；
  `sync-check.py`（canonical ↔ OpenClaw workspace）→ **RESULT: CLEAN**。
- ⚠️ **環境變數教訓**：`sync-check.py` 的 `WORKSPACE_DIR` 必須指到 **skill 子目錄**
  （`…/workspace/skills/neat-freak`），不是 workspace 根；指錯會產生 134 個假的 MISSING。
- `skill_view('neat-freak' / 'mail-triage' / 'llm-wiki' / 'follow-builders')` → 全部 **success=True**，
  `UNRESOLVABLE = []`。

### 碰撞治理
- `skill-collision-check.py` → 656 unique / 30 same-name groups / 4 identical / **26 AMBIG**
  → 與 11-25 **持平**（上游無新同名組，curator 的 category 寫入路徑未復發）。

## Pattern OOO-2（2026-11-26 新發現）：mojibake scanner 的預設 roots 覆蓋不全 —— 「0 hits」是假綠燈

**觀察**：`mojibake-repair.py` 預設只掃兩個 root：
```python
roots = args.root or [os.path.expanduser('~/.hermes/skills'),
                      os.path.expanduser('~/Documents/Agent/skills')]
```
但 loader 實際服務的 skill 樹有 **四棵**：
`~/.hermes/skills/`、`~/.hermes/hermes-agent/skills/`、`~/.hermes/profiles/<name>/skills/`、
`~/Documents/Agent/skills/`。

**後果**：11-25 及之前每一輪都報「mojibake 11,330 檔 **0 hits**」，
但 `~/.hermes/hermes-agent/skills/productivity/inbox-check/SKILL.md` 與 3 個 profile 副本
**真的帶著 double-encoded 中文**（badness 190）。**「0 hits」從來不覆蓋實際執行路徑。**

**本輪實測（`--root ~/.hermes/hermes-agent/skills --root ~/.hermes/profiles`）**：
5,714 檔 → **7 hits**（4 × `inbox-check/SKILL.md` badness 190、3 個 web cache）。

**修復**：
1. 預設 roots 補上 `~/.hermes/hermes-agent/skills` 與 `~/.hermes/profiles`。
2. 4 個 runtime 副本以 encoding-only 模式修復 → badness 190 → 35，CJK 63 → 186，**行數零變化**。

**預防**：scan root 必須從「loader 的 `get_skill_search_roots()`」反推，不是從「我記得的那兩棵」。

## Pattern OOO-3（2026-11-26 新發現）：ftfy 的 latin-1 round-trip 會把合法文字修壞 —— 需要 marker 守門

**背景**：Pattern OOO 的門檻 `len(fixed) < len(part) * 0.8` 會漏掉「單一壞字元」情境：
`â€”`（3 codepoints）修成 `—`（1 codepoint），整行只縮 2 字元 → 遠不到 0.8 倍 → **假陰性**。
把門檻放寬到 `len(fixed) < len(part)` 後，掃描從 7 hits 暴增到 67 hits —— 但其中有**假陽性**：

```
'Volume of the unit cell (Å³)'  →  'Volume of the unit cell (ų)'   ← 毀損合法內容！
```

**成因**：ftfy 會把 `Å`（U+00C5）用 **latin-1** 編碼成 `C5` 再解碼 → `ų`（U+0169）。
`fix_and_explain()` 顯示 `[('encode','latin-1'),('decode','utf-8')]`。
真正的 double-encoding 是 **cp1252** 路徑（`sloppy-windows-1252`）。

**守門實作**（`_is_real_mojibake()`）：
- 接受條件 = (a) CJK 字數增加 **或** (b) 原文含**可辨識的 mojibake marker**
  （`â€` `â„` `âˆ` `Ã` `ðŸ` `Â°` `Â©` `ï¼` `å…` …）**或** (c) ftfy 解釋為 `sloppy-windows-1252`。
- **明確排除**：`é` `ç` `Å` 這類單一字母**不是** marker —— 合法法文/西班牙文到處都是；
  它們的 mojibake 形式一律帶 `Ã` 前綴（已被 marker 涵蓋）。
- 10 條測試用例全數通過（Å³ / Malmö / château / naïve / Ângström 判 False；
  â€” / Ã© / rÃ©ception 判 True）。

**修復後**：67 → **53 hits**（angstrom 類假陽性全數排除），全部為真 mojibake。

**驗證**：`--apply` 後 53 檔**行數零變化**（逐檔比對），複掃 **0 hits**（15,118 檔）。

**預防**：放寬門檻**必須**同時加上 marker 守門；否則會把 `Å³` 修成 `ų` 這類靜默資料毀損。

## Phase 4 — Cron Output Retention
- `cron-output-cleanup.py --dry-run` → 20 檔 / 726.8 KB；正式執行 → removed 20；複掃 → **0**。
- `~/.hermes/cron/output` 剩 **30 個 .md** / 4.8 MB（7 天口徑正常）。

## Phase 5 — Hermes Backup
- 每日 tarball：`~/Documents/hermes-backups/hermes-backup-20261126_002211.tar.gz`（3.02 MB，00:22 產出，cron `337ca0092eb1` ok）。
  輪替 7 份（11-20 ~ 11-26，連續 7 天）。
- workspace backup 本輪補跑：`~/.hermes/scripts/hermes-backup.sh` → `~/.hermes/workspace-backups/20261126_160601/`（14 MB / 7 paths）。
- **備份覆蓋率實測（Pattern NNNN）**：`tar -tzf` 反查 376 筆 →
  `P0-core|P1-90days|P2-30days` 命中 **0**、`skills/` 命中 **0**、`plugins/` 命中 **0**、`kanban.db` 命中 **0**、
  `.env` 只有 **1 個**（`./.env`）。
  → **記憶三軌、skills、plugins、kanban.db、其餘 3–4 個 profile `.env` 仍全部不在備份內。**
  （延續 11-25 的 Decision #3，尚未修補。）

## 其他發現
- cron `7c0ef3b50e5a`（AI Builders Digest）`last_status = error`、`last_error = interrupted`（11-26 00:21）。
  該 skill **可解析**（`skill_view('follow-builders')` → success=True，位於 `~/.hermes/skills/openclaw-imports/` 系）。
  屬上游 feed 降級 + 中斷，非 skill 缺失；`last_error` 依規範**未手動改寫**。
- `mojibake-repair.py` 掃描範圍擴大後，canonical tree 實測 **13,083 檔 → 7 hits**；
  workspace tree **1,201 檔 → 0 hits**。

## 結論
五 Phase 全綠（2 修復：Agent repo 落後 8 commit 拉齊 + 未同步副本補齊；
1 新修：mojibake scanner 兩個 bug（roots 覆蓋不全 + 假陰性/假陽性）；1 發現：備份覆蓋率仍缺記憶三軌）。
