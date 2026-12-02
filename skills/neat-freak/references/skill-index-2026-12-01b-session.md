# neat-freak session — 2026-12-01 16:00 UTC (/home/pigo)

第三十一 run（本機 `/home/pigo`）。上游 `/home/x` 同日 06:00 CST 已跑一輪
（見 Agent repo `references/skill-index-2026-12-01-session.md`），本輪為 16:00 UTC run。

本輪主軸：**Vault rebase 事故造成真實資料遺失（1 篇 note + 2 筆索引列）→ 從 stash 補回** +
**canonical `~/.hermes` 再次落後共享 Agent repo → 單向補齊（Pattern TTT/11-30 復發）** +
**每小時 neat-freak 健康 job 紅燈（`failure_streak=3`）→ 根因即 canonical 落後，本輪修復後轉綠**。

## 新發現：stash 裡的「未完成 rebase」快照是資料遺失的唯一倖存者

### 症狀

Vault `00-Inbox/index.md` 的 dead-link 檢查（2,713 條 md-link）抓到 3 條死鏈，
其中 1 條是 **2026-12-01 當天的筆記**：

```
DEAD: 2026-12-01_KAW_leaf_sanren_Gemini_4_Neon_自動化影片剪輯完整工作流.md
```

追查發現該筆記 **在 HEAD、在工作樹都不存在**，但：

- `00-Inbox/index.md` 有指向它的 row（HEAD 第 7 行）
- `12-Meta/x-note-index.md` 沒有
- `08-Learning/99_Maintenance/status/LLM-Wiki-Index.md` 也沒有（stash 版本有）
- `08-Learning/99_Maintenance/status/LLM-Wiki-Ingest-Log.md` 也沒有（stash 版本有）

### 根因

Vault `stash@{0}` 為 `rebase-wip-20261201-1323`（stash commit `95ddd7ee8c`，
merge parent `40d8144d0` + `6517d2da7`）——這是 **12-01 13:23 的 rebase 中途快照**。
該 stash 內含 3 檔：

| 檔案 | stash 內容 | HEAD 狀態 |
|------|-----------|----------|
| `00-Inbox/2026-12-01_KAW_leaf_sanren_...md` | **278 行完整 note**（frontmatter + 16 條來源） | **不存在（遺失）** |
| `08-Learning/.../LLM-Wiki-Index.md` | 3294 行，含 leaf_sanren + SuohaAI 兩筆 row | 3293 行，**兩筆 row 皆缺** |
| `08-Learning/.../LLM-Wiki-Ingest-Log.md` | 1463 行，含對應 5 行 | 1460 行，**對應 5 行皆缺** |

**關鍵**：rebase 完成後，stash 的內容被「apply 到了舊 base」，而新 base 上已有
flxrnc 那筆 row → rebase 解決衝突時 **stashed 側的 2 筆 row 被丟棄**（stash 並非 HEAD 的超集）。

### 本輪處置（零刪除）

1. **先備份**：`~/.hermes/cache/scratch/neat-freak-backup-20261201/canonical-skill-tree.tar.gz`
   （canonical skill 樹，403,479 B）。
2. **從 stash 還原 note**：
   ```bash
   git show 'stash@{0}:00-Inbox/2026-12-01_KAW_leaf_sanren_Gemini_4_Neon_自動化影片剪輯完整工作流.md' \
     > '00-Inbox/2026-12-01_KAW_leaf_sanren_Gemini_4_Neon_自動化影片剪輯完整工作流.md'
   ```
   驗證 `git hash-object` = `1c105c81ed2794a9a2f73b77ef32d652000c3f34`
   = stash 內 blob sha **byte-identical**；frontmatter YAML 解析 OK（`type: x-note`、
   `sources` 3 筆、`date: 2026-11-30`）。
3. **索引合併（不是覆蓋）**：用 `difflib.SequenceMatcher` 做 3-way 行級比對，
   取得 `only-in-HEAD` 與 `only-in-stash` 兩個集合，再把 **stash 獨有列附加到 HEAD 尾端**：
   - `LLM-Wiki-Index.md`：HEAD-only 2 行（flxrnc row + 空行）**保留**；
     stash-only 3 行（leaf_sanren row + SuohaAI 區塊標題 + SuohaAI row）**補回** → 3293 → 3296 行。
   - `LLM-Wiki-Ingest-Log.md`：HEAD-only 2 行（flxrnc row + 空行）**保留**；
     stash-only 5 行**補回** → 1460 → 1465 行。
4. **死鏈驗證（basename-fallback + NFC 正規化）**：`LLM-Wiki-Index.md` 死鏈
   **HEAD 158 → 合併後 158**（0 增加，158 是既有債）。
   `00-Inbox/index.md` 死鏈 **3 → 2**（leaf_sanren 已解）。

### 預防（新增 5 條）

1. **stash 不是 HEAD 的超集**——rebase 解決衝突時，stashed 側的**獨有內容會被丟棄**。
   修復必須做 **行級 3-way 合併**（`difflib.SequenceMatcher`），**不可用 `git checkout stash -- <file>` 覆蓋**。
2. **stash 的存在本身就是事故現場**：任何 `stash@{N}:<path>` 裡存在、而 HEAD 與工作樹都不存在的
   檔案 → **資料遺失**，必須立刻還原，不能只做 dead-link 修補。
3. **dead-link 檢查必須含 basename fallback + NFC 正規化**：
   Vault 的 index 大量使用「僅 basename」的 wikilink（如 `2026-09-26_x-note_0xcodez_...`），
   只做完整路徑比對會產生大量假陽性。本輪實測：`LLM-Wiki-Index.md` 完整路徑比對得 269 死鏈，
   加 basename fallback 後真實死鏈為 **158**（差 111）。
4. **檔案存在 ≠ 被索引**：本輪 leaf_sanren note 復原後，`12-Meta/x-note-index.md` 仍無其 row
   → 復原資料時**必須同時檢查三個索引層**（`00-Inbox/index.md` /
   `LLM-Wiki-Index.md` / `LLM-Wiki-Ingest-Log.md`）。
5. **本輪留下的 2 條死鏈是既有債，非本輪造成**：
   `../18-Wealth/docs/每日要聞/2026-10-16_yt-note_小翠時政財經_華為還在修踏板.md` 與
   `2026-10-15_..._全球股災跌麻了.md` —— `18-Wealth/docs/每日要聞/` 目錄**從未存在於 git 歷史**
   （`git log --all --diff-filter=D` = 0 命中），是 11-14 commit `772e1a37d` 的 rebuild 殘留。
   **需 Pigo 裁決**（刪 row / 重建目錄 / 標註為外部來源路徑）。

## canonical `~/.hermes` 第二次落後共享 Agent repo（11-30 復發）

### 量測

進場時 canonical `SKILL.md` md5 = `b88aee9a2ce029727127d414bbaa9579`（3198 行），
共享 Agent repo 版 = `58373c0bd69ac4f434473160d3884357`（3202 行）。
差異：**canonical-only 行 = 0（嚴格單向）**，repo-only = 4 行
（`## 附：2026-12-01 run 新增參考` 段 + `references/skill-index-2026-12-01-session.md`）。

→ **superset 測試嚴格單向 → 安全單向補齊**（與 11-30 同一手法）。

### 補齊後

- **5 份 SKILL.md md5 全等 `58373c0bd69ac4f434473160d3884357`**（canonical / Agent `skills/` /
  Agent repo-root / OpenClaw `skills/` / OpenClaw repo-root）。
- `sync-check.py` 對 Agent repo 與 OpenClaw workspace **兩個目標皆 `RESULT: CLEAN`**
  （含 content consistency + repo-root copy + `__pycache__` 三項）。
- canonical ↔ Agent repo 全樹比對：**142 vs 140 檔**，差集僅
  `Readme.md` / `README.md`（repo 端，**兩檔 byte-identical**，md5 `b0bcc269e3c7ad1447c47ad0ebc47fbd`）
  與 `SKILL.md.bak-20261110`（canonical 端備份，保留）。

## 每小時 neat-freak 健康 job 紅燈 → 根因是 canonical 落後

`33f50df6ac6b`（Neat-freak 每日四次雙目標掃描，`0 2,8,14,20 * * *`，`no_agent=True` +
`script: neat-freak-hourly.sh`）自 11-30 起 `last_status=error`、`failure_streak=3`，
`last_error` 開頭為 `Script exited with code 1 … ❌ sync-check FAILED`。

**根因**：該 script 用 `WORKSPACE_DIR=$HOME/Documents/Agent/skills/neat-freak` 跑 `sync-check.py`，
而 canonical 落後 → sync-check 回報 CONTENT DIFFERS → exit 1 → job 紅燈。
**canonical 補齊後立即轉綠**：

```
--- Checking: Agent skill sync ---
  ✅ sync-check OK
--- Checking: Agent docs index ---
  ✅ skill-index-check OK
--- Checking: skill name collisions ---
  ✅ 無 ambiguous skill 名稱碰撞
--- Summary ---
⚠️  檢查通過但有 2 項警告（repo 有未 commit 變更，非致命）
=== exit=0 ===
```

→ **每小時 job 是 canonical 落後的免費警報器**。這是 Pattern TTT 的**實用監測價值**，
也證明「canonical 沒有反向同步機制」是會持續製造紅燈的結構性問題（**最大復發點**）。

## Pattern MMMM 補充：本機 host facts 複測

本機（`/home/pigo`）2026-12-01 複測，四項全數**存在**：
`~/.local/bin/himalaya`、`~/.local/bin/xurl`、`~/gmail_app_password.txt`、
`~/.config/himalaya/config.toml`；`~/.hermes/skills/mail-triage` 存在；
cron job `6ca3edf45d2b`（每日 02:00 Gmail Ingest）`enabled + last_status=ok`。

repo 副本 `P1-90days.md` 的 `/home/x` 段落（11-24 註記）**本機不適用**，
故 **P1 仍維持「兩邊並陳超集」狀態，不以 canonical 覆寫 repo 副本**（Pattern MMMM 守門正常運作）。
`P0-core.md` / `P2-30days.md` 兩側 **byte-identical**（md5 `ab3f10a6…` / `1e301a99…`）。

## 量測基準（第三十一 run）

| 項目 | 值 |
|------|-----|
| Skill_Index rows | 762（header 762、8 sections、dangling 0、API 32/195/535、Skill_Category 582） |
| index↔disk 雙向 | index-only 0 / disk-only 20（全部為 submodule `follow-builders` + `nuwa-skill/examples/` + `.agents/` + `neat-freak/` repo-root，非真遺漏） |
| RRR 語意補測 | 6 mismatch（**全部為 false positive**：frontmatter `description` 含 `\n` 而 index 為單行，文字內容完全相同） |
| collision | 657 unique / 4 same-name groups / 4 identical / **0 AMBIG**（`gstack-claude-code` 已於 11-30 處理完畢） |
| cron-declared skills | **12 個全部 `success=True`，UNRESOLVABLE = []**（`skill_view()` 必須 `json.loads()` 後讀 `success`） |
| mojibake | **14,986 檔 / 0 hits**（EXEMPT_MARKER 守門生效） |
| Vault fsck | 1 dangling commit + 1 dangling tree + 2 dangling blob |
| cron output | 清理 18 檔 / 313.3 KB → 剩 240 檔 / 4.1 MB |
| 備份覆蓋 | 今日 tarball 2 份（12,555 筆）、memory 三軌 ✓、`skills/` 11,175 筆、`plugins/` ✓、`kanban.db` ✓、`.env` ×6 ✓ |
| workspace backup | `20261201_160825`（14 MB / 7 paths） |
