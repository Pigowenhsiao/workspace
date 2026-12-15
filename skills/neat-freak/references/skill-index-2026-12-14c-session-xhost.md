# neat-freak Run 48 — 2026-12-14 18:00 CST（/home/x）

## 結果摘要

五 Phase：Vault ✅（clean + fsck 空 + ff-pull `c586f42e8`）、Memory ✅（P0/P2 identical；P1 = MMMM 並陳，run 46/47 裁決沿續、兩檔 mtime 同為 04:56 今日已刷新）、Skills ⚠️→✅（雙層修復）、Cron output ✅（全 ≤50）、Backup ✅（`hermes_2026-12-14_030057.tar.gz` 03:00 已跑）。

## 發現 1：upstream date-priority synthesis 對 neat-freak workspace copy 的雙層damage

今日 14:00 CST 左右，codex 主機推送 PR #4（`3b59a587` merge，含 `5b7bbf20` "Integrate Agent branches by latest file date"）——從 origin/main + 5 個分歧 branches 做**逐路徑最新 timestamp 合成**。ff-pull 後 sync-check.py 報 DRIFT：

- **MISSING in workspace（51）**：49 個 session references（2026-10-22 ～ 2026-11-25）+ `scripts/mojibake-repair.py` + `scripts/skill-collision-check.py`
- **CONTENT DIFFERS（14）**：Readme.md、5 個 references、4 個 scripts 等

**方向判定（Pattern TTT superset 測試）**：14 檔全部 BIDIR，但逐檔看 ws-only 行——全部是**舊 host 路徑殘留**：
- `hermes-cron-jobs.md` / `verify-skill-frontmatter.sh` / `cron-output-cleanup.py`：`/home/pigo/...`
- `skill-index-2026-05-21-session.md`：`/Users/pigo/...`（更早的 mac 路徑）
- `skill-index-check.py`：`AGENT_ROOT = "/home/pigo/Documents/Agent"`（舊版）
- `Readme.md`：`Last updated: 2026-07-14`（舊日期）
- `hermes-backup-protocol.md`：2026-10-24 重寫前的舊版 "Backup Scope" 表

**關鍵證據（dead-link 判定法）**：SKILL.md 五副本內容相同（皆含附錄 116 個 `references/skill-index-2026-*` 連結），但 workspace copy 的 49 個被連結檔案被合成刪掉 → **dead links 證明刪除是 synthesis side-effect（date-priority 撿了舊 branch 狀態），不是有意清理**。

**修復**：51 檔 restore + 14 檔 canonical 覆蓋（canonical 完勝：ws-only 行全為舊殘留）。

## 發現 2：同一 merge 引入 dead-skill archive → 17 dangling rows

`5b7bbf20` 同時拉入了 `a2d66c1b` "chore: archive 440+ dead skills via deadskills analysis" 的刪除效果：17 個 skill 目錄自磁碟消失（`skills/rw-research-skill/` 整棵 ×12 sub-skills、`dashiai-ppt`、`guizang-social-card-skill`、`pptx-posters/ppt-master-v2`、`media-documents/chinese-novelist`、`agent-workflows/superpowers/diagnosing-superpowers`），但 Skill_Index.md 的 rows 未同步 → checker [3] 報 17 dangling。

**修復**：移除 17 rows，三口徑重算：
- Active Skills 769 → **752**
- api_key breakdown：需要 33（不變）/ 可能需要 198 → **197** / 不需要 538 → **522**（移除列 = 16×不需要 + 1×可能需要）
- Section headers：agent-workflows 195→194、media-documents 72→71、Root-level 161→146
- Category Map 三列同步（sum 752）

superpowers/ 目錄本身仍存在（brainstorming 等其余 child 存活）→ Category Map 的 "(incl. superpowers/)" 註記仍正確。

## 發現 3：Skill_Category.md [7] self-contradiction 修復

checker [7]（2026-10-29 新增）報 claim=595 vs table=581。根因：「Current Verification Notes」的 2026-05-19 歷史註記聲稱 "Sum of category counts: 595"，但表格其後已重 scop 為 581（Pattern YYY：14-category 功能快照，與 live index 不同命名系統）。修復：claim 改為 "Table row sum: 581 ✓"，歷史脈絡保留為 dated note。

## 新 Pattern 候選：SSSS — date-priority synthesis 的 dead-link 判定法

跨主機合成（逐路徑取最新 timestamp）**不等於內容正確性**：舊 branch 的殘留狀態（舊 host 路徑、旧版文件）會因 commit timestamp 較新而勝出。判定「合成刪除是 side-effect 還是有意清理」的可靠證據：**共享的 SKILL.md 附錄是否仍連結被刪檔案**——dead link = side-effect（restore）；連結已同步移除 = 有意清理（接受）。本輪 51 檔全數 dead-link 判定為 side-effect。

## 驗證

- `sync-check.py`：ALL CLEAN（51 restore + 14 覆蓋 + SKILL.md 五副本同步）
- `skill-index-check.py`：7/7（dangling 0、三口徑 752=752=752、[7] claim=581=table）
- Vault：`git status` clean、fsck 無 unreachable、與 origin/main 同步
- Backup：`~/Documents/Backup/hermes/hermes_2026-12-14_030057.tar.gz`
