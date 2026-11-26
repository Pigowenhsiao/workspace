#!/usr/bin/env python3
"""
Fallback batch quote fetch for the research-heartbeat loop.

Why this exists (2026-11-19):
    Google Finance hard-blocks this host with HTTP 403 and the body text
    "Google 財經目前不支援你所在的地區" (region not supported). The Playwright
    fetch therefore returns `status=unavailable` for every ticker, and because
    the reviewer's C1 gate only counted *rows* (not OK rows) the loop still
    reported PASS with 0/32 data. This script provides a non-browser path so
    the loop produces real quotes.

Data sources (all public, no API key):
    US (NASDAQ/NYSE)  → stock-sdk Node bridge (Tencent Finance)  ~2s for the batch
    TWSE listed       → TWSE MI_INDEX「每日收盤行情」 (today's close)
    TPEx listed (OTC) → TPEx「上櫃股票每日收盤行情」 (today's close)

Output schema is identical to scripts/fetch_batch.py so the reviewer, the
writer and update_context.py need no changes:
    {ticker, exchange, url, timestamp, price, currency, change_pct,
     prev_close, open, high, low, volume, source, status, error}

Usage:
    python3 fetch_fallback.py watchlist.json output.md
    python3 fetch_fallback.py --gap-fill EXISTING.json watchlist.json output.json

Gap-fill mode (added 2026-11-24):
    Google Finance does not cover 上櫃 (TPEx) stocks at all, and a single
    transient GF page failure leaves that ticker with status=unavailable for
    the whole run. The batch-level fallback in run_loop.sh only triggers when
    the *entire* batch collapses (OK_COUNT < len//2), so these per-ticker gaps
    were never filled. Gap-fill mode patches ONLY the unavailable rows of an
    existing batch using the official TWSE / TPEx daily-close tables, leaving
    every row that already has a quote untouched.
"""
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
NODE_BRIDGE = SKILL_DIR / "lib" / "node-bridge" / "stock-sdk-bridge.mjs"
DEFAULT_OUTPUT_DIR = Path.home() / "Downloads" / "Sotck"

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

TWSE_MI_INDEX = (
    "https://www.twse.com.tw/rwd/zh/afterTrading/MI_INDEX"
    "?date={date}&type=ALLBUT0999&response=json"
)
TPEX_OTC = (
    "https://www.tpex.org.tw/www/zh-tw/afterTrading/otc"
    "?d={roc_date}&l=zh-tw&o=EW&response=json&type=EW"
)


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _num(value):
    """Parse a price-like string into float; return None when unusable."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip().replace(",", "").replace("+", "")
    if s in ("", "--", "-", "N/A", "除權息", "X"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _http_json(url: str, timeout: int = 30, retries: int = 3):
    """GET + JSON decode with retries. Returns (payload, error)."""
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": UA,
                "Accept": "application/json, text/javascript, */*; q=0.01",
                "Referer": url.split("?")[0],
            })
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", "replace")
            return json.loads(raw), None
        except Exception as e:  # noqa: BLE001 - transport errors are expected
            last_err = f"{type(e).__name__}: {e}"
    return None, last_err


def _roc_date(d: datetime) -> str:
    """Gregorian -> ROC year (e.g. 2026-11-19 -> 115/11/19)."""
    return f"{d.year - 1911:03d}/{d.month:02d}/{d.day:02d}"


# --------------------------------------------------------------------------
# US: stock-sdk (Tencent) via the Node bridge
# --------------------------------------------------------------------------

def fetch_us(tickers):
    """Batch-fetch US quotes through the stock-sdk Node bridge."""
    if not tickers:
        return {}, "no US tickers"

    if not NODE_BRIDGE.exists():
        return {}, f"stock-sdk bridge missing: {NODE_BRIDGE}"

    payload = json.dumps({"tickers": [{"code": t, "market": "us"} for t in tickers]})
    try:
        proc = subprocess.run(
            ["node", str(NODE_BRIDGE)],
            input=payload.encode("utf-8"),
            capture_output=True,
            timeout=120,
        )
    except Exception as e:  # noqa: BLE001
        return {}, f"bridge exec failed: {type(e).__name__}: {e}"

    if proc.returncode != 0:
        return {}, (proc.stderr.decode("utf-8", "replace")[:300] or f"exit={proc.returncode}")

    try:
        data = json.loads(proc.stdout.decode("utf-8", "replace"))
    except json.JSONDecodeError as e:
        return {}, f"bridge returned invalid JSON: {e}"

    out = {}
    for r in data.get("results", []):
        ticker = str(r.get("ticker", "")).split(".")[0].upper()
        if ticker:
            out[ticker] = r
    return out, None


# --------------------------------------------------------------------------
# Taiwan: TWSE + TPEx daily close tables
# --------------------------------------------------------------------------

def fetch_twse(date_str: str):
    """Return {code: {name, close, prev_close, change, ...}} for TWSE today."""
    url = TWSE_MI_INDEX.format(date=date_str)
    payload, err = _http_json(url)
    if payload is None:
        return {}, f"TWSE MI_INDEX failed: {err}"

    tables = payload.get("tables") or []
    target = None
    for t in tables:
        if t.get("title") and "每日收盤行情" in t["title"]:
            target = t
            break
    if target is None:
        return {}, "TWSE MI_INDEX: 「每日收盤行情」table not found"

    out = {}
    for row in target.get("data") or []:
        if not row:
            continue
        code = str(row[0]).strip()
        close = _num(row[8]) if len(row) > 8 else None
        if not code or close is None:
            continue
        sign_raw = row[9] if len(row) > 9 else ""
        sign_txt = re.sub(r"<[^>]+>", "", str(sign_raw)).strip()
        diff = _num(row[10]) if len(row) > 10 else None
        if diff is None:
            diff = 0.0
        # sign '+' → close = prev + diff ; sign '-' → close = prev - diff
        prev = close - diff if sign_txt == "+" else close + diff
        out[code] = {
            "name": row[1],
            "close": close,
            "prev_close": prev,
            "open": _num(row[5]) if len(row) > 5 else None,
            "high": _num(row[6]) if len(row) > 6 else None,
            "low": _num(row[7]) if len(row) > 7 else None,
            "volume": _num(row[2]) if len(row) > 2 else None,
        }
    return out, None


def fetch_tpex(roc_date: str):
    """Return {code: {...}} for TPEx (上櫃) today."""
    url = TPEX_OTC.format(roc_date=roc_date)
    payload, err = _http_json(url, timeout=45)
    if payload is None:
        return {}, f"TPEx otc failed: {err}"

    out = {}
    for t in payload.get("tables") or []:
        if not t.get("totalCount"):
            continue
        for row in t.get("data") or []:
            if not row:
                continue
            code = str(row[0]).strip()
            close = _num(row[2]) if len(row) > 2 else None
            if not code or close is None:
                continue
            diff = _num(row[3]) if len(row) > 3 else None
            diff = diff if diff is not None else 0.0
            out[code] = {
                "name": row[1],
                "close": close,
                "prev_close": close - diff,
                "open": _num(row[4]) if len(row) > 4 else None,
                "high": _num(row[5]) if len(row) > 5 else None,
                "low": _num(row[6]) if len(row) > 6 else None,
                "volume": _num(row[7]) if len(row) > 7 else None,
            }
    return out, None


# --------------------------------------------------------------------------
# assembly
# --------------------------------------------------------------------------

def build_entry(ticker, exchange, price, currency, change_pct, prev_close,
                open_=None, high=None, low=None, volume=None, source="",
                url=None, note=None):
    entry = {
        "ticker": ticker,
        "exchange": exchange,
        "url": url or f"https://www.google.com/finance/quote/{ticker}:{exchange}",
        "timestamp": _now_iso(),
        "price": price,
        "currency": currency,
        "change_pct": change_pct,
        "prev_close": prev_close,
        "open": open_,
        "high": high,
        "low": low,
        "volume": volume,
        "source": source,
        "status": "ok" if price else "unavailable",
        "error": None,
    }
    if note:
        entry["note"] = note
    return entry


def fetch_all(watchlist):
    now_tw = datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=8)))
    date_str = now_tw.strftime("%Y%m%d")
    roc = _roc_date(now_tw)

    us_tickers = [w["ticker"] for w in watchlist
                  if (w.get("exchange") or "").upper() in ("NASDAQ", "NYSE")]
    tw_codes = [w["ticker"] for w in watchlist
                if (w.get("exchange") or "").upper() in ("TPE", "TPEX")]

    print(f"[us] fetching {len(us_tickers)} tickers via stock-sdk (Tencent)...",
          file=sys.stderr)
    us_map, us_err = fetch_us(us_tickers)
    if us_err:
        print(f"[us] ERROR: {us_err}", file=sys.stderr)

    print(f"[tw] fetching TWSE daily close ({date_str})...", file=sys.stderr)
    twse_map, twse_err = fetch_twse(date_str)
    if twse_err:
        print(f"[twse] ERROR: {twse_err}", file=sys.stderr)

    print(f"[tw] fetching TPEx daily close ({roc})...", file=sys.stderr)
    tpex_map, tpex_err = fetch_tpex(roc)
    if tpex_err:
        print(f"[tpex] ERROR: {tpex_err}", file=sys.stderr)

    results = []
    for w in watchlist:
        ticker = w["ticker"]
        exchange = (w.get("exchange") or "").upper()

        if exchange in ("NASDAQ", "NYSE"):
            r = us_map.get(ticker.upper())
            if not r or not r.get("price"):
                results.append(build_entry(
                    ticker, exchange, None, "USD", None, None,
                    source="stocksdk",
                    note=f"stock-sdk returned no quote (err={us_err})"))
                continue
            results.append(build_entry(
                ticker, exchange,
                _num(r.get("price")), "USD",
                _num(r.get("change_pct")), _num(r.get("prev_close")),
                _num(r.get("open")), _num(r.get("high")), _num(r.get("low")),
                _num(r.get("volume")),
                source=f"stocksdk:{r.get('raw_source') or 'tencent'}"))

        elif exchange in ("TPE", "TPEX"):
            row = twse_map.get(ticker) or tpex_map.get(ticker)
            if not row:
                results.append(build_entry(
                    ticker, exchange, None, "TWD", None, None,
                    source="twse/tpex",
                    note=f"no daily-close row (twse_err={twse_err}, tpex_err={tpex_err})"))
                continue
            close = row["close"]
            prev = row.get("prev_close")
            chg = None
            if close and prev:
                chg = round((close - prev) / prev * 100, 4)
            src = "twse" if ticker in twse_map else "tpex"
            results.append(build_entry(
                ticker, exchange, close, "TWD", chg, prev,
                row.get("open"), row.get("high"), row.get("low"), row.get("volume"),
                source=src))

        else:
            results.append(build_entry(
                ticker, exchange, None, None, None, None,
                source="none", note=f"unsupported exchange: {exchange}"))

    return results


def render_markdown(results, watchlist_path=None):
    ok = [r for r in results if r["status"] == "ok"]
    unavailable = [r for r in results if r["status"] != "ok"]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    md = ["# Quote Report (fallback sources)", "",
          f"**Generated**: {now}  ",
          f"**Watchlist**: `{watchlist_path}`  " if watchlist_path else "",
          f"**Total tickers**: {len(results)}  ",
          "", "## Summary", "",
          "| Status | Count |", "|--------|-------|",
          f"| ✅ OK | {len(ok)} |",
          f"| ⚠️ Unavailable | {len(unavailable)} |",
          "", "## ✅ Quotes", "",
          "| Ticker | Exchange | Price | Currency | Change | Source | Timestamp |",
          "|--------|----------|-------|----------|--------|--------|-----------|"]
    for r in ok:
        md.append(f"| {r['ticker']} | {r['exchange']} | {r['price']:,.2f} | "
                  f"{r['currency']} | {r.get('change_pct')} | {r['source']} | {r['timestamp']} |")
    if unavailable:
        md += ["", "## ⚠️ Unavailable (no data)", "",
               "| Ticker | Exchange | Note |", "|--------|----------|------|"]
        for r in unavailable:
            md.append(f"| {r['ticker']} | {r['exchange']} | {r.get('note') or r.get('error') or '-'} |")
    md += ["", "---", f"*Generated by fetch_fallback.py at {_now_iso()}*"]
    return "\n".join(md) + "\n"


def gap_fill(existing_rows, watchlist):
    """Patch only the unavailable rows of an existing batch from official TW sources.

    Returns (rows, stats). Rows that already carry a quote are never touched, so
    a Google Finance price always wins over the exchange table. Only 上櫃/TPEx
    tickers are eligible: for a TWSE-listed ticker the GF page usually exists,
    and swapping an exchange close for it would lose the intraday fields.
    """
    now_tw = datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=8)))
    date_str = now_tw.strftime("%Y%m%d")
    roc = _roc_date(now_tw)

    by_ticker = {(w.get("ticker") or "").upper(): w for w in watchlist}
    missing = [r for r in existing_rows if not r.get("price")]

    gap_tickers = []
    for r in missing:
        w = by_ticker.get(str(r.get("ticker", "")).upper())
        ex = ((w or {}).get("exchange") or r.get("exchange") or "").upper()
        if ex in ("TPE", "TPEX"):
            gap_tickers.append(r)

    stats = {"missing": len(missing), "eligible": len(gap_tickers), "filled": 0}
    if not gap_tickers:
        return existing_rows, stats

    twse_map, twse_err = fetch_twse(date_str)
    tpex_map, tpex_err = fetch_tpex(roc)

    for r in gap_tickers:
        ticker = str(r.get("ticker", "")).upper()
        row = twse_map.get(ticker) or tpex_map.get(ticker)
        if not row:
            continue
        close = row.get("close")
        prev = row.get("prev_close")
        if not close:
            continue
        chg = None
        if close and prev:
            chg = round((close - prev) / prev * 100, 4)
        src = "twse" if ticker in twse_map else "tpex"
        r.update({
            "price": close,
            "currency": "TWD",
            "change_pct": chg,
            "prev_close": prev,
            "open": row.get("open"),
            "high": row.get("high"),
            "low": row.get("low"),
            "volume": row.get("volume"),
            "source": src,
            "status": "ok",
            "error": None,
            "timestamp": _now_iso(),
        })
        r.pop("note", None)
        stats["filled"] += 1

    print(f"[gap-fill] TWSE err={twse_err} TPEx err={tpex_err}", file=sys.stderr)
    return existing_rows, stats


def main():
    argv = sys.argv[1:]
    gap_mode = False
    if argv and argv[0] == "--gap-fill":
        gap_mode = True
        argv = argv[1:]
        if len(argv) < 3:
            print("Usage: fetch_fallback.py --gap-fill EXISTING.json WATCHLIST.json OUTPUT.json",
                  file=sys.stderr)
            sys.exit(1)
        existing_path, watchlist_path, output_path = Path(argv[0]), Path(argv[1]), Path(argv[2])
        with open(existing_path, encoding="utf-8") as f:
            rows = json.load(f)
        with open(watchlist_path, encoding="utf-8") as f:
            watchlist = json.load(f)
        rows, stats = gap_fill(rows, watchlist)
        print(f"Gap-fill: missing={stats['missing']} eligible={stats['eligible']} "
              f"filled={stats['filled']}", file=sys.stderr)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=2)
        ok = sum(1 for r in rows if r.get("status") == "ok")
        print(f"After gap-fill: {ok}/{len(rows)} ok", file=sys.stderr)
        sys.exit(0)

    if len(argv) < 1:
        print("Usage: fetch_fallback.py WATCHLIST.json [OUTPUT.md]", file=sys.stderr)
        sys.exit(1)

    watchlist_path = argv[0]
    if not os.path.exists(watchlist_path):
        print(f"Error: watchlist not found: {watchlist_path}", file=sys.stderr)
        sys.exit(1)

    with open(watchlist_path, encoding="utf-8") as f:
        watchlist = json.load(f)

    if len(argv) >= 2:
        output_path = Path(argv[1])
    else:
        ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        DEFAULT_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        output_path = DEFAULT_OUTPUT_DIR / f"google-finance-{ts}.md"

    results = fetch_all(watchlist)

    ok = sum(1 for r in results if r["status"] == "ok")
    print(f"Successful: {ok}", file=sys.stderr)
    print(f"Unavailable: {len(results) - ok}", file=sys.stderr)
    print(f"Errors: 0", file=sys.stderr)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(render_markdown(results, watchlist_path))

    json_path = output_path.with_suffix(".json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"✅ Report written to: {output_path}", file=sys.stderr)
    print(f"   JSON: {json_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
