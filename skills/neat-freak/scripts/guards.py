#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shared strict-guard helpers for vault link repairs (imported by the repair scripts)."""
import os, re, unicodedata, posixpath
from collections import defaultdict

VAULT = "/home/pigo/Documents/Pigo_Obsidian"
EXCLUDE_DIRS = {".git", ".obsidian", ".trash", "node_modules", ".vault-index", "__pycache__",
                ".pi-subagents", ".codex", ".claude", ".baoyu-skills", ".playwright-mcp",
                ".pi", ".gstack", ".github"}
RETIRED = ("04-Archive", "X-Notes")
rel = lambda p: p[len(VAULT)+1:] if p.startswith(VAULT) else p

def build_indexes():
    base_index = defaultdict(list)
    full_index = set()
    md_list = []
    for root, dirs, files in os.walk(VAULT):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for f in files:
            if f.endswith(".md"):
                r = rel(os.path.join(root, f))
                md_list.append(r)
                full_index.add(r[:-3]); full_index.add(r[:-3].lower())
                base_index[f[:-3].lower()].append(r)
    return base_index, full_index, md_list

def nfc(s): return unicodedata.normalize("NFC", s)

def strip_md(t):
    t = t.strip()
    if t.endswith(".md"): t = t[:-3]
    return t.rstrip("/")

def resolve(target, from_rel, full_index, base_index):
    t = strip_md(nfc(target))
    if not t: return "dead", []
    folder = posixpath.dirname(from_rel)
    if "/" in t:
        for c in (t, posixpath.normpath(posixpath.join(folder, t))):
            if c in full_index or c.lower() in full_index:
                return "ok", [c + ".md"]
        return "dead", []
    hits = base_index.get(t.lower(), [])
    if len(hits) == 1: return "ok", hits
    if len(hits) > 1: return "ambiguous", hits
    return "dead", []

# ---- date token extraction: handles 'YYYY-MM-DD', 'YYYY/MM/DD', 'YYYY-MM', 'YYYY' ----
_DASH_DATE = re.compile(r'20\d{2}(?:-\d{2}(?:-\d{2})?)?')
# month/day must be valid calendar ranges AND not be a prefix of a longer number
_SLASH_DATE = re.compile(r'20\d{2}/(?:0[1-9]|1[0-2])(?:/(?:0[1-9]|[12]\d|3[01]))?(?!\d)')

def date_tokens(path):
    """Date-like tokens present in a path (year / year-month / full date)."""
    out = set()
    for m in _DASH_DATE.finditer(path):
        out.add(m.group(0)[:4])
        if len(m.group(0)) >= 7: out.add(m.group(0)[:7])
        if len(m.group(0)) == 10: out.add(m.group(0))
    for m in _SLASH_DATE.finditer(path):
        parts = m.group(0).split("/")
        out.add(parts[0])
        if len(parts) >= 2: out.add(f"{parts[0]}-{parts[1]}")
        if len(parts) >= 3: out.add(f"{parts[0]}-{parts[1]}-{parts[2]}")
    return out

def fm_source(relpath):
    p = os.path.join(VAULT, relpath)
    try:
        t = open(p, encoding="utf-8", errors="replace").read()
    except Exception:
        return None
    if not t.startswith("---"): return None
    end = t.find("\n---", 3)
    head = t[3:end] if end > 0 else t[:2000]
    m = re.search(r'^(?:source_url|source)\s*:\s*["\']?(https?://[^"\'\n]+)', head, re.M)
    return m.group(1).strip() if m else None

def build_url_map(md_list):
    url_to_basenames = defaultdict(set)
    for r in md_list:
        s = fm_source(r)
        if s: url_to_basenames[s].add(os.path.basename(r)[:-3])
    return url_to_basenames

def guards(old_target, cand, url_to_basenames):
    """Return list of failed guards (empty = accepted)."""
    fails = []
    bn = os.path.basename(strip_md(old_target))
    cb = os.path.basename(strip_md(cand))
    if cb.lower() != bn.lower():
        fails.append("G1-basename")
    dt_old, dt_new = date_tokens(old_target), date_tokens(cand)
    miss = dt_old - dt_new
    if miss:
        fails.append("G3-date:" + ",".join(sorted(miss)))
    cp = os.path.join(VAULT, cand)
    if not os.path.isfile(cp) or os.path.getsize(cp) < 200:
        fails.append("G4-size")
    su = fm_source(cand)
    if su:
        others = url_to_basenames.get(su, set())
        # a THIRD basename with the same source_url means genuine ambiguity
        if others - {bn, cb}:
            fails.append("G5-url-collision")
    return fails
