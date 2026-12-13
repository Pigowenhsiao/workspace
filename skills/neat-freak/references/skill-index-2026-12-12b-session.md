# 2026-12-12 18:00 CST run（第四十四 run，/home/x）

例行 run + 實質修復輪。主軸：**跨主機 rescan 把共享索引「校正」成掃描主機磁碟的樣貌**——雙向破壞（灌入 dangling + 刪掉他機 row）。

## 時間軸

| 時間 | Commit | 事件 |
|---|---|---|
| 06:50 | — | 第四十三 run（本機）：full rescan `076d15f1` → 766 rows ALL CLEAN |
| 12:41–12:59 | d6411990 / 5bbc8aca / **4dac69d4** | notebooklm-bridge 修復 ×2 + "agent: sync skill index and workflows"（掃描主機 = **另一台**）→ index 766 → **835**（+74/−5） |
| 18:00 | bdfc97ae / **d43e9d42** | 本輪：sync-check DRIFT 修復 + 索引修復 835 → **768** |

## 68 條 dangling rows（只存在於掃描主機）

- **gstack-latest mirror ×63**：`skills/agent-workflows/gstack/gstack-latest/` 在本機自 10-20 起就是空目錄（gitlink 11-28 被 `25b756a2` "orphaned submodule gitlinks... zero index refs" 刪除），掃描主機卻有內容（疑似 symlink 或殘留 checkout）。**63 條全部有有效 non-latest counterpart**（`gstack/<name>/SKILL.md` 磁碟存在且已有 row）→ 刪除前逐一驗證，零技能覆蓋損失。
- **node_modules/playwright ×3**：`node_modules/` 在本機根本不存在（掃描主機的 playwright-core 內含 `lib/tools/skills/`）。
- **xxd-panel-028/060 ×2**：空目錄（gitlink 同被 `25b756a2` 移除）。**xxd-panel-061 磁碟存在 → row 保留**。

## 同一次 rescan 的代價：follow-builders row 被刪

掃描主機**未初始化 follow-builders submodule** → inventory 沒有它 → rescan 視為「已刪」。該 row 是 12-08b（Pattern DDDDD）補的，12-12 06:50 本輪還確認在（`git submodule update --init` + row 在）。已從 `4dac69d4^` 原樣取回（description 與 frontmatter 一致、RRR 前綴通過）。

## 修復（commit d43e9d42，7 檔）

1. `docs/Skill_Index.md`：刪 68 rows + 補回 follow-builders → **768**；四口徑 actual = Summary = Category Map = section sum = **768**；api_key 32/198/538；section headers agent-workflows 261→195、Root-level 161→160；blockquote + Last updated 同 commit 更新（metadata 原子性）。
2. 重建來源同步：`01-disk-inventory.json`（768 entries + `patch_note`）、`02-input-G1/G8`、`03-rows-G1/G8`（headers 同步 195/160）→ 下次 full rebuild 不會復活 68 條。
3. **政策修復**：`generate_index_rows.py` `EXCLUDED_DIRS` += `node_modules` + `gstack-latest` → 68 條中的 66 條在任何主機都不再被掃入。

## 驗證

- `skill-index-check.py` **7/7 ALL CLEAN（exit 0）**
- 獨立三口徑 **768=768=768=768**；雙向比對 **disk=768 index=768、disk-only=0、index-only=0**
- RRR 語意補測 **768 rows / 0 mismatch**
- `sync-check.py` **CLEAN**（bdfc97ae 還原 `references/cron-followup-workflow.md` 後）
- collision **685 unique / 91 群 / 81 AMBIG**（持平）；mojibake **12,875 檔 0 hits**；cron-declared UNRESOLVABLE **[]**

## 新通則：跨主機 rescan 是雙向破壞源

Pattern MMMM/LLLL 的索引變體：**共用 repo + 各主機磁碟狀態不同**（submodule 初始化、node_modules、殘留鏡像）→ rescan 把索引「校正」成掃描主機磁碟的樣貌：

- **加入**只存在於該主機的 rows → 在他機變 dangling（checker 的 dangling 檢查是單向的，**抓得到**）
- **刪除**只存在於他機的 rows → 他機的技能不可見（**checker 抓不到**——要靠雙向比對 + `git log -S` 追誰刪的）

防御：① 每輪跑雙向比對（本輪 follow-builders 即靠它抓到）；② 主機特定樹（node_modules/鏡像）進 EXCLUDED_DIRS 政策；③ submodule 初始化狀態是主機特定事實（Pattern DDDDD 同族）——**follow-builders ping-pong 仍在**：掃描主機不 `git submodule update --init`，下個 rescan 還會刪 row。

## 其他量測

- **Phase 1**：Vault 0/0 clean、`LC_ALL=C git fsck` dangling 0、stash 空；`backup/sync-2026-12-12` = upstream 快照分支（落後 main 55 commits）→ 不處理
- **Phase 2**：P0/P2 IDENTICAL；P1 = Pattern MMMM 跨主機超集 → 不覆寫
- **Phase 3**：sync-check DRIFT → `references/cron-followup-workflow.md` canonical→workspace restore（bdfc97ae，已 push）→ CLEAN
- **Phase 4**：cron output 最大 50 檔/目錄 < 500 → 無需清理
- **Phase 5**：`hermes_2026-12-12_030012.tar.gz` 489 MB / 25,227 entries；覆蓋斷言通過（`.env`×4 + memory 三軌 + kanban.db + config.yaml + auth.json）
- 五副本 SKILL.md md5 全等（附錄 append 後驗證）

## 未處理

- **follow-builders ping-pong**：掃描主機端需 `git submodule update --init`（否則下個 rescan 再刪 row）
- `01-disk-inventory.json` indent=1→2 reformatting noise（內容不變，machine-generated 檔）
- xxd-panel-028/060 空目錄仍在磁碟（git 不追蹤空目錄，無害）