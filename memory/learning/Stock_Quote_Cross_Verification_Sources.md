---
title: 股價交叉驗證來源備援清單（Yahoo / CNBC / Stooq / Nasdaq）
description: 當 reviewer 標記 SUSPECT 時，用哪個獨立來源驗證報價真值；含 2026-12-18 三路被擋的實測結果
---

# 股價交叉驗證來源備援清單

## 何時需要

`reviewer-finance` 標記 **SUSPECT**（例如 `kline_price_far_from_ma20`、
`price_out_of_band`）時，**必須先用獨立來源驗證報價**，才能下「parser 壞了」或「規則誤報」的結論。
在 sources 相同（例：fetch 用 Tencent、驗證也用 Tencent）的情況下，交叉驗證毫無意義。

## 各來源實測狀況（2026-12-18 實測）

| 來源 | 端點 | 狀況 | 備註 |
|------|------|------|------|
| **Yahoo chart API** | `https://query1.finance.yahoo.com/v8/finance/chart/{SYM}?range=5d&interval=1d` | 當日 **429 Too Many Requests**（多次重試+延遲仍失敗） | 台股 `.TW` 可用；`.TW` 對某些中小型股要改用 `.TWO`（例：`4533.TWO`）才 200 |
| **CNBC quote API** | `https://quote.cnbc.com/quote-html-webservice/restQuote/symbolType/symbol?symbols={SYM}&requestMethod=quick&noform=1&partnerId=2&fund=1&exthrs=1&output=json` | ✅ **可用** | 回傳 `last`、`change_pct`、`last_time`（16:00 ET 收盤時間）、`volume`。可一次多檔（逗號分隔） |
| **Stooq CSV** | `https://stooq.com/q/d/l/?s={sym}.us&i=d` | ❌ JS challenge 擋（回 HTML，非 CSV） | 需要 JS 執行 PoW 才過 |
| **Nasdaq API** | `https://api.nasdaq.com/api/quote/{SYM}/info?assetclass=stocks` | ❌ 讀取逾時 | 需要更像瀏覽器的 header + 更長 timeout |

## 建議流程

1. **美股**：先用 **CNBC quote API**（快、免 key、回應精簡）
   ```bash
   curl -s -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36" \
     "https://quote.cnbc.com/quote-html-webservice/restQuote/symbolType/symbol?symbols=ORCL&requestMethod=quick&noform=1&partnerId=2&fund=1&exthrs=1&output=json"
   ```
2. **台股**：用 **Yahoo chart API 的 `meta.regularMarketPrice`**
   （`chart` 陣列的最後一筆 close 可能是 `None`，取 meta 欄位較穩）
   ```python
   url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=5d&interval=1d"
   r = json.load(urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 ..."})))["chart"]["result"][0]
   price = r["meta"]["regularMarketPrice"]
   ```
   - 中小型股代號後綴可能是 `.TWO` 而非 `.TW`（Yahoo 對 `.TW` 回 404）
3. **被擋時的降級順序**：Yahoo → CNBC → Stooq → Nasdaq
   （本次 Yahoo 掛掉後，CNBC 直接解鎖）
4. **比對容差**：`price` 差異 < 0.5%（盤後最後一筆微調，如 ORCL 120.46 vs 120.55）視為一致；
   `change_pct` 同樣容差 0.1% 內。

## 為什麼值得記

2026-12-16 ~ 12-18 連三天，`kline_price_far_from_ma20` 對同一批 AI 半導體股
（ORCL / AMD / LITE）報 SUSPECT，每次都被獨立驗證為**真實強勢上漲**。
若當時 Yahoo 也被擋，就會誤以為 parser 壞掉而走上錯誤的除錯路線。
**交叉驗證來源必須多元，不能只有 Yahoo。**

## 附註

CNBC 的官方 RSS 也可以用來抓標題（見 workspace `AGENTS.md` 的 News Fetch Notes），
但 quote API 是另一個路徑，不需要 Playwright、不吃 geo-block。
