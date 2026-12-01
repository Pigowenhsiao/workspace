# neat-freak session — 2026-11-30 16:00 UTC (/home/pigo)

第三十 run（本機 `/home/pigo`）。上游 `/home/x` 同日已跑 12:00 / 18:00 CST 兩輪，
本輪為 16:00 UTC 補跑，**三輪互補**。

本輪主軸：**canonical `~/.hermes` 落後共享 Agent repo 達 6 檔 → 單向補齊** +
**新 AMBIG `gstack-claude-code`（Pattern VVV 於 11-30 01:04 復發）** +
**每日備份 cron 靜默失敗（回報 ok 但無 tarball）→ 手動補跑**。

## 新 Pattern TTTT：cron job 回報 `last_status=ok` 但 agent turn 被截斷 → 交付物根本沒產出

### 症狀

Hermes 每日智慧備份 cron（job `337ca0092eb1`，`0 0 * * *`）在 11-30 00:02 的
cron output 檔 `~/.hermes/cron/output/337ca0092eb1/2026-11-30_00-02-27.md` 中，
**final response 只有一行**：

> No backup-specific lessons found. Let me check the `.hermes` top-level structure
> to confirm what will be included, then run the script.

agent turn 在「準備執行腳本」的前一句就結束了 →
`~/Documents/hermes-backups/hermes-backup-20261130_*.tar.gz` **不存在**，
但 registry 裡 `last_status=ok`、`last_error=null`、`failure_streak=0`。

### 根因

1. job 是 **agent 型**（`no_agent=False` + prompt），交付物必須由 agent turn 實際執行腳本才會產生。
2. agent turn 可能**在執行工具前被截斷**（長 prompt + 輸出預算耗盡 / provider 異常 / 中斷）。
3. registry 只記 job 的**回覆產出**，不驗證**任務的實際產物** → 綠燈。

這是 Pattern FFFF 的**姊妹型**：Pattern FFFF 是「宣告的 skill 沒載入但 job 報綠燈」，
Pattern TTTT 是「宣告的任務沒執行但 job 報綠燈」。**共同根因都是 registry 缺少產物層斷言。**

### 預防

1. **健康判定必須查「產物存在性」，不可只看 `last_status`**。
   neat-freak Phase 5 應改為斷言「今日 tarball 存在且 `tar -tzf` 可列出內容」，
   而非目視 job 狀態。
2. **能改成 script 型的 job 就改**：`no_agent=True` + `script:` 走純腳本路徑，
   繞開 agent turn 截斷這個失效點（本例 backup job 完全適合）。
3. 每日備份這類「必須產出實體檔」的關鍵路徑，**應有第二道獨立產物檢查**（例如 neat-freak 自己的 Phase 5）。
4. 若必須保留 agent 型 job，則在 prompt 內加**硬性順序約束**：先執行腳本 → 再輸出回報。

### 本輪實測

```bash
# 1. 找出「回報 ok 但無今日產物」的 job
python3 - <<'PY'
import json, os, glob, datetime
d=json.load(open('/home/pigo/.hermes/cron/jobs.json'))
jobs = d if isinstance(d,list) else d.get('jobs',d)
if isinstance(jobs,dict): jobs=list(jobs.values())
today=datetime.date.today().strftime('%Y%m%d')
for j in jobs:
    if j.get('id')=='337ca0092eb1':
        print(j.get('name'), j.get('last_status'), j.get('last_error'))
PY
# 2. 核對產物
ls -la ~/Documents/hermes-backups/ | grep "$(date +%Y%m%d)"
# → 11-30 當天無任何 tar.gz（直到本輪手動補跑）
```

補跑：`bash /home/pigo/backup-hermes.sh` → `hermes-backup-20261130_160909.tar.gz`（109 MB），
驗證 7/7 OK、skills 11,173 筆、輪替 7 份。

## 新發現：canonical `~/.hermes` 是共享 repo 的**下游消費者**，卻沒有反向同步機制

### 症狀

進場時 canonical `~/.hermes/skills/neat-freak/SKILL.md` 停在 **11-16 版**
（md5 `da51d6e5ee43ef6888396bd7cac4b327`，3115 行），
而共享 Agent repo 版已到 **11-30**（md5 `be863a07cee6ebc14252cdbed96ed838`，3129 行）。
**落差 6 檔**，且其中包含**功能性修補**：

| 檔案 | canonical 缺什麼 | 後果 |
|------|-----------------|------|
| `scripts/mojibake-repair.py` | `EXEMPT_MARKER` 豁免（11-28 Pattern KKKK 修補） | **教材本體會被自己的工具修壞**（合法 `Å³` → `ų`） |
| `scripts/skill-collision-check.py` | 11-29 語意修訂 | 碰撞報告語意過時（cron 影響判定被誇大） |
| `references/skill-index-2026-11-26b-session.md` | `<!-- mojibake-exempt -->` 標記行 | 上一列的豁免前提失效 |
| `SKILL.md` | 11-28 / 11-29 / 11-30 / 11-30b 四段附錄 | 教材與 session reference 不可達 |

### 為何這不是既有 Pattern

Pattern TTT 處理的是「canonical ↔ workspace **同一 skill 的兩份樹**內容分歧」，
判定方向用 superset 測試。本例的關鍵差異：

- 比較對象不是兩棵 skill 樹，而是 **canonical skill 樹 vs 共享 Agent repo**。
- 共享 repo 是**跨主機共同上游**（`/home/x` 與 `/home/pigo` 都推同一份），
  canonical 是它的**單向消費者**——**canonical 沒有任何機制把 repo 的更新吃回來**。
- 因此落差會**每一輪重新累積**，除非有人手動同步。

### 本輪處置

superset 測試（canonical-only 行 = 0，嚴格單向）→ 安全單向補齊：

```bash
tar -czf ~/.hermes/cache/scratch/neat-freak-backup-20261130/canonical-skill-tree.tar.gz \
    -C /home/pigo/.hermes/skills neat-freak          # 先備份
cp -p <repo>/skills/neat-freak/SKILL.md                 ~/.hermes/skills/neat-freak/SKILL.md
cp -p <repo>/skills/neat-freak/scripts/*.py             ~/.hermes/skills/neat-freak/scripts/
cp -p <repo>/skills/neat-freak/references/*.md          ~/.hermes/skills/neat-freak/references/
# 再同步到 OpenClaw workspace（skills/ 與 repo-root 兩份）
```

同步後 **5 份 SKILL.md md5 全等 `be863a07…`**、**139 檔 tree byte-identical（0 divergent）**、
`sync-check.py` 對兩個目標皆 `RESULT: CLEAN`。

### 預防

1. neat-freak Phase 3 應把「canonical vs 共享 Agent repo」列為**常態檢查項**，
   而非只在「workspace sync copy」層面檢查。
2. **canonical 的更新來源必須明確**：本例是共享 repo，方向恆為 repo → canonical。
3. 若 canonical 落後且 superset 嚴格單向 → 直接補齊；若雙向分歧 → 走既有裁決流程。
4. 附帶效益：補齊後 `mojibake-repair.py` 才帶 `EXEMPT_MARKER`，
   **本輪實測 14,969 檔 0 hits**，證明教材本體（`skill-index-2026-11-26b-session.md`，
   含刻意保留的 `Å³` / `â€"`）**未被自我修復** → Pattern KKKK 修補在本機首次生效並驗證。

## 新 AMBIG：`gstack-claude-code`（Pattern VVV 於 2026-11-30 01:04 復發）

### 量測

```
unique skill names: 656
same-name groups: 5
identical SKILL.md groups: 4
AMBIGUOUS groups: 1
  AMBIG  gstack-claude-code
          ~/.hermes/skills/gstack-claude-code/SKILL.md        (10-27, md5 2eecab3f…, 47,800 B)
          ~/.hermes/skills/gstack/gstack-claude-code/SKILL.md  (11-30 01:04, md5 cddb39de…, 27,485 B)  <- newest
```

`skill_view('gstack-claude-code')` → **Ambiguous skill name**，bare-name 查找失敗。

### 兩份內容差異（皆 AUTO-GENERATED from SKILL.md.tmpl）

- root 版（10-27）：frontmatter description 較長，含「Use for "claude review"…」；
  內文有 `## Preamble (run first)`。
- category 版（11-30 01:04）：frontmatter description 較精簡；
  有 **`sections/` 子目錄** + **shared preamble 機制**
  （`preamble.md` + `eb1254b1b3ab` content id）。

→ 兩者**不是同一份的不同長度**，而是**上游生成器改了輸出格式**（新版加了 shared preamble + sections 拆檔）。
category 版較新且功能較完整，但 root 版是 10 月的舊版。

### 影響評估

- **無 cron job 綁定 `gstack-claude-code`**（實測 `jobs.json` 全部 skills 綁定中僅
  `morning-brief` 綁 `productivity/aihot`）→ 目前為**手動查找風險，非 cron 失效**。
- 但 `~/.hermes/skills/gstack/` 下有 **62 個** category skill，root 層另有 3 個 `gstack-*`；
  兩層同名只有這一組 → 尚未全面失控，但**新增入口成立**。

### 來源

`~/.hermes/skills/gstack/` 整棵的 mtime 為 **2026-11-30 01:04:27**（62 個子目錄同一秒），
且含嵌套的 `gstack/gstack/` → 像是**安裝器在 category 路徑下重新鋪了一份 skill 集合**，
連帶建立了 `gstack/gstack-claude-code`。這正是 Pattern VVV 的復發源頭：
**curator / 安裝器在 category 路徑下建立同名 skill**。

### 建議（待 Pigo 裁定，未執行）

1. 以 category 版為準，把 root 版整棵 `mv` 進 `~/.hermes/skills/.archive/`（先備份 tarball）；
2. 或以 root 版為準反向處理；
3. 或改 frontmatter `name` 區分兩者（**需改上游生成模板**，非本機可單方面解決）。
4. **不可**用 curator 的 category 寫入路徑再建立同名 skill。

## 新發現：cron job 的 legacy `skill` 欄位是死 binding

### 量測

job `cf6d3fac7156`（morning-brief）同時帶：

```json
"skills": ["productivity/aihot"],
"skill":   "research/aihot"
```

`cron/scheduler_prompt.py::_job_skill_names()` 的實作：

```python
skills = job.get("skills")
if skills is None:
    legacy = job.get("skill")
    skills = [legacy] if legacy else []
elif isinstance(skills, str):
    skills = [skills]
```

→ **`skills` 有值時 legacy `skill` 欄位被完全忽略**。實測 11-29 cron output 第 10 行確認
載入的是 `productivity/aihot`。

而 `research/aihot` **已不存在於 skills root**（11-26 批次 archive 移至
`.archive/ambig-2026-11-26/research/aihot/`）→ 該欄位是**死 binding**。

### 結論

- **不影響實際執行**（`skills` 有值）。
- 但 `skill_view()` 全量掃描會把它報成 `UNRESOLVABLE` → **污染 Pattern FFFF 的量測訊號**。
- 屬 cron 設定殘留，**修改 job 欄位需 Pigo 確認**（本輪未動）。

## 碰撞數 26 → 1：真實下降，非偵測回歸（交叉驗證）

本輪 `skill-collision-check.py` 報 AMBIG 由 11-26 的 26 降為 **1**。
這在「腳本同時被改版」的情況下極易是**假訊號**（新腳本漏判）。交叉驗證：

```bash
# 用 11-16 舊版 canonical 腳本（解壓自本輪備份）重跑同一環境
python3 /tmp/nf-old/neat-freak/scripts/skill-collision-check.py
# → 656 unique / 5 groups / 4 identical / 1 AMBIG   ← 同樣 1
```

→ **舊版腳本也得 1**，確認是**環境實變**。實際原因：

- 11-26 22:33 的**批次 archive**：`~/.hermes/skills/.archive/ambig-2026-11-26/`
  （18 個子目錄 / 47 檔）把 25 組同名副本移出 loader 視域。
- 該 archive 是 AMBIG 由 26 降為 1 的**唯一證據來源** → **不可刪除**。

### 預防

**collision 數下降時必須交叉驗證**：用舊版腳本重跑同一環境，
不可只看新舊數字就當成修好或當成壞掉。

## Phase 1 — Vault Git

- `origin/main...HEAD` = 0/0；working tree **完全乾淨**（0 筆）。
- `git fsck --full` → **3 dangling commit + 21 dangling tree + 5 dangling blob**。
  - 3 個 dangling commit 仍為 11-25 WIP stash 殘留（`dd76d8aacd` / `6eba4dcfcd` / `1a2617f687`）→ 依零刪除原則保留。
  - dangling tree 由 11-26 的 15 增至 **21**、blob 由 2 增至 **5**（+6 tree / +3 blob）→
    推測來自 11-26 之後的 Vault commit 被 reflog 回收。**本輪首次觀察到增量**，已如實記錄。
- `stash@{0}: autostash` 仍在（**未 drop**）。
- `00-Inbox/` **8 檔**：3 筆今日 `2026-11-30_youtube_*` + `AI-Builders-Digest-20261129.md` +
  `Finance/` + `STATUS_ALL.md` + `index.md` + `log.md`。
  今日新增 3 筆 YouTube 筆記**尚未見下游索引收錄**（待觀察，未擅改）。
- **6 個 active writer**（bash ×2、omp ×2、omp daemon、python3）cwd 位於 Vault → **不 commit Vault**。
- 磁碟：217G total / 153G used / 55G avail（74%）。

## Phase 2 — Memory 三軌

- `P0-core.md` → **IDENTICAL**（md5 `ab3f10a6…`）。
- `P2-30days.md` → **IDENTICAL**（md5 `1e301a99…`）。
- `P1-90days.md` → canonical（1,965 B）與 repo 副本（2,920 B）**分歧** — Pattern MMMM 的設計：
  repo 副本是「/home/pigo 實測」＋「/home/x 實測」**兩邊並陳的超集** → **不以 canonical 覆寫**。
- 本機複測（2026-11-30 16:0x）：`himalaya` / `xurl` / `gmail_app_password.txt` /
  `config.toml` **全 EXISTS**；`jobs.json` 含 `mail-triage` 4 處、job `6ca3edf45d2b`（每日 02:00）
  **enabled + last_status=ok** → 本機事實**仍成立**，repo 副本的 /home/pigo 段落**無需更新**。
- **HF papers 競態裁定複核**：Hermes `24ee57ac0783`（0 1 * * *）enabled + ok；
  OpenClaw `~/.openclaw/cron/jobs.json` 已遷移（僅剩 `.bak` / `.migrated`，最後修改 2026-06-16）→
  **「OpenClaw 端已 disable、留 Hermes 端為唯一權威」的裁定仍有效**。
- `memory/index.md`：19 個引用**全部存在**（0 missing）；`memory/learning/` 17 檔**全部已索引**（0 unindexed）。

## Phase 3 — Skill 一致性

- `sync-check.py`（canonical ↔ Agent repo）→ **RESULT: CLEAN**。
- `sync-check.py`（canonical ↔ OpenClaw workspace）→ **RESULT: CLEAN**。
- 全樹比對：canonical 139 檔 vs repo 140 檔，**divergent = []**；
  差集僅 `SKILL.md.bak-20261110`（canonical 端）與 `README.md` / `Readme.md`（repo 端，**byte-identical 雙檔**）。
- **SKILL.md 五份 md5 全等 `be863a07cee6ebc14252cdbed96ed838`**
  （canonical / Agent `skills/` / Agent repo-root / OpenClaw `skills/` / OpenClaw repo-root）。
- `skill-index-check.py` → `OVERALL: ✓ ALL CLEAN`
  （762/762、8 sections、dangling 0、purpose 腐蝕 0、API key 32+195+535、Skill_Category 582）。
- `verify-skill-frontmatter.sh neat-freak` → `[OK]`。
- `mojibake-repair.py`（含 EXEMPT_MARKER）→ **14,969 md / 0 hits**。
- cron 宣告 13 個 skill：12 個 `success=True`、`research/aihot` False（死 binding，不影響執行）。

## Phase 4 — Cron output retention

- dry-run → **69 檔 / 1,389.5 KB**；正式執行 → removed 69；複掃 → **0 檔剩餘**。
- 現況：232 個 .md / 3.9 MB。

## Phase 5 — Hermes backup

- 每日 tarball（**cron 漏跑，本輪手動補**）：`hermes-backup-20261130_160909.tar.gz`（**109 MB**），輪替 7 份。
- workspace backup：`~/.hermes/workspace-backups/20261130_160826/`（14 MB / 7 paths），輪替 2 → **3 份**。
- **備份覆蓋率複測（Pattern NNNN，11-26 修補後維持綠）**：11-29 tarball 12,575 筆，
  memory 三軌全在、`skills/` 11,167、`plugins/` 1,032、`kanban.db` 1、`.env` **6**
  （`./.env` + `profiles/{kaw,命大師,ppt-master,Analysis}/.env` + `external/Documents/.env`）
  → **記憶三軌 / skills / plugins / kanban.db / 全部 profile `.env` 皆在備份內**。
  → **11-25 / 11-26 連續兩輪的 Decision #2 已實質解決**，本輪起降級為常態檢查。

## 三 repo 狀態（本 run 未 push）

- **Vault**：0/0，working tree 乾淨，6 個 active writer → 不 commit。
- **Agent repo**：進場 12/0 → `git pull --ff-only` → **0/0**；working tree **0 筆**。
- **OpenClaw workspace**：0/0；working tree **20 筆**
  （本輪 skill 同步 7 筆 M + 其他 session 產物 13 筆：`DREAMS.md` / `LOOP-STATE.md` / dreaming 筆記）。
- **canonical `~/.hermes`**（非 git repo）：6 檔補齊已落磁碟。

## 本輪未做

- 三 repo **均未 push**；workspace 變更只留工作樹（夾雜其他 session 產物，不可混 commit）。
- Vault dangling commit / tree / blob **均未刪**（3 + 21 + 5）；`stash@{0}` **未 drop**。
- 新 AMBIG `gstack-claude-code` **未搬移**（需 Pigo 指定權威版）。
- 死 binding `research/aihot` **未清理**（cron 設定變更需 Pigo 確認）。
- 記憶三軌 **未 commit**（只做檔案層同步）。
- **未刪除任何 Vault 資料、未對外發送或發布任何內容。**
