# neat-freak 2026-11-16 16:00 UTC run — Pattern V（同名鏡像副本）

> 第二 run（同日）。04:00 UTC 那輪修了 `productivity/mail-triage`（Pattern HHH）並宣告修復；
> 本輪量測時 `neat-freak` 自己也 ambiguous 了 → 找到真正的復發機制。

## 觸發

```
Skill name collision for 'neat-freak': 2 candidates —
  /home/pigo/.hermes/skills/neat-freak/SKILL.md
  /home/pigo/.hermes/skills/productivity/neat-freak/SKILL.md
```

## 兩份的實際狀態

| 項目 | canonical `neat-freak/` | `productivity/neat-freak/` |
|------|------------------------|------------------------------|
| SKILL.md | 190,248 bytes / 2,687 行 | 181,299 bytes / 2,593 行 |
| 檔案數 | 118 | 114 |
| 獨有檔案 | 4 份 session reference | **0**（嚴格子集） |
| mtime | 2026-11-16 04:39 | **2026-11-12 16:18** |
| md5 | `904d436408addedbd8ca268e9880ffcb` | `d2f033419598efbe0b2b4e6a2e97693c` |

11-12 16:18:21–16:18:32 這 11 秒區間內，`references/skill-index-2026-11-12b-session.md` 與
`-2026-11-12c-session.md` 兩份同時被寫入 → 整樹 `cp` 鏡像的指紋，不是逐檔編輯。

## 根因

`productivity/neat-freak` 是 canonical 的**鏡像副本**，自 11-12 起變成定時炸彈：

canonical 每被更新一次（每次 neat-freak run 都會改 SKILL.md + references）
→ 鏡像落後 → 不再 byte-identical → `provably_same_skill()` 自動解析失效
→ `Ambiguous skill name` → cron 宣告該 skill 的 job 被 skip，**但 `last_status=ok`**（Pattern FFFF）。

11-13 的「覆寫成 byte-identical」處置本身就是製造這顆炸彈的動作；04:00 run 只修 `mail-triage` 單例，未修機制。

## 全域量化

- 檔案系統層掃描（排除 `.archive`/`.git`/`.hub`/`.curator_backups`/`.locks`/`__pycache__` + support dirs `references|templates|assets|scripts`）：
  **649 unique names / 36 組同名**
  - 9 組 byte-identical → loader 可自動解析（暫時安全）
  - **27 組內容不同 → 必然 Ambiguous**
- 逐一實測 loader（Hermes venv）：36 組中 **29 組實際回 `Ambiguous skill name`**
  （差異 2 組：loader 的 `pick_skill_candidate` 對某些同 tier 組合有 precedence 裁決）
- `find_all_skills()` → **668 skills / 668 unique names / COLLISIONS: 0**（loader 只認現存目錄，frontmatter name 解析與掃描有差異）

## 處置（零覆寫、零刪除）

1. 備份：`tar -czf ~/.hermes/cache/scratch/productivity-neat-freak-collision-20261116_1608.tar.gz -C ~/.hermes/skills/productivity neat-freak` → 314,146 bytes / 118 項目
2. 整棵移入 `~/.hermes/skills/.archive/productivity-neat-freak-20261116/`（`.archive` ∈ `EXCLUDED_SKILL_DIRS`）
3. 驗證：
   - `skill_view(name='neat-freak')` → `success: true`
   - 22 個 cron job 宣告的 13 個 skill（去重）→ **全部 OK，bad=[]**
   - `find_all_skills()` → 668 / 668 / 0 collisions
   - `neat-freak-hourly.sh` → 全綠
4. 新增守門腳本 `~/.hermes/skills/neat-freak/scripts/skill-collision-check.py`
   - 檔案系統層掃描，不依賴 loader（可在沒有 venv 的環境跑）
   - 輸出 identical / ambiguous 分組，ambiguous > 0 → exit 1
   - 自帶零刪除 remediation 說明

## 教訓

identical 只在「兩份 mtime 之後沒有任何一方被改」的期間有效。canonical 每天至少被改一次 →
**覆寫方案的保質期以小時計**。移出掃描路徑（`.archive/`）才是根治。

## 判斷 stale 方向的方法

| 指紋 | 類型 | 處置 |
|------|------|------|
| 整樹 mtime 落在同一秒區間 | 鏡像複製 | 移入 `.archive/`（本輪） |
| 個別檔案 mtime 較新且有獨有內容 | 上游改寫 | 兩版並存 + 人工裁決（Pattern HHH） |
