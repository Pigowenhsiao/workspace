# skill-index-2026-12-19h-session.md — 第六十三 run（/home/pigo，17:45 UTC）

> neat-freak 排程 run。**上游 merge-back damage 體檢 + 選擇性吸收輪**。
> 上游 `/home/x` 完成 run 61／62，但其 `origin/main` 被 Agent-repo PR #11 merge 回捲 6 檔。

## Phase 0 — Canonical self-check（全綠）

- `sync-check.py` → **CLEAN**（exit 0；含 5th copy 檢查、`__pycache__` 檢查、repo-root mirror）
- `skill-index-check.py` → **ALL CLEAN (7/7), 769**（Summary／header／per-section／dangling／purpose／API-key／category 全 ✓）
- `rrr-purpose-check.py` → **checked=769 / mismatches=0**
- `skill-collision-check.py` → **unique 660／same-name 4／identical 4／AMBIGUOUS 0**
- mojibake gate（canonical 口徑）→ **14,344 檔 0 hits**
- cron output cleanup → **0 檔待清**；backup **7 份**（上限 7）

## Phase 1 — Vault 開盤：乾淨

- `main` ff → `629ede38e`（run 62）；**`00-Inbox` ＝ 3 常駐檔**（index／log／STATUS_ALL）→ 已歸零
- conflict-marker 全 vault 掃描（14,253 md）→ **0 檔真衝突**
- open PR **0 個**；stash 5 筆皆他程序 WIP（未動）
- 本機 `aba8cb377`（12-19 16:50 triage 40 檔）**已在 `origin/main` 祖先鏈**
  → 上游 run 62 的「theirs wins」裁決與本機成果一致，**無待合併分歧**

## Phase 2 — 🔴 新 Pattern CCCCCCCC：上游 merge-back damage

`78406130c6`（merge PR #11，first parent `471bd67563`）回捲 6 檔：

| 檔案 | 損傷前 | 損傷後 | 實測影響 |
|---|---|---|---|
| `docs/Skill_Index.md` | 841 rows／841 header（對自身 tree 死鏈 0） | 580／471 | DRIFT −109、3 section 偏移、對自身 tree 死鏈 203 |
| `docs/STATUS_ALL.md` | 2,443 行／70 條 | 190 行／13 條 | **58 條 STATUS 蒸發** |
| `skills/neat-freak/SKILL.md` | 1,516 行 | 1,411 行 | 整體回捲（上游 run 62 已自行修復） |
| `skill-index-check.py` | `^\&#124; [^\&#124;]+\| [^\s\&#124;]+\.md\s+\` | `^\&#124; [^\&#124;]+\| [^\&#124;]+\.md\s+\` | **Pattern RRRR regex 回捲** |
| `false-drift-2026-07-22.md` | 含 RRRR 註記 | 註記被刪 | 假 drift snippet 復活 |
| 4 份 07-2x／07-3x ref | 含 RRRR 警告 | 警告被刪 | 同上 |

**核心教訓：「conflicts: main wins」不等於「main 的版本被保留」** —— merge 取的是**舊分支側**。

### Pattern RRRR 回捲的雙重傷害（實測）

- 上游 `false-drift-2026-07-22.md` 內嵌 snippet 回到舊 regex `^\| [a-z0-9]`
  → **rows=767 vs header=769（diff=2）＝假 drift**
- 上游 `skill-index-check.py` 同步回捲成寬鬆 regex
  → 對上游自身 index 報 **580／471／DRIFT −109／580 dangling**
  → **假 CLEAN 與真 DRIFT 同時存在**（寬鬆 regex 讓 dangling 檢查命中 0 路徑，與真實 203 死鏈矛盾）

### 四口徑分離量測（跨主機可比）

| revision | rows | header | sectionOff | danglingVsOwnTree |
|---|---|---|---|---|
| `3b5aefa8d8`（損傷前） | 841 | 841 | 0 | **0** |
| `25d3b6fde2`（run 53） | 776 | 776 | 0 | 203 |
| `17704488c7`／`7ee69a5184` | 561／580 | 471 | 3 | 203 |
| `origin/main`（損傷後） | 580 | 471 | 3 | 203 |

> `danglingVsOwnTree` ＝ 對**該 commit 自身 `git ls-tree`** 的死鏈數，**不依賴磁碟**。
> 對磁碟量會混進主機特定噪音（本機 1,589 個 SKILL.md ≠ 上游樹）。

## Phase 2.5 — 選擇性吸收

**吸收**：2 份上游 session ref（12-19／12-20）＋ SKILL.md 附錄（上游 1,520 行對本機 1,512 行為**純超集，零 `<` 行**）
＋ 本輪 `12-19h` 條目 → **1,530 行**；5 副本 md5 全等 `8c218e90`；references canonical/workspace **181**。

**拒絕吸收**：`docs/Skill_Index.md`、`docs/STATUS_ALL.md`、`skills/neat-freak/SKILL.md`、
`skill-index-check.py`、`false-drift-2026-07-22.md`、4 份 07-2x·07-3x ref。

> ⚠️ **不能整包 pull 上游 SKILL.md** —— 它會連帶引用受損的 script 與 ref。

## Phase 3 — 記憶三軌 + 雙向集合比對

- `P0-core.md` md5 `ab3f10a6` **IDENTICAL**；`P2-30days.md` md5 `1e301a99` **IDENTICAL**
- `P1-90days.md` **MMMM 並陳沿續**（hermes 1,965 B `4448516e` vs repo 2,916 B `707289ed`）→ 不動
- **memory/ 雙向集合比對：hermes-only ＝ 0（無缺口）**；repo-only 95 檔為歷史 union（不刪）

## Phase 4 — 健康度

- cron output cleanup → **0 檔待清**（< 7 天門檻內；腳本為唯一口徑）
- backup **7 份**，最新 `hermes-backup-20261219_000008.tar.gz`（116 MB）

## 本輪實際修改

| 位置 | 修改 | 狀態 |
|---|---|---|
| Canonical skill | 2 份上游 ref ＋ 附錄 ＋ 本輪 `12-19h` | 不進 git |
| Agent repo | 同上（path-limited） | 待 commit |
| OpenClaw workspace | 同上（path-limited） | 待 commit |
| Vault | **零變更**（僅 ff pull） | `629ede38e` |
