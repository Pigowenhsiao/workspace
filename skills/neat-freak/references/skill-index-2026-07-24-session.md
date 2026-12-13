# Skill Index — 2026-07-24 Session
> ⚠️ **2026-12-11 更正（Pattern RRRR）**：本檔記載的 row-count regex
> （形如 `re.match(r'^\| [A-Za-z0-9]', l) and 'SKILL.md' in l`）**是錯的** ——
> 它會把 **Category Map 的說明列**算成資料列（該列字面含 `SKILL.md`）→ count 多 1 → 假 drift。
> 正確口徑：`re.match(r'^\| [^|]+\| [^\s|]+\.md\s+\|', l)`（錨定「第二欄是路徑且以 .md 結尾」）。
> 詳見 SKILL.md 的 Pattern RRRR。**本檔其餘內容保留為當時的歷史記錄。**

## 口徑狀態

| 口徑 | 數值 |
|------|------|
| Header 宣告 | 460 |
| 實際 rows | 469 |
| Drift | +9（落後） |

## 發現：Pattern AA 部分迴歸

**Header-level 口徑**：仍準確——正確捕獲 460 vs 469 的 +9 drift。

**Per-section drift**：4 個 section 仍有報告差異，研判是 `skill-index-check.py` 的 `check_per_section_drift()` regex 未完全適配 pipe-table format（`| name | path | description |`），而非真正的 drift。

### 獨立驗證（不走 script）

```python
# pipe table format count
actual = [l for l in content.split('\n') 
          if re.match(r'^\| [a-z]', l) and 'SKILL.md' in l]
# Result: 469 rows
```

## 修復動作

- **ahead-only**: 1 commit (memory sync) → 已 push
- **Remote divergence**: 已 pull --no-rebase → 解決 → 已 push
- **x-note session-learnings**: `skills/x-note/references/session-learnings-20260724.md`（零產出，資訊性）→ 已 commit + push
- **Pattern AA regression**: 已寫入腐蝕圖譜

## Canonical vs Workspace Content Diff

所有 44 個 references/ + 4 個 scripts/ 全部完全一致，無需 restore。

## 備註

Skill_Index.md drift（460 vs 469）累積自 2026-07-23 rebuild 以來新增的 9 個 skills，下次 rebuild 時一併修正是合理做法（而非每次增刪一個就修一次 header）。
