# 2026-12-20 06:00 CST run（第六十三 run，/home/x）— merge-back damage 第二波修復輪

## 總覽

PR #11（`17704488` + `7ee69a51`，皆 "merge origin/main into feat/validate-note-auto-prune, **conflicts: main wins**"，2026-12-19 20:46/20:54，00:31 隨 pull 落地）造成**四層回退**。Run 62 只修了 `skills/neat-freak/SKILL.md` 一層，其餘三層全部漏掉，本輪補齊。五個修復 commit 全部入 origin/main。

## 修復明細

### 1. Memory P0/P2 回退（`05eb907b`）

- `memory/P0-core.md` −120 行：Mojibake 偵測與修復段、Agent Repo Git 與憑證安全段、Canonical skill 樹兩條硬規則段全失。
- `memory/P2-30days.md` −11 行：清理狀態被改寫（2026-07-26 一次性事件 5 條复活、檔末 newline 消失）。
- **方向判定**：`17704488^1`（merge 前 feat 側）與 `~/.hermes/memory/` canonical **逐字節相同** → 現存 repo 版 = main 側回退，非 hermes 過期 → hermes → repo 回寫。
- **教訓**：前幾輪 neat-freak 記錄「P0/P2 IDENTICAL」被同一個 merge 推翻——**merge-back damage 的偵測不能靠上一輪的結論，每輪必須重新 md5/逐行比對**。

### 2. Skills workspace 落後 + missing ref（`f4c0edf5`）

`sync-check.py` DRIFT 確診（superset 測試：7 檔全部 canonical 領先、workspace 為嚴格落後副本）：

| 檔案 | 落後內容 |
|---|---|
| 4 份 July session refs + `skill-index-false-drift-2026-07-22.md` | 缺 2026-12-11 Pattern RRRR 更正區塊；false-drift 版仍 hardcoded `/home/pigo` 路徑 + pre-RRRR regex（`^\| [a-z0-9]`，GGGG 大寫漏算 bug） |
| `Readme.md` | Last updated 2026-07-14 vs canonical 2026-10-22；triggers 區缺「同步一下/整理文件/更新記憶/收尾」；一行截斷殘骸（`- **Age`） |
| `scripts/skill-index-check.py` | pre-RRRR regex（`[^\|]+\.md` vs canonical `[^\s\|]+\.md` 錨定第二欄路徑） |
| `references/skill-index-2026-12-20-session.md` | **MISSING**（run 62 的 session ref 只進 canonical，workspace copy 漏 restore） |

修後 `sync-check.py` → CLEAN；repo-root mirror（`Agent/neat-freak/`）rolling window 已含 12-20 ref，無需動作；openclaw ×2 只有 SKILL.md（in sync）。

### 3. Skill_Index.md 回退修復（`98c4acf2`）

- **症狀**：header 471 / actual 580 rows / 203 dangling——checker 三層全炸。
- **根因**：merge 兩側的 origin/main 索引本来就是 471 態（stale）；"main wins" 採納它。而 feat 側 `3b5aefa8`（12-17 08:53，daily-repo-start）的 **841 索引**被第二個 merge（`7ee69a51`，20:54）蓋回 471。
- **候選比較**（實測）：841 ⊋ 776（strict superset，+65 rows 全 live：daily-repo-start/pstack/gstack_YT_Skill 等）；841 與現行 Skill_Category.md（582，12-17 note「daily-repo-start added」）同期；776 = run 61 驗證態但為 841 子集 → **選 841**。
- **pi-compaction-enabler**：471 索引唯一 live 而 841 缺的 row（`docs/skills/pi-compaction-enabler/`，git tracked）→ 插回 Root-level 段（paper-read 與 pigo-ppt-style 之間，字母序）+ 四處口徑同步（Active 841→842、Root-level 210→211、Category Map 210→211、api 不需要 610→611）。驗證：path set = 841 set + {pi}、removed=0。
- **203 dangling 定性**：`a2d66c1b`（archive 440+ dead skills → `_dead-skills/`，含 yao-*）+ knowledge-vault 縮減（38→1 book-reading）——`git ls-tree origin/main` 實證共享 tree 已定態（skills/yao-* + knowledge-vault 僅 4 paths）→ 依 run 62 MMMM 先例**留 row 不砍**（ping-pong 防範）。Checker [1][2][4][5][6][7] 全綠、[3]=203 為已知狀態。

### 4. RRR purpose cell（`36adf5e4`）

x-note row：idx「bb-browser 抓 timeline」vs fm「CDP（cookies + Chrome profile）+ fx…」——frontmatter 經 merge/上游改寫，row 未隨動（RRR-2 上游事件常態）。PyYAML 回填 → **RRR 639/0**（checked=639 = 842 − 203 dangling）。

## 🔴 Pattern 候選：merge stat 的删除量是「全層檢查」的驅使信號

Run 62 的 merge-back damage 檢查只覆蓋 SKILL.md（因為有人回報/目擊了它），漏掉 memory/（−131 行）、docs/Skill_Index.md（841→471）、workspace 七檔。三個 merge 的 `--stat` 合計 **503,549 deletions / 14,774 files**——這樣刪除量的 merge，**觸及層必須逐層比對（memory/、docs/、skills/ 兩軌、references/），不能只查目擊層**。偵測指紋：「上一輪結論 IDENTICAL/ALL CLEAN」+「新 merge 落地」= 必須重測，不可沿續（與教訓 1 同源）。

## Gates（本輪實測）

| Gate | 結果 |
|---|---|
| sync-check.py | CLEAN（修後） |
| SKILL.md 五副本 | 修前 md5 全等 `91eb6171`（1,520 行）；附錄寫入後再同步重驗 |
| skill-index-check.py | [1][2][4][5][6][7] ✓ / [3] 203 dangling（已知狀態） |
| RRR | 639/0（x-note 修後） |
| Frontmatter | canonical 856/0 invalid；workspace 1,797 檔 1 invalid = `_dead-skills/guizang-material-illustration`（密封區，run 54 先例；live 區 0 invalid。總數 2000→1797 = merge 歸檔 440+ dead skills 所致） |
| Collision | 91 same-name / 81 AMBIG（持平） |
| Mojibake gate | 10,498 檔 0 hits |
| Cron output | −4 檔 / 658.2 KB（7 天保留） |
| Backup | `89c411611e6d` 03:00:42 ok → `hermes_2026-12-20_030018.tar.gz` 驗證在位（21 份 / 9.6 GB） |
| Vault | `e42871a10` 同步；`git-dangling-cleanup.sh` → fsck 零輸出（`07587c977` tree + `3cb8c803a`/`078624dc6` reflog-only objects 清除——40 檔內容已由 pigoserver2 `aba8cb377` absorb）；00-Inbox 3 常駐檔 |
| Memory | P0/P2 md5 對齊（4 檔 2 unique hashes）；P1 = MMMM 並陳沿續（零動作）；handoffs hermes-only = 0 |

## 其他

- **Competing push（Pattern LL 重演）**：`0054cfb7`（x-agent artifacts，06:13 他端推送）於本輪 push 時抵達 → rebase 乾淨（純 artifacts 新增 8 檔）→ push 成功。
- **常駐未處理**：`.vault-index/`（notes.db + .bak + rag/）untracked 且未進 `.gitignore`（run 62 起留 Pigo 裁決）；`_dead-skills/guizang-material-illustration` frontmatter invalid（密封區）。
