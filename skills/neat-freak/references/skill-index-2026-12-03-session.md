# neat-freak session — 2026-12-03 00:00 CST run (/home/x)

## Pattern AAAA（新）：雙空柵欄 frontmatter（`---\n---\n` leading + trailing double fence）

**症狀**：檔案以 `---\n---\n` 開頭（空 YAML），真實 frontmatter 位於其後，且結尾又是 `---\n---\n`。YAML parse 結果為空 dict → Obsidian properties / 任何 frontmatter 消费端靜默失效。與 QQQQ（注入器吞閉合 fence 黏行）不同族：這是**在真實 frontmatter 前後各多加一層空柵欄**。

**偵測**：`txt.startswith('---\n---\n') or txt.startswith('---\n\n---\n')`（注意 CRLF 變體 `---\r\n\r\n---\r\n`）。

**受害與修復**：active 區 21 檔（08-Learning 18、09-Article-Notes 1、10-LLM-Wiki 1、LLM-Wiki-Index 1）全部修復；X-Notes/04-Archive 41 檔依退役區慣例不動。修復=移除多重空柵欄、保留真實 frontmatter 單一圈。無 frontmatter 的純空柵欄檔直接刪除柵欄。

**溯源**：9682c88c7（11-22）起多波寫入器；`cd9bdaed9`（12-02 20:57「chore(vault): file notes and refresh indexes」）對 LLM-Wiki-Index 又追加一次。**該 commit 同時把 32 檔從 00-Inbox 搬進 08-Learning——與 Filing Authority「Coordinator 未指派前禁止 filing」直接衝突**，來源主機未明 → 已上呈 Pigo 追查。

**教訓**：任何寫入器對 index/筆記做 prepend/append 前，必須先 parse 現有 frontmatter 邊界；「在檔案開頭寫 `---`」的 naive prepend 會把既有 frontmatter 推進正文變成孤兒文字。

## 連結治理（本輪）

- LLM-Wiki-Index.md 死 wikilink 154 → 0：144×`00-Inbox/` 搬遷未重導（basename 配對至 numbered canonical）、9×`04-Archive` 缺 `/2026/` 層、1×數學粗體字母 codepoint 變體（`𝗳𝘂𝗹𝗹` 兩變體）＋同檔雙行重複。
- 00-Inbox/index.md：frontmatter 被 cd9bdaed9 损毁（空柵欄+中段孤兒）還原；16 死 md-link 重導 0；87 條 `[[../` 前綴污染去前綴（HHHH 家族再现於 inbox index）；補登記 5 檔未列管 intake（其中 2 對是已 filed 檔的 Inbox 殭屍副本，body-hash 相同僅 location 欄差，保留待裁决）。
- vault-wide 概念死鏈 ~6.4k 條 `[[00-Inbox/概念名]]`：notes 生成器把「相關概念」清單寫成 Inbox 前綴 wikilink——生成器 bug，列為待裁决治理項，不批次動。

## Inbox / 治理狀態

- Inbox 53 內容檔全 intake-only，零擅自 filing（合規）；finance-cron summary 補 frontmatter。
- `08-Learning/AI-Agent/` stray root 167 檔無新增。
- 待 Pigo：cd9bdaed9 來源追查（新紅線）、stray root 封存、tags 7,325/490、概念死鏈策略。

## Agent repo

0/0 clean；SKILL.md 三副本 md5 `e66b7aca…` 全等；無需動作。
