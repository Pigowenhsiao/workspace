# skill-index-2026-12-20-session.md — 第六十二 run（/home/x，00:00 CST）

> neat-freak 排程 run（inbox triage 變體）。平行 triage 確認＋legacy 復活清理＋超長檔名修復。

## Phase 1 — Vault Sync 與平行 triage 確認

- 開盤本機 `7b493b903` 落後 origin/main **6,681 commits**（PR #42–#51）。第一次 `git pull --ff-only` 報 **6 個「檔名太長」checkout 錯誤**且 HEAD 實際未動（exit 1 的 ff 是 no-op——教訓：用 `git log HEAD..origin/main` 驗證 ref 移動，不能只看 exit code 與「更新 …」訊息）。
- **🔴 `aba8cb377`（pigoserver2，12-19 16:50）已歸檔同一批 40 檔**：34 x-note（two-scouts 分類、dedup 零碰撞）＋ News-Update ×3 → `08-Learning/AI-News/` ＋ Digest ×2 ＋ finance ×1 → `07_Business-Finance/finance/`；9 目的地 index ＋ AI-Agent-MOC ＋ Research-Papers-MOC ＋ inbox index（+38 行）＋ sorter post-it 更新。52 檔 +250/−14。
- 本機在 fetch 之前已獨立完成同批 triage（`triage_20261220.py`：frontmatter 補齊＋`git mv`＋ledger＋MOC＋log/STATUS，00-Inbox 43→3 檔，commit `3cb8c803a`）→ rebase 撞車（DD/AU/UA/UU ×70）→ **裁決 theirs wins**（origin 共用狀態＋two-scouts pipeline 先行），本機 commit 丟棄（`reset --hard origin/main`）。
- **分類差異 ~15 檔**（兩側皆合理光譜，留 Pigo 裁決、不重搬）：bcherny ×2（本機 04 → theirs Agent-Workflow）、cyrilxbt_048063（06_Finance-Markets → 07_Business-Finance/finance）、danshipper ×2（Agent-Insights/03 → 02/08）、dotey_336711（08_Creative → Agent-Workflow）、op7418_893918（03 → 08）、steipete_562389（09_General → Agent-Workflow）、swyx_110841（04 → Agent-Workflow）、swyx_964139（Agent-Insights → 04）、voxyz_ai_581246（04 → 08）、voxyz_ai_949443（09 → 08）、ylecun_689404（02_AI-Research → 09_General）、akshay_pachaar_454206／rauchg_614906（Agent-Workflow → `01_AI-Agent/` 父目錄）。
- **Pattern BBBBBB 第二變體（並發搶跑）**：run 60（/home/pigo）是「開 PR 前發現上游已完成 → close PR」；本輪是**兩機各自 commit 同批工作** → 解法＝`reset --hard origin/main`，零 reconcile。**教訓：动手前先 fetch 且檢查上游 commit 內容**——本輪開盤有 fetch（看到 `8df4c4211`）但只對比 ledger 未細看 commit 內容，開工後才发现 `aba8cb377` 已完成 → 40 檔工白做（learned：fetch 之後必須 `git log --oneline HEAD..origin/main` 逐則讀）。

## Phase 2 — Legacy 復活清理（PR #51 副產品）

- `8df4c4211`（merge PR #51，legacy master history，「conflicts: main wins」）把 **00-Inbox 舊檔 868 個一次復活**：769 md ＋ 99 artifact（`x-note/` 90、`transcripts/` 3、`xnote_*_2026-08-22*.json` 6）。
- Basename twin 分析（vs 全 vault 非 00-Inbox）：**679 twins**（散佈 04-Archive/08-Learning/10-LLM-Wiki/03-Resources/02-Areas/01-Projects）→ `git rm`；**84 solo**（2026-08-22 ×20、2026-10-18 ×2、2026-10-20 ×62；全為舊格式無 `source_url`，URL 級驗證不可行，但同作者在 vault 他處有 148–281 檔歸檔）→ 隔離 `04-Archive/legacy-inbox-pre-sync/`；artifact 99 個一併隔離。
- 00-Inbox 恢復 3 常駐檔（index/log/STATUS_ALL）✓。Commits：`1247cb0a7`（679 D＋189 R）＋ `d2d6348be`（log/STATUS）。
- **Pattern AAAAAA（resurrection）第三變體**：run 58 的復活＝下游 commit 把已歸檔檔灌回 00-Inbox；本輪＝**legacy master history merge** 整個舊 00-Inbox（pre-sync-2026-10-23 backup branch）一次拖回 868 檔。偵測法同：追蹤同批 basename 在各 commit 的路徑分佈。
- **清理僅造 1 條死鏈**：`99_Output/2026-10-26_HV-Article-High-Risk-Claims…` → `00-Inbox/transcripts/2026-10-21_KAW_索羅斯1997….transcript.txt` → re-point 至 archive 路徑（fix commit）。

## Phase 3 — 超長檔名修復（ext4 255 B 上限）

- 6 檔 basename **259–264 B > ext4 255 B 上限**（BTCqzy1 ×3、yaojingang ×3，皆 2026-10-20 批次、全 vault tree 僅此 6 檔）→ checkout/rebase 反覆 `cannot stat … 檔名太長`。
- 修復：① `git sparse-checkout init --no-cone` ＋ 6 條 `!path` 排除（clone-local，寫入 `.git/info/sparse-checkout`）→ rebase/checkout 解封；② 6 檔 solo 以**截斷改名**隔離：basename 截 240 B ＋ `sha1[:6]` 後綴防碰撞（BTCqzy1 兩筆同名前綴靠 `__170` 原suffix＋hash 區分）→ `update-index --cacheinfo` ＋ `git rm --cached --sparse` ＋ `checkout-index` materialize。
- **教訓 ×3**：`git rm --cached` 對 sparse 排除路徑必須加 `--sparse`（否則 refused）；`git diff --name-status` 的 $1 可能是 `R100` 而非 `R`（awk 精確比對會漏）；sparse 排除是 **clone-local state**——pigoserver2 側需等價設置，否則 6 長檔名會在對方 checkout 時再爆。
- `00-Inbox/log.md` 存在**第二個 `## Log` section**（line 89，legacy merge 產物）→ 本輪條目插在第一個 section 後；留專輪整併。

## Phase 4 — Gates & Skills Sync

- `audit-wikilinks.py`（23,317 md 檔、133,213 occurrences）：unresolved **30,257**＝legacy tree 基線（merge 帶入 ~3k 檔舊樹帶舊 links；run 56 口徑 25,381 為 20k 檔樹）；**本輪清理净新增死鏈＝1（已 re-point）**。
- **五副本 SKILL.md 破損**：4 副本全等 `b2f13c5f`（1,516 行＝run 61 終態）＋ **`Agent/skills/neat-freak/SKILL.md` 被 Agent-repo PR #11 merge（`17704488`「conflicts: main wins」）回捲至 1,411 行**（名义 main-wins 實際取了舊分支側——merge-back damage 新變體）→ 自 canonical 重同步＋本輪附錄 → **五副本 1,520 行 md5 全等**。
- Session ref：`skill-index-2026-12-20-session.md`（canon references 176 ＋ mirror 40；無撞名，Pattern ZZZZZ 檢查通過）。
- Agent repo：ff `78406130`（PR #11）＋本輪 commit；openclaw workspace repo 零 commits（master 無提交，沿例只同步檔案不 commit）。
- `.vault-index/` 3 條 untracked（notes.db／.bak／rag/）＝本地索引狀態，不入 commit。

## Follow-ups

- 分類差異 ~15 檔留 Pigo 裁決（theirs 已在 origin，不重搬）。
- `log.md` 第二個 `## Log` section（line 89）＋ `Agent/skills/neat-freak/` 舊樹（agents/scripts/references  staleness）留專輪。
- sparse-checkout 排除需同步到 pigoserver2 clone（或对方 rename 6 長檔）。
- Legacy tree（01-Projects/02-Areas/03-Resources/10-LLM-Wiki 共 ~3k 檔）的 30k unresolved 基線屬 merge 既有債，未處理。