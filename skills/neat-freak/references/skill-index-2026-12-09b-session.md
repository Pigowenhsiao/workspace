# Skill Index Session — 2026-12-09 16:00 UTC run（第四十一 run，/home/pigo）

> OpenClaw cron `31f0439f-532f-4e3e-8e14-38d4a82aadd1`（neat-freak daily sync，`0 */12 * * *` Asia/Taipei）。
> 延續同日 04:00 UTC 輪（第四十 run，見 `references/skill-index-2026-12-08b-session.md`）——
> **該輪因 minimax Token Plan 402 billing 失敗**，本輪是自該次失敗後第一次真正執行的整輪。

## 本輪性質

**實質修復輪**。修掉兩處真實的知識層缺口：

1. **Pattern EEEEE（新）**：upstream 新增 root-level skill 後**索引未同步** —— 補 `frontend-design` row + 四個計數。
2. **Pattern FFFFF（新）**：SKILL.md **五份副本中第五份長期失檢** —— `~/.openclaw/workspace/neat-freak/SKILL.md`
   停在 3,656 行（canonical 已 3,700 行），`sync-check.py` 根本不看這條路徑。

## 量測值

### Phase 1 — Vault Git（`~/Documents/Pigo_Obsidian`）

| 項目 | 值 |
|---|---|
| branch | `main`，`origin/main...HEAD` = **0/0**（已同步） |
| 工作樹 | **1 檔** modified：`07-Daily/Briefing/2026/12/2026-12-09-晚報.md`（併發 job 寫入） |
| stash | **3 筆**完整保留（`news-20261207-wip` / `x-agent-20261204-index-wip` / `rebase-wip-20261201-1323`） |
| `LC_ALL=C git fsck --full` | **18 dangling**、**missing = 0**（逐一 `git cat-file -t` 驗證全在磁碟，不清理） |
| 併發寫入者 | **17 個行程 cwd = Vault**（omp / herdr-core / chrome / bb-browser node）→ 依通則**未對 Vault 做任何 commit** |
| 磁碟 | **78G avail (63%)** |

### Phase 2 — 三 repo 狀態

| Repo | 狀態 |
|---|---|
| Agent repo | branch `main`，工作樹**本輪修改前乾淨**，`origin/main` 已含 `cfc9f5816f`（765→766） |
| OpenClaw workspace | branch `neat-freak-2026-11-30`，對 `origin/neat-freak-2026-11-30` = 0/0 |
| Vault | 0/0 |

記憶三軌：`P0-core.md` canonical ↔ repo **IDENTICAL**（md5 `ab3f10a6…`）；
`P2-30days.md` **IDENTICAL**（md5 `1e301a99…`）；`P1-90days.md` canonical 1,965 B vs repo 2,920 B
= Pattern MMMM 設計（repo 為兩主機並陳超集）→ 不覆寫。

### Phase 3 — Skill 一致性 / 索引口徑

| 檢查 | 結果 |
|---|---|
| `sync-check.py` | **CLEAN / exit 0**（canonical ↔ Agent repo 全檔 byte-identical；repo-root copy in sync；`__pycache__` 乾淨） |
| `skill-index-check.py`（修前） | ALL CLEAN (7/7)，**766 rows** / 8 sections / api_key 32+197+537 |
| `skill-index-check.py`（修後） | ALL CLEAN (7/7)，**767 rows** / 8 sections / api_key 32+197+**538** |
| `verify-patch.py` | Summary **MATCH** / Per-section **ALL CLEAN (8 sections)** |
| 獨立三口徑 count | actual **767** = Summary **767** = Category Map sum **767** |
| 雙向比對（disk ↔ index） | disk-only（排除 `_dead-skills`/`_revived`/`*.bak`/`examples/`/`test/fixtures`/`.agents/`）= **0**；index-only dangling = **0** |
| collision（Hermes root） | 662 unique / 4 same-name / 4 identical / **0 AMBIG** |
| collision（Agent repo tree） | 既有 AMBIG 群組 + **新 `frontend-design` AMBIG**（本輪上游帶入，見下） |
| collision（OpenClaw workspace tree） | 114 unique / **0 same-name / 0 AMBIG** |
| `mojibake-repair.py` | **15,217 md scanned, 0 hits** |
| frontmatter YAML（3 棵樹） | Agent repo 1,586 / OpenClaw 114 → **0 invalid**；Hermes root 666 → **5 個 yaml 假陽性**（見下） |

### 本輪實際修改

| 檔案 | 修改 |
|---|---|
| `docs/Skill_Index.md` | ① 新增 `frontend-design` row（Root-level 區段、字母序 `expert-skill` → `frontend-design` → `follow-builders` → `git-broken-submodule-recovery`）；② description 用 frontmatter 原文（233 字，未截斷）；③ api_key = `不需要`；④ 四個計數更新（Active 766→767、不需要 537→538、Root-level 158→159、Category Map sum 766→767）；⑤ header 加 `repair 2026-12-09b`；⑥ `Last updated` 改寫並把原 12-09 條目降為 `Previous`（metadata 與內容同 commit） |
| `docs/.index-rebuild/02-input-G8-root-level.json` | 補 `frontend-design` entry（64 筆） |
| `docs/.index-rebuild/03-rows-G8.md` | 補 row + header `63` → `64` |
| `AGENTS.md`（OpenClaw workspace） | L44 + L107：`765` → **`767`** |
| `skills/neat-freak/SKILL.md` + 4 份鏡像 | 新增 Pattern EEEEE + Pattern FFFFF + 本輪附錄條目 |
| `references/skill-index-2026-12-09b-session.md`（新增 ×3 + repo-root mirror） | 本輪 run log |

## Pattern EEEEE：upstream 新增 root-level skill 後索引未同步 —— 補列時會製造名稱碰撞

**現象**：upstream commit `cfc9f5816f`（2026-12-09 06:39 UTC）新增 `skills/frontend-design/SKILL.md`
（47 行，Anthropic frontend-design skill 改寫版）**並同時把 `auditing-agent-docs` 補進索引**，
但 **`frontend-design` 本身沒被補** → 索引對該 skill 完全不可見。

**為什麼舊檢查抓不到**：
- `skill-index-check.py` 的 dangling 檢查是「**索引有但磁碟沒有**」→ 單向，**看不到磁碟有但索引沒有**。
- 索引重建快照 `docs/.index-rebuild/01-disk-inventory.json` mtime = **2026-08-24**，
  早於 `skills/frontend-design/` 的加入（2026-12-09）→ 快照天然漏掃（Pattern DDDDD 同根因）。
- 上游自己就是用「補快照 → 增量修索引」的流程，因此 upstream 的修法與本 skill 的修法**撞在一起**，
  上游只補了它自己注意到的那一個。

**診斷鏈（可複用）**：

```bash
# 1. 雙向比對：磁碟有、索引沒有（排除歷史/備份/範例目錄）
cd ~/Documents/Agent
python3 -c "
import os,re
lines=open('docs/Skill_Index.md').read().split('\n')
idx=set()
for l in lines:
    if re.match(r'^\| [A-Za-z0-9]', l) and 'SKILL.md' in l:
        m=re.search(r'(skills/[^\s|]+\.md)', l)
        if m: idx.add(os.path.normpath(m.group(1)))
SKIP={'.git','node_modules','__pycache__','.venv','_dead-skills','.agents','examples','test','fixtures'}
disk=set()
for dp,dirs,files in os.walk('skills'):
    dirs[:]=[d for d in dirs if d not in SKIP and not d.endswith('_revived') and not d.endswith('.bak')]
    if 'SKILL.md' in files: disk.add(os.path.normpath(os.path.join(dp,'SKILL.md')))
print([d for d in sorted(disk) if d not in idx])
"
#   → ['skills/frontend-design/SKILL.md']   ← ★ 就是它

# 2. 快照漏掃確認
python3 -c "import json; d=json.load(open('docs/.index-rebuild/01-disk-inventory.json')); \
  print('frontend-design' in json.dumps(d))"
#   → False（快照 2026-08-24，早於加入日）

# 3. ★ 補列前必查名稱碰撞（本輪的關鍵教訓）
python3 ~/.hermes/skills/neat-freak/scripts/skill-collision-check.py --root ~/Documents/Agent/skills \
  | grep -A4 frontend-design
#   → AMBIG frontend-design
#       skills/design-frontend-visual/frontend-design/SKILL.md      (md5 b7ea212f…)
#       skills/design-frontend-visual_revived/frontend-design/SKILL.md
#       skills/frontend-design/SKILL.md                            (md5 36314790…)  ← newest
```

**為什麼這裡的碰撞特別值得注意**：
索引裡**早已有** `frontend-design` 這一列（指向 `skills/design-frontend-visual/frontend-design/SKILL.md`，
描述是「Build web interfaces with genuine design quality, not AI slop…」，api_key `可能需要`）。
上游新搬進來的是**同名但內容不同**的版本（描述「Use when creating or substantially reshaping a web interface…」，
api_key 應為 `不需要`）。兩者 md5 不同 → `provably_same_skill()` 回 False → loader **拒絕猜** → bare-name `frontend-design` 變 AMBIG。

**通則**：
1. **補列前必查同名碰撞** —— 索引裡同名 row 已存在時，「補列」不是新增一列，而是製造歧義。
2. **同名不同內容要並列而非覆寫** —— 兩列都留，各自指向自己的路徑（loader 會標 AMBIG 由人裁決，
   而不是讓索引單方面宣告「這一版才是真的」）。
3. **api_key 必須各自按 frontmatter 實掃**，不能沿用同名舊列的判定。
4. **索引漏列不影響 skill 載入**（Hermes 掃磁碟不讀 index），但影響「人用索引找 skill」與下游引用。
5. **`skill-index-check.py` 的 dangling 是單向的** —— 「磁碟有但索引沒有」要用獨立雙向比對抓，
   不能指望 checker。

## Pattern FFFFF：SKILL.md 的「五份副本」中，第五份從未被任何 checker 覆蓋

**現象**：`~/.openclaw/workspace/neat-freak/SKILL.md`（**OpenClaw workspace repo-root 鏡像**）
停在 **3,656 行 / md5 `99f1884d…`**，canonical 已是 **3,700 行 / md5 `9b52e9d4…`**。
12-08 的 run handover 宣稱「SKILL.md **三份** md5 全等 `9b52e9d4…`」——**宣稱本身就有缺口**：
實際存在**五份**副本，而當時的量測只列了三份。

**五份副本的完整清單**：

| # | 路徑 | 誰看它 |
|---|---|---|
| 1 | `~/.hermes/skills/neat-freak/SKILL.md` | **canonical**（真正的來源） |
| 2 | `~/Documents/Agent/skills/neat-freak/SKILL.md` | `sync-check.py` content-consistency ✅ |
| 3 | `~/Documents/Agent/neat-freak/SKILL.md` | `sync-check.py` repo-root copy ✅ |
| 4 | `~/.openclaw/workspace/skills/neat-freak/SKILL.md` | `sync-check.py` 的 workspace 目標 ✅ |
| 5 | `~/.openclaw/workspace/neat-freak/SKILL.md` | **沒有任何 checker 看它** ❌ ← 本輪抓到 |

**為什麼第 5 份會漏**：
- `sync-check.py` 的 workspace 目標是 `~/Documents/Agent`（`WORKSPACE_ROOT` env），
  **不會**掃 `~/.openclaw/workspace` 的 repo-root 鏡像。
- 12-08 run 的 commit `87a289b` 只同步了 `skills/neat-freak/`（第 4 份），
  **沒有同步** workspace 的 repo-root `neat-freak/`（第 5 份）→ 落後是**必然**，不是意外。
- 歷史 handover 一律寫「三份 md5 全等」，量測口徑本身漏了 2 份 → **每次都「全綠」，
  因為從來沒有量過第 5 份**。

**為什麼第 5 份值得修**：
`~/.openclaw/workspace/` 是 **OpenClaw 自己**的工作區。`~/.openclaw/workspace/neat-freak/SKILL.md`
落後 44 行 → OpenClaw 端若用這份當 context，看到的是**舊的 pattern 集**，
其中**不含本 skill 最新寫入的 Pattern**（本輪寫的 EEEEE / FFFFF 就看不到）。

**通則**：
1. **「同一份內容有多份副本」時，先列出所有副本位置**（Pattern XXXX 早已寫過，
   但口徑只列了 3 份 → 漏 2 份 → 同一個坑第 N 次）。
2. **量測報告寫「N 份全等」時，N 必須等於磁碟上實際存在的份數** ——
   用 `find` / `md5sum` 實際列舉，不要靠記憶。
3. **checker 沒覆蓋到的路徑，會安靜地一直落後** —— 修根因是「把路徑納入 checker」，
   不是「再手動 `cp` 一次」。
4. **自我參照的 SKILL.md 落後 = pattern 集落後** → 新寫的 pattern 在另一端根本看不到。

**本輪修法**：
- 把第 5 份以 **byte-identical copy** 對齊 canonical（md5 驗證），不是整檔覆蓋猜測。
- **本輪同時把「五份」這個口徑寫進 SKILL.md 與 handover**，避免下一輪又寫「三份」。

## Hermes root 5 個 frontmatter「yaml 假陽性」

`/usr/bin/python3` + `yaml.safe_load` 掃 666 個 SKILL.md → 5 個 invalid。但用 **Hermes 自己的 parser**
（`agent.skill_utils.parse_frontmatter(content)`，注意簽章是**收 content 不是收路徑**）複驗：

| Skill | yaml.safe_load | Hermes parser | 真實狀態 |
|---|---|---|---|
| `creative/khazix-writer` | ✗ | ✓ `name='khazix-writer'` | frontmatter 內含 `**重要：…**` markdown 行 → yaml 不合法但 Hermes 可解析 |
| `lint` | ✗ | ✓ `name='lint'` | 同上 |
| `productivity/obsidian-cli` | ✗ | ✓ `name='obsidian-cli'` | 同上 |
| `openclaw-imports/lightpanda-browser` | ✗ | ✓ `name='Lightpanda'` | `metadata` 下的巢狀結構 |
| `openclaw-imports/codex-safety-hooks` | ✗ | ✓（無 frontmatter，`name=None`） | **canonical 版根本沒有 frontmatter**；OpenClaw workspace 副本**有** frontmatter → 兩版內容不同（md5 `620c9e67…` vs `00bde685…`） |

**結論**：5 個全是**假陽性**（Hermes 能載入），**不需修**。
唯一真的不一致是 `codex-safety-hooks` 的 canonical 與 OpenClaw workspace 副本內容不同，
但那是**兩棵不同樹的 skill**（OpenClaw 自己加了 frontmatter 以便被 OpenClaw 載入），
**不是 drift**，不動。

## 未處理

- **三 repo 的 commit 全部未 push**（本 job 規則：commit 後待檢查再推）。
- `frontend-design` **名稱碰撞**（AMBIG）待 Pigo 裁決：保留兩版並列（索引已如此），
  或是把其中一版 archive。**Hermes 對 AMBIG 拒絕猜**，但目前**無 cron 綁定**該名稱
  → 不影響排程任務，僅影響人工 bare-name 呼叫。
- 全 vault **既有 path 型死鏈積壓**（本輪 `vault-link-audit.py` A=5 為 12-02 歷史爭議 / B=0 / C=0）→ 未擴大處理範圍。
- `reverse-sync-check.py` → REPO-ONLY **105** / FORWARD-DRIFT **342**（屬結構代際差，跨輪延續）。
- **`docs/.index-rebuild/merge_index.py` 的 `ROOT` 硬編 `/Users/pigo/...`**（macOS 路徑）→
  在本機（`/home/pigo`）**無法直接執行**；本輪的索引修正是**直接編輯 `docs/Skill_Index.md`**
  + 同步 `02-input-G8` / `03-rows-G8`，**沒有**跑 merge_index.py。
  → 這是 Pattern DDDDD 的**第二個可修點**：重建工具本身不能用，等於「沒有可重播的重建流程」。
- **`docs/.index-rebuild/01-disk-inventory.json` 快照仍停在 2026-08-24** —— 本輪已**手動補 G8 輸入檔**，
  但**沒有重掃全碟快照**（重掃 = 重建，會把 368 個 `_dead-skills` + 400+ 個 `*_revived` 重新納入討論，
  屬大工程，需 Pigo 裁決）。
