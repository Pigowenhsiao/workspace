#!/usr/bin/env python3
"""
gdrive_cdp.py — Google Drive 存取（既有 Chrome CDP session :9222）。

為什麼這樣做：本機沒有 Google Cloud OAuth client（無 rclone / gcloud / service account），
但 Chrome profile 已登入 Google，drive.google.com 的 session cookie 有效。
所有動作都在你自己的瀏覽器 session 內執行，不新增 OAuth、不輸出認證值。

用法：
    python3 gdrive_cdp.py status                       # 登入 / 存取狀態
    python3 gdrive_cdp.py list [--limit N]             # 列出 My Drive 根層
    python3 gdrive_cdp.py search <keyword>              # 以 Drive UI 搜尋（名稱含關鍵字）
    python3 gdrive_cdp.py info <fileId>                 # 單檔 metadata（大小 + 檔名）
    python3 gdrive_cdp.py info-name <name>              # 以檔名查 metadata
    python3 gdrive_cdp.py download <fileId> --out PATH  # 下載（瀏覽器式）
    python3 gdrive_cdp.py download-name <name> --out P  # 以檔名下載（先搜尋取得 id）
    python3 gdrive_cdp.py upload <localPath>            # 上傳（base64 注入 + drop）
    python3 gdrive_cdp.py trash <name>                  # 移至垃圾桶（並驗證）
    python3 gdrive_cdp.py delete <name>                 # 從垃圾桶永久刪除（並驗證）
    python3 gdrive_cdp.py verify <name>                 # 只驗證 My Drive / 垃圾桶狀態

安全：cookie / token 值一律不輸出、不寫檔、不列印。
"""
import asyncio
import base64
import json
import os
import sys
import urllib.request

import websockets

CDP = "http://localhost:9222"
MY_DRIVE = "https://drive.google.com/drive/u/0/my-drive"
TRASH = "https://drive.google.com/drive/u/0/trash"
VIEWPORT = {"width": 1600, "height": 1200, "deviceScaleFactor": 1, "mobile": False}
DOWNLOAD_DIR = "/tmp/gdrive_dl"


# ------------------------------------------------------------------ CDP client

class ChromeCDP:
    """既有 Chrome 的 CDP 連線。browser-level 指令不帶 sessionId。"""

    def __init__(self):
        self.ws = None
        self.mid = 0
        self.session = None
        self.target_id = None
        self.events = []

    async def __aenter__(self):
        v = json.loads(urllib.request.urlopen(CDP + "/json/version", timeout=10).read().decode())
        # ping_interval=None：base64 注入期間 eval 會阻塞事件迴圈，keepalive ping 會被誤判逾時
        self.ws = await websockets.connect(v["webSocketDebuggerUrl"], max_size=400 * 1024 * 1024,
                                           ping_interval=None)
        r = await self.send("Target.createTarget", {"url": "about:blank"}, session=False)
        self.target_id = r["targetId"]
        r = await self.send("Target.attachToTarget", {"targetId": self.target_id, "flatten": True},
                            session=False)
        self.session = r["sessionId"]
        await self.send("Page.enable")
        await self.send("DOM.enable")
        await self.send("Runtime.enable")
        await self.send("Network.enable")
        await self.send("Emulation.setDeviceMetricsOverride", VIEWPORT)
        return self

    async def __aexit__(self, *a):
        try:
            await self.send("Target.closeTarget", {"targetId": self.target_id}, session=False)
        except Exception:
            pass
        if self.ws:
            await self.ws.close()

    async def send(self, method, params=None, session=True):
        self.mid += 1
        mid = self.mid
        msg = {"id": mid, "method": method, "params": params or {}}
        if session and self.session:
            msg["sessionId"] = self.session
        await self.ws.send(json.dumps(msg))
        while True:
            raw = json.loads(await self.ws.recv())
            if raw.get("id") == mid:
                if "error" in raw:
                    raise RuntimeError(f"{method}: {raw['error']}")
                return raw.get("result", {})
            self.events.append(raw)

    async def eval(self, expr, timeout=180):
        r = await self.send("Runtime.evaluate", {
            "expression": expr, "returnByValue": True, "awaitPromise": True,
            "timeout": timeout * 1000})
        if r.get("exceptionDetails"):
            raise RuntimeError(json.dumps(r["exceptionDetails"])[:800])
        return r.get("result", {}).get("value")

    async def nav(self, url, wait=12):
        await self.send("Page.navigate", {"url": url})
        await asyncio.sleep(wait)

    async def click(self, x, y):
        for typ in ("mousePressed", "mouseReleased"):
            await self.send("Input.dispatchMouseEvent", {
                "type": typ, "x": x, "y": y, "button": "left", "clickCount": 1,
                "buttons": 1 if typ == "mousePressed" else 0})
            await asyncio.sleep(0.15)

    async def move(self, x, y):
        await self.send("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": x, "y": y})
        await asyncio.sleep(0.4)

    async def key(self, key, code, vk, modifiers=0):
        for typ in ("rawKeyDown", "keyUp"):
            p = {"type": typ, "key": key, "code": code, "modifiers": modifiers,
                 "windowsVirtualKeyCode": vk, "nativeVirtualKeyCode": vk}
            await self.send("Input.dispatchKeyEvent", p)
            await asyncio.sleep(0.08)


# ------------------------------------------------------------------ page JS

ROWS_JS = r"""
(() => { const out=[];
  for (const r of document.querySelectorAll('tr[data-id]')) {
    const a=Array.from(r.querySelectorAll('[aria-label]')).map(e=>e.getAttribute('aria-label')).filter(Boolean);
    // size 只存在於列內的 tooltip/aria-label（文字格式 "Size: 12.3 MB"）
    let size='';
    for (const el of r.querySelectorAll('[data-tooltip],[aria-label],[title]')) {
      for (const at of el.getAttributeNames()) {
        const m=(el.getAttribute(at)||'').match(/Size:\s*([\d.]+\s*[KMGT]?B)/i);
        if (m) { size=m[1]; break; }
      }
      if (size) break;
    }
    out.push({id:r.getAttribute('data-id'), label:a[0]||'', size}); }
  return JSON.stringify(out); })()
"""

SEARCH_JS = r"""
(() => { const i=document.querySelector('input[aria-label*="搜尋"], input[role="searchbox"], input[type="search"]');
  if(!i) return 'no-search-input'; i.focus();
  const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;
  s.call(i, %KEY%); i.dispatchEvent(new Event('input',{bubbles:true}));
  i.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',code:'Enter',keyCode:13,bubbles:true}));
  return 'ok'; })()
"""

SCROLL_JS = r"""
(() => { let n=0;
  const grid=document.querySelector('div[role=grid]');
  if(grid && grid.scrollHeight>grid.clientHeight){ grid.scrollTop += grid.clientHeight*0.9; n++; }
  const sc=Array.from(document.querySelectorAll('div')).filter(d=>d.scrollHeight>d.clientHeight+80 && d.clientHeight>200);
  for(const d of sc.slice(0,4)){ d.scrollTop += d.clientHeight*0.9; n++; }
  window.scrollBy(0, window.innerHeight*0.9);
  return String(n); })()
"""

MENU_ITEMS_JS = r"""
(() => { const out=[];
  for (const el of document.querySelectorAll('[role=menuitem],[role=menuitemcheckbox],[role=menuitemradio],[role=option]')) {
    const r=el.getBoundingClientRect(); const cs=getComputedStyle(el);
    if(r.width<=0||r.height<=0||cs.visibility==='hidden'||cs.display==='none') continue;
    out.push({t:(el.innerText||'').trim().replace(/\n/g,' / ').slice(0,40), x:r.x+r.width/2, y:r.y+r.height/2}); }
  return JSON.stringify(out); })()
"""

# 點 menuitem：在元素上直接 dispatch 事件，與畫面座標無關（選單常渲染在視窗外）。
CLICK_MENU_ITEM_JS = r"""
(() => { const want=%WANT%;
  const cands=[];
  for (const el of document.querySelectorAll('[role=menuitem],[role=menuitemcheckbox],[role=menuitemradio],[role=option]')) {
    const t=(el.innerText||'').trim(); if(!t||!t.includes(want)) continue;
    const r=el.getBoundingClientRect(); const cs=getComputedStyle(el);
    if(r.width<=0||r.height<=0||cs.visibility==='hidden'||cs.display==='none') continue;
    cands.push({el:el,t:t,x:r.x+r.width/2,y:r.y+r.height/2}); }
  if(!cands.length) return '';
  const h=cands[0];
  const o={bubbles:true,cancelable:true,clientX:h.x,clientY:h.y,view:window};
  h.el.dispatchEvent(new PointerEvent('pointerdown',{...o,pointerId:1,isPrimary:true,button:0}));
  h.el.dispatchEvent(new MouseEvent('mousedown',{...o,button:0}));
  h.el.dispatchEvent(new PointerEvent('pointerup',{...o,pointerId:1,isPrimary:true,button:0}));
  h.el.dispatchEvent(new MouseEvent('mouseup',{...o,button:0}));
  h.el.dispatchEvent(new MouseEvent('click',{...o,button:0,detail:1}));
  return JSON.stringify({t:h.t}); })()
"""

# 確認對話框的按鈕：必須限定在 [role=dialog] 內，否則會抓到工具列的「清空垃圾桶」。
CONFIRM_DIALOG_JS = r"""
(() => { const re=/永久刪除|確定|確認|刪除|移除/;
  for (const d of document.querySelectorAll('[role=dialog],[role=alertdialog],div[aria-modal="true"]')) {
    const r=d.getBoundingClientRect(); const cs=getComputedStyle(d);
    if(r.width<=0||r.height<=0||cs.visibility==='hidden'||cs.display==='none') continue;
    for (const b of d.querySelectorAll('button,[role=button]')) {
      const t=(b.innerText||b.getAttribute('aria-label')||'').trim();
      if(!t||t.length>18||!re.test(t)) continue;
      if(/清空/.test(t)) continue;   // 絕對不點「清空垃圾桶」
      const br=b.getBoundingClientRect(); const bc=getComputedStyle(b);
      if(br.width<=0||br.height<=0||bc.visibility==='hidden'||bc.display==='none') continue;
      const o={bubbles:true,cancelable:true,clientX:br.x+br.width/2,clientY:br.y+br.height/2,view:window};
      b.dispatchEvent(new MouseEvent('mousedown',o)); b.dispatchEvent(new MouseEvent('mouseup',o));
      b.dispatchEvent(new MouseEvent('click',o));
      return JSON.stringify({t:t}); } }
  return ''; })()
"""


# 註：舊的 INFO_JS（fetch /drive/v3/files/<id>）已移除 —— 該端點在瀏覽器 session 內
# 一律回 404 HTML，www.googleapis.com 版回 403，不可作為 metadata 來源。
# cmd_info() 改用 UI：清單列 tooltip 的 "Size: X MB" + 預覽頁 <title>。

# 上傳：把 bytes 以 base64 注入頁面 → File → DataTransfer → dispatch drop。
# 必須是 async () => {...}，包在同步 wrapper 會報 await is only valid in async functions。
DROP_JS = r"""
(async () => {
  const b64 = window.__b64 || '';
  const bin = atob(b64);
  const arr = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
  const file = new File([arr], %NAME%, {type: %TYPE%});
  const dt = new DataTransfer();
  dt.items.add(file);
  const opts = {bubbles:true, cancelable:true, dataTransfer:dt};
  const hits=[]; const seen=new Set();
  const push=(el)=>{ if(el && !seen.has(el)){ seen.add(el); hits.push(el); } };
  for (const pt of [[200,300],[400,250],[700,400]]) push(document.elementFromPoint(pt[0],pt[1]));
  push(document.querySelector('div[role=main]')); push(document.body);
  for (const el of hits) for (const t of ['dragenter','dragover','dragenter','dragover'])
    el.dispatchEvent(new DragEvent(t, opts));
  await new Promise(r => setTimeout(r, 600));
  for (const el of hits) el.dispatchEvent(new DragEvent('drop', opts));
  window.__b64='';
  return JSON.stringify({size:file.size, targets:hits.map(e=>e.tagName)});
})()
"""

TITLE_JS = r"""(() => document.title)()"""
URL_JS = r"""(() => location.href)()"""


def _sub(expr, **kw):
    """取代 JS 樣板中的佔位符：優先 %KEY% 形式，其次裸 KEY。"""
    for k, v in kw.items():
        val = json.dumps(v, ensure_ascii=False)
        tok = f"%{k.upper()}%"
        if tok in expr:
            expr = expr.replace(tok, val)
        else:
            expr = expr.replace(k.upper(), val)
    return expr


# ------------------------------------------------------------------ helpers

async def rows(c):
    return json.loads(await c.eval(ROWS_JS))


async def find_row(c, name, tries=15):
    """在目前列表（含捲動）找檔名包含 name 的列。"""
    for _ in range(tries):
        for r in await rows(c):
            if name in r["label"]:
                return r
        await c.eval(SCROLL_JS)
        await asyncio.sleep(1.2)
    return None


MORE_BTN_JS = r"""
(() => { const row=document.querySelector('tr[data-id="%ID%"]'); if(!row) return '{}';
  row.scrollIntoView({block:'center'});
  let b=row.querySelector('button[aria-label*="更多動作"], button[aria-label*="More actions"]');
  if(!b){ b=Array.from(document.querySelectorAll('button[aria-label]'))
        .find(x=>/更多動作|More actions/i.test(x.getAttribute('aria-label'))); }
  if(!b) return '{}';
  b.click();
  return JSON.stringify({al:b.getAttribute('aria-label')}); })()
"""


async def open_row_menu(c, row_id):
    """打開列的 context menu。

    可靠做法：按 row 內 `button[aria-label*="更多動作"]`（含 Alt+A），用 JS .click()。
    坑：**第一次點擊不會開選單**，只會 prime overlay；必須重複點擊直到 menuitem 真的出現
    （實測第 2 次才開，最多重試 4 次）。
    鍵盤序列（Shift+F10 → Alt+A）不穩定，只作 fallback。
    選單項渲染在視窗外（x=128、y≈1219），所以點擊必須 dispatch 在元素上而非座標。
    """
    more_btn = MORE_BTN_JS.replace("%ID%", row_id)
    for _ in range(4):
        await c.eval(more_btn)
        await asyncio.sleep(2.0)
        items = json.loads(await c.eval(MENU_ITEMS_JS))
        if items:
            return items
        await c.key("Escape", "Escape", 27)
        await asyncio.sleep(1.2)

    # fallback: 鍵盤序列
    box = json.loads(await c.eval(r"""
(() => { const row=document.querySelector('tr[data-id="%ID%"]'); if(!row) return '{}';
  row.scrollIntoView({block:'center'});
  const cell=row.querySelector('td[data-column-field="6"], td');
  const r=cell.getBoundingClientRect();
  return JSON.stringify({x:r.x+18, y:r.y+r.height/2}); })()
""".replace("%ID%", row_id)))
    if not box:
        return []
    await c.move(box["x"], box["y"])
    await asyncio.sleep(1.2)
    await c.click(box["x"], box["y"])
    await asyncio.sleep(1.5)
    await c.eval("""(() => { const r=document.querySelector('tr[data-id="%ID%"]'); if(r) r.focus(); return true; })()"""
                 .replace("%ID%", row_id))
    await c.key("F10", "F10", 121, modifiers=8)   # Shift+F10
    await asyncio.sleep(1.5)
    await c.eval("""(() => { const r=document.querySelector('tr[data-id="%ID%"]'); if(r) r.focus(); return true; })()"""
                 .replace("%ID%", row_id))
    await c.key("a", "KeyA", 65, modifiers=1)     # Alt+A
    await asyncio.sleep(2.5)
    return json.loads(await c.eval(MENU_ITEMS_JS))


async def click_menu_item(c, wants):
    for w in wants:
        got = await c.eval(_sub(CLICK_MENU_ITEM_JS, WANT=w))
        if got:
            return got
    return ""


async def confirm_dialog(c):
    return await c.eval(CONFIRM_DIALOG_JS)


async def search(c, keyword):
    await c.eval(_sub(SEARCH_JS, KEY=keyword))
    await asyncio.sleep(5)


async def verify_state(c, name):
    """回傳 {'my_drive': n, 'trash': n, 'trash_labels': [...]}"""
    await c.nav(MY_DRIVE, wait=11)
    await search(c, name)
    md = await rows(c)
    await c.nav(TRASH, wait=12)
    tr = await rows(c)
    return {"my_drive": len(md), "trash": len(tr),
            "trash_labels": [r["label"] for r in tr][:200],
            "my_drive_labels": [r["label"] for r in md][:50]}


# ------------------------------------------------------------------ commands

async def cmd_status(c):
    await c.nav(MY_DRIVE, wait=11)
    title = await c.eval(TITLE_JS)
    url = await c.eval(URL_JS)
    r = await rows(c)
    logged_in = "登入" not in (title or "") and "Sign in" not in (title or "")
    print(json.dumps({
        "title": title, "url": url, "logged_in": logged_in,
        "rows_visible": len(r),
        "sample": [x["label"] for x in r][:5],
        "note": "認證值未讀取、未輸出",
    }, ensure_ascii=False, indent=2))


async def cmd_list(c, limit):
    await c.nav(MY_DRIVE, wait=11)
    r = await rows(c)
    for x in r[:limit]:
        print(f"{x['label'][:70]:<72} {x['id']}")
    print(f"total_visible={len(r)}")


async def cmd_search(c, keyword):
    await c.nav(MY_DRIVE, wait=11)
    await search(c, keyword)
    r = await rows(c)
    for x in r:
        print(f"{x['label'][:70]:<72} {x['id']}")
    print(f"matches={len(r)}")


async def _preview_title(c, fid):
    """開預覽頁取 <title>，確認檔名存在。"""
    await c.nav(f"https://drive.google.com/file/d/{fid}/view", wait=13)
    title = await c.eval("document.title")
    kind = ""
    if title and " - Google" in title:
        kind = title.rsplit(" - Google", 1)[0].strip()
    return title, kind


async def _content_length(c, fid):
    """
    從下載端點的 Content-Length 取精確 bytes。

    這是唯一可靠的精確大小來源：
      - REST API（/drive/v3/files）一律 404/403
      - 搜尋結果列的 size 欄位是空殼
      - 預覽頁「詳細資料」面板不進 DOM
    端點：drive.usercontent.google.com/download?id=<fid>&export=download
    回應標頭帶 content-length + content-type + content-disposition(filename)。

    ⚠️ Page.navigate 會真的把檔案下載到本機！必須先把下載行為設為 deny，
    只取標頭後立刻還原，否則每次 info 都會在 ~/Downloads 留下一份副本。
    """
    url = (f"https://drive.usercontent.google.com/download?id={fid}"
           f"&export=download&authuser=0")
    await c.send("Browser.setDownloadBehavior",
                 {"behavior": "deny"}, session=False)
    try:
        await c.send("Page.navigate", {"url": url})
        deadline = asyncio.get_event_loop().time() + 30
        while asyncio.get_event_loop().time() < deadline:
            await asyncio.sleep(1.0)
            best = None
            for e in c.events:
                if e.get("method") != "Network.responseReceived":
                    continue
                resp = e.get("params", {}).get("response", {})
                u = resp.get("url", "")
                if "usercontent.google.com/download" not in u or f"id={fid}" not in u:
                    continue
                hdrs = {k.lower(): v for k, v in (resp.get("headers") or {}).items()}
                cl = hdrs.get("content-length")
                if cl and cl.isdigit():
                    cd = hdrs.get("content-disposition") or ""
                    fname = ""
                    if 'filename="' in cd:
                        fname = cd.split('filename="', 1)[1].split('"', 1)[0]
                    best = {"bytes": int(cl), "mime": hdrs.get("content-type", ""),
                            "filename": fname}
            if best:
                return best
        return None
    finally:
        # 還原下載行為，否則後續 download 指令會失效
        await c.send("Browser.setDownloadBehavior",
                     {"behavior": "allow", "downloadPath": DOWNLOAD_DIR,
                      "eventsEnabled": True}, session=False)


async def cmd_info(c, fid):
    """
    取檔案 metadata。

    注意：Google Drive 的 REST 端點（/drive/v3/files/<id>、/drive/v2/files/<id>）
    在瀏覽器 session 內一律回 404 HTML；www.googleapis.com/drive/v3 回 403。
    可靠來源：
      1. 下載端點的 Content-Length → 精確 bytes
      2. 預覽頁 <title> → 檔名與存在性
    """
    cl = await _content_length(c, fid)
    title, kind = await _preview_title(c, fid)
    out = {"ok": True, "id": fid, "title": title, "kind": kind, "source": "drive_ui"}
    if cl:
        out["bytes"] = cl["bytes"]
        out["size"] = cl["bytes"]
        out["mime"] = cl["mime"]
        if cl["filename"]:
            out["name"] = cl["filename"]
    else:
        out["ok"] = False
        out["error"] = f"無法取得 {fid} 的 Content-Length（檔案可能不存在或不可存取）"
    # 補上根層清單列的 tooltip size（若有）
    for r in await rows(c):
        if r["id"] == fid and r.get("size"):
            out["size_label"] = r["size"]
            break
    print(json.dumps(out, ensure_ascii=False))


async def cmd_info_name(c, name):
    """以檔名查 metadata：搜尋結果列已帶 data-id，再由下載端點取精確 bytes。"""
    await c.nav(MY_DRIVE, wait=12)
    await search(c, name)
    row = await find_row(c, name, tries=10)
    if not row:
        print(json.dumps({"ok": False, "error": f"My Drive 找不到檔名含 {name} 的檔案"},
                         ensure_ascii=False))
        return
    await cmd_info(c, row["id"])


async def cmd_download(c, fid, out):
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    await c.send("Browser.setDownloadBehavior",
                 {"behavior": "allow", "downloadPath": DOWNLOAD_DIR, "eventsEnabled": True},
                 session=False)
    url = f"https://drive.google.com/uc?export=download&id={fid}"
    await c.send("Page.navigate", {"url": url})
    for _ in range(30):
        await asyncio.sleep(1)
        files = [f for f in os.listdir(DOWNLOAD_DIR) if not f.endswith(".crdownload")]
        if files:
            src = os.path.join(DOWNLOAD_DIR, files[0])
            size = os.path.getsize(src)
            if size > 0:
                if out:
                    os.replace(src, out)
                else:
                    out = src
                print(json.dumps({"ok": True, "saved": out, "bytes": size,
                                  "source_url": url}, ensure_ascii=False))
                return
    print(json.dumps({"ok": False, "error": "下載逾時，未取得檔案",
                      "dir": os.listdir(DOWNLOAD_DIR)}, ensure_ascii=False))


async def cmd_download_name(c, name, out):
    await c.nav(MY_DRIVE, wait=11)
    await search(c, name)
    row = await find_row(c, name, tries=4)
    if not row:
        print(json.dumps({"ok": False, "error": f"找不到檔名含 {name} 的檔案"},
                         ensure_ascii=False))
        return
    await cmd_download(c, row["id"], out)


async def cmd_upload(c, path):
    path = os.path.abspath(path)
    if not os.path.isfile(path):
        print(json.dumps({"ok": False, "error": f"檔案不存在: {path}"}, ensure_ascii=False))
        return
    size = os.path.getsize(path)
    name = os.path.basename(path)
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    await c.nav(MY_DRIVE, wait=12)
    before = {r["id"] for r in await rows(c)}
    # 注入方式：分塊 push 到陣列，最後一次 join。
    # 不可用 `window.__b64 += chunk` —— 對 77MB 字串做 O(n²) 拼接會慢到數十分鐘，
    # 且 websocket 會在期間被 keepalive 判定逾時而斷線。
    CH = 4 * 1024 * 1024
    await c.eval("window.__parts=[];")
    for i in range(0, len(b64), CH):
        await c.eval(f"window.__parts.push({json.dumps(b64[i:i+CH])});")
    await c.eval("window.__b64 = window.__parts.join(''); window.__parts=[];")
    injected = await c.eval("window.__b64.length")
    if injected != len(b64):
        print(json.dumps({"ok": False, "error": f"注入不完整 {injected}/{len(b64)}"},
                         ensure_ascii=False))
        return
    mime = "video/mp4" if name.lower().endswith(".mp4") else "application/octet-stream"
    drop = await c.eval(_sub(DROP_JS, NAME=name, TYPE=mime), timeout=300)
    # 大檔上傳耗時長，給足等待時間（58MB 約需數分鐘）
    deadline = asyncio.get_event_loop().time() + 900
    while asyncio.get_event_loop().time() < deadline:
        for r in await rows(c):
            if name[:40] in r["label"] and r["id"] not in before:
                print(json.dumps({"ok": True, "name": name, "size": size,
                                  "file_id": r["id"], "label": r["label"],
                                  "drop": json.loads(drop)}, ensure_ascii=False, indent=2))
                return
        await asyncio.sleep(3)
    print(json.dumps({"ok": False, "error": "上傳逾時（未在列表出現新檔）",
                      "drop": json.loads(drop) if drop else None,
                      "size": size}, ensure_ascii=False))


async def cmd_trash(c, name):
    await c.nav(MY_DRIVE, wait=12)
    await search(c, name)
    row = await find_row(c, name, tries=6)
    if not row:
        print(json.dumps({"ok": False, "error": f"My Drive 找不到 {name}"}, ensure_ascii=False))
        return
    items = await open_row_menu(c, row["id"])
    print("menu:", json.dumps([i["t"] for i in items], ensure_ascii=False))
    got = await click_menu_item(c, ["移至垃圾桶", "垃圾桶", "移至"])
    if not got:
        print(json.dumps({"ok": False, "error": "選單內找不到『移至垃圾桶』",
                          "menu": [i["t"] for i in items]}, ensure_ascii=False))
        return
    await asyncio.sleep(2.5)
    conf = await confirm_dialog(c)
    if conf:
        await asyncio.sleep(4)
    state = await verify_state(c, name)
    ok = state["my_drive"] == 0 and any(name in l for l in state["trash_labels"])
    print(json.dumps({"ok": ok, "clicked": json.loads(got), "confirm": conf,
                      "state": state}, ensure_ascii=False, indent=2))


async def cmd_delete(c, name):
    """從垃圾桶永久刪除。只刪指定檔案，絕不點『清空垃圾桶』。"""
    await c.nav(TRASH, wait=13)
    row = await find_row(c, name, tries=15)
    if not row:
        print(json.dumps({"ok": False, "error": f"垃圾桶找不到 {name}"}, ensure_ascii=False))
        return
    items = await open_row_menu(c, row["id"])
    print("menu:", json.dumps([i["t"] for i in items], ensure_ascii=False))
    got = await click_menu_item(c, ["永久刪除", "永久移除", "Delete forever"])
    if not got:
        print(json.dumps({"ok": False, "error": "選單內找不到『永久刪除』",
                          "menu": [i["t"] for i in items]}, ensure_ascii=False))
        return
    await asyncio.sleep(2.5)
    conf = await confirm_dialog(c)
    await asyncio.sleep(5)
    state = await verify_state(c, name)
    still = any(name in l for l in state["trash_labels"])
    print(json.dumps({"ok": not still, "clicked": json.loads(got), "confirm": conf,
                      "still_in_trash": still, "state": state}, ensure_ascii=False, indent=2))


async def cmd_verify(c, name):
    print(json.dumps(await verify_state(c, name), ensure_ascii=False, indent=2))


# ------------------------------------------------------------------ main

async def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return

    def opt(flag, default=None):
        return args[args.index(flag) + 1] if flag in args else default

    cmd = args[0]
    async with ChromeCDP() as c:
        if cmd == "status":
            await cmd_status(c)
        elif cmd == "list":
            await cmd_list(c, int(opt("--limit", "100")))
        elif cmd == "search":
            await cmd_search(c, opt("kw", "") or args[1])
        elif cmd == "info":
            await cmd_info(c, args[1])
        elif cmd == "info-name":
            await cmd_info_name(c, args[1])
        elif cmd == "download":
            await cmd_download(c, args[1], opt("--out"))
        elif cmd == "download-name":
            await cmd_download_name(c, args[1], opt("--out"))
        elif cmd == "upload":
            await cmd_upload(c, args[1])
        elif cmd == "trash":
            await cmd_trash(c, args[1])
        elif cmd == "delete":
            await cmd_delete(c, args[1])
        elif cmd == "verify":
            await cmd_verify(c, args[1])
        else:
            print("未知指令:", cmd)
            print(__doc__)


if __name__ == "__main__":
    asyncio.run(main())
