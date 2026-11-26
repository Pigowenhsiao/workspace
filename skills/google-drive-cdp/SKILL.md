---
name: google-drive-cdp
description: "Operate Google Drive via existing Chrome CDP session."
---

# Google Drive 存取（既有 Chrome CDP session）

## 首要動作：直接用已驗證的腳本，不要重寫

```bash
cd ~/.hermes/skills/google-drive-cdp/scripts
python3 gdrive_cdp.py <command> [args]
```

完整命令：

| 命令 | 用途 | 驗證狀態 |
|---|---|---|
| `status` | 登入 / 存取狀態（不輸出認證值） | ✅ |
| `list [--limit N]` | 列出 My Drive 根層 | ✅ |
| `search <keyword>` | 以 Drive UI 搜尋 | ✅ |
| `info <fileId>` | 單檔 metadata（大小 + 檔名） | ✅ 名稱/ID；size 欄位可能空 |
| `info-name <name>` | 以檔名查 metadata | ✅ |
| `download <fileId> --out PATH` | 下載（瀏覽器式） | ✅ |
| `download-name <name> --out PATH` | 以檔名下載（先搜尋取 id） | ✅ md5 round-trip 一致 |
| `upload <localPath>` | 上傳（base64 注入 + drop） | ✅ 58MB 實測 md5 一致 |
| `trash <name>` | 移至垃圾桶（自動驗證） | ✅ |
| `delete <name>` | 從垃圾桶永久刪除（自動驗證） | ✅ |
| `verify <name>` | 只驗證 My Drive / 垃圾桶狀態 | ✅ |

**執行時間**：每個命令約 60–180 秒（Drive UI 載入 + 捲動 + 等待）。用背景執行，不要用前台
短 timeout，否則會被砍掉。**大檔上傳需 900s 以上 timeout。**

## 存取路由（為什麼這樣做）

- 沒有專用 Drive tool、沒有 `rclone` / `gdrive` / `gcloud`、沒有 OAuth client。
- 唯一可用路徑：既有 Chrome 的 CDP endpoint `http://localhost:9222`
  （browser profile：`~/.bb-browser/browser/user-data/Default/`）。
- 已登入 Google 帳號，Drive 頁面可直接開啟。
- **永遠不要輸出、保存或摘要 cookie / token 值**；只判斷登入與存取狀態。認證值一律 `[REDACTED]`。

## 不可行路線（別重蹈）

這些都**實測確認不可行**，不要再花時間試：

- `https://www.googleapis.com/drive/v3/files` 直接 fetch → **404**（路徑不存在）。
- 在頁面內算 `SAPISIDHASH`（crypto.subtle）再打 `www.googleapis.com/drive/v3/files` → **401**
  （該 API 要 OAuth access token，SAPISIDHASH 只對部分內部端點有效）。
- `/drive/v3/files?q=...` 同源路徑 → **404 HTML**（`?fields=*`、`supportsAllDrives=true`、
  `/drive/v2/files/<id>`、`in owners` 全部 404）。
- `www.googleapis.com/drive/v3/files/<id>` → **403** `Permission denied on the service`。
- 本機起 HTTP server 讓頁面 fetch 後再 drop → **mixed content 被擋**（Drive 是 https）。
- Drive「新增 → 檔案上傳」menu route → 選單項不在 DOM 中、渲染在視窗外 / 事件不可靠，別再試。
- `DOM.setFileInputFiles` → Drive 頁面**完全沒有 `<input type=file>`**（`querySelectorAll`
  結果為 0，含 shadow root 掃描），無法 attach 本機路徑。
- `Page.setInterceptFileChooserDialog` → 「新增」按鈕點得開（`aria-label="新增"`），但選單
  裡找不到「檔案上傳」leaf element，`Page.fileChooserOpened` 事件從不觸發。
- 預覽頁「詳細資料」面板 → 點得開（`aria-label="詳細資料"`，click 後 body 出現
  「已展開詳細資料面板。」），但**面板內容不進 DOM**，`innerText` 永遠只有
  「播放 (K 鍵) | 已展開詳細資料面板。」，撈不到 size。

## 關鍵實作細節

### 開啟列選單（最容易卡住的地方）

可靠做法是按 row 內的 `button[aria-label*="更多動作"]`（aria-label 為 `更多動作 (Alt+A)`），
用 **JS `.click()`**。

坑：

- **第一次點擊不會開選單**，只會 prime overlay；必須重複點擊（Escape 後再點）直到 menuitem
  真的出現。實測第 2 次才開，最多重試 4 次。腳本已內建這個迴圈。
- 鍵盤序列（`Shift+F10` → `Alt+A`）不穩定，只作 fallback。
- 不要點 icon cell 當開頭，會誤觸預覽。

### 點選單項（位置陷阱）

選單渲染在**視窗外**（x=128、y≈1219，viewport 1200px），真實滑鼠座標點不到。
解法：**在 menuitem 元素上直接 dispatch**
`pointerdown → mousedown → pointerup → mouseup → click`（帶 `clientX/clientY`），
與畫面座標無關。

My Drive 選單項：`選擇開啟工具 / 下載 / 重新命名 / 建立副本 / 共用 / 整理 / 檔案資訊 / 移至垃圾桶`
垃圾桶選單項：`選擇開啟工具 / 檔案資訊 / 還原 / 永久刪除`

### 上傳（大檔必讀，58MB 實測）

1. 把檔案 bytes 以 base64 注入頁面。
2. 頁面內 `new File([bytes], name)` → `new DataTransfer()` → `dt.items.add(file)`。
3. dispatch `dragenter` / `dragover` / `drop` 到多個候選 target
   （`elementFromPoint` 幾個點 + `div[role=main]` + `body`）。
4. 以「列表出現新 id 且檔名相符」判定成功，輸出 `file_id`。
5. **drop 的 JS 必須是 `async () => {...}`**；包在同步 wrapper 裡會報
   `SyntaxError: await is only valid in async functions`，事件不會跑完。

#### 坑 A：base64 注入必須用陣列 push，不要用字串累加

```js
// ❌ 錯：對 77MB 字串做 O(n²) 拼接，慢到數十分鐘，且 websocket 會被 keepalive 判定逾時
window.__b64 += chunk;

// ✅ 對：分塊 push 到陣列，最後一次 join（4MB/chunk）
window.__parts.push(chunk);
window.__b64 = window.__parts.join('');
```

症狀：`timeout 500` 後 exit 124，但**上傳其實早已成功**——被砍掉的是後面的驗證迴圈。
千萬別因為 timeout 就重傳或刪除，先用 `search` + `download-name` 比對 md5 確認。

#### 坑 B：注入期間必須停用 websocket keepalive

```python
websockets.connect(url, max_size=400 * 1024 * 1024, ping_interval=None)
```

症狀：`websockets.exceptions.ConnectionClosedError: sent 1011 (internal error) keepalive
ping timeout`。原因是 base64 注入的 eval 會阻塞事件迴圈，ping 得不到回應。
`max_size` 也要從 200MB 提到 400MB（77MB base64 + JSON 編碼膨脹）。

#### 坑 C：注入後要主動檢查完整性

```python
injected = await c.eval("window.__b64.length")
if injected != len(b64): ...
```

#### 坑 D：drop 階段的 timeout 要放大

`Runtime.evaluate` 的 timeout 給 300s，drop 後的「等待新檔案出現」deadline 給 900s。
原本的 180s 對 58MB 不夠。

### 下載

`Browser.setDownloadBehavior`（browser-level 指令，**不帶 sessionId**）+ navigate 到
`https://drive.google.com/uc?export=download&id=<fileId>`。
輪詢下載目錄直到檔案出現且非空。已驗證 md5 round-trip 一致。

### 危險 selector（踩過）

確認對話框的按鈕**必須限定在 `[role=dialog]` / `[role=alertdialog]` / `div[aria-modal="true"]` 內**掃描。
全頁掃 `button,[role=button]` 會抓到工具列的「**清空垃圾桶**」——點下去會清空使用者所有
垃圾桶內容，不只是目標檔。腳本內已額外排除含「清空」字樣的按鈕。

## 上傳成功的驗證方式（不要只看 exit code）

**唯一可信的驗證是下載回來比對 md5**：

```bash
python3 gdrive_cdp.py download-name test.mp4 --out /tmp/verify.mp4
md5sum /tmp/verify.mp4 /home/pigo/Downloads/uploads/test.mp4
```

2026-11-16 實測：`846bb602ef8851709fa3a43673db5661` 兩邊一致，60,860,417 bytes。

#### 坑 E：上傳成功但驗證迴圈找不到新列 → 會誤報「上傳逾時」（2026-11-16，89.7MB 實測踩到）

症狀：程序輸出
```json
{"ok": false, "error": "上傳逾時（未在列表出現新檔）",
 "drop": {"size": 94071725, "targets": ["SPAN","TABLE","DIV","BODY"]}, "size": 94071725}
```
看起來像失敗，但 **drop 已成功**（`drop.size` = 本地精確 bytes）。

原因：`cmd_upload` 的驗證迴圈靠比對 `rows(c)` 出現新 id，但 Drive 清單不會
把剛上傳的檔案即時插到目前捲動位置（同一頁 50 rows 沒有它），於是空轉到
900s deadline，最後報「逾時」。

**判斷上傳是否真的成功的可靠依據（依序）：**

1. **Drive 自己的上傳 toast**：`div[aria-label*="上傳"]` 會出現
   `已成功上傳 1 個項目`、`上傳檔案：<name>`、
   `取消上傳 - 已上傳 89.7 MB，共 89.7 MB (進度：100%)`。
   這是 Drive 內部狀態，比自己掃 DOM 可靠。
2. **`search <name>`**：會回傳新檔案與其 file id。
3. **`info <fileId>`**：回傳精確 `bytes`。
4. **下載回來比 md5**（最終可信驗證）。

**絕對不要**因為看到「上傳逾時」就重傳 —— 那會產生重複檔案。
先跑 `search` 確認。

### 89.7MB 實測（2026-11-16，test.mp4 第二次上傳）

- 檔案：94,071,725 bytes，H.264 1280x704 + AAC，239.875 秒，bitrate ~3.1 Mbps
- MD5：`7c3c927f9cf8390127b357c332173200`
- 雲端 file id：`1Vc2hOcf1kibzGEN5Hhu40KqWGaO969xN`
- 雲端 `info` bytes：`94071725`（= 本地精確值）
- 下載回傳 md5：`7c3c927f9cf8390127b357c332173200` 兩邊一致 ✅
- base64 長度約 125MB → 4MB 分塊約 31 次 eval
- **注入階段耗時最長**：程序存活 580s+ 時仍在注入（RSS ~171MB、CPU ~2%）。
  這個階段沒有任何 stdout 輸出，屬正常，不要誤判為卡死。
- 判斷進度用唯讀方式：另開一個 CDP 連線到某個 `my-drive` 分頁，
  執行 `document.querySelectorAll('tr[data-id]')` 看有沒有出現新檔案。
  **不要**在同一個分頁上搶操作，會干擾 upload 的 drop 流程。

⚠️ `browser_cdp` 工具與本 Skill 使用的 CDP endpoint **不是同一個 port**
（工具走 19825，Skill 走 9222）。工具回 `ConnectionRefusedError` 時
改用 `urllib.request.urlopen("http://localhost:9222/json/list")` + websockets 直連。

## metadata 來源（REST 全死，只能靠 UI）

| 想要 | 可用來源 | 狀態 |
|---|---|---|
| 精確 bytes | 下載端點 `drive.usercontent.google.com/download?id=<fid>&export=download&authuser=0` 的 `Content-Length` 標頭 | ✅ **首選** |
| MIME type | 同上標頭的 `content-type` | ✅ |
| 原始檔名 | 同上標頭的 `content-disposition` 的 `filename="..."` | ✅ |
| 存在性 | 預覽頁 `document.title`（如 `test.mp4 - Google 雲端硬碟`） | ✅ |
| 檔名 | 清單列 `aria-label`（如 `test.mp4 影片`） | ✅ |
| file ID | `tr[data-id]` | ✅ |
| 人類可讀大小 | 根層清單列 tooltip 文字 `Size: 76 KB` / `Storage used: 76 KB` | ⚠️ 只在根層清單列有 |

**`cmd_info()` 已實作並驗證**，輸出範例：

```json
{"ok": true, "id": "1HTuZ-zryeaFpJK9dxM7ipepSJY2kr5th",
 "title": "test.mp4 - Google 雲端硬碟", "kind": "test.mp4",
 "source": "drive_ui", "bytes": 60860417, "size": 60860417,
 "mime": "video/mp4", "name": "test.mp4"}
```

### 取 Content-Length 的做法（重要）

不能用 `fetch()`（混合內容 + CORS），要在 CDP 的 **Network domain** 攔：

```python
await c.send("Page.navigate", {"url": f"https://drive.usercontent.google.com/download?id={fid}"
                                      f"&export=download&authuser=0"})
# 然後掃 self.events 找 Network.responseReceived，
# 篩 url 含 "usercontent.google.com/download" 且含 f"id={fid}"
# 取 headers 的 content-length / content-type / content-disposition
```

注意：**必須用 `drive.usercontent.google.com`** 而不是 `drive.google.com/uc?export=download`
—— 後者的 `Network.responseReceived` 抓不到檔案本身的 `Content-Length`（只會看到週邊資源）。

### ⚠️ 取 Content-Length 會真的下載檔案（踩過）

`Page.navigate` 到下載端點 = **真的把整個檔案下載到本機**。實測 `info` 跑兩次就在
`~/Downloads/` 留下兩份 58MB 副本（`test.mp4`、`test (1).mp4`）。

修法：取標頭前先把下載行為設為 `deny`，取完在 `finally` 立刻還原：

```python
await c.send("Browser.setDownloadBehavior", {"behavior": "deny"}, session=False)  # browser-level，不帶 sessionId
try:
    ...  # Page.navigate + 掃 Network.responseReceived
finally:
    await c.send("Browser.setDownloadBehavior",
                 {"behavior": "allow", "downloadPath": DOWNLOAD_DIR, "eventsEnabled": True},
                 session=False)
```

**沒還原的話，後續 `download` 指令會整個失效**（下載被 deny）。必須用 try/finally。

驗證：`info` 後 `find ~/Downloads -maxdepth 1 -newermt <時間>` 應為空，
且 `download` 仍能落地檔案、md5 一致。

### 撈不到 size 的兩個地方（別再試）

- **搜尋結果列**：`td[data-column-id="2"]` 是空殼，無 tooltip，`aria-label`/`title` 全空。
- **預覽頁「詳細資料」面板**：點得開（`aria-label="詳細資料"`，click 後 body 出現
  「已展開詳細資料面板。」），但**面板內容不進 DOM**，`innerText` 永遠只有
  「播放 (K 鍵) | 已展開詳細資料面板。」。

### 根層清單捲動的限制

`SCROLL_JS` 捲 30–40 次仍只在 My Drive 根層看到 **50 個唯一 id**（虛擬捲動沒生效或
目標根本不在根層）。因此 `info` 不要靠掃根層清單找目標 id —— 走 Content-Length 路徑，
這對**任何資料夾層級**都有效。

### 要精確大小就用下載

`download` 指令已回傳 `bytes` 欄位（本地實際落檔大小），比湊 UI 的 "58.0 MB" 可靠。

## CDP renderer 卡死（renderer wedge）的診斷與恢復

**症狀**：`gdrive_cdp.py list/status` 一直不動直到 timeout；對任何 page target 送
`Runtime.evaluate` 都無回應（等 25–45s 也不回）。

**先分清「CDP 死了」還是「renderer 卡了」——用 browser-level 指令探，不要用 page-level。**
browser-level 的 `Target.getTargets` 在所有 page renderer 都卡死時**仍然瞬間回**，
這是唯一可靠的判別點：

```python
import json, urllib.request, websockets
v = json.load(urllib.request.urlopen("http://localhost:9222/json/version", timeout=10))
# v["webSocketDebuggerUrl"] → ws://localhost:9222/devtools/browser/<id>
# 對這個 browser ws 送 {"method":"Target.getTargets"} → 立刻回 targetInfos
```

**Pitfall：不要逐頁串行探 page target。** 每頁 40s timeout、5 頁就是 3 分多鐘純浪費，
而且分不出「全部卡死」與「只有某頁卡死」。用附帶的 `scripts/cdp_triage.py`，
一次並發探完所有 page target 並給出判定：

```bash
python3 ~/.hermes/skills/google-drive-cdp/scripts/cdp_triage.py --port 9222 --timeout 8
```

exit 0 = 有 page 正常；exit 2 = endpoint 活著但所有 page target 都卡死（renderer wedge）；
exit 1 = endpoint 不可達。

**Pitfall：卡死是 browser-wide，不是單一 renderer。** 開新的 tab（`PUT /json/new?url=...`）
不會绕過它——实测新開的 target 同樣不回應。所以「再開一個分頁」不是解法，
確認是 wedge 之後要重啟瀏覽器本體。

**恢復：重啟 Chrome（保留同一個 profile，session 才能續用）**

```bash
/opt/google/chrome/chrome --remote-debugging-port=9222 --no-sandbox --no-first-run \
  --no-default-browser-check --user-data-dir=/home/pigo/.bb-browser/browser/user-data \
  'https://drive.google.com/drive/u/0/my-drive'
```

**Pitfall：`pkill -f "chrome.*remote-debugging-port=9222"` 會杀掉自己的 shell。**
該 pattern 會匹配到執行 `pkill` 的那支 shell 自身的 command line，結果是 exit `-15`
（SIGTERM）、而不是把 Chrome 收乾淨。改用不會自匹配、或不自我匹配的写法：

```bash
pkill -f '[r]emote-debugging-port=9222'   # 或先 pgrep -f 'remote-debugging-port=9222' 拿 PID 再 kill
```

## 本機 / 雲端雙邊檔案：數量對不上時怎麼處理

`~/Downloads/uploads/` 這類本機暫存區，與 Drive 上的雲端副本是**兩個獨立的 scope**。
使用者說「清除這兩個檔案」時，數量可能只對得上其中一邊。

**規則：先列出該 scope 的實際內容，再動作，不要先入為主。**

- 本機只有 1 個、但使用者說「兩個」→ 這是**要回報的落差**，不是要你去雲端湊數。
  先刪掉本機那個（數量已明確），然後在回覆裡說清楚：另一個可能是雲端副本、本機沒有對應檔。
- 不要為了「湊出兩個」而擴大搜尋範圍（例如翻遍整個 Downloads 或掃垃圾桶）——那是未經授權的破壞性操作。
- 如果雲端分頁當下卡死無法列舉，就**如實說明「雲端未能核實」**，不要猜、也不要聲稱已清除。
- 刪除前先記 md5（`md5sum`）並在刪除後 `ls` 驗證目錄狀態，讓使用者可核對。

**Pitfall：刪除本機檔案不影響雲端。** 兩邊都要動時要分開講、分開驗證；
只刪了本機就說「已清除」是錯誤陳述。

## 驗證（刪除必做）

1. My Drive 重新搜尋 → 應為 0 筆。
2. Trash 頁（`/drive/u/0/trash`）**不要帶搜尋**列出 → 應看到該檔。
   （垃圾桶頁的搜尋框不會索引已回收項目，帶搜尋會得到 0 筆假象。）
3. 本地原始檔仍在，md5 未變。

`trash` 與 `delete` 指令已內建以上驗證並輸出 `ok: true/false`。

### ⚠️ 以檔名操作的指令可能命中錯的檔案

`search` / `info-name` / `download-name` / `trash` / `delete` 全部是**先以檔名搜尋再取第一筆命中**。
同名檔案（不同資料夾內的同名檔、Drive 的「檔案名稱衝突」副本）會讓指令作用在錯誤的檔案上。

**高風險操作（`trash` / `delete` / 下載覆寫）前先確認 file ID**：

```bash
python3 gdrive_cdp.py search "<name>"     # 先列出所有命中及其 id
python3 gdrive_cdp.py info <fileId>      # 用 ID 確認名稱、類型、bytes
```

多筆命中時不要猜——問使用者哪一個，或改用更長的關鍵字。
`trash` 與 `delete` 目前只接受檔名，**多筆同名時一律先停下來確認**，不要直接執行。

### ⚠️ 使用者說「我刪除了」或「先不用找」時，立刻停止

驗證迴圈要能在正確的點停下：

- 使用者自己完成了清理（例：自行刪掉雲端檔案）並說「我刪除了」→ **接受這個事實，不要再去重跑 search / download 找那個檔案**。
- 使用者說「先不用找」→ **停止擴大搜尋範圍，也不要重啟已取消的驗證工作**；若先前有背景程序在跑，應停掉它而不是等它回報。

沒有使用者指示時，驗證做到「能證明目標狀態」為止；再往下的確認屬於不必要的背景工作，會浪費 token 並讓使用者以為還在進行中。

## 已知限制

- 只操作 My Drive 根層與垃圾桶；**沒有子資料夾遞迴**。
  （實測：搜尋結果列可見子資料夾內檔案，但根層清單捲動撈不到。）
- 上傳檔案會進 My Drive 根層。
- `info` 的 size 欄位在搜尋結果列取不到（見上表）。
- 舊的 `~/.hermes/cache/scratch/gdrive.py` 的 `list` 實作仍 exit 1，**不要**當正式 helper 用。

## 腳本撰寫教訓（避免再踩）

- **CDP 回應取值**：`send()` 已經回傳 `result`，不要再取一次 `r["result"]["result"]`。
- **JS 佔位符替換**：`_sub()` 必須優先替換完整的 `%KEY%` token。若只替換 token 內文，
  會留下 `%` 造成 `SyntaxError: Unexpected token '%'`。
- **JS 字串內的 `%`**：寫 `encodeURIComponent` 或改用其他方式，否則 `_sub` 的佔位符邏輯
  會誤判（例如 `%20` 被當成佔位符殘留）。
- **probe 腳本自身別有 bug**：曾把 function 當值傳進 `c.eval()` →
  `TypeError: Object of type function is not JSON serializable`。寫 probe 時先確認傳進去
  的是字串。
- **`_sub` 與 `%` 的取捨**：probe 裡若用 `.replace("FID", ...)`，字串中的 `%20` 等會讓
  Python `str.replace` 無害，但若改用 `_sub` 就會壞掉——兩套機制不要混用。
- **重跑前先看程式碼**：同一個檔案被 patch 多次後，先 `read_file` 確認現況再改，
  避免用過期的 `old_string` 對不上而失敗。
