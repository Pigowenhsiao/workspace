# Neat-freak session ref — 2026-12-23 04:00 UTC run（/home/pigo 側，run 71）

## 結果摘要

例行 run，五 Phase 全綠，1 組實質修復（SKILL.md 3-way union + 12-23 附錄吸收），
另**攔截上游 `x-note/bin/curator.py` API 蒸發缺陷延續**（連續第 2 輪未修）。

- **Phase 0 Canonical self-check**：`sync-check.py` → CLEAN（exit 0，5 副本 + repo-root mirror + `__pycache__` 全綠）；
  `skill-index-check.py` → ALL CLEAN (7/7)，769；`rrr-purpose-check.py` → checked=769 / mismatches=0；
  `skill-collision-check.py` → unique 660 / same-name 4 / identical 4 / **AMBIGUOUS 0**；
  frontmatter 可解析性 canonical **664 / 0 invalid**、Agent repo **1,588 / 0 invalid**、OpenClaw workspace **114 / 0 invalid**；
  mojibake gate canonical **3,132 檔 / 0**、Agent repo docs **181 檔 / 0**；
  `classify-skill-diff.py` → true_diverge **4**（darwin-skill / hermes-agent-self-evolution-executor / kaw / x-note）、ws_superset 0、canon_superset 0（持平）；
  cron output cleanup → **13 檔 / 561.9 KB**。
- **Phase 1 上游進展**：`origin/main` 由 `743d83ea28` 前進到 **`e65434602a`**（run 70：5-copy sync md5 `ae1e9fe8` + 12-23 session ref）。
  本機分支 `codex/neat-freak-2026-12-15` 領先 **6**、落後 **227** commits。
  上游 16 個 scripts 與 canonical **全 byte-identical（16/16）**。
  上游 refs 191 檔 vs canonical 193 檔 → 上游獨有 **1 檔**（12-23），canonical 獨有 2 檔（12-21c / 12-22c）。
- **Phase 2 SKILL.md 3-way union（零刪除）**：上游 1,621 行 vs 本機 1,630 行 → **僅 1 行實質 diff**（line 441 `打字員隻會` 單字元腐蝕）。
  吸收上游新增 `## 附：2026-12-23 06:00 CST run 新增參考`（1,139 B）＋ 保留本機獨有 12-21c / 12-22c 兩段附錄（6,183 B，逐 byte 保留）
  → 合併 **1,632 行**，5 副本 md5 全等 **`4b50f47d`**。四項驗證全通過（body 三方一致／兩側所有 `## 附：` 標題逐條存在／零真 conflict marker／本機尾段逐 byte 保留）。
- **Phase 3 記憶三軌**：`P0-core.md` md5 `ab3f10a6` **IDENTICAL**（12,388 B ≡ 12,388 B）；
  `P2-30days.md` md5 `1e301a99` **IDENTICAL**；`P1-90days.md` **MMMM 並陳沿續**
  （hermes 1,965 B md5 `4448516e` vs repo 2,916 B md5 `707289ed`）→ 不動（runs 49–70 裁決）。
- **Phase 4 Vault（實際變更 = 零）**：`origin/main` = `1ab9eb172`；本機分支落後 **15,295 commits**、
  領先 **13**（本機 `x-agent/local/2026-12-20-...` 分支有大量 deleted 檔案，其他程序進行中）；
  全 vault `origin/main` **14,366 md**，conflict-marker 掃描 **0 檔真衝突**；
  `git fsck --full` → **22 dangling blob / 37 dangling commit / 1 tag / 52 tree**（與 11-18／11-19／12-22 基線同量級 → 無新產生、無資料遺失、未刪）；
  stash **6 筆**皆他程序 WIP → 未動；open PR **2 個**（#68 / #69，皆純新增，無重疊）。

## 🔴 本輪攔截：上游 `x-note/bin/curator.py` API 蒸發缺陷**連續第 2 輪未修**

上游 `origin/main` 的 `skills/x-note/bin/curator.py` **仍為 417 行版本**，公開 API 缺 **8 個**
（`CLASSIFICATION_MAP` / `classify_with_llm` / `score_post_with_llm` / `validate_note_with_llm` /
`_fallback_rule_score` / `_fallback_rule_classify` / `_fallback_validate_note` / `selected_model`），
只多出 **2 個無 caller 的死 API**（`translate_full_text` / `_is_likely_chinese`）。

| symbol | upstream `e65434602a` | 本機 HEAD `e0019e65bd` | 上游 caller |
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

**本機處置**：**拒絕吸收**。`skills/x-note/bin/curator.py` 維持 HEAD `e0019e65bd`（927 行，8 API 齊全）**零變更**
（`git diff HEAD -- skills/x-note/bin/curator.py` = empty；本機 md5 `fa9282fa` vs 上游 `e67df398`）。
上游 `origin/main` 的 `e65434602a`（run 70）**未修復此缺陷**，且其 commit message 未提及 curator.py → 缺陷已跨 2 輪未被察覺。

**新 Pattern（續 BBBBBB）：「上游沒提到 ≠ 上游修好了」——
缺陷會靜默存活跨越多輪，只要沒有任何一輪把它列為「本輪要看的項目」。**
上一輪（run 70 / `/home/x` 側）把它列為主修復（GitHub 100MB push 阻塞），
但**沒有把 curator.py 納入檢查清單** → 本輪以「上游所有共用 module 都比對 symbol 集合」全量掃描才重新抓到。
**規則：每輪吸收上游 SKILL.md 時，把上游 tree 中**所有被本機 pipeline 引用的共用 module**
列為必檢項（而非只檢 SKILL.md 本身）。**

## 其他量測

| 項目 | 量測值 |
|---|---|
| Vault md 數（origin/main） | 14,366 |
| Vault conflict marker | 0 檔 |
| Vault fsck | 22 dangling blob / 37 dangling commit / 1 tag / 52 tree |
| Vault stash | 6 筆（皆他程序 WIP，未動） |
| Vault open PR | 2 個（#68 / #69） |
| Agent repo divergence | `227  6`（落後 227 / 領先 6） |
| 5 副本 SKILL.md md5 | `4b50f47d`（1,632 行）全等 |
| canonical refs | 194 檔；上游 191 檔 **全 byte-identical（192/192）** |
| 本機獨有 refs | 12-21c / 12-22c / 12-23c（本輪新增） |
| cron output cleanup | −13 檔 / 561.9 KB |
| 磁碟 | `/` 65% used（73G free）、`/tmp` tmpfs 21% used（6.0G free）——**本輪無 tmpfs 壓力** |

## 教訓

1. **commit message 不可信，必須實測**（沿用 run 70）。上游 `e65434602a` 自稱「sync 5-copy + add ref」，
   但缺陷檔 `curator.py` 完全未被提及也未被修復——「沒提到」不等於「修好了」。
2. **共用 module 的 symbol 集合比對應常態化**（續 BBBBBB）——`classify-skill-diff.py` 只比行數，
   本輪 upstream 417 行 vs 本機 927 行，行數口徑看起來是「上游大幅精簡」，實為 8 活 API → 2 死 API。
3. **本機尾段附錄內含被引用字串 `打字員隻會` 時，不可無腦 `bytes.replace`**——
   本輪實測：本機 SKILL.md 有 **2 處** `打字員隻會`，其中 1 處是 live corruption（line 441）、
   1 處在附錄敘述中**引用該字串作為紀錄**（Pattern AAAAAAA 的案例說明）。
   修正只做 **line 441 的具名替換**（precise `bytes.replace(..., 1)`），不動附錄敘述。
   **回溯驗證（git 實測）**：run 68 的 `0c774dc9b5` commit **確實只修 line 441**（該 commit 的 SKILL.md
   `打字員隻會` = 1 處、`打字員只會` = 2 處；其父 commit `0a4f538608` 為 `0` / `1` → **附錄敘述未被改寫**）。
   → 結論：**run 68 的修法實作上是正確的**（那次全域 `bytes.replace` 在該輪語境下只命中 live corruption，
   因為當時尚無引用該字串的附錄段落）。**但該法在 run 68 之後已變危險**：
   run 68 自己新增的 12-21c 附錄段落**引用了 `打字員隻會`**（記錄 corruption 案例）→
   從下一輪起，全域替換會**改寫歷史紀錄**。
   **規則：先定位 live corruption 位置（line/anchor），再做最小替換；附錄敘述內的引用字串需顯式排除。**
4. **上游新增附錄要吸收，本機獨有附錄要保留**——本輪上游 +1 附錄（12-23）、本機獨有 2 附錄（12-21c / 12-22c），
   合併後 117 個 `## 附：` 標題（上游 115 ＋ 本機 116 → 去重後 117），零靜默吞段。
