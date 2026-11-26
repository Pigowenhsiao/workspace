# neat-freak session — 2026-11-17 16:00 UTC run

> Pattern VVV：curator 的 category 寫入製造同名 skill 副本；
> `find_all_skills()` 的「COLLISIONS: 0」是假綠燈。

## 本輪量測摘要

| 項目 | 2026-11-16 16:00 | 2026-11-17 16:00 | 變化 |
|---|---|---|---|
| unique skill names | 649 | 649 | — |
| same-name groups | 36 | 27 | −9 |
| identical SKILL.md groups（潛伏炸彈） | 9 | **1** | **−8** |
| loader 實際回 Ambiguous | 26 | 26 | — |
| cron-declared skill 可解析 | 12/12 | **12/12** | 維持 |
| cron job last_status | 21 ok / 1 error | **22/22 ok** | ✅ 恢復 |

## 關鍵發現 1：`find_all_skills()` 的 COLLISIONS: 0 是假綠燈

`tools/skills_tool.py::find_all_skills()` 回傳的是 `load_name`：

```python
return [{"name": s["load_name"], ...} for s in _skill_catalog(...) if s["load_name"]]
```

同名副本在 `_skill_catalog()` 裡會被轉成 **path-qualified load_name**（如 `vault/x-note`、`productivity/aihot`），
因此 **同名群組在 `unique names` 統計裡永遠不顯示為 collision**。

→ `668 skills / 668 unique names / COLLISIONS: 0` 在有 26 組 ambiguous 的情況下**同時成立**。
→ **不可用 `find_all_skills()` 判斷 ambiguity。** 必須：
- `skill_view(name='<bare>')` 實測 → `success: false` + `Ambiguous skill name`，或
- `scripts/skill-collision-check.py`（檔案系統層掃描，不依賴 loader）。

實測 ambiguous（2026-11-17 16:10）：
`x-note` / `vault-knowledge` / `lint` / `setup` / `transcribe` / `obsidian-cli` / `gstack` / `ui-design-system`

## 關鍵發現 2：curator 才是復發引擎（Pattern VVV）

`~/.hermes/skills/.curator_ledger.jsonl`：

```json
{"ts": "2026-11-17T14:48:48.970950+00:00", "actor": "curator", "action": "patch",
 "skill": "vault/x-note",
 "before": [{"path": ".../skills/vault/x-note/SKILL.md", "sha256": "b5b43c..."}],
 "after":  [{"path": ".../skills/vault/x-note/SKILL.md", "sha256": "c1a147..."}]}
```

`tools/skill_manager_tool.py::_resolve_skill_dir(name, category)` → `skills_root / (category or "") / name`

→ curator consolidate 帶 `category='vault'` 就會寫出 `skills/vault/x-note/`，
與既有 `skills/x-note/`（173 檔）**frontmatter name 相同** → loader ambiguous。

**Pattern V（人為 cp 整樹）只發生一次；curator consolidate 每次 run 都可能再生一顆。**
這是「只搬走 `productivity/neat-freak` 不會根治」的證據。

## 關鍵發現 3：安全壓縮的判定 bar

```python
# O 可歸檔 ⟺ O 的每個檔案在 K 都存在且 md5 相同（含 SKILL.md）
all(f in ck and ck[f] == co[f] for f in co)
```

- 只差 `SKILL.md.bak`（且 .bak 與同樹 SKILL.md byte 相同）→ **零資訊陳屍，不阻擋歸檔**。
- 任一邊有 unique 檔案 → 不動，等裁決。
- 歸檔前驗「路徑無引用」：`rg` 掃 `cron/jobs.json`、`.hub/index-cache/`、所有 `SKILL.md`。

### 本輪壓縮 8 組（皆先 tar 備份 → mv 進 `.archive/`，零刪除）

| skill | 歸檔 | 保留 |
|---|---|---|
| deadline-summary | productivity/deadline-summary | deadline-summary |
| json-canvas | productivity/json-canvas | openclaw-imports/json-canvas |
| learning-assistant | productivity/learning-assistant | learning-assistant |
| meeting-brief | productivity/meeting-brief | meeting-brief |
| playwright-cdp-existing-chrome | openclaw-imports/playwright-cdp-existing-chrome | playwright-cdp-existing-chrome |
| vault-supersede-audit | productivity/vault-supersede-audit | vault-supersede-audit |
| weekly-summary | productivity/weekly-summary | weekly-summary |
| iching | productivity/iching | iching |

備份 tarball（8 份）：`~/.hermes/cache/scratch/<name>-collision-20261117.tar.gz`
歸檔落地：`~/.hermes/skills/.archive/{productivity-<name>-20261117, openclaw-imports-<name>-20261117}/`

**踩到的坑**：第一次執行時 dest 命名只取 `<parent>-<date>` → 5 組同名 skill 撞在同一個
`productivity-20261117` → 被「dest already exists」跳過。修正為 `<parent>-<name>-<date>` 後才補完。

**自己踩到的第二個坑**：第一版 pre-flight 對不存在的路徑回報「0 files / missing=[] / OK」→ 假 OK。
（`productivity/json-canvas` 當時的路徑寫錯。）修正：pre-flight 必須先斷言 keeper 與 archived
**路徑都存在於磁碟**，不存在 → 直接 SKIP。

## 剩餘 26 組（需 Pigo 裁定權威版）

`Remotion` / `Slide Deck (幻燈片簡報)` / `agent-create` / `agent-manage` / `aihot` /
`article-writer` / `asset-first-build` / `baoyu-creative` / `cron-handover` / `find-skills` /
`gstack` / `gstack-claude-code` / `khazix-writer` / `lint` / `obsidian-bases` / `obsidian-cli` /
`obsidian-markdown` / `pigo-brand-guidelines` / `setup` / `transcribe` / `ui-design-system` /
`vault-knowledge` / `vault-management` / `x-note` / `coherence-reviewer` / `Remotion`（共 26）

多數是**雙向分歧**（兩邊各有 unique 檔案），需指定權威版 → 架構決策，未動。

## 建議的根因修法（待 Pigo 裁決）

1. **curator 寫入層**：讓 `skill_manage(patch)` 在目標目錄不存在時，改為在**既有權威目錄**就地 patch，
   而不是新建 `<category>/<name>/`。可加一道 guard：若目標 basename 已在其他路徑存在同名 skill → 拒絕建立新樹。
2. 或 **curator consolidate 前先跑 collision check**，發現同名就改為就地 patch。
3. `~/.hermes/config.yaml` 的 `curator.consolidate: false` 目前已是關閉狀態；
   但本次 ledger 記錄 actor=curator、action=patch → **走的是 patch 路線**，所以關 consolidate 不夠，
   guard 要加在 patch 路徑上。

## 其他量測

- Vault：17,940 檔 / 97,714 wikilink / **20,348 斷鏈目標**（32,167 處引用）→ 與 11-16 baseline 持平（20,348）。
- Vault index incremental：scanned 17,755 / changed 166 / created 137 / deleted 48。
- vault-supersede-audit：scanned 17,947 / auto-superseded 0 / needs-review 396。
- 新 autostash `c2c2623da`：與 HEAD 比對 **0 檔案為 autostash 獨有** → 無資料遺失，未 drop。
- cron output cleanup：移除 18 檔 / 129.5 KB；複掃 old_remaining = 0；4.1M → 3.9M。
- Hermes backup：`20261117_161636`（2.0G），維持 14 份輪替。
- 磁碟：217G total / 179G used / 29G avail（87%）。
