# Cron 報告 follow-up workflow

Trigger：使用者說「修正 <skill> 發現的錯誤」／「fix what the cron found」／引用某輪 cron 巡檢報告。

## 程序

1. `session_search('<skill-name>', sort='newest', detail='full')` 定位最新一輪 cron 報告，讀出 BLOCKED／待裁／未處理各節。
2. 分類處理：
   - **BLOCKED** —— 只卡在簽核的項目（protected file 如 AGENTS.md／CLAUDE.md 的修改、被簽核政策擋下的 push）→ follow-up session 直接修。
   - **待裁／未處理** —— 需要裁決的項目（去重、合併、刪除、搬移、結構調整）→ 只列給使用者，不動。
3. Protected file 寫入時簽核 prompt 可能在使用者正在對話時逾時（"silence is not consent"）→ 用 `clarify` 附上精確的替換文案（不是泛問「要寫嗎？」——必須帶確切新文字），取得回應再重試寫入。不要跳過，也不要把沉默當同意。
   - **Denial breaker**：`denial_breaker_threshold: 3`——連續 3 次 BLOCKED 後 breaker 跳掉，後續寫入被快速自動擋下（不再等 prompt timeout，秒回 BLOCKED）。使用者互動（clarify 獲得回應）重置 breaker，重試即過。
   - **換工具沒用**：`patch` 和 `write_file` 撞同一道 protected-file 簽核（protected 的是檔案，不是工具），別浪費 attempts 切換工具；直接走 clarify→核准→重試。
4. 收尾巴：在報告指向的 log 檔（vault 為 `00-Inbox/STATUS_ALL.md`）補一筆 follow-up 條目，關閉報告中的 BLOCKED 迴圈——否則下一輪 cron 會重新列同樣的項目，使用者要簽核兩次。
5. 每個被改的 repo commit + push。多主機並行推送時 remote 可能已前進：`git fetch` → `git pull --rebase` → push → 回報前驗證 `git status -sb` 為 0/0。

## Why

cron 報告的價值在被跟進。BLOCKED 項目没人收，就會在每輪報告裡原地復活的幽靈；follow-up session 是唯一的簽核入口。
