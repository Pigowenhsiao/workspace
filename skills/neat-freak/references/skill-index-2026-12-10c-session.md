# Skill Index Session — 2026-12-10 16:00 UTC（第四十四 run，本機 `/home/pigo`）

## 摘要
第三 run（今日 04:00 / 07:13 之後）。**本輪是「稽核稽核報告」輪** ——
不改任何索引內容，只驗證前兩輪的量測值是否可信。
結果抓到 **3 個「報告本身不準」的問題**（其中 1 個是連續三輪的錯誤數字），
以及 **1 個 Vault 側的真實事件**（orphan commit + 2 筆 staged deletion）。

## 本輪發現

### ★ Pattern OOOO：「AMBIG 數字」連續三輪報錯，且報錯方向是「自欺」
12-09b / 12-10 / 12-10b 三份 handover 都寫 Agent repo tree 為 `788/472/113/358 AMBIG`。
但 **472 − 113 = 359**，**358 在算術上不可能**。
本輪實測（同一支 `skill-collision-check.py`，md5 `f63fb252…`，三棵樹全等）：
| 樹 | unique | same-name groups | identical | AMBIG |
|---|---|---|---|---|
| 12-09 基準 `88c3fe876a` | 786 | 472 | 113 | **359** |
| 04:00 `076d15f1e4` | 786 | 472 | 113 | **359** |
| 07:13 `1a15c1da84` | 786 | 472 | 113 | **359** |
| 工作樹 | 788 | 472 | 113 | **359** |

→ **真值是 359，從 12-09b 起就是 359。** 04:00 輪宣稱「frontend-design archive 後
AMBIG 359 → **降 1**」是**誤讀**：archive 掉的是 `skills/frontend-design/`（root tree），
但 `frontend-design` 這個 **name** 仍由 `design-frontend-visual/frontend-design/` 與
`design-frontend-visual_revived/frontend-design/` 兩份**內容不同**的 SKILL.md 佔用
→ 它**從來就還是 AMBIG**，archive root tree 只是移掉第 3 個 copy。
→ 12-10b 輪把 358 當成基準寫進「較上輪 359 降 1」的敘述，**把一個沒發生的改善當成成果**。
**教訓：報告裡的「下降 N」必須能用同口徑重算驗證，不能只靠相減字面量。**

### ★ Pattern PPPP：collision scanner 的 EXCLUDED_PARTS 不含 `.agents` → 影子樹被算進來
`skills/.agents/skills/humanizer-zh/SKILL.md`（**gitignored**，`skills/.gitignore:40` 的
`.agents/` 規則）是 shadow tree，不是 canonical skill。
但 `skill-collision-check.py` 的 `EXCLUDED_PARTS` 只有 `.git/.github/.hub/.archive/
.curator_backups/.locks/.venv/venv/node_modules/site-packages/__pycache__/.tox/.nox/
.pytest_cache/.mypy_cache/.ruff_cache` —— **沒有 `.agents`**。
→ 掃描結果 unique names 在工作樹 = **788**、在乾淨 HEAD 樹 = **786**，
差額 2 個正是 `.agents` 影子樹 + `skills/follow-builders`（git submodule，`git archive` 不含）。
`humanizer-zh` 本身不造成 AMBIG（Hermes 端同名 skill 在 `.archive/` 內，已被排除）。
**後果**：unique 名稱數量會隨「本機剛好有什麼 shadow tree」浮動 → 不能當基準值。

### ★ Pattern QQQQ：index 允許同名 skill 兩列，但 loader 對同名會拒絕猜
`Skill_Index.md` 766 列中 **unique name 只有 729**，**36 個名字各出現 2～3 次**。
其中 3 組是**兩份都在 active tree**（真 loader 風險）：
- `aihot` → `skills/browser-web-social/aihot/` vs `skills/aihot/`
- `punk-avatar` → `skills/punk-skills/skills/punk-avatar/` vs `skills/punk-avatar/`
- `punk-cover` → `skills/punk-skills/skills/punk-cover/` vs `skills/punk-cover/`
其餘 33 組是 gstack 家族（`gstack/` vs `gstack/commands/gstack-*/`）與
`inbox-check` / `llm-wiki`(×3) / `note-update` / `baoyu-danger-x-to-markdown`。
**這是「索引口徑」與「loader 口徑」的結構性落差**：索引按「磁碟上有幾個檔」列，
loader 按「name 能不能唯一解析」載入。兩者都「對」，但合起來會產生
「索引說有 766 個 skill，實際用 `skill_view('aihot')` 會被拒絕」的局面。
**已確認無 cron 綁定到這 3 個 name**（`openclaw.json` 與 hermes cron 設定皆無 `aihot`/
`punk-avatar`/`punk-cover` 綁定）→ **本輪實務風險 = 0**，但仍需 Pigo 裁決是否收斂。

### Vault 事件（07:13 之後發生，非本輪造成）
1. **`git reset: moving to origin/main`**（reflog `HEAD@{0}` = `28e9e313d`）
   → 丟棄了 orphan commit **`97aab92b2`（feat(daily): 2026-12-10 晚報）**。
   **內容無損失**：orphan 的 `2026-12-10-晚報.md` 與 HEAD 版本 **md5 完全相同**
   （`1dc12251…`）；9 個「只在 orphan」的檔案在 HEAD 都只是**改了位置**（00-Inbox → 分類區），
   逐檔比對**內容無遺失**（60 檔抽驗：0 檔內容倒退）。
2. **2 筆 staged deletion**（工作樹 `D`）：
   - `08-Learning/01_AI-Agent/2026-12-08_llm-wiki_Khazix0918_100倍妄想Prompt與三模型協作工作流.md`
   - `08-Learning/03_Prompt-Context-Engineering/2026-12-08_llm-wiki_SUOHA_AI_土豆姐Lauren提示詞終極指南與12套大白話模板.md`
   兩者**皆可用 `git cat-file -e HEAD:<path>` 取回**（未失去），
   且**全 vault 無任何 index 指向這兩條路徑**（`00-Inbox/index.md` 與
   `LLM-Wiki-Index.md` 都沒有）→ **刪除不會製造死鏈**。
   第一筆疑似與 `08-Learning/04_AI-Engineering-Tools/2026-12-08_x-note_Khazix0918_213012_百倍目標與多模型驗證.md`
   同源（同 x status `2130126462825243134`），但 **md5 不同、篇幅 8,307B vs 3,459B** →
   **不是簡單重複**，刪除前需人工確認。
   第二筆 source `https://x.com/SUOHA_AI/status/2129810628533440681` **全 vault 無第二份**。

## 本輪實測值

| 項目 | 值 |
|---|---|
| Vault branch / ahead-behind | `main` / **2 ahead, 0 behind** |
| Vault 工作樹 | 86 untracked + 16 M + 7 R + 3 MM + 2 D + 2 A + 2 M |
| Vault stash | **3 筆完整保留** |
| `LC_ALL=C git fsck --full` | **19 dangling**（9 commit / 7 tree / 3 blob），**missing = 0** |
| 併發寫入者 cwd=Vault | **18 個行程**（chrome ×6 / omp ×5 / node / bash ×5） |
| 磁碟 | **78G avail (63%)** |
| 記憶三軌 | P0 **IDENTICAL**（`ab3f10a6`）/ P2 **IDENTICAL**（`1e301a99`）/ P1 **Pattern MMMM**（repo 46 行超集） |
| SKILL.md **五份** md5 | 全等 `134d0d67…`（**3,919 行**） |
| references | **151 × 3 棵樹** |
| `sync-check.py` | **CLEAN / exit 0** |
| `skill-index-check.py` | **ALL CLEAN (7/7)** / **766 rows** / 8 sections / api_key **32+197+537** |
| `verify-patch.py` | **MATCH** / 8 sections |
| **索引重建 round-trip**（隔離 `/tmp/nf-rt`） | `generate_index_rows.py` → 766/766 api_key reused、0 heuristic、8 group rows **與已提交版 byte-identical**；`merge_index.py` → **exit 0**、766 rows、`> Previous:` **9 條完整保留**、合併結果與現行 index **diff = 0 行**；重建後 checker 仍 **7/7 ALL CLEAN** |
| 語意補測（Purpose cell ↔ frontmatter） | 766 checked / **0 mismatch / 0 degenerate** |
| 投影一致性（index vs `03-rows-G*.md`） | path drift **0** / description diff **0** / api_key diff **0** |
| 雙向比對（disk ↔ index） | disk-only **0** / index-only **0** |
| **index 同名列** | 766 rows / **729 unique** / **36 個重複名** |
| collision | Hermes root **662/4/4/0** / OpenClaw tree **114/0/0/0** / Agent repo **788/472/113/359**（HEAD 樹 786/472/113/359） |
| mojibake | Vault **19,948 md / 0 hits** / Agent docs **181 md / 0 hits** |
| `nf-prefix-repair.py --plan` | 19,680 檔 / **0 needing repair** |
| `vault-link-audit.py` | **A=5**（12-02 歷史爭議）/ **B=0 / C=0** |
| OpenClaw cron | **7 個：5 ok / 1 skipped**（heartbeat empty-file，設計如此）/ 1 running（本次）/ 每日新聞 ok / Weekly Defrag ok |
| backup tarball | **7 份 / 765M**，最新 `hermes-backup-20261210_000053.tar.gz` |
| `Skill_Index.md.pre-merge-backup` | **仍在 gitignore**（`.gitignore:85`） |
| `> Previous:` 歷史 | **9 條完整保留** |

## 本輪修改
**索引內容零修改**（本輪刻意為「稽核輪」）。實際寫入僅：
- 本檔 `references/skill-index-2026-12-10c-session.md`（×3 棵樹同步）
- `memory/handoffs/neat-freak_2026-12-10c.md`
- `skills/neat-freak/SKILL.md` + `neat-freak/SKILL.md`（2 份鏡像）追加本輪附錄
- OpenClaw `AGENTS.md` 不需改（766 數字已正確）

## 未處理 / 待裁決
- **AMBIG 359**（真值，非 358）——仍全部來自歷史復原樹（`_dead-skills` / `*_revived` /
  `gstack.v1.1.0.bak`）；**3 組為 active-tree 真碰撞**（aihot / punk-avatar / punk-cover），
  但**無 cron 綁定** → 實務風險 0。
- **index 36 個同名列**（與 loader 口徑的結構性落差）。
- **Vault 2 筆 staged deletion** —— 需 Pigo 裁決保留或刪除（內容仍在 HEAD 可取回）。
- **Vault orphan commit `97aab92b2`** —— 內容已由 HEAD 覆蓋（md5 相同），無需復原。
- **兩個 repo 的 commit 全部未 push**（本 job 規則）。
- 32 個 reference 未列入 SKILL.md 附錄（上游基線同樣比例）。
- 全 vault 既有 path 型死鏈積壓。
