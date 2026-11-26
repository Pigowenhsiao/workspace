#!/usr/bin/env python3
"""Diagnose which Chrome CDP page targets still respond to Runtime.evaluate.

Browser-level CDP (Target.getTargets) answers instantly even when every page
renderer is wedged, so it is the cheapest way to tell "the CDP endpoint is
dead" apart from "the page renderers are stuck". Page-level probing is
concurrent and bounded so one hung target cannot stall the whole sweep.

Usage:
    python3 cdp_triage.py
    python3 cdp_triage.py --port 9222 --timeout 8

Exit codes:
    0  at least one page target responded
    1  endpoint unreachable / no page targets
    2  endpoint alive but every page target timed out (renderer wedge)
"""
import argparse
import asyncio
import json
import sys
import urllib.request

import websockets


def http_json(url, timeout=10):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.load(r)


async def probe_page(ws_url, timeout):
    try:
        async with websockets.connect(
            ws_url,
            max_size=50 * 1024 * 1024,
            ping_interval=None,
            open_timeout=timeout,
        ) as c:
            await c.send(
                json.dumps(
                    {
                        "id": 1,
                        "method": "Runtime.evaluate",
                        "params": {"expression": "1+1", "returnByValue": True},
                    }
                )
            )
            while True:
                msg = json.loads(await asyncio.wait_for(c.recv(), timeout=timeout))
                if msg.get("id") == 1:
                    res = msg.get("result", {})
                    if "exceptionDetails" in res:
                        return "EXC " + str(res["exceptionDetails"].get("text"))
                    return repr(res.get("result", {}).get("value"))
    except asyncio.TimeoutError:
        return "TIMEOUT"
    except Exception as exc:  # noqa: BLE001
        return f"ERR {type(exc).__name__}"


async def main_async(port, timeout):
    base = f"http://localhost:{port}"
    try:
        version = await asyncio.to_thread(http_json, f"{base}/json/version", 10)
    except Exception as exc:  # noqa: BLE001
        print(f"endpoint unreachable: {type(exc).__name__}: {exc}")
        return 1

    browser_ws = version["webSocketDebuggerUrl"]
    async with websockets.connect(
        browser_ws,
        max_size=50 * 1024 * 1024,
        ping_interval=None,
        open_timeout=10,
    ) as c:
        await c.send(json.dumps({"id": 1, "method": "Target.getTargets"}))
        targets = []
        while True:
            msg = json.loads(await asyncio.wait_for(c.recv(), timeout=15))
            if msg.get("id") == 1:
                targets = msg.get("result", {}).get("targetInfos", [])
                break

    pages = [t for t in targets if t.get("type") == "page"]
    if not pages:
        print("no page targets")
        return 1

    print(f"browser-level CDP OK, {len(pages)} page target(s)")
    results = await asyncio.gather(
        *[
            probe_page(f"ws://localhost:{port}/devtools/page/{t['targetId']}", timeout)
            for t in pages
        ]
    )

    alive = 0
    for t, r in zip(pages, results):
        title = (t.get("title") or "")[:45]
        print(f"  {t['targetId'][:8]}  {r:<26}  {title}")
        if r != "TIMEOUT" and not r.startswith("ERR"):
            alive += 1

    if alive:
        print(f"RESULT: {alive}/{len(pages)} page target(s) responsive")
        return 0

    print("RESULT: endpoint alive but every page target timed out (renderer wedge)")
    print("next: restart Chrome on the same profile, then re-run this script")
    return 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=9222)
    ap.add_argument("--timeout", type=float, default=8.0)
    args = ap.parse_args()
    return asyncio.run(main_async(args.port, args.timeout))


if __name__ == "__main__":
    sys.exit(main())
