#!/usr/bin/env python3
"""
reviewer-finance skill — Reviewer for Google Finance batch reports.

Input: google-finance JSON report (from fetch_batch.py)
Output: review-verdict.md + review-verdict.json (PASS/FAIL with findings)

Review criteria (per Kimberly's Reviewer skill spec):
1. Price sanity (US $1-10000 / TW NT$5-6000 / HK HK$1-10000)
2. Status completeness (all tickers must be 'ok')
3. Change detection (vs LOOP-STATE last report — flag >20% moves)
4. URL reachability (basic check that quote URL is well-formed)
5. Currency consistency (TPE/TPEX → TWD, NASDAQ/NYSE → USD, HKG → HKD)
6. Known ticker band — per-ticker expected price range (catches parser regressions
   even when no LOOP-STATE baseline exists; e.g. 2317 should be ~100-350 not 15)
7. K-line trend consistency (Step C, 2026-07-10) — opt-in via --enable-kline:
   price must not deviate excessively from MA20 with RSI disagreement,
   RSI overbought (>75) → SUSPECT, MACD death cross → WARN.
"""
import asyncio
import json
import sys
import os
import re
from pathlib import Path
from datetime import datetime, timezone, timedelta

# Optional K-line check (Step C). Loaded lazily to keep the default review path
# dependency-free when --enable-kline is not requested.
def _kline_check():
    """Lazy import for kline_check module (located in scripts/)."""
    sys.path.insert(0, str(Path(__file__).parent))
    import kline_check  # type: ignore[import-not-found]
    return kline_check


# --- Review rules ----------------------------------------------------------

# Ticker → expected exchange (for cross-check)
TICKER_EXCHANGE = {
    "AAPL": "NASDAQ", "MSFT": "NASDAQ", "GOOGL": "NASDAQ",
    "AMZN": "NASDAQ", "META": "NASDAQ", "NVDA": "NASDAQ",
    "TSLA": "NASDAQ", "NFLX": "NASDAQ", "LITE": "NASDAQ",
    "ORCL": "NYSE", "PLTR": "NASDAQ", "TSM": "NYSE",
    # MRVL added 2026-11-23: Marvell is acquiring Lumentum (LITE) in an all-stock
    # deal (4.5 MRVL shares per LITE share, $115B, expected to close 1H2028).
    # LITE now trades as a derivative of MRVL, so MRVL is the single most
    # informative quote for interpreting LITE's price. Without it the loop could
    # report LITE's daily move without any explanation of the cause.
    "MRVL": "NASDAQ",
}

# Price sanity ranges
PRICE_RANGES = {
    "USD": (1.0, 10000.0),
    "TWD": (5.0, 6000.0),   # bumped from 5000 → 6000 (MediaTek ~4000)
    "HKD": (1.0, 10000.0),
}

# Per-ticker expected price band (loose sanity check for tickers with no LOOP-STATE baseline).
# If parsed price is outside this band, flag as SUSPECT even when general sanity passes.
#
# Provenance (refreshed 2026-11-20): every band below is derived from the REAL
# 1-year range (Yahoo Finance chart API, low/high over the trailing 1y) with a
# ~15% margin on each side. The old hand-maintained bands were "typical price"
# guesses that went stale as soon as a stock made a new 52-week high or low, and
# the review then flagged a perfectly correct quote as SUSPECT.
#
# 2026-11-20 trigger: Delta (2308) closed at exactly NT$900.00 (limit-down,
# -10.00%), which the stale NT$1000 floor flagged as SUSPECT. Verified against
# the TWSE official daily close (close=900.00, low=900.00) — the price was
# right, the band was wrong. Several other bands were within a hair of the same
# failure (2454 floor 3200 vs 1y low 1130; LITE cap 1000 vs 1y high 1143;
# ORCL cap 250 vs 1y high 250.25; 1303 floor 150 vs 1y low 50.1; GOOGL floor
# 100 vs 1y low 272) and were refreshed at the same time.
#
# Rule for future refreshes: take the 1y low/high, apply ~15% margin, and keep
# the current price inside the band. Do NOT set a band from "typical price" —
# that is what caused the false positives.
KNOWN_TICKER_BANDS = {
    # --- Taiwan large caps (1y ranges 2025-11 ~ 2026-11, +~15% margin) ---
    "2330": (1150.0, 3000.0),  # TSMC 1y 1375-2590, now ~2000
    "2317": (150.0, 370.0),    # Hon Hai 1y 187.5-314
    "2303": (35.0, 215.0),     # UMC 1y 44.2-185.5
    "2454": (900.0, 6300.0),   # MediaTek 1y 1130-5480
    "2881": (65.0, 195.0),     # Fubon 1y 83.5-164.5
    "2882": (50.0, 140.0),     # Cathay Fin Holdings 1y 63.6-118
    "2308": (700.0, 2950.0),   # Delta 1y 886-2585 (limit-down at 900 on 2026-11-20)
    "2597": (120.0, 240.0),    # Auras 1y 149-205
    "4104": (50.0, 100.0),     # GeneReach 1y 67.3-82.4
    "2409": (8.0, 52.0),       # AUO 1y 10.8-43.55
    "8131": (30.0, 105.0),     # Sigmatech 1y 37.85-87.1
    "2891": (32.0, 95.0),      # CTBC Fin Holdings 1y 42.75-80.6
    "1303": (40.0, 410.0),     # NPC 1y 50.1-350.5
    "2886": (28.0, 68.0),      # Mega Fin Holdings 1y 37.85-56.5
    "1723": (48.0, 110.0),     # CTCI 1y 63.8-93.9
    "2301": (110.0, 385.0),    # Liteon 1y 139.5-328
    "4533": (15.0, 50.0),      # Chwang Electric 1y 19.25-41.85
    "2002": (12.0, 28.0),      # China Steel 1y 17-21.6
    "2201": (18.0, 46.0),      # Yulon 1y 23.3-39
    # --- US large caps ---
    "AAPL": (195.0, 420.0),   # 1y 243.42-360.83
    "MSFT": (280.0, 645.0),   # 1y 349.2-559.15
    "GOOGL": (220.0, 475.0),  # 1y 272.11-408.61
    "AMZN": (160.0, 335.0),   # 1y 196-287.2
    "META": (420.0, 900.0),   # 1y 520.26-779.82
    "NVDA": (105.0, 280.0),   # 1y 124.50-243.37 (1y low rewritten by the 2026-11-20 -14% crash)
    "TSLA": (240.0, 580.0),   # 1y 297.38-498.83
    "NFLX": (45.0, 130.0),    # 1y 58.18-111.1
    "ORCL": (85.0, 295.0),    # 1y 109.21-250.25
    "AMD":  (150.0, 760.0),   # 1y 188.22-658.52
    # PLTR: Palantir moved from NYSE to Nasdaq (Nov 2024). The old NYSE mapping
    # made Google Finance return "unavailable" for PLTR:NYSE, so the ticker
    # silently dropped out of the watchlist on 2026-10-24 and the loop's
    # "七大關注股" lost a member. Restored 2026-11-13 with the Nasdaq mapping.
    "PLTR": (85.0, 250.0),    # 1y 106.37-212.94
    "TSM": (210.0, 565.0),    # 1y 266.82-487.47
    "LITE": (185.0, 1320.0),  # 1y 229.59-1143.0
    "MRVL": (60.0, 380.0),    # 1y 70.69-329.88
}

# Currency hint by exchange
EXCHANGE_CURRENCY = {
    "NASDAQ": "USD",
    "NYSE": "USD",
    "HKG": "HKD",
    "TPE": "TWD",
    "TPEX": "TWD",
}


ERROR_THRESHOLD = 2  # criteria 8: ERROR count > 2 → FAIL
REQUIRED_BASELINE_TICKERS = ["LITE", "MRVL", "2330", "NVDA", "TSM", "AMD", "ORCL", "2454", "PLTR"]
# Expected ticker count for the coverage criterion (C1).
# The watchlist grew 31 -> 32 on 2026-11-13 (PLTR restored). Hardcoding a stale
# count silently broke C1. run_loop.sh now exports EXPECTED_TOTAL_TICKERS from the
# watchlist file itself, so the gate tracks the real watchlist size.
EXPECTED_TOTAL_TICKERS = int(os.environ.get("EXPECTED_TOTAL_TICKERS", "32"))


def _has_baseline(loop_state_path: str) -> dict[str, bool]:
    """Check which priority tickers have baseline prices in LOOP-STATE.md.
    
    Returns dict mapping ticker -> bool (has baseline in 「上次報告摘要」section).
    """
    if not loop_state_path or not Path(loop_state_path).exists():
        return {t: False for t in REQUIRED_BASELINE_TICKERS}
    
    try:
        content = Path(loop_state_path).read_text(encoding="utf-8")
    except Exception:
        return {t: False for t in REQUIRED_BASELINE_TICKERS}
    
    # Extract 「上次報告摘要」 section
    # Bug fix 2026-07-21: original used `content.find('## ', ...)` which matched the
    # substring `## ` inside `### ` sub-headings, truncating the section to ~33 bytes.
    # Use line-start anchor so we only cut at real `## ...` headers.
    start_marker = "## 上次報告摘要"
    start_idx = content.find(start_marker)
    if start_idx < 0:
        return {t: False for t in REQUIRED_BASELINE_TICKERS}
    after_start = start_idx + len(start_marker)
    end_match = re.search(r'^## ', content[after_start:], re.MULTILINE)
    end_idx = (after_start + end_match.start()) if end_match else len(content)
    section = content[start_idx:end_idx]
    
    result = {}
    for ticker in REQUIRED_BASELINE_TICKERS:
        # Match `- TICKER ...` line (allow optional leading whitespace; bold allowed)
        result[ticker] = bool(re.search(rf'^[ \t]*- \*?\*?{re.escape(ticker)}', section, re.MULTILINE)) or \
                        bool(re.search(rf'^[ \t]*- {re.escape(ticker)}\b', section, re.MULTILINE))
    return result


def _read_metric_from_state(loop_state_path: str, key: str) -> str | None:
    """Extract a single metric line from LOOP-STATE.md「本次 loop 紀錄」section.
    
    Looks for pattern: - KEY: value
    """
    if not loop_state_path or not Path(loop_state_path).exists():
        return None
    try:
        content = Path(loop_state_path).read_text(encoding="utf-8")
    except Exception:
        return None
    
    # Find within last 20 lines (where metrics live)
    lines = content.split("\n")
    recent = "\n".join(lines[-30:])
    m = re.search(rf'^- {re.escape(key)}:\s*(.+)$', recent, re.MULTILINE)
    return m.group(1).strip() if m else None


VAULT_ALERT_DIRS = [
    "/home/pigo/Documents/Pigo_Obsidian/00-Inbox",
    "/home/pigo/Documents/Pigo_Obsidian/08-Learning/Projects/quant-finance",
]


def write_alert_note(review: dict, fetch_entries: list, alert_dir: str = None) -> str:
    """Write the vault alert note for SUSPECT/ERROR findings.

    Bug fix 2026-11-20: the alert note used to be written by run_loop.sh at
    Step 3.5 — i.e. AFTER the reviewer had already evaluated Criterion 5
    ("異常告警: actionable findings have an alert note"). C5 therefore read
    "alert note exists=False" on the very first run of a day, failed, and
    blocked the write — a structural ordering bug, not a real data problem.
    The reviewer now owns the alert note: it writes the note while it is
    assembling the verdict, so C5 evaluates a note that is already on disk.

    Returns the path of the written note, or "" when nothing needed writing.
    """
    actionable = [f for f in review.get("findings", []) if f.get("severity") in ("SUSPECT", "ERROR")]
    if not actionable:
        return ""

    today = datetime.now().strftime("%Y-%m-%d")
    out_dir = Path(alert_dir) if alert_dir else Path(VAULT_ALERT_DIRS[0])
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{today}_alert-research-heartbeat.md"

    try:
        tw = timezone(timedelta(hours=8))
    except Exception:
        tw = timezone.utc
    ts = datetime.now(tw).strftime("%Y-%m-%d %H:%M")

    price_map = {e.get("ticker"): e for e in fetch_entries if isinstance(e, dict)}

    lines = [
        "---",
        f"title: 研究心跳異常告警 {today}",
        "source: research-heartbeat-loop",
        "processed: true",
        "tags: [研究心跳, 異常告警, finance]",
        f"created: {today}",
        "---",
        "",
        f"# 研究心跳異常告警 {today}",
        "",
        f"- **產生時間**：{ts}（Asia/Taipei）",
        f"- **verdict**：{review.get('overall')}（score {review.get('score')}）",
        f"- **異常筆數**：{len(actionable)}",
        "",
        "## 異常清單",
        "",
        "| 級別 | Ticker | 規則 | 說明 |",
        "|---|---|---|---|",
    ]
    for f in actionable:
        msg = (f.get("message") or "").replace("|", "\\|")
        lines.append(f"| {f.get('severity')} | {f.get('ticker', '-')} | {f.get('rule', '-')} | {msg} |")

    lines += ["", "## 本次報價", "", "| Ticker | 交易所 | 價格 | 幣別 | 漲跌幅 |", "|---|---|---|---|---|"]
    # One row per ticker, not per finding: a ticker with two findings (e.g. band +
    # change_detection) used to be listed twice with identical values.
    seen_tickers = set()
    for f in actionable:
        tk = f.get("ticker")
        if tk in seen_tickers:
            continue
        seen_tickers.add(tk)
        e = price_map.get(tk)
        if not e:
            continue
        p = e.get("price")
        p_str = f"{p:,.2f}" if isinstance(p, (int, float)) else "N/A"
        chg = e.get("change_pct")
        c_str = f"{chg:+.2f}%" if isinstance(chg, (int, float)) else "-"
        lines.append(f"| {tk} | {e.get('exchange', '-')} | {p_str} | {e.get('currency', '-')} | {c_str} |")

    lines += [
        "",
        "## 建議處理",
        "",
        "- SUSPECT：先對照其他報價來源（Yahoo Finance / 交易所官網）確認真值，再決定是否修正 band 或 parser。",
        "- ERROR：屬於抓取／傳輸失敗，需確認 Google Finance 頁面是否仍可達。",
        "- 已產生 `loop-report` 與 reviewer JSON，詳見 `~/Downloads/Sotck/`。",
        "",
        "---",
        "",
        "*Generated by reviewer-finance (alert note)*",
    ]

    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(out)


def evaluate_completion_criteria(
    summary: dict,
    findings: list,
    loop_state_path: str = None,
    report_path: str = None,
) -> dict:
    """
    Evaluate the 8 Loop Completion Criteria from LOOP-STATE.md v1.1.
    
    Returns dict with:
        - criteria: list of {id, name, status: PASS/FAIL/WARN, detail: str}
        - passed_count: int
        - failed_count: int
        - loop_write_allowed: bool (only True if all 8 criteria PASS)
    """
    criteria_results = []
    
    # Criterion 1: 覆蓋率 32/32
    total = summary.get("total", 0)
    ok_count = summary.get("ok", 0)
    suspect = summary.get("suspect", 0)
    error_count = summary.get("error", 0)
    coverage_pct = (total / EXPECTED_TOTAL_TICKERS * 100) if EXPECTED_TOTAL_TICKERS else 0
    # Bug fix 2026-11-19: the gate used to compare only `total == EXPECTED`,
    # i.e. it counted ROWS and not OK rows. On 2026-11-19 Google Finance hard-
    # blocked this host with HTTP 403 and every ticker came back
    # status=unavailable; the batch still had 32 rows, so C1 passed and the
    # whole loop reported PASS (score=100) with 0/32 real quotes. The gate must
    # require the rows to actually carry usable data: either a priced OK row, or
    # an explicit SUSPECT/ERROR finding that explains the gap.
    priced_rows = summary.get("priced", ok_count)
    c1_pass = (total == EXPECTED_TOTAL_TICKERS
               and (ok_count + suspect + error_count) >= EXPECTED_TOTAL_TICKERS
               and priced_rows > 0)
    criteria_results.append({
        "id": 1, "name": f"覆蓋率 {EXPECTED_TOTAL_TICKERS}/{EXPECTED_TOTAL_TICKERS}",
        "status": "PASS" if c1_pass else "FAIL",
        "detail": f"total={total}/{EXPECTED_TOTAL_TICKERS} (ok={ok_count}, suspect={suspect}, error={error_count}, priced={priced_rows})"
    })
    
    # Criterion 2: 帶寬合規（0 SUSPECT from KNOWN_TICKER_BANDS）
    band_suspect = [f for f in findings if f.get("rule") == "known_ticker_band"]
    c2_pass = len(band_suspect) == 0
    criteria_results.append({
        "id": 2, "name": "帶寬合規 (0 SUSPECT)",
        "status": "PASS" if c2_pass else "FAIL",
        "detail": f"{len(band_suspect)} ticker(s) out of band: {[f.get('ticker') for f in band_suspect]}"
    })
    
    # Criterion 3: Baseline 可比（七大關注股都有 baseline）
    baseline_map = _has_baseline(loop_state_path)
    missing_baseline = [t for t, has in baseline_map.items() if not has]
    c3_pass = len(missing_baseline) == 0
    criteria_results.append({
        "id": 3, "name": "Baseline 可比",
        "status": "PASS" if c3_pass else "FAIL",
        "detail": f"{len(missing_baseline)} missing: {missing_baseline}" if missing_baseline else f"all {len(REQUIRED_BASELINE_TICKERS)} tickers have baseline"
    })
    
    # Criterion 4: 產出檔案（loop-report.md + .json 都寫入）
    # This criterion is evaluated BY write_report.py itself, not the reviewer.
    # Reviewer just notes it.
    report_exists = Path(report_path).exists() if report_path else False
    json_path = str(Path(report_path).with_suffix(".json")) if report_path else None
    json_exists = Path(json_path).exists() if json_path else False
    c4_pass = report_exists and json_exists
    criteria_results.append({
        "id": 4, "name": "產出檔案",
        "status": "PASS" if c4_pass else "WARN",
        "detail": f"report_exists={report_exists} json_exists={json_exists} (this criterion is enforced by write_report.py, not here)"
    })
    
    # Criterion 5: 異常告警（SUSPECT/ERROR 都有 alert note in vault）
    # Best-effort check: search vault 00-Inbox for today's alert note if any SUSPECT/ERROR
    #
    # Bug fix 2026-11-20: the note is written by the reviewer itself (see
    # write_alert_note) BEFORE these criteria are evaluated. It used to be
    # written by run_loop.sh at Step 3.5, after the review had already judged
    # this criterion, so C5 read "alert note exists=False" on the first run of
    # every day and failed the gate for a note that did in fact get written
    # seconds later.
    alert_note_exists = False
    if findings:
        today = datetime.now().strftime("%Y-%m-%d")
        for vault_path in VAULT_ALERT_DIRS:
            if Path(vault_path).exists():
                for f in Path(vault_path).glob(f"{today}_alert-*.md"):
                    if f.exists():
                        alert_note_exists = True
                        break
            if alert_note_exists:
                break
    
    if not findings:
        c5_pass = True
        c5_detail = "no findings, no alert needed"
    else:
        # Only SUSPECT/ERROR require an alert note. WARN findings (e.g. a ticker
        # Google Finance has no quote page for) are informational and must not
        # fail this criterion.
        actionable = [f for f in findings if f.get("severity") in ("SUSPECT", "ERROR")]
        if not actionable:
            c5_pass = True
            c5_detail = f"{len(findings)} WARN-only finding(s), no alert needed"
        else:
            c5_pass = alert_note_exists
            c5_detail = f"actionable findings={len(actionable)}, alert note exists={alert_note_exists}"
    criteria_results.append({
        "id": 5, "name": "異常告警",
        "status": "PASS" if c5_pass else "FAIL",
        "detail": c5_detail
    })
    
    # Criterion 6: 狀態更新（LOOP-STATE.md append 3-5 條「當前市場線索」）
    # Best-effort: check if 「當前市場線索」 section was updated today
    state_updated_today = False
    if loop_state_path and Path(loop_state_path).exists():
        try:
            content = Path(loop_state_path).read_text(encoding="utf-8")
            today_compact = datetime.now().strftime("%Y-%m-%d")
            # Find 「當前市場線索」 section
            m = re.search(r'## 當前市場線索.*?(?=^## |\Z)', content, re.MULTILINE | re.DOTALL)
            if m and today_compact in m.group(0):
                state_updated_today = True
        except Exception:
            pass
    c6_pass = state_updated_today
    # C6 is a WARN, not FAIL: the reviewer runs BEFORE Step 4 (state update), so on
    # the first run of any day the state can never contain today's date yet. Making
    # it a hard FAIL created a circular dependency — the pipeline could never pass
    # its own gate and therefore never produced a report. Kept as WARN so it still
    # surfaces, consistent with C4/C7.
    criteria_results.append({
        "id": 6, "name": "狀態更新 (LOOP-STATE)",
        "status": "PASS" if c6_pass else "WARN",
        "detail": f"「當前市場線索」段含今天日期={state_updated_today}"
    })
    
    # Criterion 7: Baseline 完備（首次 fetch 的 ticker 進「上次報告摘要」建 baseline）
    # Best-effort: count tickers marked "NEW" in this batch
    # For now, this is a soft check (we trust writer to add new ones)
    new_tickers = 0
    try:
        # Try to read the fetch batch JSON (sibling file)
        if report_path:
            base = Path(report_path).stem.replace("-review", "")
            possible_json = Path(report_path).parent / f"{base}.json"
            if possible_json.exists():
                data = json.loads(possible_json.read_text(encoding="utf-8"))
                # We don't have a "vs last" indicator in JSON; skip for now
                new_tickers = 0
    except Exception:
        pass
    # Soft check — pass if no NEW tickers OR LOOP-STATE updated today
    c7_pass = (new_tickers == 0) or state_updated_today
    criteria_results.append({
        "id": 7, "name": "Baseline 完備",
        "status": "PASS" if c7_pass else "WARN",
        "detail": f"new_tickers count={new_tickers} (heuristic; LOOP-STATE updated today={state_updated_today})"
    })
    
    # Criterion 8: 錯誤率上限（ERROR ≤ 2）
    c8_pass = error_count <= ERROR_THRESHOLD
    criteria_results.append({
        "id": 8, "name": "錯誤率上限 (ERROR ≤ 2)",
        "status": "PASS" if c8_pass else "FAIL",
        "detail": f"error_count={error_count} threshold={ERROR_THRESHOLD}"
    })
    
    passed_count = sum(1 for c in criteria_results if c["status"] == "PASS")
    failed_count = sum(1 for c in criteria_results if c["status"] == "FAIL")
    
    # 只允許 loop-report 寫入當所有 8 條 criteria 都 PASS（不含 WARN）
    loop_write_allowed = failed_count == 0
    
    return {
        "criteria": criteria_results,
        "passed_count": passed_count,
        "failed_count": failed_count,
        "loop_write_allowed": loop_write_allowed,
    }


def review(report_path: str, loop_state_path: str = None, enable_kline: bool = False) -> dict:
    """
    Review a google-finance batch report.
    
    Returns verdict dict with keys:
        - overall: PASS / FAIL
        - score: 0-100
        - findings: list of {severity, ticker, message}
        - summary: counts of ok/suspect/error
        - criteria: list of {id, name, status, detail} (Loop Completion Criteria 1-8)
        - criteria_passed: int (幾條 criteria 通過)
        - criteria_failed: int (幾條 criteria 失敗)
        - loop_write_allowed: bool (criteria 全通過才能 write loop-report)
    """
    findings = []
    
    # Load report
    try:
        with open(report_path) as f:
            data = json.load(f)
    except Exception as e:
        return {
            "overall": "FAIL",
            "score": 0,
            "findings": [{"severity": "ERROR", "ticker": None, "message": f"無法讀取報告: {e}"}],
            "summary": {"ok": 0, "suspect": 0, "error": 0, "total": 0}
        }
    
    if not isinstance(data, list):
        return {
            "overall": "FAIL",
            "score": 0,
            "findings": [{"severity": "ERROR", "ticker": None, "message": f"報告格式錯誤，預期 list 但收到 {type(data).__name__}"}],
            "summary": {"ok": 0, "suspect": 0, "error": 0, "total": 0}
        }
    
    total = len(data)
    ok_count = 0
    suspect_count = 0
    error_count = 0
    
    # Load LOOP-STATE for change detection
    last_prices = {}
    if loop_state_path and Path(loop_state_path).exists():
        last_prices = parse_loop_state_prices(loop_state_path)
    
    # Review each entry
    for entry in data:
        ticker = entry.get("ticker", "?")
        exchange = entry.get("exchange", "?")
        status = entry.get("status", "unknown")
        price = entry.get("price")
        currency = entry.get("currency")
        url = entry.get("url", "")
        
        # Check 1: status must be 'ok'.
        # 'unavailable' means Google Finance has no quote page for this ticker
        # (Page Not Found). That is a coverage gap, not a parser/transport failure,
        # so it must not be scored as ERROR (which drives score and C8).
        if status == "unavailable":
            findings.append({
                "severity": "WARN",
                "ticker": ticker,
                "rule": "quote_page_not_found",
                "message": "Google Finance 沒有這檔股票的報價頁（Page Not Found），無法取得報價"
            })
            continue
        if status != "ok":
            findings.append({
                "severity": "ERROR",
                "ticker": ticker,
                "rule": "status_completeness",
                "message": f"Status = '{status}' (預期 'ok'), error: {(entry.get('error') or 'N/A')[:100]}"
            })
            error_count += 1
            continue
        
        # Check 2: price must be a number
        if not isinstance(price, (int, float)) or price <= 0:
            findings.append({
                "severity": "ERROR",
                "ticker": ticker,
                "rule": "status_completeness",
                "message": f"Price invalid: {price}"
            })
            error_count += 1
            continue
        
        # Check 3: price sanity
        expected_currency = EXCHANGE_CURRENCY.get(exchange, "USD")
        if currency and currency != expected_currency:
            findings.append({
                "severity": "SUSPECT",
                "ticker": ticker,
                "rule": "currency_consistency",
                "message": f"Currency mismatch: exchange={exchange} 預期 {expected_currency}, 收到 {currency}"
            })
            suspect_count += 1
        
        rng = PRICE_RANGES.get(expected_currency, (0.01, 100000))
        if not (rng[0] <= price <= rng[1]):
            findings.append({
                "severity": "SUSPECT",
                "ticker": ticker,
                "rule": "price_sanity",
                "message": f"Price {price} {expected_currency} 超出預期範圍 [{rng[0]}, {rng[1]}]"
            })
            suspect_count += 1
        else:
            ok_count += 1
        
        # Check 3b: per-ticker known band (catches parser regressions even when no LOOP-STATE baseline)
        known_band = KNOWN_TICKER_BANDS.get(ticker)
        if known_band and not (known_band[0] <= price <= known_band[1]):
            findings.append({
                "severity": "SUSPECT",
                "ticker": ticker,
                "rule": "known_ticker_band",
                "message": f"Price {price} {expected_currency} outside known band [{known_band[0]}, {known_band[1]}] for {ticker} — 可能 parser 抓錯（新聞 headline、隔壁 ticker）"
            })
            suspect_count += 1
        
        # Check 4: URL well-formed (only for google-finance TW tickers; stock-sdk URLs differ)
        if exchange in ("TPE", "TPEX") and url and not re.match(r'https://www\.google\.com/finance/quote/[^:]+:[A-Z]+$', url):
            findings.append({
                "severity": "SUSPECT",
                "ticker": ticker,
                "rule": "url_format",
                "message": f"URL 格式異常: {url}"
            })
            suspect_count += 1
        
        # Check 5: change detection vs LOOP-STATE last report
        if ticker in last_prices and last_prices[ticker] is not None:
            last_p = last_prices[ticker]
            change_pct = abs((price - last_p) / last_p * 100)
            if change_pct > 20:
                findings.append({
                    "severity": "SUSPECT",
                    "ticker": ticker,
                    "rule": "change_detection",
                    "message": f"vs 上次 {last_p} → {price} {expected_currency}, 變化 {change_pct:.1f}% > 20%"
                })
                suspect_count += 1
    
    # Check 6: K-line trend consistency (Step C, 2026-07-10, opt-in via --enable-kline)
    if enable_kline:
        try:
            kline_module = _kline_check()
            async def _run_kline_for_quotes():
                # Build minimal quote dicts for kline_check
                quotes_for_kline = [
                    {"ticker": d.get("ticker"), "exchange": d.get("exchange"),
                     "price": d.get("price")}
                    for d in data
                    if d.get("price") is not None
                ]
                return await kline_module.check_batch_kline(quotes_for_kline)
            
            kline_results = asyncio.run(_run_kline_for_quotes())
            for tk, kfindings in kline_results.items():
                for f in kfindings:
                    findings.append(f)
                    sev = f.get("severity", "WARN")
                    if sev == "SUSPECT":
                        suspect_count += 1
                    elif sev == "ERROR":
                        error_count += 1
                    # OK / WARN: not counted in suspect for score purposes
        except Exception as e:
            findings.append({
                "severity": "WARN",
                "ticker": None,
                "rule": "kline_check_unavailable",
                "message": f"K-line check skipped: {e}",
            })
    
    # Score: ok=full credit, suspect=-5, error=-10 (per ticker)
    score = 100 - (suspect_count * 5) - (error_count * 10)
    score = max(0, min(100, score))

    # Count rows that actually carry a usable price. Rows with status
    # 'unavailable' are skipped above via `continue`, so they never reach
    # ok/suspect/error counters — they would otherwise vanish from the summary
    # and let a fully-empty batch look clean. (Bug fix 2026-11-19.)
    priced_count = sum(
        1 for e in data
        if isinstance(e, dict)
        and e.get("status") == "ok"
        and isinstance(e.get("price"), (int, float))
        and e.get("price") > 0
    )

    # Coverage penalty: a batch that fetched nothing scored a perfect 100
    # because the unavailable rows were skipped before the counters ran.
    # Charge the full weight of every missing priced row (2 points each) so
    # the score reflects how much real data the run actually produced.
    if total > 0:
        missing = max(0, total - priced_count)
        score -= missing * 2
        score = max(0, min(100, score))
    
    # Evaluate the 8 Loop Completion Criteria (Step 4: programatic gate)
    summary_dict = {
        "ok": ok_count,
        "suspect": suspect_count,
        "error": error_count,
        "total": total,
        "priced": priced_count,
    }

    # Bug fix 2026-11-20: write the vault alert note BEFORE the criteria are
    # evaluated. Criterion 5 checks that a note exists for every SUSPECT/ERROR
    # finding; the note used to be written by run_loop.sh at Step 3.5, i.e.
    # after this function had already judged C5, so C5 could never pass on the
    # first run of a day. The reviewer now owns the note, so C5 evaluates a note
    # that is already on disk.
    #
    # The note embeds the verdict, and the verdict depends on C5, which depends
    # on the note existing — so the note is written twice: once here with a
    # provisional verdict (so C5 can see it), then rewritten below with the
    # final verdict. Both writes target the same deterministic path, so the
    # rewrite is an overwrite, not a duplicate.
    def _write_note(overall: str) -> str:
        try:
            return write_alert_note(
                {"overall": overall, "score": score, "findings": findings},
                data,
            )
        except Exception as e:
            print(f"⚠️  alert note write failed: {e}", file=sys.stderr)
            return ""

    alert_path = _write_note("PASS" if error_count == 0 else "FAIL")

    criteria_result = evaluate_completion_criteria(
        summary=summary_dict,
        findings=findings,
        loop_state_path=loop_state_path,
        report_path=report_path,
    )
    
    # Overall verdict: PASS iff score >= 95 AND error == 0 AND all criteria PASS
    overall = "PASS" if score >= 95 and error_count == 0 and criteria_result["loop_write_allowed"] else "FAIL"

    # Rewrite the alert note with the final verdict (see the note above).
    if alert_path:
        alert_path = _write_note(overall)

    return {
        "overall": overall,
        "score": score,
        "findings": findings,
        "summary": summary_dict,
        "criteria": criteria_result["criteria"],
        "criteria_passed": criteria_result["passed_count"],
        "criteria_failed": criteria_result["failed_count"],
        "loop_write_allowed": criteria_result["loop_write_allowed"],
        "alert_note": alert_path,
    }


def parse_loop_state_prices(loop_state_path: str) -> dict[str, float]:
    """Parse LOOP-STATE.md for last reported prices.

    Scoped to the NEWEST run block inside the 「上次報告摘要」 section.

    Why the scoping matters (bug fixed 2026-11-12): the old implementation
    scanned every line of the whole file and let the LAST match win. LOOP-STATE.md
    keeps a historical 「上次報告摘要」 that still contains the original
    2026-07-07 baseline block at the bottom (LITE $722.05, NVDA $195.55,
    1303 NT$244 ...). Because run_loop.sh Step 4 prepends each new run's
    baseline block at the TOP of the section, the legacy block was always
    parsed last and therefore always won — so every "vs 上次" comparison was
    made against a four-month-old price instead of the previous run.

    Symptoms this produced:
      - report claimed LITE -10.2% / NVDA -11.2% while Google Finance reported
        +10.67% / +2.92% for the same session
      - a bogus SUSPECT for 1303 (+28.3% "vs 上次 244.0") when the real move
        was -6.39%

    Accepts formats (from actual LOOP-STATE.md, newest block):
    - `- LITE：**$648.06 USD**（+10.67%）`
    - `- 2330：**NT$2,340.00 TWD**（-2.30%）`

    Returns:
        dict mapping ticker (str) to last price (float)
    """
    prices: dict[str, float] = {}
    try:
        content = Path(loop_state_path).read_text(encoding="utf-8")

        # 1. Isolate the 「上次報告摘要」 section.
        sec = re.search(r'^##\s+上次報告摘要.*$', content, re.MULTILINE)
        if not sec:
            return prices
        rest = content[sec.end():]
        nxt = re.search(r'^##\s', rest, re.MULTILINE)
        section = rest[:nxt.start()] if nxt else rest

        # 2. Isolate the newest run block inside it. Each block starts with a
        #    bold timestamp line like `**2026-11-12 07:07 UTC**`.
        blocks = list(re.finditer(r'^\*\*\d{4}-\d{2}-\d{2}[^*\n]*\*\*\s*$',
                                  section, re.MULTILINE))

        def _scan(text: str) -> dict:
            found: dict = {}
            for line in text.split("\n"):
                if not line.strip():
                    continue
                m = re.search(r'- ([A-Z]{1,5}|\d{4})[^0-9]*\$?\*?\*?([0-9,]+\.?\d*)', line)
                if m:
                    ticker = m.group(1)
                    if len(ticker) == 4 and ticker.isdigit():
                        if 2000 <= int(ticker) <= 2030:
                            continue
                    try:
                        price = float(m.group(2).replace(",", ""))
                        if 10 <= price <= 10000:
                            found[ticker] = price
                    except ValueError:
                        pass
            return found

        # Bug fix 2026-11-19: a failed run (0/32 fetched) writes a timestamped
        # block with NO baseline lines. The newest block was then the empty
        # one, so every ticker lost its change-vs-baseline comparison. Walk the
        # blocks newest→oldest and use the first one that carries prices.
        if blocks:
            for i, bm in enumerate(blocks):
                start = bm.end()
                end = blocks[i + 1].start() if i + 1 < len(blocks) else len(section)
                found = _scan(section[start:end])
                if found:
                    prices = found
                    break
        else:
            prices = _scan(section)
    except Exception as e:
        import sys
        print(f"warn: parse_loop_state_prices failed: {e}", file=sys.stderr)
    return prices


def render_markdown(verdict: dict, report_path: str) -> str:
    """Render verdict as Markdown."""
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    
    md = []
    md.append(f"# Reviewer Verdict")
    md.append(f"")
    md.append(f"**Reviewed**: {ts}  ")
    md.append(f"**Report**: `{report_path}`  ")
    md.append(f"**Overall**: **{verdict['overall']}** (Score: {verdict['score']}/100)  ")
    md.append(f"")
    md.append(f"## Summary")
    md.append(f"")
    md.append(f"| Status | Count |")
    md.append(f"|--------|-------|")
    md.append(f"| ✅ OK | {verdict['summary']['ok']} |")
    md.append(f"| ⚠️ SUSPECT | {verdict['summary']['suspect']} |")
    md.append(f"| ❌ Error | {verdict['summary']['error']} |")
    md.append(f"| **Total** | {verdict['summary']['total']} |")
    md.append(f"")
    
    # Loop Completion Criteria section (Step 4)
    if 'criteria' in verdict and verdict.get('criteria'):
        md.append(f"## Loop Completion Criteria")
        md.append(f"")
        md.append(f"| # | Status | Criterion | Detail |")
        md.append(f"|---|--------|-----------|--------|")
        for c in verdict['criteria']:
            status_emoji = {'PASS': '✅', 'FAIL': '❌', 'WARN': '🟡'}.get(c['status'], '?')
            detail = c['detail'].replace("|", "\\|")[:200]
            md.append(f"| {c['id']} | {status_emoji} {c['status']} | {c['name']} | {detail} |")
        md.append(f"")
        write_gate = "✅ ALLOWED" if verdict.get('loop_write_allowed') else "❌ BLOCKED"
        md.append(f"**Loop-write gate**: {write_gate} ({verdict.get('criteria_passed', 0)}/8 PASS, {verdict.get('criteria_failed', 0)} FAIL)")
        md.append(f"")
    
    if verdict['findings']:
        md.append(f"## Findings")
        md.append(f"")
        md.append(f"| Severity | Ticker | Message |")
        md.append(f"|----------|--------|---------|")
        for f in verdict['findings']:
            severity_emoji = {"ERROR": "❌", "SUSPECT": "⚠️", "WARN": "🟡"}.get(f['severity'], "?")
            msg = f['message'].replace("|", "\\|")[:200]
            md.append(f"| {severity_emoji} {f['severity']} | {f['ticker']} | {msg} |")
    else:
        md.append(f"## Findings")
        md.append(f"")
        md.append(f"✅ **No issues found.**")
    
    md.append(f"")
    md.append(f"---")
    md.append(f"*Generated by reviewer-finance skill*")
    
    return "\n".join(md)


def main():
    ap_ = __import__('argparse').ArgumentParser(
        description="Review a google-finance batch report (with optional K-line check)."
    )
    ap_.add_argument("report_path")
    ap_.add_argument("loop_state_path", nargs="?", default=None)
    ap_.add_argument("--enable-kline", action="store_true",
                     help="Enable Step C K-line trend consistency check (slower, needs Node + stock-sdk).")
    args = ap_.parse_args()
    
    report_path = args.report_path
    loop_state_path = args.loop_state_path
    
    verdict = review(report_path, loop_state_path, enable_kline=args.enable_kline)
    
    # Render markdown
    md = render_markdown(verdict, report_path)
    
    # Output paths (same dir as report)
    report_dir = Path(report_path).parent
    base = Path(report_path).stem
    
    md_out = report_dir / f"{base}-review.md"
    json_out = report_dir / f"{base}-review.json"
    
    md_out.write_text(md, encoding="utf-8")
    json_out.write_text(json.dumps(verdict, ensure_ascii=False, indent=2), encoding="utf-8")
    
    print(f"✅ Review verdict: {verdict['overall']} (score={verdict['score']})", file=sys.stderr)
    print(f"   MD:  {md_out}", file=sys.stderr)
    print(f"   JSON: {json_out}", file=sys.stderr)
    print(f"   OK={verdict['summary']['ok']} SUSPECT={verdict['summary']['suspect']} ERROR={verdict['summary']['error']}", file=sys.stderr)
    
    # Criteria summary (Step 4 gate)
    if 'criteria_passed' in verdict:
        print(f"   Criteria: {verdict['criteria_passed']}/8 PASS, {verdict['criteria_failed']} FAIL, loop_write_allowed={verdict['loop_write_allowed']}", file=sys.stderr)
        for c in verdict.get('criteria', []):
            status_emoji = {'PASS': '✅', 'FAIL': '❌', 'WARN': '🟡'}.get(c['status'], '?')
            print(f"     {status_emoji} C{c['id']}: {c['name']} — {c['detail'][:120]}", file=sys.stderr)
    
    # Exit code:
    #  0 = PASS (overall + criteria OK)
    #  2 = FAIL but criteria OK (慎查，可以 write loop-report)
    #  3 = FAIL + criteria FAIL (不能 write，須修)
    if verdict['overall'] == "PASS" and verdict.get('loop_write_allowed', True):
        sys.exit(0)
    elif verdict.get('loop_write_allowed', True):
        sys.exit(2)  # overall FAIL but criteria pass — partial
    else:
        sys.exit(3)  # criteria FAIL — refuse write


if __name__ == "__main__":
    main()
