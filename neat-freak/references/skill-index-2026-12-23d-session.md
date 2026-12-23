# Neat-freak session ref — 2026-12-23 16:00 UTC run（/home/pigo 側，run 72）

## 結果摘要

例行 run，五 Phase 全綠，1 組實質修復（SKILL.md 3-way union + 上游 12-23b 附錄／ref 吸收），
另**攔截上游 `x-note/bin/curator.py` API 蒸發缺陷延續**（**連續第 3 輪未修**）。

- **Phase 0 Canonical self-check**：`sync-check.py` → CLEAN（exit 0；5 副本 + repo-root mirror + `__pycache__` 全綠）；
  `skill-index-check.py` → ALL CLEAN (7/7)，769；`rrr-purpose-check.py` → checked=769 / mismatches=0；
  `skill-collision-check.py` → unique 660 / same-name 4 / identical 4 / **AMBIGUOUS 0**；
  frontmatter 可解析性 canonical **664 / 0 invalid**、Agent repo **1,588 / 0 invalid**、OpenClaw workspace **114 / 0 invalid**；
  mojibake gate canonical **3,134 檔 / 0**、Agent repo docs **181 檔 / 0**；
  `classify-skill-diff.py` → true_diverge **4**（darwin-skill / hermes-agent-self-evolution-executor / kaw / x-note）、ws_superset 0、canon_superset 0（持平）；
  cron output cleanup → **4 檔 / 164.9 KB**。
- **Phase 1 上游進展**：`origin/main` 由 `e65434602a` 前進到 **`65991ebe77`**（run 71：5-copy sync md5 `23f9be72` + 12-23b session ref ＋ RRR correction commit `65991ebe77`）。
  本機分支 `codex/neat-freak-2026-12-15` 領先 **7**、落後 **229** commits。
  上游 16 個 scripts 與 canonical **全 byte-identical（16/16）**。
  上游 refs 193 檔 vs canonical 196 檔 → 上游獨有 **1 檔**（12-23b，本輪已吸收），canonical 獨有 3 檔（12-21c / 12-22c / 12-23c / 12-23d）。
- **Phase 2 SKILL.md 3-way union（零刪除）**：上游 1,629 行 vs 本機 1,636 行 → **僅 1 行實質 diff**（line 441 `打字員隻會` 單字元腐蝕，**上游連續第 3 輪未修**）。
  吸收上游新增 `## 附：2026-12-23 18:00 CST run` ＋ 保留本機獨有 12-21c / 12-22c / 12-23c 三段附錄（逐 byte 保留）
  → 合併 **1,641 行**，5 副本 md5 全等 **`c8989363`**。四項驗證全通過（body 三方一致／兩側所有 `## 附：` 標題逐條存在，本機 118 ＋ 上游 116 → 去重 119／零真 conflict marker／本機尾段逐 byte 保留）。
- **Phase 3 記憶三軌**：`P0-core.md` md5 `ab3f10a6` **IDENTICAL**；`P2-30days.md` md5 `1e301a99` **IDENTICAL**；
  `P1-90days.md` **MMMM 並陳沿續**（hermes 1,965 B md5 `4448516e` vs repo 2,916 B md5 `707289ed`；hermes 36 行 vs repo 46 行）→ 不動（runs 49–71 裁決）。
- **Phase 4 Vault（實際變更 = 零）**：`origin/main` = `1ab9eb172`；本機分支落後 **15,295 commits**、領先 **13**；
  全 vault `origin/main` **14,366 md**，conflict-marker 掃描 **0 檔真衝突**；
  `git fsck --full` → **22 dangling blob / 37 dangling commit / 1 tag / 52 tree**（與 11-18／11-19／12-22／12-23 基線同量級 → 無新產生、無資料遺失、未刪）；
  `.git/gc.log` **不存在**（上游 12-23b 修的 gc.log 阻塞是 `/home/x` 側，本機無此問題）；
  stash **6 筆**皆他程序 WIP → 未動；open PR **2 個**（#68 / #69，皆純新增，無重疊）。
- **Phase 4.5 cron 狀態**：`每日新聞摘要 00:00` **連續第 7 次 error**（`timeoutSeconds=900` 已到上限、`lastDurationMs=902,950`）；
  **本輪找到根因**：5 個 RSS 來源全 200，但 **The War Zone 的 `www.thewarzone.com` DNS 從本機完全無法解析**
  （DoH 回 Status=3 NXDOMAIN、apex `thewarzone.com` 可解析、`curl` exit 6）；
  cron payload 實際用的 `https://www.thedrive.com/the-war-zone/feed` → **HTTP 200 / 672,100 B / 32 items**（可達但體積最大）。
  其餘 5 個 job（neat-freak / finance-cron / Memory Dreaming / 研究心跳 / Weekly Vault Defrag）**全 ok**。

## 🔴 本輪攔截：上游 `x-note/bin/curator.py` API 蒸發缺陷**連續第 3 輪未修**

上游 `origin/main`（`65991ebe77`）的 `skills/x-note/bin/curator.py` **仍為 417 行版本**，公開 API 缺 **8 個**
（`CLASSIFICATION_MAP` / `classify_with_llm` / `score_post_with_llm` / `validate_note_with_llm` /
`_fallback_rule_score` / `_fallback_rule_classify` / `_fallback_validate_note` / `selected_model`），
只多出 **2 個無 caller 的死 API**（`translate_full_text` / `_is_likely_chinese`）。

| symbol | upstream `65991ebe77` | 本機 HEAD `e0019e65bd` | 上游 caller |
|---|---|---|---|
| `CLASSIFICATION_MAP` | ✗ 缺 | ✓ | `inbox_check.py:32`（無保護 import） |
| `classify_with_llm` | ✗ 缺 | ✓ | `inbox_check.py:32` |
| `score_post_with_llm` | ✗ 缺 | ✓ | `score_posts.py:27` |
| `validate_note_with_llm` | ✗ 缺 | ✓ | `validate_note.py:28` |
| `_fallback_rule_score` | ✗ 缺 | ✓ | `score_posts.py:27` |
| `_fallback_rule_classify` | ✗ 缺 | ✓ | 本機 inbox_check |
| `_fallback_validate_note` | ✗ 缺 | ✓ | 本機 validate_note |
| `selected_model` | ✗ 缺 | ✓ | `score_posts.py:27` |
| `translate_full_text` | ✓ 有 | ✗ 缺 | **無**（死代碼） |
| `_is_likely_chinese` | ✓ 有 | ✗ 缺 | **無**（死代碼） |

**可執行驗證（非目測）**：`git archive origin/main skills/x-note` 解到 `/tmp/nf72_shadow` 影子樹後實跑 import：
```
*** IMPORT FAILS: ImportError cannot import name 'classify_with_llm' from 'curator'
```
上游 `inbox_check.py:32` 的 `from curator import classify_with_llm, CLASSIFICATION_MAP` 是**無保護 import**
→ **上游 `inbox_check.py` 在該 tree 上直接崩潰**。
上游 md5 `e67df398`（與 run 70／71 完全相同）vs 本機 `fa9282fa`。

**本機處置**：**拒絕吸收**。`skills/x-note/bin/curator.py` 維持 HEAD `e0019e65bd`（927 行，8 API 齊全）**零變更**
（`git diff HEAD -- skills/x-note/bin/curator.py` = empty）。

**新 Pattern（續 BBBBBB / CCCCC）：「缺陷靜默存活的本質是『檢查清單會被單輪的主修復擠掉』」**——
上游 run 70 主修復是 GitHub 100MB push、run 71 主修復是 vault `gc.log` 解除，**兩輪都沒有把 curator.py 放進必檢清單** →
缺陷已跨 3 輪。
**規則（升級為強制）：共用 module 的 symbol 集合比對必須是每輪的「無條件必檢項」，
不可因該輪有其他主修復而略過；且比對範圍要涵蓋上游 tree 中所有被本機 pipeline 引用的 module。**

## 🔴 新發現：上游 SKILL.md 的 `打字員隻會` 單字元腐蝕**連續第 3 輪未修**

上游 `65991ebe77` 的 line 441 仍是 `打字員隻會`（應為 `只會`）。
本機 5 副本已於 run 68 修好，但**上游從未修** → 每輪吸收都會把這個字帶回來（本輪再次手動修回）。
**教訓**：上游的單字元腐蝕與 API 蒸發是**同一類病**——「上游沒修 = 本機每次都要重做」。
**規則：這類上游已知缺陷應開 issue / 走 PR 一次性修掉上游，而不是每輪本機補丁。**

## 其他量測

| 項目 | 量測值 |
|---|---|
| Vault md 數（origin/main） | 14,366 |
| Vault conflict marker | 0 檔 |
| Vault fsck | 22 dangling blob / 37 dangling commit / 1 tag / 52 tree |
| Vault `.git/gc.log` | 不存在（無阻塞） |
| Vault stash | 6 筆（皆他程序 WIP，未動） |
| Vault open PR | 2 個（#68 / #69） |
| Agent repo divergence | `229  7`（落後 229 / 領先 7） |
| 5 副本 SKILL.md md5 | `c8989363`（1,641 行）全等 |
| canonical refs | 196 檔；上游 193 檔 **全 byte-identical（193/193，本輪吸收 12-23b 後）** |
| 本機獨有 refs | 12-21c / 12-22c / 12-23c / 12-23d（本輪新增） |
| cron output cleanup | −4 檔 / 164.9 KB |
| 前端日期基準 | 上游 12-23b 附錄的「2026-12-23 18:00 CST」＝ 本機 12-24 00:00 CST（**上游主機 CST 落後本機 6 小時**，需注意跨主機日期對齊） |

## 教訓

1. **commit message 不可信，必須實測**（沿用 run 70／71）。上游 `65991ebe77` 自稱「RRR correction」，
   缺陷檔 `curator.py` 完全未被提及也未被修復——「沒提到」不等於「修好了」。
2. **共用 module 的 symbol 集合比對應常態化，且為無條件必檢**（續 BBBBBB / CCCCC）——
   `classify-skill-diff.py` 只比行數，本輪 upstream 417 行 vs 本機 927 行，
   行數口徑看起來像「上游大幅精簡」，實為 8 活 API → 2 死 API。
3. **DNS 層也要測，不能只測 HTTP**——本輪 The War Zone 的 `www.thewarzone.com` 在本機 **DNS 完全不可解析**
   （DoH Status=3、curl exit 6），但 apex `thewarzone.com` 正常 → 只測 HTTP 200 會誤判為「來源全綠」。
   **規則：RSS 來源健康檢查要同時回報 DNS 解析結果與 HTTP 狀態碼。**
4. **cron payload 的 URL 與文件寫的 URL 可能不同**——本輪實測 cron payload 實際用
   `https://www.thedrive.com/the-war-zone/feed`（不是 `www.thewarzone.com/feed`），
   兩者都能通但**體積差 100 倍以上**（672 KB vs 41 KB）→ 大檔案是 timeout 主因之一。
   **規則：排查 cron timeout 前先讀 `openclaw cron get <id>` 的真實 payload。**
5. **`timeoutSeconds=900` 已是 agentTurn 上限**——本輪在 dist 原始碼確認
   `isolated-agent-xY6KyGri.mjs` 的 `resolveCronRunTimeoutOverrideMs` 會 `Math.min(timeoutMs, MAX_TIMER_TIMEOUT_MS)`，
   且 `server-cron-Odn3zH8I.mjs` 對 script payload 硬寫 `Math.min(900, ...)`。
   連續 7 次 timeout 全卡在 900,000 ms 邊界 → **加 timeout 不是解法**（已被 clamp），
   必須縮減工作量（篇數／來源檔大小）或拆分 job。
6. **本機尾段附錄內含被引用字串 `打字員隻會` 時，不可無腦 `bytes.replace`**（沿用 run 71）。
   本輪合併後 `打字員隻會` 共 **6 處**：live corruption 1 處（已修）＋ 附錄敘述引用 5 處（保留）。
   **規則：先定位 live corruption 的 line/anchor，再做最小替換。**
7. **上游新增附錄要吸收，本機獨有附錄要保留**——本輪上游 +1 附錄（12-23b）、本機獨有 3 附錄（12-21c / 12-22c / 12-23c），
   合併後 119 個 `## 附：` 標題，零靜默吞段。
