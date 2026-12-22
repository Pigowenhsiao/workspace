# Neat-Freak Session Reference — 2026-12-22 16:00 UTC（/home/pigo，第七十 run）

例行 run，四 Phase 全綠，但吸收上游時抓到 **上游自身的新損傷**（`x-note/bin/curator.py`）。

## Phase 0 — Canonical self-check（全綠）

- `sync-check.py` → **CLEAN**（exit 0；5 副本、repo-root mirror、`__pycache__` 全綠）
- `skill-index-check.py` → **ALL CLEAN (7/7), 769**
- `rrr-purpose-check.py` → **checked=769 / mismatches=0**
- `skill-collision-check.py` → **unique 660 / same-name 4 / identical 4 / AMBIGUOUS 0**
- frontmatter：canonical **664 / 0 invalid**、Agent repo **1,588 / 0 invalid**、OpenClaw workspace **114 / 0 invalid**
- mojibake gate：canonical **3,131 檔 / 0**、Agent repo docs **181 檔 / 0**
- `cron-output-cleanup.py` → **18 檔 / 686.6 KB**
- `classify-skill-diff.py` → true_diverge **4**（darwin-skill / hermes-agent-self-evolution-executor / kaw / x-note）、ws_superset 0、canon_superset 0（持平）

## Phase 1 — 上游進展

`origin/main` 由 `dd8c8bb387` 前進到 `743d83ea28`（**領先本機 226 commits**）。
上游新增 commits：`743d83ea28`（run 69, 12-22b ref）｜`1c569963d5`（run 68, 12-22 ref）｜
`26fb011a00`（補回 12-19h 附錄）｜`f0d44481a4`（x-note curator.py canon_superset 修復）。

**上游 Skill_Index 四口徑實測（對上游自身 tree）**：rows **842** / header **842** / sectionOff **0** → 全綠。
上游 16 個 scripts 與 canonical **全 byte-identical（16/16）**。
上游 refs 191 檔 vs canonical 190 檔 → 上游獨有 **2 檔**（12-22、12-22b），canonical 獨有 1 檔（12-21c）。

## 🔴 Phase 2 — 新發現：上游 `f0d44481a4` 讓 `x-note/bin/curator.py` **失去 7 個公開 API**，破壞上游自己的 caller

上游 `f0d44481a4`（commit message：`sync(canonical): x-note/bin curator.py … canon_superset: translate_full_text/Chinese heuristic`）
以「canonical 為準」覆蓋了 `skills/x-note/bin/curator.py`，但那份 canonical 屬於**另一條血統**（x-agent v4 rewrite 後的版本），
**不含**本機 x-note pipeline 依賴的公開 API。

**實測（Python import 驗證，非目測）**：

| symbol | upstream | 本機 HEAD | 上游 caller |
|---|---|---|---|
| `CLASSIFICATION_MAP` | ✗ 缺 | ✓ | `inbox_check.py:32` |
| `classify_with_llm` | ✗ 缺 | ✓ | `inbox_check.py:32` |
| `score_post_with_llm` | ✗ 缺 | ✓ | `score_posts.py:27` |
| `validate_note_with_llm` | ✗ 缺 | ✓ | `validate_note.py:28` |
| `_fallback_rule_score` | ✗ 缺 | ✓ | `score_posts.py:27` |
| `_fallback_rule_classify` | ✗ 缺 | ✓ | 本機 inbox_check |
| `_fallback_validate_note` | ✗ 缺 | ✓ | 本機 validate_note |
| `selected_model` | ✗ 缺 | ✓ | `score_posts.py:27` |
| `translate_full_text` | ✓ 有 | ✗ 缺 | 無（本機 write_to_inbox 自帶） |
| `_is_likely_chinese` | ✓ 有 | ✗ 缺 | 無 |

**實測失敗輸出**（上游 tree 複製到 /tmp 後 import）：
```
*** IMPORT FAILS: ImportError cannot import name 'classify_with_llm' from 'curator'
```
→ 上游 `inbox_check.py` 的 `from curator import classify_with_llm, CLASSIFICATION_MAP` 是**無保護 import**（非 try/except），
`inbox_check.py` 在上游 tree 上**直接 ImportError 崩潰**。
注意：`f0d44481a4^` 的 curator.py **同樣**缺這些 symbol → **這不是 f0d44481a4 引入的，是上游早就壞的，
f0d44481a4 只是把壞狀態再寫一遍並冠上「canon_superset 修復」之名**。

**本輪處置**：**拒絕吸收**上游 `skills/x-note/bin/curator.py`。本機 HEAD `e0019e65bd` 版本（927 行，
含全部 8 個 pipeline API）**保持不動**。上游那 2 個「新增」API（`translate_full_text` / `_is_likely_chinese`）
在**上游 tree 內無任何 caller**（`git grep translate_full_text` 僅命中 curator.py 自身與 `04-Archive/` 舊版
`write_to_inbox.py`）→ 是死代碼，不值得為它犧牲 7 個活的 API。

**新 Pattern BBBBBB（續）：「canon_superset 修復」這個判定本身需要可執行驗證**——
本機 `classify-skill-diff.py` 只比**行數**（cn_only / ws_only），**不比 symbol 集合**。
行數多 ≠ API 齊全。本次是「用一份別的血統的檔案覆蓋」，把 7 個活 API 換成 2 個死 API，
行數口徑完全看不出來。**規則：跨血脈覆蓋任何共用 module 前，先比對公開 symbol 集合（`dir()` / AST），
再比對行數。**

## ✅ Phase 2.5 — SKILL.md 合併（3-way union，零刪除）

上游 SKILL.md 1,621 行 vs 本機 1,610 行 → **17 行 diff**，逐行確認：

| 差異 | 處置 |
|---|---|
| 上游 line 441 `打字員隻會`（單字元腐蝕，本機已修） | **修回 `打字員只會`** |
| 上游 新增 `## 附：2026-12-19 17:45 UTC run 新增參考`（12-19h，10 行） | **吸收**（本機缺，ref 檔已存在 4,811 B） |
| 上游 新增 `## 附：2026-12-22 06:00 CST run 新增參考`（12-22b） | **吸收** |
| 上游 新增 12-22 ref 條目 | **吸收** |
| 本機 獨有 `## 附：2026-12-21 16:00 UTC run 新增參考`（12-21c，2,087 chars） | **保留** |

**合併驗證（全部通過）**：
- body（附錄前）與 upstream-fixed **完全一致** → 本機 body 內容零遺失
- 兩側**所有** `## 附：` 標題**逐條存在** → 零靜默吞段（Pattern LLLL 教訓）
- 無真 conflict marker（行首 `<<<<<<<` / `>>>>>>>` / `=======`）；upstream line 1558 提及 marker 是**描述性散文**，非真衝突
- 合併後 **1,626 行**，5 副本 md5 全等 `35d8ea11`
- canonical refs **192** 檔；上游 191 檔 **全 byte-identical（191/191）**
- 新吸收 2 refs：12-22（2,257 B）、12-22b（2,805 B）

## Phase 3 — 記憶三軌

- `P0-core.md` md5 `ab3f10a6` **IDENTICAL**（hermes 12,388 B ≡ repo 12,388 B）
- `P2-30days.md` md5 `1e301a99` **IDENTICAL**
- `P1-90days.md` **MMMM 並陳沿續**（hermes 1,965 B md5 `4448516e` vs repo 2,916 B md5 `707289ed`）→ 不動（runs 49–68 裁決）

## Phase 4 — Vault

- `origin/main` = `3acbd9237`（x-agent 2026-12-22 batch, 74 notes）
- 本機 `main` 落後 **8,555 commits**（本機 main tip `33276e0c7` = Weekly defrag 2026-12-20）
- 全 vault `origin/main` **14,360 md**，conflict-marker 掃描 **0 檔真衝突**
- `00-Inbox`：`STATUS_ALL.md` / `index.md` / `log.md` **3 常駐檔** ＋ 大量 12-21/12-22 x-note 筆記（已由 x-agent 處理）
- `git fsck --full` → **22 dangling blob / 37 dangling commit / 1 tag / 51 tree**（與 11-18/11-19 基線同量級，**無新產生、無資料遺失、未刪**）
- `git fsck --unreachable --no-reflogs` → 502 blob / 123 commit / 666 tree / 1 tag + **2 missing blob / 2 missing tree**
  （partial-clone 遺留，非本輪產生）
- stash **6 筆**皆他程序 WIP → 未動
- open PR **4 個**（#60 / #61 / #64 / #65）——皆單一檔或純新增，無重疊

## 本輪實際修改

| 位置 | 修改 | 狀態 |
|---|---|---|
| Canonical skill | SKILL.md 合併（1,610 → 1,626）＋ 修字 ＋ 2 新 refs | 不進 git |
| Agent repo `skills/neat-freak/` | 同上 | commit（未 push） |
| Agent repo `neat-freak/` mirror | SKILL.md ＋ 2 refs | 同上 |
| OpenClaw workspace ×2 | SKILL.md ＋ 2 refs | commit（未 push） |
| Agent repo `skills/x-note/bin/curator.py` | **零變更**（拒絕吸收上游損壞版） | — |
| Vault | **零變更** | — |

**5 副本 SKILL.md md5 全等 `35d8ea11`（1,626 行）**

## 教訓

1. **「canon_superset 修復」這個 commit message 不可信** —— 本輪實證：上游那筆 commit 宣稱修復，
   實際上讓 7 個活 API 消失。**判定口徑必須是 symbol 集合，不是行數**。
2. **跨血脈覆蓋共用 module 前必做 import 實測** —— 建 /tmp 影子樹，`python -c "from curator import X"`，比讀 diff 快且不會漏。
3. **上游「早就壞」比「本輪弄壞」更常見** —— 本例中 `f0d44481a4^` 就已經缺 7 個 symbol，
   5 輪 run 都沒抓到。**壞掉的東西會一直躺在那裡，等一個 commit 把它命名為「修復」。**
4. **合併前的逐行 diff 只有 17 行** —— 逐行看完就足以決定處置，不要因為檔案大就跳過。

## 參考

- `references/skill-index-2026-12-22-session.md`（上游 run 68, /home/x）
- `references/skill-index-2026-12-22b-session.md`（上游 run 69, /home/x）
