# neat-freak session — 2026-11-20 16:00 UTC（第二十七 run，本機 `/home/pigo`）

> 本 run 的另一台主機（`/home/x`）已在同日 18:00 CST 先跑一輪並推了 3 個 commit（`9f798495df` / `9d5befc7db` / `1de04bd488`）。
> 本輪開跑時 `Agent` repo = **behind 3 / ahead 4**。本輪已完整解決。
> 新 Pattern：**MMMM**（跨主機共用 repo 承載「工具是否存在」等**主機特定事實** → 遠端清理在本機是**錯誤事實**）

## Phase 1 — Vault Git Health

- `~/Documents/Pigo_Obsidian`：`origin/main...HEAD = 0/0`；working tree 僅 1 筆 untracked（`00-Inbox/2026-11-20_alert-research-heartbeat.md`）。
- `git config --get core.whitespace` → `cr-at-eol`（Pattern HHHH 修正持續有效）。
- `git fsck --full` → **5 dangling commit + 8 dangling tree**：
  - dangling commit 集合與 11-18 / 11-19 **完全相同**（`c75aa024e` / `c2c2623da` / `a0b7fd8b` / `47de2ee2b` / `31f037843`）
    → 期間**無新 dangling commit、無資料遺失，全部未刪**（零刪除原則）。
  - dangling tree 由 7 筆增為 8 筆 → 新增者為**另一台主機** 18:00 CST 的 `merge -s ours` 產物（該主機 session ref 記載 `60b6ee30`）。
- Vault 內仍存 **470 個 `git ls-files X-Notes/*` 檔案**（另一台主機 18:00 run 已移除**本機**搬入的 195 份重複副本，
  但遠端樹的 470 筆存量**未清理**）→ 仍是待 Pigo 裁決項。
- `12-Meta/vault-structure.md` 第 86 行確認裁決：**`X-Notes` 已於 2026-10-31 退役**，418 篇已遷入 `08-Learning`，
  **不再建立作者導向目錄** → 本機 `inbox-check` 的舊 routing table 屬**違規方**。
- **17 個 active writer**（`omp` ×5、`omp daemon` ×2、`bash` ×5、`ssh` ×2、`node` ×1 等）cwd 位於 Vault
  → 依既有規範本 run **不 stage / 不 commit / 不 push**。

## Phase 2 — Memory 三軌

- `~/.hermes/memory/{P0-core,P1-90days,P2-30days}.md` ↔ `~/Documents/Agent/memory/` 對應檔 `cmp` 皆 **exit 0**（byte identical）。
- ⚠️ **本輪唯一實質內容衝突就在記憶軌**（見 Pattern MMMM）：
  遠端 `9d5befc7db` 把 P1 的 Email / xurl / mail-triage 三段與 P2 的 2026-04 舊事**整段刪除**。
  本機實測顯示那些事實**全部成立** → **不予採納**，改以本機 canonical 覆寫並加守門註記。
- `memory/2026-11-19.md`（遠端新增）為 **0 bytes 空檔**，與既有 `2026-11-15.md` / `2026-11-16.md` 同型
  → 屬既存 repo 慣例（`a972ccd47b` 已建立此型），保留不動。

## Phase 3 — Skill 一致性 / 碰撞治理 / **Pattern LLLL 再發 + Pattern MMMM 新增**

**一致性（全部綠）**
- `sync-check.py`：canonical ↔ Agent **RESULT: CLEAN**（含 content consistency + repo-root copy + `__pycache__`）。
- `skill-index-check.py` → `OVERALL: ✓ ALL CLEAN`：Actual rows **760** / Header **760** / 8 sections 全對 /
  dangling 0 / purpose 腐蝕 0 / API key 32+193+535 / Skill_Category 582。
- `verify-skill-frontmatter.sh neat-freak` → `[OK] frontmatter verified: name=neat-freak`。

**Pattern LLLL 再發（跨主機 divergence ping-pong，第二次實證）**
- 遠端 `1de04bd488` **又把量測命令寫死 `/home/x/` 路徑**（本輪實測遠端檔內 `/home/x/` 出現 **9 處**，
  本機版為 **0 處**）→ Pattern LLLL 的「路徑寫死 → 每輪各改一次 → 每次 fetch 都 divergence」**結構性復發**。
- 遠端檔案同時**丟失 3 個 Pattern 段落**：`JJJJ` / `KKKK` / `LLLL` 在 origin/main 為 **0 次**、
  在本機 HEAD 為 2 / 2 / 3 次 → 遠端是**舊版 base + 少量追加**（2,782 行 vs 本機 3,040 行）。
  換言之，**若本輪只做 `git merge` 取 theirs，等於把三個 Pattern 的教訓刪掉**。

**處置（零刪除，內容層聯集）**
1. 備份 → `~/.hermes/cache/scratch/neat-freak-20261120-backup/`（5 份 SKILL.md 原文 + base/ours/theirs 三份 +
   遠端 11-20 reference + `local-vs-origin.patch` + `local-worktree.patch`）。
2. `git merge-tree --write-tree HEAD origin/main` → **exit 1、2 處內容衝突**（兩份 SKILL.md）→ 先試算再實機 merge。
3. `git merge --no-commit --no-ff origin/main` → 其餘檔案自動合併（記憶軌 + inbox-check + 11-20 reference）。
4. **SKILL.md 內容層聯集**：ours（本機 3,040 行，路徑已主機無關化）＋ theirs 的 `## 附：2026-11-20 第二十五 run 新增參考`。
   - ⚠️ **Pattern LLLL 步驟 5 再次命中**：`git merge-file --ours -p` 產出的結果 **與 ours 完全相同**
     （diff = 0 行）→ theirs 的 11-20 appendix **被整段吃掉**，只有手動比對才看得出來。
   - 處置：改以 **Python 顯式拼接**（ours.rstrip + theirs 的 11-20 尾段）→ 3,045 行。
   - 驗證：**Pattern 標記集合比對** → VVV 5 / HHHH 4 / JJJJ 2 / KKKK 2 / LLLL 3 / HHHH-1119 2 全數保留；
     `## 附：` 段落 46 個；4 個 session reference link 齊備；`/home/x/` = **0**。
5. **記憶軌不採納遠端刪除**：`git checkout origin/main -- memory/P1-90days.md memory/P2-30days.md`
   後立即 `cp ~/.hermes/memory/<file> memory/<file>` 覆寫回本機 canonical（兩步驟皆記錄）。
6. **在 P1 檔頭加「跨主機分歧守門」註記**（寫明本機實測值 + 刪除前必須本機實測的規則）。
7. 新增 **Pattern MMMM** 段落 → 3,093 行。

**inbox-check routing 根因修復（Pattern HHHH-1119 第三次實證的根因）**
- 遠端 `9d5befc7db` 已把 `Agent` repo 的 `skills/inbox-check/SKILL.md` 改為 content-first → **採納**。
- 但**本機 live canonical**（`~/.hermes/skills/productivity/inbox-check/SKILL.md`）**仍是舊 routing**
  （`X-Notes/{handle}/`）→ 只修 repo 不修 canonical = **本機下次跑仍會違規**。本輪同步修 canonical。
- 額外發現 **canonical 的 vault 路徑全面過時**：`Meta/states/sorter.md` / `Meta/user-profile.md` /
  `Meta/vault-structure.md` / `Meta/tag-taxonomy.md` → vault 早已遷到 `12-Meta/`（實測：`12-Meta/states/sorter.md`、
  `12-Meta/user-profile.md`、`12-Meta/vault-structure.md`、`12-Meta/tag-taxonomy.md` **皆存在**，
  `Meta/` 下只剩 `README.md` + `states/sorter.md`）→ canonical 內 **10 處 `Meta/` 引用全部修正為 `12-Meta/`**。
- `skills/inbox-check/README.md`（Agent repo）第 7 行同樣寫著舊 routing → 已修正。
- `~/.hermes/skills/.archive/inbox-check/references/vault-routing-patterns-20260621.md`
  是 SKILL.md 指向的 reference，內含完整舊 routing table（150 行）→ **加 STALE 警示 banner**
  （不刪內容：該檔的 git mv 語法仍有效）。
- 掃描確認：`vault-inbox-daily-synthesis` / `vault-git-sync` 內的 `X-Notes` 字樣屬**歷史觀察敘述**，
  非 active routing table → **不動**。

**碰撞守門**
- cron registry（`~/.hermes/cron/jobs.json`）**22 jobs / 全部 `last_status=ok`**，無 error / paused。
- 本輪 cron 宣告的 skill 全數可解析（`skill_view` 實測，`UNRESOLVABLE = []`）。
- `vault-inbox-daily-synthesis`（job `33741928dfc8`）與 `vault-git-sync`（job `421c65050d13`）**仍 live**。

## Phase 4 — Cron output retention
- `cron-output-cleanup.py` → 本輪無需清理（各目錄檔數均低於門檻）。

## Phase 5 — Hermes backup
- 每日 tarball `~/Documents/hermes-backups/hermes-backup-20261120_030039.tar.gz`（486 MB）已涵蓋 `cron/` 與 `.env`（Pattern WWW）。

## 教訓沉澱

1. **共用 repo 上「工具是否存在」是主機特定事實**，不是 repo 公共事實 → 遠端的「清理」在本機會是**錯誤事實**。
   這比 Pattern LLLL 的路徑衝突**更危險**：路徑衝突會在 merge 時炸出來，事實錯誤會**安靜地 merge 成功**。
2. **merge 後必須逐項驗證遠端「刪除類」變更的合法性** —— `git diff HEAD origin/main` 出現整段刪除時，
   先問「這些事實在**本機**還成立嗎」。本輪實測 himalaya / xurl / mail-triage cron 全部存在 → 遠端刪除全數拒採。
3. **`git merge-file --ours -p` 會安靜吃掉對方尾段**（本輪 diff = 0 行，完全看不出來）→ 必須用
   **Pattern 標記集合 + `## 附：` 清單**交叉比對，並在必要時改用**顯式 Python 拼接**。
4. **修 routing 規則要同時覆蓋 canonical**：只修 repo 副本 = 下次本機跑仍違規。canonical 與 repo 是兩個獨立載體。

## 附：2026-11-20 16:00 UTC run 新增參考

- 本檔即為 Pattern MMMM 的 session 記錄（見上）。
