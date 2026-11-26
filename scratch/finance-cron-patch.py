#!/usr/bin/env python3
"""Patch run-finance-cron.sh: export EXPECTED_TOTAL_TICKERS from the actual watchlist.

Root cause: reviewer-finance's C1 coverage gate compares against
EXPECTED_TOTAL_TICKERS (default 32, sized for the research-heartbeat watchlist
that still carries PLTR). The post-market finance-cron reads a different
watchlist (finance-watchlist.json, 31 tickers), so C1 always FAILed with
total=31/32 even when every ticker fetched fine. run_loop.sh already exports
the real size; mirror that here.
"""
import shutil
import sys

TARGET = "/home/pigo/Documents/Agent/scripts-finance/run-finance-cron.sh"
BACKUP = TARGET + ".bak-20261120"

ANCHOR = 'export WATCHLIST OUTPUT="$OUT_DIR/finance-$TS.json" VAULT_NOTE TS\n'

BLOCK = ANCHOR + """
# The reviewer's C1 coverage gate compares the fetched ticker count against
# EXPECTED_TOTAL_TICKERS, which defaults to a hardcoded 32 (the size of the
# research-heartbeat watchlist, which still carries PLTR). This cron reads a
# different watchlist (finance-watchlist.json, 31 tickers), so C1 always
# FAILed with total=31/32 even though every ticker fetched fine.
# run_loop.sh already exports the real watchlist size; do the same here so the
# gate tracks the watchlist this pipeline actually uses.
EXPECTED_TOTAL_TICKERS=$("$PYTHON" -c "import json; print(len(json.load(open('$WATCHLIST'))))")
export EXPECTED_TOTAL_TICKERS
echo "watchlist size (EXPECTED_TOTAL_TICKERS): $EXPECTED_TOTAL_TICKERS"
"""

with open(TARGET, encoding="utf-8") as f:
    src = f.read()

if "EXPECTED_TOTAL_TICKERS" in src:
    print("ALREADY PATCHED — no change made")
    sys.exit(0)

if src.count(ANCHOR) < 1:
    print("ERROR: anchor not found")
    sys.exit(1)

shutil.copy2(TARGET, BACKUP)
# Patch only the first occurrence (the pre-fetch export); the post-reviewer
# re-export is a defensive duplicate and needs no change.
patched = src.replace(ANCHOR, BLOCK, 1)

with open(TARGET, "w", encoding="utf-8") as f:
    f.write(patched)

print(f"PATCHED {TARGET}")
print(f"backup: {BACKUP}")
