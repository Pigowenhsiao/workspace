# Neat-Freak Run 76 Session Reference — 2026-12-26 04:00 UTC（/home/pigo 側）

<!-- project: github.com/Pigowenhsiao/workspace -->

例行 run（cron `31f0439f-532f-4e3e-8e14-38d4a82aadd1`，neat-freak daily sync）。
**本輪特色：上游 Windows 分支大爆發（PR #20/#21，198 檔 x-agent + 171 檔新檔）首次做「逐檔 symbol 集合比對」分流**
**＋ 新 Pattern：symbol 集合是「必要非充分」條件（行為／安全守衛退化必須另外判定）。**

## Phase 0 — Canonical self-check（全綠）

| 檢查 | 結果 |
|---|---|
| `sync-check.py` | **CLEAN**（exit 0；5 副本 SKILL.md md5 全等 `31c400e4` / 1,666 行） |
| `skill-index-check.py` | **ALL CLEAN (7/7)**，769 rows（api 33/198/538 全對）、Category 自洽 582=582 |
| `rrr-purpose-check.py` | checked=**769** / mismatches=**0** |
| `skill-collision-check.py` | unique 658 / same-name 4 / identical 4 / **AMBIGUOUS 0** |
| mojibake gate | canonical **3,142 檔 / 0**、`hermes-agent/skills` 416 / 0、`profiles` 3,739 / 0、workspace skills 422 / 0、Agent repo `docs/` 181 / 0 |
| frontmatter 可解析性 | `~/.hermes/skills` **900 / 14 invalid**（14 筆**全在 `.archive/`**，live = **0**）、Agent repo `skills` **1,589 / 0**、workspace `skills` **114 / 0** |
| `classify-skill-diff.py` | true_diverge **4**、ws_superset 0、canon_superset 0（持平） |
| `cron-output-cleanup.py` | **15 檔 / 586.0 KB** |

## Phase 1 — 上游進展（本輪最大量）

- 上游 `origin/main` 由 `f0f0a4f23e` → **`1b39b4773f`**（**+17 commits**）；本機落後 **305**、領先 **12**
- 上游吸收 **PR #20 / PR #21（windows-pigow-local-20261225）**：x-agent 129 檔變更（**+74,735 / −661**）、x-note/llm-wiki 新增 **171 個新檔**
- 上游 neat-freak 16 個 scripts **全 byte-identical（16/16）**
- refs 上游 **197** vs 本機 **202** → 上游獨有 **1**（`skill-index-2026-12-26-session.md`）、本機獨有 **6**（12-21c/12-22c/12-23c/12-23d/12-25c/12-25d）
- refs 交集 **196 檔全 byte-identical**（diff 0）

## Phase 2 — SKILL.md 3-way union（上游 1 段附錄 + 本輪 1 段）

| 項目 | 結果 |
|---|---|
| body | 上游僅 line 441 `打字員隻會` 與本機不同 → 修正後 **逐 byte 一致**（1,666→1,670 行區段） |
| 上游獨有附錄 | **1 段**（`## 附：2026-12-26 06:00 CST run 新增參考`，859 chars）→ **已吸收** |
| 本機獨有附錄 | **6 段**（12-21c／12-22c／12-23c／12-23d／12-25 04:00／12-25 16:00）→ **逐 byte 保留** |
| 本輪新增附錄 | **1 段**（本檔 `12-26c`） |
| conflict marker | 真衝突 **0**（僅附錄敘述內引用字串） |
| 合併後 | **1,673 行**，**5 副本 md5 全等** |

## 🔴 Phase 3 — **新 Pattern：symbol 集合比對是「必要非充分」條件**

本輪對上游 x-agent / x-note / llm-wiki 三棵樹做**逐檔 AST symbol 集合比對**（非抽樣、**全量 171 新檔 + 23 變更檔**）：

### 3.1 守門攔下（上游缺 symbol → 吸收會造成 API 蒸發）

| 檔案 | 上游缺 | 判定 |
|---|---|---|
| `skills/x-note/bin/curator.py` | `CLASSIFICATION_MAP` `DEFAULT_CLASSIFICATION` `_CORRUPTION_MAP` `_api_call` `_clean_corruption` `_fallback_rule_classify` `_fallback_rule_score` `_fallback_validate_note` `classify_with_llm` `score_post_with_llm` `validate_note_with_llm` | **第 6 次拒絕**（上游仍 432 行 md5 `f5774cc2` 零變動） |
| `skills/x-agent/scripts/bb_fetch_tweets.py` | `BB_BROWSER_STDOUT_LIMIT` `Throttle` `_parse_jq_records` `_recover_truncated_timeline` `_run_tweets_adapter` `bb_cmd` `fetch_tweets` | **拒絕**（上游 435 行 vs 本機 540 行，核心 fetch 主函式蒸發） |
| `skills/x-note/bin/fetch_timeline.py` | `check_login_state` `logger` `warn_if_not_logged_in` | **拒絕** |
| `skills/x-note/bin/validate_note.py` | `validate_note_rule_based` | **拒絕** |
| `skills/x-note/bin/write_to_inbox.py` | `captured` `points_zh` `q` `summary_zh` `taipei_created` `traditional` `translate_post` `yaml_frontmatter` | **拒絕** |

### 3.2 ⚠️ **本輪新發現：symbol 是「必要非充分」——行為／安全守衛退化必須另外判定**

`skills/x-agent/scripts/fix_broken_wikilinks.py` 的 AST 比對結果是「**上游 superset（+5 symbols）**」
（上游多出 `build_targets` / `fix_text` / `repl` / `resolve`）→ 純 symbol 判斷會**放行**。

**但上游版本把 `--apply` 打開，會把不存在的 wikilink 目標自動降級成純文字**；
本機版本（`1164f7ba5f` 起的唯讀守衛）明確禁止：`--apply disabled: unresolved links must not be automatically downgraded`。
且本機 `skills/x-agent/SKILL.md` 明文寫著「`fix_broken_wikilinks.py` is read-only; `--apply` is disabled」。

→ **判定：拒絕吸收**（symbol 無蒸發，但**安全守衛被解除**）。

> **通則（升級為強制）**：共用 module 的吸收判定必須是 **三條件同時成立**才可放行：
> **(a) 上游 symbol 集合 ⊇ 本機 symbol 集合**（必要條件）；
> **(b) 差集內容不是「把本機的守衛／限制解除」**；
> **(c) 涉及寫入 Vault／發布路徑時，必須有可執行的功能性驗證**（本輪用 temp git repo 實跑）。
> 只做 (a) 會把**安全退化**誤判為**功能增強**。

### 3.3 其他拒絕（內容退化，非 symbol 蒸發）

- `skills/x-note/bin/config_loader.py`：上游刪掉跨主機 config 支援（`~/.pi/agent/.path-config.json`、`_extra`）且把 `X2_LIMIT_HANDLES` 由 `None`（不限）改成 `5`（限 5 帳）
- `skills/x-note/bin/fetch_full_post.py`：上游刪掉 CDP 重試迴圈（`max_retries`）
- `skills/x-note/bin/verify_notes.py`：上游刪掉 `media_ids` 欄位驗證
- `skills/x-note/bin/score_posts.py`：上游整支改寫成 rule-based（移除 `from curator import score_post_with_llm`）→ **LLM 評分能力蒸發**
- `skills/x-agent/references/fxtwitter-protocol.md`：上游**刪掉** UA 陷阱文件（2026-11-24 實測：`User-Agent: Mozilla/5.0` 會被 Cloudflare 攔）→ 知識損失
- `skills/x-agent/references/x-note-standards.md`：上游 L04 從「舊版檢查有已知誤判及漏判，不能視為連結正確的證明」退化為單純「error（需 repo context）」

### 3.4 ✅ 已吸收（上游超集 + 可執行驗證通過）

| 檔案 | 變更 | 驗證 |
|---|---|---|
| `skills/x-agent/scripts/private_runtime.py` | +3 symbols（`_require_private_directory` / `_windows_acl` / `_create_private_directory`）；posix 路徑行為不變 | `py_compile` OK；**posix 實跑** `_create_private_directory` + `require_private_runtime` → 通過；`~/.local/state/pigo-brain/runs` 實測 OK |
| `skills/x-agent/scripts/exchange_safe.py` | +2 symbols（`_fchmod` / `_recover_hardlink_replace`）；WSL DrvFS/9p hardlink fallback | `py_compile` OK；**temp vault 實跑** `exchange_index` → phase `completed`、strategy `renameat2`、`recover_exchange` → `completed` |
| `skills/x-agent/scripts/atomic_recoverable.py` | +2 symbols（`_flock` / `_fchmod`）；`os.name not in ('posix','nt')` 守衛 | `py_compile` OK；**temp git repo 實跑** `commit_scoped` → commit 成功 |
| `skills/x-agent/scripts/publish_vault.py` | 改用 `_create_private_directory`；`[BLOCK]` 訊息帶例外型別；index 重算失敗時輸出 stderr 尾段 | `py_compile` OK（與 private_runtime 同批吸收，import 一致） |
| `skills/x-agent/scripts/xagent_paths.py` | +1 symbol `host_tag()`（PC 名 + LAN IP） | `py_compile` OK |
| `skills/x-agent/scripts/rewrite_v2.py` | frontmatter 加 `source_host: "{xp.host_tag()}"` | `py_compile` OK（與 xagent_paths 同批吸收） |
| `skills/x-agent/scripts/update_index.py` | 新增 `--rebind-base`（已完成索引狀態在驗證過的 fast-forward 後重綁 base，**不寫索引**） | `py_compile` OK |
| `skills/x-agent/scripts/preflight.py`（上游新檔） | 前置檢查證據輸出 | `py_compile` OK；依賴 `bb_fetch_tweets` 的 `TAIPEI_TZ`/`REFERENCES_DIR`/`parse_name_md`/`resolve_x_tab` **本機全有** |
| `skills/x-agent/scripts/x_fetch.py`（上游新檔） | fxtwitter 抓取（獨立、僅標準庫） | `py_compile` OK |
| `skills/x-agent/SKILL.md` | +「Windows 主機與前置檢查」章節；索引交換段改寫 | 對照 diff 只含新增 + 一行改寫 |
| `skills/x-agent/references/contracts.md` | `bb-browser-page` 覆蓋語義 + `"method": "bb-browser-page"` | 純新增 |
| `skills/x-agent/references/state-machine.md` | 9p 交易尚未驗證的誠實註記 | 純改寫 |
| `skills/x-agent/references/name.md` | 監控 50 → **52 帳**（+`@ankeke77`、`@AdrianPunk115`） | 上游為本機超集 |
| `skills/llm-wiki/SKILL.md` | **3-way union**：上游 +295 行（達爾文 2.0 評分／雙評委／反例黑名單／Destination Rules／Ingest Workflow），**但上游刪掉了本機的資安段落** → 保留本機段落並接上上游新章節 | 共同前綴 54 行一致；union 後本機 55 行**全數保留** |
| 10 支 legacy `rewrite_*.py` / `step*.py` | 模型名 `MiniMax-M3.1-Flash` → `MiniMax-M3`（兩者皆在 model catalog） | 純字串 |

## Phase 4 — 記憶三軌

- `P0-core.md` md5 `ab3f10a6` **IDENTICAL**
- `P2-30days.md` md5 `1e301a99` **IDENTICAL**
- `P1-90days.md` **MMMM 並陳沿續**（hermes `4448516e` vs repo `707289ed`，repo 為超集）→ **不動**
- `memory/` 雙向集合比對：hermes-only = 0、repo-only = 14（歷史 union）

## Phase 5 — Vault（實際變更 = 零）

- `origin/main` = **`9c2aa63e9`**（上游再推 22 commits，含 PR #97 windows 分支合併、53 檔 conflict-marker 修復 `04ebbff41`、source_host 回填 13,379 檔）
- 本機落後 **22**、領先 **1**（`dff4a9ca8` X monitoring notes 2026-12-25）
- 全 vault **14,570 md**；`origin/main` conflict-marker **0 檔**；本機工作樹 conflict-marker **0**（唯一 1 筆 `<<<<` 命中是 `00-Inbox/STATUS_ALL.md` 的**散文敘述**，非真衝突）
- `git fsck --full` → **1 dangling blob + 1 dangling tree**；stash **0 筆**；open PR **0 個**
- 本機工作樹 3 個 modified（`00-Inbox/index.md`、LLM-Wiki status ×2）＋ 3 個 untracked → **未觸碰**

## Phase 6 — cron 狀態

| job | 狀態 |
|---|---|
| neat-freak daily sync | ok（本輪） |
| heartbeat-main | skipped（正常，`empty-heartbeat-file`） |
| 每日新聞摘要 00:00 | **ok**（`lastDurationMs = 495,959` < timeout 900 → **連續 9 次 timeout 已解除**） |
| Memory Dreaming Promotion | ok |
| Weekly Vault Defrag + Git Sync | ok |
| 研究心跳 — 每日美股+台股 Loop | ok |
| finance-cron post-market | ok |

**RSS 來源健康檢查（5 來源全 200）**：The Verge 58,448 B / 0.28 s；HN 15,904 B / 4.40 s；CNBC 20,722 B / 0.58 s；BBC 18,065 B / 0.54 s；The War Zone **544,677 B** / 1.10 s。

## 本輪實際修改

| 位置 | 修改 |
|---|---|
| Canonical `~/.hermes/skills/neat-freak/SKILL.md` | 1,666 → **1,673 行**；吸收上游 1 段附錄＋本輪 1 段附錄 |
| `references/skill-index-2026-12-26-session.md` | **新增**（上游 `/home/x` run 75，4,129 B） |
| `references/skill-index-2026-12-26c-session.md` | **新增**（本檔，本機 run 76） |
| 其餘 4 副本（`Agent/skills`、`Agent/neat-freak`、ws `skills/neat-freak`、ws `neat-freak`） | 同上 resync，**5 副本 md5 全等** |
| `~/Documents/Agent/skills/x-agent/scripts/{private_runtime,exchange_safe,atomic_recoverable,publish_vault,xagent_paths,rewrite_v2,update_index}.py` | 吸收上游 Windows/9p 強化版 |
| `~/Documents/Agent/skills/x-agent/scripts/{preflight,x_fetch}.py` | 上游新檔 |
| `~/Documents/Agent/skills/x-agent/SKILL.md`＋`references/{contracts,state-machine,name}.md` | 吸收上游 |
| `~/Documents/Agent/skills/llm-wiki/SKILL.md` | 3-way union（+295 行，保留本機資安段） |
| `~/Documents/Agent/skills/x-agent/bin/curator.py` 等 5 檔 | **零變更**（第 6 次拒絕吸收損壞版） |
| `~/Documents/Pigo_Obsidian/`（Vault） | **零變更**（僅 fetch + 讀取） |
