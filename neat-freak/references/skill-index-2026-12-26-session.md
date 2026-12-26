# Session 2026-12-26 06:00 CST — 第七十五 run（/home/x）

例行 run，五 Phase 全綠＋4 組修復。

## 修復

### 1. Vault：53 檔 x-note conflict markers 入庫（新 Pattern 候選：ZZZZZ 家族「marker commit」）
`6dc5e4c1d`（"merge origin/main and skip removed files"）把 **未解 conflict markers 直接 commit 進 main**——
53 檔 12-24/25 x-note 同時含 `<<<<<<<< HEAD:<舊路徑>` / `========` / `>>>>>>>> origin/main:<新路徑>` 三段式。
指紋：marker 是 **8 個 `<`**（非標準 7 個）且带 `HEAD:<path>` 後綴 → 路徑分歧型 rename/rename 衝突。
兩側路徑不同（HEAD 側 = 較細分類如 `01_AI-Agent/Agent-Workflow/`，origin 側 = 歸檔批量 `07_Business-Finance/`），
但 **HEAD 側 body 已含完整 frontmatter（CRLF）＋分類正確** → 取 HEAD 側。
處置：
- 53 檔取 HEAD 側（驗證：resolver 輸出與 HEAD marker 內側逐行相同，CRLF normalize 後 53/53）
- 53 檔 `location:` 欄位改寫為實際路徑（原值殘留舊分類，如 `05_Startup-Tech/`）
- 52 檔 back-link 統一為 `[[00-Inbox/index|index]]`
- **120 條 wikilink re-point**（15 個 index/MOC 檔指向舊分類路徑 → 實檔路徑；basename 0 ambiguous）
- 殘留死鏈 0、全 vault 0 marker、commit `04ebbff41` push 收斂 0/0、fsck 零輸出
- 教訓：**merge commit 的 `--stat` 大量 M 也可能是「marker 已入庫」**——ff-pull 後 `git status` 乾淨 ≠ 內容乾淨，
  conflict-marker 掃描必須是每輪 gate（本輪靠 `grep -rl '<<<<'` 抓到，53 檔全部 tracked 在 HEAD）。

### 2. Agent repo：mojibake gate ×21（commit `ae4c0d8f4`）
`mojibake-repair.py` 21 hits → `--apply` → 複測 0。全在 workspace-only 樹（matt-writing-research-lab、
nuwa-skill、ppt-master-v2、knowledge-vault 系、scientific-schematics）；canonical 側 0 hits（gate 掃四樹：
hermes skills / hermes-agent skills / profiles / Agent skills）。788/788 行對稱替換＝純 encoding 修復。

### 3. Skill_Index：upstream 新 row 未 bump derived counts（Pattern UUUUU 再現，commit `478b79754`）
`04312efeb`（algebrica-math-tutor，PR #20 windows 分支）只加 row 不改 header →
checks [1][2] 同報差 1（指紋吻合）→ 修 Summary 842→843、Root-level 211→212、Category Map、No-API 611→612。
[3] dangling 2 = 已知 MMMM（goal-style-workflow / self-evolution-executor `_revived` 版），不砍。

### 4. RRR：gstack_YT_Skill purpose cell 落後 frontmatter（commit `9df1da792`）
checker 7/7 全綠仍漏判（RRR-2 常態）→ PyYAML 回填 → RRR 841/0。

## 其他盤點

- **Agent repo**：ff 吸收 origin/main（PR #20 windows-pigow-local，13,686 files/+636K＝windows 分支 artifacts 批量）→ 收斂 0/0；
  merge-tree 預檢 0 衝突。
- **Memory**：P0/P2 md5 全等（`ab3f10a6`/`1e301a99`）；P1 = MMMM 並陳沿續（33 vs 46 行，雙向守門 block 齊全，零動作）；
  memory 雙向比對 hermes-only = 0、repo-only 27 檔皆歷史 union（7 月 handoffs 等，不刪）。
- **sync-check**：CLEAN；五副本 SKILL.md md5 全等 `a25c4c24`。
- **classifier**：true_diverge 39（持平區間）、superset 0。
- **collision**：686 unique / 91 same-name / 81 AMBIG 持平。
- **frontmatter**：856 + 1,297 檔 0 invalid。
- **cron output**：89 檔、max 50 < 500、0 檔 >7 天 → 免清理。
- **backup**：`hermes_2026-12-26_030018.tar.gz`（487 MB）已跑，21 份 / 9.6 GB。
- **Vault fsck**：零輸出。

## 教訓摘要

1. **`git status` 乾淨 ≠ 內容乾淨**——merge commit 可能把 conflict markers 當內容 commit 進去；
   marker 掃描（`grep -rl '<<<<'`）必須是 Phase 1 常規 gate。
2. **Marker 解選側的依據＝frontmatter 完整性**：HEAD 側有 CRLF frontmatter＋分類 location，origin 側 location 是裸檔名
   → HEAD 勝出；再用「resolver 輸出 == HEAD 內側」逐檔驗證，不靠目測。
3. **location 欄位腐蝕是 rename/rename 的後座力**：marker 解了，frontmatter 的 location 仍指舊分類 →
   需同步改寫（53/53）；index wikilink 同理（120 條）。