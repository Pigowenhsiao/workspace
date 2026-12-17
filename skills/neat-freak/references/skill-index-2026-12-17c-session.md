# 2026-12-17 12:00 CST run 56（/home/x）— Inbox 4 檔歸檔 + PR#15 merge damage 修復輪

Job：`539040a91ad2`「Vault 整潔同步（neat-freak）」12:00 CST run。

## Phase 結果

- **Phase 1 Vault sync**：`git pull --ff-only origin main` `fa5d1ab9a..ae40e3391`（+3 commits：#15 finance+news notes（pigoserver2 舊版 index 区块 merge-back）、#19 finance-cron 12-16、#20 Digest 1216）→ 00-Inbox 新增 4 檔。
- **Phase 2 Inbox filing（4 檔，git mv）**：finance ×2 → `08-Learning/07_Business-Finance/finance/`（沿 12-08..12-14 連續 5 例慣例；**推翻 18-Wealth 假設**——以最近連續案例而非單一 dir listing 決定慣例）；News-Update 12-16 + Digest 1216 → `08-Learning/AI-News/`。12-16 finance 版原無 frontmatter → 補齊；全部 4 檔補 status/filed-date/location。
- **Phase 3 00-Inbox/index.md surgery**（10,716→5,443 行，−5,273）：
  - **PR#15 merge-back damage**：頂部重複 `## 2026-12-15 - x-note` ×2 + 59 條 space-style 列（**與 canonical 列交錯而非獨立区块**）→ 3 列重登記（cyrilxbt GAME-STUDIOS / shao__meng ×2 → `01-Projects/`）、56 列丟棄（27 dup + 21 phantom + 8 re-listed）；**yaojingang 已在 canonical 表**（run 54 登記指向 `效果 1.md`）→ 新增列（指向 `04-Archive/效果.md` dedup 副本）經 cleanup 刪除。
  - **HF Daily Papers copy B** 刪除（75 行；與 copy A 逐行比對僅差 1 空行）。
  - **檔尾舊快照 v2**（5,139 行）刪除：subset 驗證——4,812 非空行中 4,797 存在於 v1，其餘 15 行在 v1 全有更新版本（unscored→filed、filing queue→completed、bullet→filed 路徑）→ 零資訊損失。
  - 12-16 news-aggregator 列 intake-待分類→已歸檔 + re-point；ledger +3 列（finance ×2、digest ×1）；**ledger 重複列去重**（632/635 identical）。
  - 終態：**25 canonical 列全數 live link**（逐一驗證）。
- **Phase 4 Destination index + 死鏈掃蕩**：
  - finance/index.md：`## Inbox filing — 2026-12-15` ×2 去重 + 新增 12-17 filing section。
  - AI-News/index.md：新增 12-17 filing section（News-Update + Digest）。
  - 07_Business-Finance/index.md：補 `Inbox filing — 2026-12-14` 缺 `##` 的 header。
  - **LLM-Wiki-Index 死鏈 ×166 re-point**：PR#15 新死鏈 11 occurrences（6 目標）+ bulk 155 occurrences（148 distinct 目標）；**21 phantom refs 留置**（12-15 x-note 系列，全 vault 無檔——留 Pigo 裁決）。
- **Phase 5 Gates**：mojibake gate **20,872 檔 0 hits**（`/usr/bin/python3` + ftfy）；audit-wikilinks 20,661 檔 / 125,431 occurrences（**unresolved 25,381 基線持平**——re-point 屬路徑衛生：audit 以 basename 解析，原链接本就可解析）；skill-index-check **ALL CLEAN**（7 項；api 33/196/547＝776）；RRR **772/0**；classifier **50 true-diverge / 0 superset** 持平；collision **91 same-name / 81 AMBIG** 持平；sync-check **CLEAN**；SKILL.md ×3 md5 全等 `94b1ca9f`。
- **Cron output**：`cron-output-cleanup.py` −1 檔 / 2.4 KB（job b27de85df4a3）。
- **Backup**：job `89c411611e6d`（03:00）今日已跑 ok（run 55 實測 `hermes_2026-12-17_030018.tar.gz`、21 份/9.6 GB）。
- **Commit**：vault `78a7214f4`（12 檔：4 檔歸檔 + index/log/STATUS + 3 destination index + LLM-Wiki-Index + audit report）→ pushed。

## 新 Pattern / 教訓

- **Pattern NN 候選 — merge-back damage**：跨機 PR（pigoserver2 #15）把舊版 index 区块 merge 回來 → 頂部重複 section + `./` 死鏈 + 檔尾舊快照。**跨機合併後必須 diff index 区块**（merge 兩側列保留，表面「解衝突」實為列的聯集）。
- **Surgery 二次重掃**：第一版手術只刪 leading block `[11, first_canon)`，但 PR#15 的 space 列**交錯嵌入 canonical 区块內**（3 列）→ 漏刪存活；靠術後 `grep "^| 2026-12-15 | @"` 全表重掃發現、cleanup 刪除。**教訓：index 手術後必須全表重掃殘留舊格式列**。
- **basename 近碰撞**：yaojingang `…效果.md`（04-Archive dedup 副本）vs `…效果 1.md`（01-Projects canonical）——不同 basename、bmap 各別唯一匹配，新增列指向了 archive 副本。**補列前先 grep canonical 表有無同 author+title**。

## 觀察（非新 Pattern）

- **LLM-Wiki-Index 18,325 行＝兩半拼接**（31/9,315 行各一個 `# LLM-Wiki Index`；兩半差 975 行——真分歧非純複製；PR#15 已做過一次不完整重建）。完整 dedup 重建留專輪；本輪僅死鏈 re-point。
- **21 phantom refs**（LLM-Wiki ingest log 指向从未 captured 的 12-15 x-note）——留 Pigo 裁決。
