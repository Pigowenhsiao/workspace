# Neat-freak session ref — 2026-12-23 06:00 CST run（/home/x，run 70）

## 結果摘要

例行 run，五 Phase 全綠，1 組實質修復（vault push 阻塞）。

- **Phase 1 Vault Git Health**：工作樹乾淨；fetch 發現 origin/main +1 commit（`6c943d5dd` finance-cron #66）→ merge（ort，零衝突，+1 檔）→ **push 被拒**（見下）。
- **Phase 2 Memory Sync**：P0/P2 md5 全等；P1 = MMMM 並陳沿續（12-13 起裁決，雙側守門 block 齊全）→ 零動作。
- **Phase 3 Skills Consistency**：sync-check CLEAN；SKILL.md 五副本 md5 全等 `6a7c2801`；classifier true_diverge 24 / superset 0 持平；frontmatter canonical 856 + workspace 1,797 檔 **0 invalid**；index-check 842=842 全綠（api 33/198/611）、[3]=203 dangling 為 MMMM 已知；mojibake gate 10,521 檔 0 hits。
- **Phase 4 Cron Output**：`cron-output-cleanup.py` −4 檔/203.4 KB（88→84 檔）；max 50 < 500。
- **Phase 5 Backup**：03:00 已跑（`hermes_2026-12-23_030018.tar.gz` 487 MB，21 份）。

## 🔴 本輪主修復：GitHub 100MB 上限阻塞 push（新 Pattern 候選）

**症狀**：`git push origin vault-slim-20261221` 連續被 pre-receive hook 拒絕：
`GH001: Large files detected` — `12-Meta/generated/audit-wikilinks-2026-08-08.json` **104.33 MB > 100 MB**。

**根因序列**：
1. `d118c68e4`（12-23 00:24 audit-wikilinks refresh）把該檔從 91.6 MB 撐到 **104.33 MB**——vault  grows 使 audit 報表同步膨脹。
2. 該檔是 **tracked**（`git ls-files` 有）且 `.gitignore` 已有 `12-Meta/generated/`（Pattern AAAAAAA 教訓：混合目錄 ignore 不影響已 tracked 檔，但 push 檢查仍命中 history blob）。
3. **關鍵誤判點**：`rm --cached` + commit 只清 tip tree，**push 檢查的是 pushed commits 的完整 object set**——history 中 `d118c68e4`/`fbc7ceede`/`3e6137c45` 仍含 104MB blob → 仍被拒。
4. 真正修法：`git filter-branch --index-filter 'git rm --cached --ignore-unmatch <path>' --prune-empty -- 6d735181c..HEAD`（range 限定在 ahead commits，避開整棵 8,691-commit 歷史全掃）→ 10 分鐘完成，refs 重寫後 push 成功（`6d735181c..690c1d17d`）。

**教訓（Pattern 候選：audit-wikilinks refresh 的檔案膨脹會週期性撞 GitHub 上限）**：
- `12-Meta/generated/audit-wikilinks-*.json` 每次 refresh 都整體重寫（2.2M 行 diff），vault 檔案數 +95 x-notes 就讓它 +12.7MB。**下一次撞限可預期**（audit 報表隨 vault 線性成長）。
- 處置優先序：① `rm --cached`（若只在 tip）→ ② range-limited `filter-branch --index-filter`（若在 history 且 range 小）→ ③ LFS migrate（最重）。**不要**直接 reset 歷史——merge 結構會炸。
- **驗證指紋**：push 前用 `git rev-list --objects <range> | git cat-file --batch-check` 預掃 >100MB blob，比等 pre-receive 拒絕快（本輪 range 掃描實測 <5s）。
- filter-branch 後必做：`update-ref -d refs/original/...` + `reflog expire` + `gc --prune=now`（本輪 gc 後 fsck 零輸出）。

## 其他量測

- dangling tag `8a68e833`（`vault-rebuild-preflight-74a43ee65`）指向歷史 commit、2,785 revs 可達 → 非孤立，保留。
- Vault 分支 `vault-slim-20261221` 現已推送同步（HEAD `690c1d17d` = merge origin/main + 本輪 untrack commit + filter-branch 重寫）。
- Agent repo：0/0 同步、工作樹乾淨。
- collision/RRR 等 gates 沿續上輪狀態（本輪無索引變更）。
