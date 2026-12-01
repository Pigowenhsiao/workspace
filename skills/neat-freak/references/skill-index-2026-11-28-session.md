# neat-freak session — 2026-11-28 06:00 CST run（/home/x）

## Phase 結果
| Phase | 結果 |
|---|---|
| 1 Vault git | 工作樹乾淨、0/0 同步；dangling tree `a450be76` 按 Pattern EEE 清除（`reflog expire + gc --prune=now`），`git fsck --full` 完全無輸出 |
| 2 Memory | P0/P2 byte-identical；P1 為**兩邊並陳超集**（Pattern MMMM）→ 不以 canonical 覆寫，僅目標性刷新 /home/x 複測註記（2026-11-28：himalaya/xurl/gmail_app_password 仍不存在、仍無 mail-triage job——`ls` + `cron/jobs.json` 逐項實測） |
| 3 Skills | sync-check CLEAN；skill-index-check 7 項全綠（762 三口徑一致）；雙向比對 762=762；RRR 語意補測 0 mismatches；collision 92 組 / 82 AMBIG（持平，cron-declared 12 skill `UNRESOLVABLE=[]`）；curator 11-27 以來無新 category-qualified 同名組 |
| 4 Cron output | 21 目錄全部 <100，無需清理 |
| 5 Backup | `hermes_2026-11-28_030016.tar.gz`（487 MB）；抽查覆蓋：`./.env`、`./Documents/.env`、兩 profile `.env`、memory 三軌、kanban.db、config.yaml、auth.json、cron/jobs.json、plugins **全在**（Pattern NNNN 缺口已不存在於本輪量測） |

## 新發現：mojibake gate 的「教材自我修復」漏洞（Pattern KKKK 延伸）
- 本輪 dry-run 抓到 2 檔 `skill-index-2026-11-26b-session.md`（canonical + workspace），內容是 **Pattern OOO-3 教材本體**：`Å³`（合法 unit cell 符號）與 marker 清單（`Â°`/`Â©`）会被 ftfy 修成 `ų`/`°`/`©` = **靜默毀損教材**。
- 先前各輪這檔未被修，是因為 gate 的 CJK 門檻湊巧擋住；門檻一放宽（該檔正是主張放宽的文件）就會自我吞噬。**這是「教材會被自己的工具吃掉」的必然形態，不是僥倖逃過。**
- 修復：`mojibake-repair.py` 新增 `EXEMPT_MARKER = 'mojibake-exempt'` substring 豁免；教材檔頭插入 `<!-- mojibake-exempt: ... -->`。
- 負向測試（Pattern DDDD 原則）：注入真 mojibake 檔 → 仍被抓到（found 1）；教材豁免後全掃 12,712 檔 found 0、exit 0。
- 踩坑：用 `importlib` 驗證 gate 時在 canonical `scripts/` 產生 `__pycache__` → sync-check 立即紅燈。canonical 樹執行任何 Python import 後必查 `__pycache__`（Pattern H item 20 再現，本次是**自己製造的**）。

## 變更清單（Agent repo commit）
- `memory/P1-90days.md` — /home/x 守門註記複測日期 2026-11-27 → 2026-11-28
- `skills/neat-freak/scripts/mojibake-repair.py` — EXEMPT_MARKER 豁免閘
- `skills/neat-freak/references/skill-index-2026-11-26b-session.md` — 檔頭豁免標記
- 本檔 — 新增（canonical 先行，同步 workspace）

## 未處理
- collision 82 組 AMBIG 地雷清單持續待 Pigo 裁決（現行 cron 全可解析，無即時風險）
- Vault root `04_AI-Engineering-Tools/` 425 檔殭屍鏡像 dead-link 專項（11-25 已上呈）仍未執行
