# neat-freak 2026-11-29 12:00 CST run（/home/x）

## 新 Pattern QQQQ：frontmatter 注入器吞掉閉合 `---` fence（RR/SS 家族第三型）

**症狀**：vault 筆記 frontmatter 最後一行變成
`location: "08-Learning/xxx/"## 核心摘要（繁體中文）`——閉合 `---` 與正文首個標題
黏死在同一行，frontmatter 無閉合 fence → 整段 YAML parse 失敗、正文首標題消失。

**成因**：批次 triage 的 frontmatter 注入器（追加 status/filed-date/location 三鍵）
在「frontmatter 閉合 fence 與 body 交界」處拼接錯誤：把 `\n---\n\n## 標題` 的
`---\n\n` 段吃貨，直接接上 `## 標題`。11-27/28 批次 33 檔受害
（30 x-note + 3 arXiv）。

**為什麼舊檢查抓不到**：
- YAML invalid 總數是既有基線（vault 長期有 invalid 檔），增量被淹沒
- 相對時間 / mojibake / wikilink 檢查完全不涉及 fence 結構
- 注入器自己「補了三個 key」看起來像完成，沒有 parse 回驗

**偵測（可靠）**：全 vault `grep -rE '^location: "[^"]*"\#\# '`——
任何 frontmatter value 直接接 `## ` 就是這個形態。可推廣為
`^<anykey>: "[^"]*"\#\# `（本 vault 只有 location 中招）。

**修復**：binary 模式（Pattern SS）把 `location: "X/"## H` 拆為
`location: "X/"\n---\n\n## H`。

**驗證（Pattern UUU 雙量測）**：改動檔 HEAD invalid=41 → worktree invalid=0、
regressions=0；偵測 pattern 複測殘留=0。

**預防**：
1. 任何 frontmatter 注入器寫完必須**立即 parse 回驗該檔**（追加位置要在閉合
   fence 之前，且不得動 fence 後的第一個 body 元素）
2. 批次注入後跑一次 fence 結構偵測（上式 grep），不要只數「補了幾個 key」

## 其他

- Inbox：`git pull --ff-only`（落後 2）帶進遠端 hf-daily 3 檔 arXiv → 全部
  `git mv` 至 `08-Learning/05_Papers/arxiv/`（慣例目的地），補 filed frontmatter。
- `08-Learning/05_Papers/index.md` 補 11-28/29 六檔 arXiv 區塊。
  **結構債確認**：index 對 arxiv/ 子層 2026-11-25 ~ 11-27 批次（~40 檔）完全沒收錄
  ——hf-daily 落位管線不更新 05_Papers/index.md。列入未處理。
- Agent repo：sync-check CLEAN、skill-index-check 7 項全綠（582/582）、無動作。
- 未處理沿續前案：44 檔 `*-from-X-Notes.md` 孤兒、139 組跨子層雙落位、
  tags 47 組大小寫變體、legacy redirect 目錄維持。
