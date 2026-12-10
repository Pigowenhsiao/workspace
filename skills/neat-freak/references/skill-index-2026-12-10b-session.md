# Skill Index Session — 2026-12-10 07:13 UTC（第四十三 run，本機 `/home/pigo`）

## 摘要
延續 04:00 UTC 輪（第四十二 run）留下的「重建流程」成果，但**本輪驗證該成果本身**，
發現 04:00 輪的 `076d15f1e4` commit 在 repo 內**留下自相矛盾的產物**，並修掉
4 個真實缺陷 + 補回被清掉的 8 條索引變更歷史。

## 本輪發現（全部經實測確認，非推論）

### ★ Pattern JJJJ：merge_index.py 的 row-count regex 把 Category Map 那列也算成資料列
`live_rows` 用 `re.match(r"^\| [A-Za-z0-9]", line) and "SKILL.md" in line` 計數，
而 Category Map 的 `| Root-level Skills (standalone) | 160 | Bare \`skills/<name>/SKILL.md\` (no parent category) |`
**字面含有 `SKILL.md`** → `live_rows = 767`（真實資料列 766）。
後果：merge 前後 row count 差 1 → 觸發 exit 3「row count differs」，
**一個 byte-identical 的重建被誤判成 drift，只能靠 `--force` 硬推過去**。
修法：改用與 `skill-index-check.py` 同一口徑 `^\| [^|]+\| [^\s|]+\.md\s+\|` → 766。
驗證：patch 後 `live_rows = 766`，`merge_index.py` exit 0 正常寫入。

### ★ Pattern KKKK：重建會靜默清掉索引的「Previous:」變更歷史鏈
`merge_index.py` 是 replace 語意，`parts.append()` 從頭組檔 → 舊的
`> Previous: <date> — <what changed>` 累積鏈**每次重建都整條消失**。
04:00 輪的重建把 **8 條歷史砍到剩 1 條**（12-09 / 12-08 / 12-07 / 11-26 / 11-13 /
11-04 / 10-29 / 10-22 全沒了，只留 06-29）。
**這是「編輯優於追加」原則的反面**：重建工具不該抹掉人類累積的脈絡。
修法：`merge_index.py` 從舊 index 讀回 history entries（`HISTORY_KEEP = 12`）接續輸出；
本輪另從 04:00 commit (`c7f1660c91`) 抓回遺失的 7 條 + 現有 1 條 → **9 條全回**。
驗證：merge 跑完 history 仍為 9（**重跑不會再掉**）。

### ★ Pattern LLLL：產物檔被 commit 進 repo = 把暫存檔當成真相來源
`docs/Skill_Index.md.pre-merge-backup`（merge_index.py 每次寫入前的 `shutil.copy2` 備份）
被 `git add -A` 收納進 `076d15f1e4` → **git 內有兩份 api_key 不同的 Skill_Index.md**。
且該備份檔是 **08-24 快照時代的版本**（api_key 6/30/730），
不是 04:00 的 curated 版本（32/197/538）→ **備份檔誤導了 api_key 還原來源**。
修法：`git rm --cached` + `.gitignore` 加規則。

### ★ Pattern MMMM-2（延伸）：repo 內的產物彼此矛盾，checker 全綠也不會報
`076d15f1e4` 提交的 `docs/.index-rebuild/03-rows-G*.md` 合計 766 列，
但其 **api_key 分布 = 6/30/730**；同時提交的 `docs/Skill_Index.md` = **32/197/537**。
**同一個 commit 裡兩份「索引」互相矛盾 224 列**。
而 `skill-index-check.py` 只讀 `docs/Skill_Index.md`（不讀 group rows）→ **7/7 ALL CLEAN**。
教訓：**checker 只檢查單一檔案時，跨檔案的矛盾完全隱形**。
`03-rows-G*.md` 與 `Skill_Index.md` 必須視為**同一份索引的兩種投影**，任何一次重建都要
逐列比對（path set + description + api_key），不能只看其中一份綠燈。

### ★ Pattern NNNN：naive frontmatter parser 讀不到「空值 + 縮排續行」的 YAML 樣式
`generate_index_rows.py` 的 `frontmatter()` 掃描器**跳過所有縮排行**
→ YAML 合法樣式 `description:`（值空）後接縮排續行 → 掃描器拿到 `""`。
該 skill 因此 fallback 到「正文第一個非標題行」→ **purpose cell 靜默變成內文句子**。
全庫僅 1 例：`skills/browser-web-social/web-access/SKILL.md`
（`description:` 空值 + 2 行縮排中文）。
後果：index 的 purpose cell 從 frontmatter 原文（193 字）
變成 `在开始联网操作前，先检查 CDP 模式可用性：`
→ 語意補測抓出 **1 mismatch**（Pattern RRR 的補測機制成功運作）。
修法：新增 `_read_indented_scalar(text, key)` 處理此樣式；
**注意**：此樣式與 `description: |` block scalar 是**兩種不同的 YAML**，不可混用解析路徑。

## 修前 / 修後量測

| 項目 | 修前 | 修後 |
|---|---|---|
| index rows（checker 口徑） | 766 | 766 |
| `merge_index.py` `live_rows` | **767**（誤） | **766** |
| `merge_index.py` 重建 exit | 3（需 `--force`） | **0** |
| committed group rows api_key | 6/30/730 | **32/197/537**（與 index 一致） |
| index vs group rows 矛盾列 | **224** | **0** |
| purpose cell 語意 mismatch | **1**（web-access） | **0** |
| `> Previous:` 歷史條目 | **1**（8 條被清） | **9** |
| `Skill_Index.md.pre-merge-backup` | tracked in git | gitignored |
| `skill-index-check.py` | 7/7 ALL CLEAN | 7/7 ALL CLEAN（但這次是真的） |

## 未處理 / 待裁決

- **`frontend-design` 名稱碰撞**（延續第三輪）：root-level tree 已 archive 至
  `skills/.archive/frontend-design-2026-12-01/frontend-design-root-level/`，
  索引只留 `skills/design-frontend-visual/frontend-design/SKILL.md` 一列 →
  **本輪 Agent repo tree AMBIG 由 359 降至 358**（仍屬 `_dead-skills` / `*_revived` 歷史樹群組）。
  建議維持現狀。
- **Agent repo tree 仍有 358 AMBIG**：全部來自歷史復原樹（`_dead-skills` / `*_revived`），
  與 Hermes root（0 AMBIG）、OpenClaw tree（0 AMBIG）的差距是**結構代際差**，非本輪造成。
- **34 個 reference 未列入 SKILL.md 附錄**（上游基線同樣比例，延續）。
- **Vault 未做任何 commit**（21 個併發寫入者）。

## 本輪驗證口徑

```bash
python3 docs/.index-rebuild/generate_index_rows.py     # 766/766 api_key reused, 0 heuristic
python3 docs/.index-rebuild/merge_index.py              # exit 0, 766 rows, history 9 preserved
python3 ~/.hermes/skills/neat-freak/scripts/skill-index-check.py   # 7/7 ALL CLEAN
python3 ~/.hermes/skills/neat-freak/scripts/verify-patch.py        # MATCH / 8 sections
# 語意補測（Purpose cell ↔ frontmatter）：766 checked / 0 mismatch / 0 degenerate
# 投影一致性：index vs 03-rows-G*.md → path drift 0 / content diff 0
```
