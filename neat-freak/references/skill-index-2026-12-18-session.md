# 2026-12-18 00:00 CST run（run 58，/home/x）

例行 run：42 檔 x-note 批次歸檔（PR #21 rescue 存量）＋ gates 複驗。

## Phase 結果

- **Phase 1 Vault**：run 開端 ff-pull 已同步（HEAD `2819d4b2e` = #22）；動工前 `git status` 乾淨。00-Inbox 存量 42 檔 `2026-12-16_x-note_*.md`（#21 自 closed PR #18 救回、尚未 triage；#22 歸檔的是 12-15 批次 20 篇）。
- **分類**：content-first —— 42 檔 `## 核心摘要` 逐檔抽取＋`12-Meta/inbox-triage/taxonomy.md`＋classifier 規則優先序＋同 handle 落位先例。實證两件：①rescue branch（`wip/pigoserver2-rescue-20261217`）tree 顯示 42 檔全部仍在 00-Inbox（**無先前落位先例**，推翻早期「amasad→business」假設）；②arXiv ×3（BoxBox/Zevo/PreMortem）已在 main（`4a369e716`），非滯留。
- **落位**（vault commit `edad41cb3`，56 files +1,791/−1,580）：10 目的地 —— 04_AI-Engineering-Tools ×11、06_Finance-Markets ×9、08_Creative-Applications ×6、01_AI-Agent/Agent-Workflow ×5、02_AI-Research ×3、01_AI-Agent ×2、01_AI-Agent/Agent-Insights ×2、03_AI-Product ×2、07_Business-Finance ×1、09_General-Learning ×1。git mv ×42＋status/filed-date(2026-12-18)/location ×42；零刪除。
- **Index surgery**：00-Inbox/index.md 42 列 re-point（`./` → `../<dest>/`）0 殘留 0 warn；目的地 index ×9 補 `## 2026-12-18 Inbox triage` 區塊（Agent-Insights 無 index.md —— 01_AI-Agent 下 13 個子目錄無 index 為常態，×2 記 MOC＋inbox index）；AI-Agent-MOC ×9＋Research-Papers-MOC ×3；log.md/STATUS_ALL.md 補登；00-Inbox 殘留僅 index/log/STATUS_ALL（常駐三檔）。
- **Phase 3 Skills**：sync-check／skill-index-check／RRR／classifier／collision／mojibake —— 見下節 gates。
- **Phase 4 Cron output**：42 檔、單目錄 max 19（539040a91ad2）、全部 <7 天 → 無需清理。
- **Phase 5 Backup**：`hermes_2026-12-17_030018.tar.gz` 最新（昨日 03:00）；21 份/9.6 GB/30 天保留 → 無需動作（今日 03:00 依排程）。

## Vault health 基線

`check-vault-health.py` ok=False 為**既有漂移**：notes.db（383 MB）自 11-13 未重建；missing=4682/stale=1162/hash_mismatches=3106/duplicates=646/unresolved_candidates=31,569 在 worktree `2819d4b2e`＋同 notes.db 與 commit 後複測**完全一致** → 本輪零恶化。`vault-index-check.py` 需 `.vault-index/note_index.json`（本機不存在）→ legacy gate，跳過。

## 教訓（Pattern 候選）

1. **CRLF→LF 正規化**：Python text-mode `read()`＋`"\n".join()`＋`write()` 會把 CRLF 檔整檔轉 LF。`01_AI-Agent/index.md`（全 vault 唯一 CRLF 檔）→ 3,080 行 diff（僅行尾；內容 diff 實測＝僅新 section 4 行，`tr -d '\r' | diff` 驗證）。回寫大 index 前先看線尾，或 `open(newline='')`。
2. **冪等 recovery**：腳本 `git mv` 後再開舊路徑 → 中途 crash（1 檔已搬、frontmatter 未補）。 recovery 設計＝glob 找已搬檔＋frontmatter 冪等檢查（`status: filed` 已在 fm block 則跳過）→ 可安全重跑。
3. **handle ≠ destination**：wallstengine ×11 拆 06_Finance-Markets ×9＋04_AI-Engineering-Tools ×1（Apple-Micron）＋03_AI-Product ×1（NVDA 決策模型）——content-first 壓過 handle 先例。
4. **早期假設被實證推翻**：rescue branch 曾被認為含同批 note 的落位路徑 → 全 ID 迴圈實證全在 00-Inbox，假設作廢（教訓：branch tree 須以 `git ls-tree` 全量迴圈驗證，不靠单次 grep 印象）。

## 其他量測

- SKILL.md 附錄新增本條目；五副本同步（canonical／Agent skills／Agent root mirror／openclaw ×2），sync-check 複驗。
- Mirror references/（31 檔 curated subset → 32）收錄本檔。
