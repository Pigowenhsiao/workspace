# Neat-Freak Run 75 Session Reference — 2026-12-25 16:00 UTC（/home/pigo 側）

<!-- project: github.com/Pigowenhsiao/workspace -->

例行 run（cron `31f0439f-532f-4e3e-8e14-38d4a82aadd1`，neat-freak daily sync）。
**本輪特色：跨主機 ref 檔名撞名首次出現並被解決（Pattern CCCCC 新變體）＋ 上游 curator.py 第 5 輪拒絕吸收。**

## Phase 0 — Canonical self-check（全綠）

| 檢查 | 結果 |
|---|---|
| `sync-check.py` | **CLEAN**（exit 0；寫入後複驗仍 CLEAN） |
| `skill-index-check.py` | **ALL CLEAN (7/7)**，769 rows（api 33/198/538 全對）、per-section 8/8 綠、Category 自洽 582=582 |
| `rrr-purpose-check.py` | checked=**769** / mismatches=**0** |
| `skill-collision-check.py` | unique 658 / same-name 4 / identical 4 / **AMBIGUOUS 0** |
| mojibake gate | canonical **3,139 檔 / 0**（merge 後複驗 3,140 / 0）、Agent repo `docs/` **181 檔 / 0** |
| frontmatter 可解析性 | `~/.hermes/skills` **1,218 / 14 invalid**（14 筆**全在 `.archive/`**，live = **0**）、Agent repo `skills` **2,110 / 0**、OpenClaw workspace `skills` **120 / 0** |
| `classify-skill-diff.py` | true_diverge **4**、ws_superset 0、canon_superset 0（持平） |
| `cron-output-cleanup.py` | **4 檔 / 105.0 KB** |

> frontmatter 計數口徑修正：舊 run 記「662 / 1,588 / 114」，本輪實測為 **1,218 / 2,110 / 120**（舊口徑只數特定子目錄）。**新口徑已含 `.archive/`**；`.archive/` 內 14 筆 invalid 全為 alias 掃描器誤報（`ScannerError ... alias`），live tree 為 0。

## Phase 1 — 上游進展

- 上游 `origin/main` 由 `262b9b8ebf` → **`f0f0a4f23e`**（**+5 commits**）；本機落後 **288**、領先 **9**
- 新 commits：`f0f0a4f23e`（run 74 session ref + SKILL.md appendix sync）、`abd836d3f9`（frontmatter ×3）、`ee463efb3d`（RRR purpose cell ×2）、`f36ace52ab`（移除 stale duplicate row）、`927e842782`（x-agent Windows opt-in）
- 上游 16 個 scripts **全 byte-identical（16/16）**
- refs 上游 **196** vs 本機 **200** → 上游獨有 **0**、本機獨有 4（12-21c/12-22c/12-23c/12-23d）
- 上游 196 檔 refs 中 **195 檔 byte-identical**、**1 檔不同**（即撞名檔，見 Phase 2）

## 🔴 Phase 2 — **新 Pattern：跨主機 ref 檔名撞名（首次出現，已解決）**

兩台主機在**同一天、同一輪號**各自建立了**同名** session ref，但**內容完全不同**：

| 檔名 | 來源 | 大小 | md5 | 內容 |
|---|---|---|---|---|
| `skill-index-2026-12-25-session.md` | 上游 `/home/x` | 2,844 B | `86a925c4` | 第七十四 run（/home/x），五 Phase 全綠＋3 組修復 |
| `skill-index-2026-12-25-session.md` | 本機 `/home/pigo` | 12,708 B | `9f0154d0` | 第七十四 run（/home/pigo），SKILL.md 3-way union no-op ＋ timeout 結論推翻 |

**撞名根源**：兩台主機的 run 編號是**各自獨立遞增**的（`/home/x` 的 run 74 ≠ `/home/pigo` 的 run 74），
但 ref 檔名只用日期 + 輪次，**沒有主機前綴**。

**解決方式（採用既有 `c`/`d` 後綴慣例）**：
- 本機側檔名 → **`skill-index-2026-12-25c-session.md`**（保留原內容 md5 `9f0154d0`，逐 byte 不變）
- 上游側檔名 → 維持 **`skill-index-2026-12-25-session.md`**（md5 `86a925c4`）
- 兩者內容**都完整保留**，僅檔名分離；SKILL.md 內引用同步更新

**既有慣例佐證**：refs 中 `12-21b`（上游）／`12-21c`（本機）、`12-22b`／`12-22c`、
`12-23b`／`12-23c`／`12-23d` 皆為同一模式（上游用無後綴或 `b`，本機用 `c`/`d`）。
**本輪是首次撞到「上游無後綴 + 本機已有無後綴」的直接對撞**。

**新規則（升級為強制）**：
> **跨主機 session ref 檔名必須先做全域撞名檢查再寫入。**
> 寫入前必查：`ls ~/.hermes/skills/neat-freak/references/<name>` **且** `git show origin/main:skills/neat-freak/references/<name>`
> ——兩者皆存在且 md5 不同 → 必須改名（沿用 `c`/`d` 後綴），**不可覆蓋任一方**。

### ✅ SKILL.md 3-way union（本輪實際有合併）

| 項目 | 結果 |
|---|---|
| body（附錄前） | 上游僅 line 441 `打字員隻會` 與本機不同；修正後 **逐 byte 一致** |
| 上游獨有附錄 | **1 段**：`## 附：2026-12-25 18:00 CST run 新增參考`（772 chars）→ **已吸收** |
| 本機獨有附錄 | **5 段**（12-21c／12-22c／12-23c／12-23d／12-25 04:00 UTC）→ **逐 byte 保留** |
| 附錄總數 | 123 → **124**（上游 119 全數存在） |
| conflict marker | **0** |
| 本機尾段 | 逐 byte 保留（僅 1 處引用改名） |
| 合併後 | **1,663 行**，md5 **`3dc13926`**，**5 副本 md5 全等** |

## 🔴 Phase 3 — 上游 `x-note/bin/curator.py` API 蒸發**連續第 5 輪未修**

| 指標 | 上游 `f0f0a4f23e` | 本機 HEAD |
|---|---|---|
| 行數 | **432**（與 run 74 **完全相同** → 檔案本輪零變動） | 927 |
| md5 | `f5774cc2`（與 run 74 相同） | `fa9282fa` |
| 8 個公開 API | **✗ 仍缺 7**（僅 `selected_model` 在） | ✓ 全齊 |

可執行驗證（非目測）：`git archive origin/main skills/x-note` 解到 `/tmp/nf75_shadow` 影子樹後實跑 import
→ **`*** IMPORT FAILS: ImportError cannot import name 'classify_with_llm' from 'curator'`**
→ 上游 `inbox_check.py:32` 為**無保護 import** → 該 tree 上直接崩潰。

**本輪處置：拒絕吸收**，`skills/x-note/bin/curator.py` 維持 HEAD（927 行、8 API 齊全）**零變更**。

**本輪新觀察（強化 run 74 教訓）**：上游該檔**本輪零變動**（432 行／md5 `f5774cc2` 與 run 74 完全相同）。
→ 進一步確認：**判定缺陷是否修復要以 symbol 集合比對為準；「檔案變動」與「檔案不變動」都不能代替 symbol 比對。**

## 🟡 Phase 3.2 — 上游 `打字員隻會` 單字元腐蝕**連續第 5 輪未修**

上游 line 441 仍是 `打字員隻會`（應為 `只會`）。本機 5 副本自 run 68 已修好。
本輪**已吸收上游 SKILL.md**，但僅吸收**附錄區塊**（body 逐 byte 一致、line 441 未被帶回來）→ **live corruption 未回歸**。
合併後 5 處 `打字員隻會` **全在附錄敘述內**（引用該字串作為歷史紀錄），line 441 為 `打字員只會`（正確）。

## ✅ Phase 3.5 — 吸收上游 `x-agent` Windows opt-in（`927e842782`）

上游新增 Windows 支援（`XAGENT_ALLOW_NONPOSIX=1` opt-in escape hatch）：

| 檔案 | 變更 |
|---|---|
| `skills/x-agent/scripts/safe_note_write.py` | `PLATFORM_NAME != 'posix'` 守衛加 `XAGENT_ALLOW_NONPOSIX=1` 條件；`os.fchmod` 加 `hasattr` guard |
| `skills/x-agent/scripts/private_runtime.py` | `os.name!='posix'` 守衛加同樣 opt-in 條件 |
| `skills/x-agent/artifacts/qa_result_2026-12-24.json` | 新增 QA 證據（82 created / 8 sampled / **8 PASS** / 0 FAIL，verdict `pass`） |

**驗證**：`py_compile` 通過；`PLATFORM_NAME = posix` 實測匯入正常（**Linux 路徑行為完全不變**）；
artifact JSON 可解析且與上游 byte-identical。

**為何這次可安全吸收**：與 curator.py 不同 —— 這是**平台守衛的加法式放寬**（posix 行為不變），
且上游附 QA 證據；無 API 蒸發風險。

## ✅ Phase 4 — 記憶三軌

- `P0-core.md` md5 `ab3f10a6` **IDENTICAL**
- `P2-30days.md` md5 `1e301a99` **IDENTICAL**
- `P1-90days.md` **MMMM 並陳沿續**（hermes 36 行 md5 `4448516e` vs repo 46 行 md5 `707289ed`）→ repo 為超集 → **不動**
- `memory/` 雙向集合比對：**hermes-only = 0**、repo-only = 14（歷史 union）、shared 3

## ✅ Phase 5 — Vault（實際變更 = 零）

- `origin/main` = **`2522cf84`**（本輪期間上游又推進 1 commit：Add news update 2026-12-26）；本機落後 **1**、領先 **0**
- 全 vault **14,524 md**，conflict-marker **0 檔真衝突**；`00-Inbox/` 3 常駐檔（index／log／STATUS_ALL）
- `git fsck --full` → **1 dangling blob**（run 74 基線 23 blob／37 commit／1 tag／53 tree → 大幅收斂，
  對應上游 12-25 `chore(git): reset vault history to clean main epoch 2026-12-25` 的歷史重置）
- `.git/gc.log` 不存在；stash **0 筆**（run 74 為 6 筆，已隨上游歷史重置清空）
- open PR **1 個**（#94「sync Windows local vault changes」，+48,063／−986）→ 未介入
- 本機工作樹僅 4 項變更（`00-Inbox/index.md`、LLM-Wiki status 檔 ×2、1 個 untracked 筆記）→ **未觸碰**

### 🟡 Phase 5.2 — 上游 `docs/STATUS_ALL.md` 損傷**連續第 5 輪未修**（58 條蒸發）

| 版本 | `# STATUS` 條數 | 行數 |
|---|---|---|
| 上游 `origin/main` | **13** | 190 |
| 本機 `docs/STATUS_ALL.md` | **71** | 2,458 |

→ 仍缺 **58 條**，自 run 68 首次發現起**連續 5 輪未被上游修復**。本輪**未動**（跨主機寫入需授權）。

### 🟡 Phase 5.3 — 上游 `docs/Skill_Index.md` 口徑差異（842 vs 769）**本輪已分類**

本輪首次對 91 列差異做**雙向磁碟實測分類**：

| 分類 | 數量 | 驗證方式 |
|---|---|---|
| 上游獨有 91 列 | **在上游 tree 全部存在（91/91）**，但在本機磁碟 **0/91 存在** | `git cat-file -e origin/main:<path>` + `os.path.exists()` |
| 本機獨有 18 列 | **在上游 tree 0/18 存在**，但在本機磁碟 **18/18 存在** | 同上 |

→ 判定：這是**兩台主機各自持有不同的 skill 集合**，**不是索引腐爛**，也不是 merge-back damage。
→ 直接寫回任一側都會**抹掉另一側的真實 skill**（寫上游會刪掉本機 18 個 skill 的索引列；
寫本機會抹掉上游 91 個 skill 的索引列）。
→ **因此本輪維持不動**，這是口徑差異而非缺陷；**須靠 skill 集合收斂（非索引合併）才能解決**。

> 另註：`ppt-master` 的 path 在兩側不同（本機 `skills/pptx-posters/ppt-master-v2/` vs 上游 `skills/ppt-master-v2/`），
> `vault-knowledge` 的 purpose cell 本機**已是**上游修好的 Telegram 版 → 上游 `ee463efb3d` 的 RRR 回填對本機**無增量**。

## ✅ Phase 6 — cron 狀態

| job | 狀態 |
|---|---|
| neat-freak daily sync | ok（本輪） |
| heartbeat-main | skipped（正常，`empty-heartbeat-file`） |
| 研究心跳 — 每日美股+台股 Loop | ok |
| finance-cron post-market | ok |
| Memory Dreaming Promotion | ok |
| Weekly Vault Defrag + Git Sync | ok |
| **每日新聞摘要 00:00** | **error，consecutiveErrors = 9**（持平），`lastDurationMs = 903,379`、`timeoutSeconds = 900` |

## ✅ Phase 6.2 — RSS 來源健康檢查（本輪實測，5 個全 200）

| 來源 | HTTP | 大小 | 耗時 |
|---|---|---|---|
| The Verge | 200 | 58,448 B | 0.28 s |
| HN（hnrss.org/newest） | 200 | 16,481 B | 1.16 s |
| CNBC | 200 | 20,722 B | 0.52 s |
| BBC World | 200 | 20,308 B | 0.46 s |
| www.thedrive.com/the-war-zone/feed | 200 | **641,846 B** | 0.84 s |

→ 全部可達；**thedrive 的 641 KB 仍是最大單檔**（run 74 的建議仍未執行）。

## 本輪實際修改

| 位置 | 修改 | Commit |
|---|---|---|
| Canonical `~/.hermes/skills/neat-freak/` | SKILL.md 1,657 → **1,663 行**（md5 `3dc13926`）；`references/skill-index-2026-12-25-session.md` 改為上游內容（`86a925c4`）；新增 `references/skill-index-2026-12-25c-session.md`（本機內容 `9f0154d0`）；新增 `references/skill-index-2026-12-25d-session.md`（本檔） | 不進 git |
| `~/Documents/Agent/skills/neat-freak/` ＋ `neat-freak/` mirror | 同上（sync copy） | `8202d3b032` |
| `~/.openclaw/workspace/skills/neat-freak/` ＋ `neat-freak/` mirror | 同上 | `63ed40c` |
| `~/Documents/Agent/skills/x-agent/scripts/{safe_note_write,private_runtime}.py` | 吸收上游 Windows opt-in | `8202d3b032` |
| `~/Documents/Agent/skills/x-agent/artifacts/qa_result_2026-12-24.json` | 新增上游 QA 證據 | `8202d3b032` |
| `~/Documents/Agent/skills/x-note/bin/curator.py` | **零變更**（第 5 次拒絕吸收上游損壞版） | — |
| `~/Documents/Pigo_Obsidian/`（Vault） | **零變更**（僅 fetch + 讀取） | — |

**5 副本 SKILL.md md5 全等 `3dc13926`（1,663 行）**；`12-25-session.md` 5 副本 md5 全等 `86a925c4`；
`12-25c-session.md` 5 副本 md5 全等 `9f0154d0`；寫入後 `sync-check.py` 複驗 **CLEAN**；無真 conflict marker。

## 產出

- 本檔：`references/skill-index-2026-12-25d-session.md`（5 副本 md5 全等）
- 交接檔：`memory/handoffs/neat-freak_2026-12-25_1600.md`
