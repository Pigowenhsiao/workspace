# CHANGELOG

2026-03-19: OpenClaw 更新與筆記整理。新增與整理如下：

- 整理並納入三層記憶模型的筆記與索引，方便跨裝置共享與檢索。
- 新增/補充「5 種 Agent Skill 設計模式」的骨架與摘要，方便落地實作。
- 加強安全審查與 approvals 機制的參考內容，並規劃自動化審核腳本的雛形。
- 推出骨架檔案模板，方便快速建立新技能（Tool Wrapper、Generator、Pipeline 等模式的骨架與範例）。
- 建立索引頁 memory/index.md 的骨架，方便快速導航現有筆記。
## 20260327-075531
- 一鍵更新執行
- 備份: /home/pigo/.openclaw/.openclaw/backups/openclaw-backup-20260327-075531.tar.gz
- 索引重建: /home/pigo/.openclaw/workspace/memory/index.md
- 學習筆記數量: 9
- 技能數量: 8

## 20260404-102542
- 一鍵更新執行
- 備份: /home/pigo/.openclaw/.openclaw/backups/openclaw-backup-20260404-102542.tar.gz
- 索引重建: /home/pigo/.openclaw/workspace/memory/index.md
- 學習筆記數量: 17
- 技能數量: 20

## 2026-08-02

### HF Daily Papers cron — 重複批次處理模式確立
- **現象**：週日（2026-08-02）觸發的 cron 從 arXiv cs.AI 取得的 10 筆論文與前一天（2026-08-01）完全相同（2607.28575 ~ 2607.28628，全部 published 2026-07-30）
- **根因**：arXiv 週末（週六/週日）無新提交，cron 仍按 schedule 觸發，arXiv API 返回「最新 10 篇」即為前一週最後的批次
- **決策**：跳過新 markdown 寫入，僅更新索引/日誌說明原因
- **理由**：避免 vault 重複污染（昨日筆記已涵蓋完整內容），保持 vault 整潔
- **下次預期**：2026-08-03（週一）01:02 UTC 應有新批次
- **長期建議**：可考慮將 cron schedule 改為週一至週六觸發，或在週日偵測到「與上次相同批次」時自動跳過
- 相關檔案：
  - `/home/pigo/.openclaw/workspace/memory/handoffs/hf-daily-papers_2026-08-02.md`
  - `/home/pigo/Documents/Pigo_Obsidian/00-Inbox/log.md`（已追加 2026-08-02 段落）
  - Git commit `8063d8ca`

## 2026-11-30

### neat-freak 第三十 run — 新 Pattern TTTT / TTTT-2

- **Pattern TTTT**：cron job（`337ca0092eb1` 每日智慧備份）回報 `last_status=ok`，
  但 agent turn 在執行腳本前被截斷 → 當日 tarball **未產出**。
  這是 Pattern FFFF 的姊妹型（skill 沒載入 vs 任務沒執行），共同根因＝registry 缺產物層斷言。
  本輪手動補跑 `bash /home/pigo/backup-hermes.sh` → 109 MB / 驗證通過 / 輪替 7 份。
- **Pattern TTTT-2**：cron legacy `skill` 欄位在 `skills` 有值時被忽略
  （`cron/scheduler_prompt.py::_job_skill_names()`）→ `research/aihot` 成為死 binding，
  污染 Pattern FFFF 的量測訊號（假 UNRESOLVABLE）。不影響實際執行。
- **canonical 落後共享 Agent repo 6 檔 → 單向補齊**（含 11-28 的 `EXEMPT_MARKER` 功能性修補）。
  canonical 是共享 repo 的下游消費者卻無反向同步機制 → 落差會每輪重新累積，列為最大復發點。
- **新 AMBIG `gstack-claude-code`**（11-30 01:04 在 category 路徑下新建 → Pattern VVV 復發）。
- **碰撞 26 → 1 為真實下降非偵測回歸**（用 11-16 舊版腳本重跑同一環境同樣得 1）。
- **備份覆蓋率**：記憶三軌 + skills + plugins + kanban.db + `.env`×6 全覆蓋
  → 11-25 / 11-26 連續兩輪的 Decision #2 實質解決。
- 相關檔案：
  - `/home/pigo/.openclaw/workspace/memory/handoffs/neat-freak_2026-11-30.md`
  - `~/.hermes/skills/neat-freak/references/skill-index-2026-11-30c-session.md`
  - `~/Documents/Agent/skills/neat-freak/SKILL.md`（Pattern TTTT / TTTT-2 章節）
