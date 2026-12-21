# skill-index-2026-12-21c-session.md — 第六十八 run（/home/pigo，16:00 UTC，neat-freak daily sync）

> neat-freak 排程 run（cron `31f0439f`，每日 vault 整理＋同步檢查）。
> 延續 `neat-freak_2026-12-19.md`（第六十三 run）。
> **本輪定位：上游 merge-back damage 復檢＋單字元腐蝕修復輪**。

## Phase 0 — Canonical self-check

- `sync-check.py` → **CLEAN**（exit 0；5 副本、repo-root mirror、`__pycache__` 全綠）
- `skill-index-check.py` → **ALL CLEAN (7/7), 769**
- `rrr-purpose-check.py` → **checked=769 / mismatches=0**
- `skill-collision-check.py` → **unique 660 / same-name 4 / identical 4 / AMBIGUOUS 0**
- frontmatter 可解析性：canonical **664 / 0 invalid**、workspace **1,588 / 0 invalid**
- mojibake gate：canonical **3,122 檔 / 0**、Agent repo memory **80 檔 / 0**、
  Agent repo docs **181 檔 / 0**
- cron output cleanup → **20 檔 / 720.1 KB**

## Phase 1 — 上游 `origin/main` 進展與 merge-back damage 復檢

`origin/main` 由 `b029823636` 前進到 `dd8c8bb387`（**領先本機 222 commits**）。

### ✅ 上游已自行修復 run 62 的 merge-back damage（6 檔中的 3 檔）

| 檔案 | run 63 實測損傷 | 上游現況 | 修復 commit |
|---|---|---|---|
| `docs/Skill_Index.md` | 580 rows／471 header／203 死鏈 | **842／842，8 section 全綠** | `98c4acf225` |
| `skills/neat-freak/scripts/skill-index-check.py` | RRRR regex 回捲 | **RRRR 已回**（`[^\s|]+`） | `36adf5e4ea` |
| `skills/neat-freak/references/skill-index-false-drift-2026-07-22.md` | RRRR 註記被刪 | **已補回**，與本機 byte-identical | — |
| 4 份 07-2x／07-3x session ref | RRRR 警告被刪 | **全部 byte-identical**（4/4） | — |

上游 16 個 scripts 檔全部與 canonical **byte-identical**（16/16）。

### 🔴 `docs/STATUS_ALL.md` 損傷**仍未修復**（本輪修復）

- 上游現況：**13 條**（190 行）／本機 `212e305152`：**70 條**（2,443 行）→ **58 條蒸發**
- **損傷源頭定位**：`17704488c7`（`merge origin/main into feat/validate-note-auto-prune (conflicts: main wins)`）
  —— 與 `471bd67563`（PR #10 merge，70 條）相比，**−2,429 行 / +41 行**
- 這是 **run 63 已定位的同一缺陷**，上游 run 63/64/65/66/67 五輪**皆未修復**
- **本輪動作**：以本機 70 條 ＋ 上游唯一獨有條目 `STATUS_2026-07-24_neat-freak_session`
  ＝ **71 條 union**，**最小 diff（+15 行）**寫回 `docs/STATUS_ALL.md`
  （第一次嘗試整檔重寫會多出 26 個空行 → 已改用 byte-level 最小插入修正）

### 🔴 新發現：單字元腐蝕 `打字員隻會`（→ 應為 `只會`）

- **引入點**：上游 `ed96689e4b`（Pattern AAAAAAA commit，2026-12-20 07:11 +0800）
  —— 該 commit 對 `SKILL.md` 的 diff **唯一非新增行**就是把 `只` 改成 `隻`
- **傳播範圍**：canonical ＋ Agent repo ＋ Agent repo-root mirror ＋ OpenClaw skills ＋ OpenClaw repo-root mirror
  **5 副本全中**（上游 `origin/main` 亦同）
- **偵測**：mojibake gate 抓不到（單字元簡繁／異體字替換，badness = 0）→ **必須靠版本 diff**
- **修法**：byte-level `bytes.replace(b'打字員隻會', b'打字員只會')` 全 5 副本一次性修正
  → 修後 **5 副本 md5 全等 `d41deb88`**（1,606 行）
- **本機無 anchor**：本機 HEAD `0a4f538608` 的 `SKILL.md` **仍是正確的 `只會`**
  → 本機 12-20 執行時吸收的是上游 `ed96689e4b` 之後的版本，帶進了這個字

### ✅ GFM table 逃逸缺陷（本機版壞、上游版好）

`skill-index-2026-12-19h-session.md` 的 damages 表格中，
`skill-index-check.py` 那一列的 regex 含 **未跳脫的 `|`** → GFM **切成 10 cells**（應為 4）。
上游已用 `&#124;` 修正（**6 cells**，渲染正常）。
本輪吸收上游版（**本機舊版為 10 cells，實測確認**）。

## Phase 2 — 選擇性吸收

**吸收（8 檔）**：
`git-repo-triage.md`、`skill-index-2026-12-20b/c/d-session.md`、
`skill-index-2026-12-21-session.md`、`skill-index-2026-12-21b-session.md`（上游新增 6 檔）＋
`skill-index-2026-12-19h-session.md`（GFM 修正版）＋
`skill-index-2026-12-20e-session.md`（補 trailing newline）

**SKILL.md**：上游 1,606 行對本機 1,598 行為**純超集，零 `<` 行** → 吸收

**驗證**：吸收後 canonical **189 refs 全部 byte-identical to upstream**

**拒絕吸收**：無（上游 merge-back damage 已於 run 63 擋下，本輪上游未再引入新損傷檔）

## Phase 3 — 記憶三軌

- `P0-core.md` md5 `ab3f10a6` **IDENTICAL**（hermes 12,388 B ≡ repo 12,388 B）
- `P2-30days.md` md5 `1e301a99` **IDENTICAL**
- `P1-90days.md` **MMMM 並陳沿續**（hermes 1,965 B md5 `4448516e` vs repo 2,916 B md5 `707289ed`）→ 不動
- 上游 `origin/main` 的 memory P0/P2 亦與本機 **md5 全等**

## Phase 4 — Vault

- `origin/main` = `897449a4d`（Weekly defrag 2026-12-20，PR #59 merged）
- `00-Inbox` = **3 常駐檔**（index／log／STATUS_ALL）→ 已歸零
- 全 vault **14,286 md**、conflict-marker 掃描 **0 檔真衝突**
- open PR：**2 個**（#61 synthesis 321 行／#60 AI Builders Digest 449 行）——皆單一檔新增、無重疊

## 本輪實際修改

| 位置 | 修改 | 狀態 |
|---|---|---|
| Canonical skill | 修 `隻`→`只`；吸收上游 SKILL.md（1,606 行）＋ 8 refs | 不進 git |
| Agent repo `skills/neat-freak/` | 同上（path-limited） | 待 commit |
| Agent repo `neat-freak/` mirror | 同上 | 待 commit |
| Agent repo `docs/STATUS_ALL.md` | **+15 行 union（71 條）** | 待 commit |
| OpenClaw workspace ×2 | 同步 SKILL.md ＋ 8 refs | 待 commit |
| Vault | **零變更** | — |

## 新 Pattern（續 AAAAAAA：敘述 vs 實測）

**Pattern AAAAAAA 續：單字元腐蝕是「靜默檔案」的盲區。**
mojibake gate 對 `只`→`隻` 這類**同義異體字替換完全失明**（badness = 0，無編碼異常）。
唯一的偵測手段是**版本 diff**：對照一個已知良好 anchor（本機 HEAD 或 pre-damage commit）
逐行比對。**本機 HEAD 乾淨 + 上游某 commit 改動 = 該 commit 是嫌疑點**——
本輪正是靠 `git log -S"打字員隻會"` 一步定位到 `ed96689e4b`。

> **規則**：吸收上游 SKILL.md 之前，先 `git log -S"<本機已知良好字串>"` 確認上游是否改過它，
> 再 `git show <commit> -- <file>` 逐行看 diff。**上游 commit 的 diff 行數 ≠ 該 commit 的內容行數**——
> `ed96689e4b` 對 SKILL.md 有 31 行 diff，但其中 **30 行是 Pattern 正文新增，只有 1 行是字元篡改**。

## 教訓

1. **merge-back damage 不會因為「大家都在跑 neat-freak」而自動修好**——
   `docs/STATUS_ALL.md` 的 58 條蒸發，上游連續五輪（run 63/64/65/66/67）都沒抓到。
   **同一缺陷可以連續 5 輪被漏掉**，因為每一輪只驗自己看得到的檔案。
2. **「上游已修復」也要逐檔驗，不能信 commit message**——本輪上游確實修了
   Skill_Index（842/842 ✓）與 RRRR regex，但 **STATUS_ALL 沒修**，且**同時帶進新的單字元腐蝕**。
3. **吸收前先 diff 已知良好的 anchor**——成本 5 秒（本輪 `git log -S` + `git show`），
   收益是抓到一個「所有 5 個副本都爛掉」的錯誤。
