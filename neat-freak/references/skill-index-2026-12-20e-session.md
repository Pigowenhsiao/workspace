# skill-index-2026-12-20e-session.md — 第六十六 run（/home/pigo，20:00 UTC，vault defrag）

> neat-freak 排程 run（weekly vault defrag + git sync）。**基準切換輪**。
> 本輪最大發現：**共享 repo 上做批次修復，基準必須是 remote tip，不是本機分支**。

## Phase 0 — 開盤

- 本機主分支 `x-agent/local/2026-12-19-...`：`git rev-list --left-right --count origin/main...HEAD` → **`6712  6`**
  → **本機落後 `origin/main` 6,712 commits**，本機量到的索引死鏈只有 842 條，`origin/main` 實測 **3,147 條**（**差 3.5 倍**）
- `git ls-files -u` → 0（無未解決衝突）
- `sync-check.py` → **CLEAN**（5 副本全等 `8c218e90`、無 `__pycache__`、repo-root mirror in sync）
- 記憶三軌：P0/P2 byte-identical ✅／**P1 = MMMM 並陳沿續**（hermes 1,965 B vs repo 2,916 B，非本機事實 → 未覆寫）

## Phase 1–3 — Vault 五階段 defrag（基準 = `origin/main`）

- **Phase 1**：23,082 檔 md；vault root staging 0；命名異常 0；source-type 殘留 16 處（12 active）
- **Phase 2**：source_url 重複群 2,523；byte-identical 重複群 635（1,272 檔）；unique tags 11,654 / 變體簇 957；Inbox 3 檔
- **Phase 3**：**1,538 條索引死鏈修復**（3,147 → 1,609，**−51.1%**，29 個 index 檔）；**frontmatter 實質破損 0 檔**
- **Phase 4**：`12-Meta/health-reports/2026-12-20 — Vault Defrag Report.md`
- **Phase 5**：**PR #59 merged → `origin/main` `33276e0c7`**

### 安全驗證（全綠）

| 檢查 | 結果 |
|---|---|
| 候選目標存在且 ≥200 bytes | 1,538/1,538 ✅ |
| 1,493 筆 unresolvable 逐一 probe | **0 筆 false dead** ✅ |
| 43,262 條 resolved link 回磁碟驗證 | **0 條 broken** ✅ |
| `git diff --numstat` | added 1,540 / deleted 1,540（純同行替換）✅ |
| 非 link 內容變動 | **0 檔**（逐檔骨架比對）✅ |
| 刪除 / rename | **0 / 0** ✅ |

## 🔴 新 Pattern WWWW：`./` 前綴的 link target 必須先剝前綴再解析

第一版掃描器把 `[[./08-Learning/05_Research-Papers/xxx.md]]` 判成 DEAD（理由：vault-root 精確命中失敗 → 找 basename）。
但 `./08-Learning/...` 本身就是 **vault-root 相對路徑**，只是多了一層前綴修飾。

**後果**：153 筆「B-moved 修復」其實不需要修，且其中一部分被 G5 擋下而未套用 → **掃描器數字不可信**。

**修正**：解析順序在「剝 `.md`」之後多一步「剝 `./` 前綴」。

**通則**：link target 的正規化必須把「前綴修飾」列為獨立步驟，**不要寄望 basename fallback 兜底**。

## 🔴 新 Pattern XXXX：G5（source_url 碰撞）必須對「basename 完全相同」免疫

12-06 的 G5 邏輯：候選檔的 `source_url` 若對應到**第三個** basename → 判錯接、拒修。

實測：**vault 本身就大量存在同 URL 多檔**（source_url 重複群 2,523、byte-identical 重複 635 組）。候選檔與原 link target 的 basename **完全相同**時，那是「同一篇筆記的鏡像／衍生」，不是「指錯了」。

**後果**：第一版因此拒掉 **87 筆真實可修的 B-moved**。

**修正**：G5 只在 **basename 不完全相同（case-sensitive）** 時才觸發。

**通則**：守門的否決條件必須先證明「存在同等或更強的反向證據」；「同名鏡像」不是反證。
> **守門誤拒 = 假綠燈的變體**（動作沒做，但報告看起來像「已審查、無問題」）。

## 🔴 新 Pattern YYYY：frontmatter 檢測器必須只認「leading block」

第一版 frontmatter 檢測器回報 **2,961 檔 unterminated + 2,016 檔 double-fm**。逐檔複驗：

- 2,961 筆「unterminated」中 **2,960 筆是 body 內的 `---` 水平線**被誤判成 fence（真實 unterminated 只有 **1 筆**，在退役區）。
- 2,016 筆「double-fm」全是**合法雙區塊**（frontmatter + body 內另一 YAML 區塊），屬結構冗餘不是破損。

**通則**：frontmatter 的定義是「**檔案開頭的 leading block**」。掃描器一旦放寬到掃全文 `---`，Markdown 的水平線與 code fence 內的 YAML 全部被算進來。**檢查器自己必須先做負向測試**（已知健康檔案不該被報錯）。

## 🔴 新 Pattern ZZZZ：共享 repo 上做批次修復，基準必須是 remote tip

本機主分支落後 `origin/main` **6,712 commits** → 本機量到的索引死鏈只有 842 條，`origin/main` 實測 **3,147 條**（**差 3.5 倍**）。
若照本機數字去修再推 main，等於**用舊快照覆蓋上游數千 commits 的成果**。

**實測補強（rebase 撞車）**：第一次對 `cf1ae1988` 修復後 rebase，上游當晚又推 **16 commits**（其中 `d8884b4a4` 正在做同類 stale-link 修補）→ rebase 直接衝突（`LLM-Wiki-Index.md` 3 處）→ **abort → `reset --hard origin/main` → 重跑完整修復 → 零衝突**。

**修正**：所有批次修復在 **獨立 worktree（基於 `origin/main`）** 執行，走 PR 合併。

**衍生（硬體限制）**：worktree 與備份**一律放實體磁碟**（`~/.hermes/cache/scratch/`），**不要放 `/tmp`**：

- `/tmp` 是 **7.5G tmpfs、已用 80%（剩 1.6G）**，vault 有 24,767 檔 → `git worktree add` 直接爆 `error: unable to write file …` + `fatal: 無法將索引檔案重設到修訂版「HEAD」`
- 備份寫 `/tmp` 也爆過一次 `OSError: [Errno 122] Disk quota exceeded`

## Phase 5 — Git 維護

**Vault**：獨立 worktree `~/.hermes/cache/scratch/vault-defrag-20261220`（branch `wip/vault-defrag-2026-12-20`）→ commit `633226782` → push → **PR #59 → MERGED → `origin/main` `33276e0c7`**。
主工作樹**零污染**（其他 pipeline 的未提交變更一筆未動；vault `agents-md-guide.md` 明文禁止 `git add -A`，本輪全程在 worktree 內操作）。

**Agent repo**：`git rev-list --left-right --count origin/main...HEAD` → **`218  1`**（上游領先 218）。
本機唯一 commit `0a4f538608`（run 63：12-19h session ref + SKILL.md 附錄）**在 `origin/main` 不存在** → branch-only 內容。
**未直接 push 本機分支**（會覆蓋上游 218 commits 成果）→ 改走 PR 選擇性吸收（沿用 12-19h 先例）。

## 未做（需 Pigo 裁決）

1. **LLM-Wiki-Index 五份分岔仍無唯一權威**（連續第 5 輪）。`status/` 份已達 **10.4MB / 62,331 行**＝root 份（135KB）的 **77 倍**，兩個 writer 同寫、分歧持續擴大。
2. **source_url 重複群 2,523**（12-06 的 21.9 倍）。
3. **Tag 體系失控**（11,654 unique / 957 變體簇，較 12-06 各 +58% / +91%）。
4. **ambiguous-active 407 條**（多個同 basename 檔，需指定 active 區）。
5. **基準政策需長期確認**：後續每輪 defrag 以 `origin/main` tip 為基準、獨立 worktree、走 PR 合併。

## Gates

- `sync-check.py` → **CLEAN**
- 索引死鏈（`origin/main` 基準）：3,147 → **1,609（−51.1%）**
- frontmatter 實質破損 **0**
- unresolvable false-dead **0**；resolved link broken **0**
- 刪除 / rename **0 / 0**
- 記憶 P0/P2 identical、P1 = MMMM 並陳沿續
