# neat-freak session reference — 2026-12-07 16:00 UTC（/home/pigo，第三十七 run）

## 一句话

**兩個真實 regression 被找出並修掉**：① Vault 的 `08-Learning/08-Learning/...` 重複路徑前綴 → **2768 條死鏈修復**（227 檔 / 1996 個 link target 改寫 / 零內容損失 / CRLF 保留）；② Agent repo 的 `Skill_Index.md` 因上游 commit `bbe119b6b1` 把 `bb-browser` row 追加到**檔案尾端**（不在任何 section 內）且 api_key cell 用了 legend 外的值 `視網站而定` → **摘要 / section header / Category Map / api_key 分解四方不一致**（`skill-index-check.py` 回報 `Root-level: header=156 actual=157` + `Header: 763 vs 764`），修正後 **OVERALL ALL CLEAN**。另外解掉了**每小時 job 長期 error 的真正根因**：`sync-check.py` 把 Agent repo 內 legitimate 的 2 個 script 判成 EXTRA → exit 1 → hourly script `FAILED=1`；把這 2 檔補進 canonical 後 `sync-check.py` → **CLEAN / exit 0**，hourly job 轉綠。

## 新 Pattern VVVVV：路徑前綴改寫會產生「重複 segment」

**觸發**：`git show 68fc87ecd` 顯示 Vault commit（2026-12-07 01:16 UTC，Hermes Agent）
「refactor(vault): retire root 04_AI-Engineering-Tools zombie mirror via 3-step …
rewrite 224 files' mirror refs to 08-Learning canonical」把

    [[08-Learning/04_AI-Engineering-Tools/x-note/X.md]]
改成
    [[08-Learning/08-Learning/08-Learning/04_AI-Engineering-Tools/x-note/X.md]]

也就是**把已經有前綴的路徑又加了一次前綴**。該 commit 的 added 行中有 **1818 筆**含 `08-Learning/08-Learning` 的行、**removed 行 0 筆** → 全是新增的壞鏈。

**量測**（全 vault 掃描 117,097 條 md/wikilink）：
- 含重複前綴的 link target：**2750 筆**（分佈於 214 檔）
- 折疊成單一前綴後**全部可解析**（2534 + 216 = 2750 → resolved 2750 / 0 unresolved）
- 同型第二例（更早，2026-10-11 auto-sync `d14e04a34`）：`inbox/inbox/index` → `00-Inbox/index.md`（磁碟上唯一的 Inbox index）

**為什麼舊檢查抓不到**：
- `vault-link-fix.py` 的 TARGETS 白名單只含 4 個索引檔，且它的 resolver 走「剝掉日期前綴的 basename 索引 + mtime tiebreak」，**從不檢查『相鄰 path segment 是否重複』** → 一個 `08-Learning/08-Learning/...` 的 target 會被當成普通 stem 去比對 basename。
- `vault-link-audit.py` 的 section A 掃描的是 **12-02 commit 的 before/after 快照**（歷史報告，非現況），對 12-07 新產生的 regression 一律無感。
- Pattern UUUU-2（12-06）已指出「TARGETS 是人工白名單 → 覆蓋率必有缺口」，本輪證實缺口不只在**檔案層級**，也在**連結形狀層級**。

**修法**：
- 只改 link **target**；顯示文字與 alias 不動。
- **byte-level** 編輯 → 每檔沿用它自己的 dominant line terminator（本 vault **8239** 個 CRLF-dominant vs **11351** 個 LF）。
- 每個候選必須**唯一命中一個存在的檔案**才套用（0 ambiguous / 0 unresolved；ambiguous 一律留死鏈不猜）。
- 零刪除：`insertions == deletions`（2727/2727），227 檔全為 line-count 相等。
- 只動 **git tracked** 的 `.md`。

**修後驗證**：該 227 檔的 path 型死鏈 **3581 → 813（-2768）**；全 vault live link target 仍含重複前綴者 **0**。

## 新 Pattern WWWWW：byte-level 取代必須 longest-first，否則 3× 只修一半

**踩坑實錄**：第一版修補套用後，live link target 仍殘留 **21 筆** `08-Learning/08-Learning/...`。
根因是**字串取代的順序**：`'08-Learning/08-Learning/X'` 是 `'08-Learning/08-Learning/08-Learning/X'` 的**子字串**。
若先用 2× 的 pattern 去取代，3× 的那筆會被折成 2×，**之後就不再被 2× 的 pattern 命中** → 永遠停在 2×。

    double_old = "08-Learning/08-Learning/04_AI-X.md"
    triple    = "08-Learning/08-Learning/08-Learning/04_AI-X.md"
    triple.replace(double_old, single)
    -> "08-Learning/08-Learning/04_AI-X.md"   # 仍是壞的！

**修法**：`apply_byte_edits()` 依 `len(old)` **降冪**排序後才取代。
（本輪已先從 backup 還原 227 檔再重跑，**不是**在壞狀態上疊補。）

**通則**：任何「多層前綴折疊」或「多層巢狀 pattern」取代，一律 longest-first；並且**必須從乾淨狀態重跑**，不能靠第二次套用補救。

## 新 Pattern XXXXX：`git ls-files` 會 quote 非 ASCII 路徑 → CJK 檔名被靜默跳過

**觸發**：第一版修補只改到 **227 檔**，但全 vault 掃描出的受影響檔是 **214+ 檔**且不少是中文/emoji 檔名。

**根因**：`git ls-files -- '*.md'` 對含特殊字元的路徑會輸出 **quoted** 形式：

    "05-People/2026-10-13_x-note_voxyz_ai_If-you've-installed-REA,-\360\235\230\200...md"

我的比對程式拿這串去跟磁碟上的真實路徑比 → **永遠不相等** → 這些檔被判定為「untracked」而**靜默跳過**（第一版漏掉 57 檔）。

**修法**：

    git -c core.quotepath=false ls-files -z -- '*.md'

（`-z` 避免 quoting，`core.quotepath=false` 避免 escape）。修後掃描 **12168 → 19408** 檔，受影響檔 169 → **227**，改寫 1887 → **1996**。

**通則**：任何「git ls-files」輸出一律要用 `-z` + `core.quotepath=false` 解析，尤其在 vault / 中文 repo 場景；否則會**靜默漏掉整批非 ASCII 檔名**，而且報告數字看起來完全合理。

## Skill_Index 漂移：上游把 row 追加到檔案尾端

**觸發**：上游 commit `bbe119b6b1`（2026-12-07 07:37 UTC）的 diff 末尾：

    +| bb-browser | skills/browser-web-social/bb-browser/SKILL.md | 使用 bb-browser 操作既有瀏覽器與網站 adapter。 | 視網站而定 |

**兩個獨立缺陷**：
1. **位置錯**：追加在**整個檔案尾端**（`## Root-level Skills` section 之後），不在 `browser-web-social` 這個 section 裡 → 該 row 被計入 Summary 總數，卻不屬於任何 section → per-section drift。
2. **值域錯**：api_key cell 寫 `視網站而定`，但 Legend 只有三個合法值（`需要` / `可能需要` / `不需要`）→ api_key 分解加不出來。

**症狀**：`skill-index-check.py` → `Root-level Skills: header=156, actual=157` + `Header: 763 vs actual 764`，但 **dangling 0 / purpose 0 / 其他六項全綠** → 典型的「局部綠」假訊號。

**修法**：
- 把 row 移到正確 section（`browser-web-social`），依字母序插入。
- api_key 正規化為 **`可能需要`**：它操作**使用者已登入的瀏覽器 session**（cookies / tokens 在途），與同 section 的 `web-access` / `X-note` / `test-browser` 一致。
- description 改用 SKILL.md frontmatter 原文。
- 重算全部計數：Active Skills **763 → 764**、可能需要 **195 → 196**、browser section **92 → 93**、Category Map Root-level **155 → 156**、Category Map sum **762 → 764**。
- 補一段 dated changelog 記錄成因（**metadata 與內容同一次 commit 更新**，避免日後再產生無價值的口徑修正 commit）。
- 修後 `skill-index-check.py` → **OVERALL: ✓ ALL CLEAN**（7/7，764 rows / 8 sections）。

**注意**：Category Map 的 Root-level 是 **standalone skills** 口徑，與 `## Root-level Skills` section header（156）**不同義** —— 前者數的是 repo root 直屬 skill，後者數的是 section 內的 row 數。兩者碰巧同值但來源不同，改動時務必分開算。

## 每小時 job 長期 error 的真正根因（已修）

**症狀**：`33f50df6ac6b`（Neat-freak 每日四次雙目標掃描）長期 `last_status=error`。
**根因**：`sync-check.py` 把 Agent repo 內兩個 legitimate script 判成「EXTRA in workspace」：

    + scripts/crlf_safe.py
    + scripts/guards.py

這兩檔由上游 commit `f51b6ce275`（2026-12-06 20:17 UTC，「add vault link-repair guard module
(guards.py) + CRLF-safe byte editor (crlf_safe.py) — 2026-12-06 defrag findings」）加進
Agent repo，但 **canonical `~/.hermes/skills/neat-freak/scripts/` 沒有** → canonical 落後 repo。

`sync-check.py` 回 **exit 1** → hourly script 第 41 行 `FAILED=1` → job 恆為 error。
（這正是 Pattern H 的雙軌結構陷阱：**canonical 落後共享 repo** → 必須補回 canonical。）

**修法**：把兩檔補進 canonical（md5 `29680f85…` / `34742c85…`），並同步到 OpenClaw workspace 副本。
→ `sync-check.py` → **RESULT: CLEAN / exit 0** → hourly script → **exit 0，1 項警告**（reverse-sync drift，非致命）。

**殘留**：`reverse-sync-check.py` 仍報 **FORWARD-DRIFT 378 檔 / REPO-ONLY 130 檔**（我的獨立重算口徑；
官方腳本報 342 / 107，因它只印前 10 筆並做了自己的過濾）。集中在 `x-note`（142）、`research`（129）、
`devops`（40）、`darwin-skill`（28）、`kaw`（20）—— **屬結構／代際差，非本輪 scope**。

## 本輪量測

- **Vault**：開頭 `origin/main...HEAD` = **0/0**；工作樹 2 檔 modified（`LLM-Wiki-Index.md` /
  `LLM-Wiki-Ingest-Log.md`，x-agent 於 12-07 寫入）+ 1 untracked（`00-Inbox/2026-12-07_x-note_double_burger_2_886791_用目標與創作取代囤積知識.md`）
  → **本輪 commit 只含 227 檔 link 修復**，那 3 筆**保持 unstaged 不混入**。
  本輪 commit `106c6247a`（227 檔 / 2727 ins / 2727 del，**零刪除**）。
  stash **3 筆完整保留**（`news-20261207-wip`、`x-agent-20261204-index-wip`、`rebase-wip-20261201-1323`）。
- **死鏈**：受影響 227 檔 path 型死鏈 **3581 → 813**（**-2768**）；全 vault live link target 殘留重複前綴 **0**；
  全 vault path 型 link 82,351 條 → unique-resolvable 70,934 / dead 11,415 / ambiguous 2（**11,415 為既有積壓，非本輪造成**）。
- **Agent repo**：開頭 0/0，工作樹乾淨 → 本輪 commit `71e071ddc9`（`docs/Skill_Index.md`，10 ins / 9 del）。
- **Skill_Index**：**763 → 764**（基準數更新，下一輪勿沿用 763）。
- **skill 三副本**：SKILL.md 五份 md5 全等 `db57d49b54acb667c46027732c04a34e`（3,524 行）；
  `references/` **144 檔 ×3 全等**；`scripts/` **13 檔 ×3 全等**（新增 crlf_safe.py / guards.py）。
- **collision**：662 unique / 4 same-name / 4 identical / **0 AMBIG**。
- **mojibake**：15,183 檔 **0 hits**。
- **cron output**：清理 **23 檔 / 519.9 KB**。
- **備份**：`hermes-backup-20261207_000042.tar.gz`（**12,591 筆** / memory 三軌 3 命中 / `.env` ×6 / kanban.db ✓）。
- **磁碟**：48G avail (77%)。
- **併發寫入者**：盤點期間 **56 個進程** cwd 指向 vault（`omp` ×3、`herdr-core` serve/hold、`herdr-app`、
  `codex app-server-daemon` ×3、chrome-devtools-mcp、herdr-coreserve/connect）。

## 未處理 / 待裁決

1. **Vault `106c6247a` 與 Agent repo `71e071ddc9` 是否 push** —— 本 job 規則：commit 後待檢查再推。
2. **11,415 條既有 path 型死鏈積壓** —— 本輪只修 regression，未做全 vault 掃描式修復（範圍過大）。
3. **`reverse-sync-check.py` 的 FORWARD-DRIFT 378 檔** —— 集中在 x-note / research / devops / darwin-skill / kaw，
   屬結構代際差，需人工判斷是否補齊（不在本輪 scope）。
4. **canonical 78 個 skill 目錄不在 Agent repo** —— 長期存在的結構差，本輪未動。
5. **`bb-browser` 只存在於 Agent repo**（canonical / workspace 皆無同名 skill）→ 已確認**無名稱碰撞**，
   但 `~/.hermes/skills/` 下無此 skill 代表 Hermes runtime 載不到它。

## 回歸守門（新增建議）

- 任何「prefix rewrite / path rewrite」批次，**必須驗證相鄰 segment 是否重複**，
  而不只驗「目標檔案是否存在」。
- 批次修補後**重跑全 vault 掃描**，確認 live link target 殘留 = 0（不能只看自己修的那批檔）。
- 任何 byte-level 修補：**longest-first** + **從乾淨狀態重跑** + **line-count 與 EOL 守恆驗證**。
- `git ls-files` 一律 `-z` + `core.quotepath=false`。
- canonical 落後共享 repo 時，`sync-check.py` 會回 exit 1 → **hourly job 恆 error**；
  看到 hourly error 先查 `sync-check.py` 的 exit code，不要先懷疑 vault。
