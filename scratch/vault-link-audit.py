#!/usr/bin/env python3
"""Audit Vault index link targets for cross-date / wrong-note mis-links.

A mis-link = the link's ORIGINAL stem (before the 12-02 repair commit) names a
file that EXISTS on disk, but the link now points at a DIFFERENT file.

Method:
  1. Reconstruct the pre-repair link set from the 12-02 commit's diff
     (commit 4f859b165: every rewritten target has a recorded before/after).
  2. For each rewritten target, check whether a file whose basename EXACTLY
     equals the original stem exists on disk.
  3. If yes -> the repair pointed at the wrong file. Report it.

Also flags links in the same index files whose target basename date-prefix
differs from the date-prefix embedded in the link display text, which is the
signature of a date-drift mis-link.

Zero deletions: read-only audit.
"""
import os, re, sys, json, subprocess, unicodedata, collections

ROOT = "/home/pigo/Documents/Pigo_Obsidian"
REPAIR_COMMIT = "4f859b165"

TARGET_FILES = [
    "00-Inbox/index.md",
    "08-Learning/99_Maintenance/status/LLM-Wiki-Index.md",
    "08-Learning/99_Maintenance/status/LLM-Wiki-Ingest-Log.md",
    "08-Learning/08_Creative-Applications/index.md",
]

SKIP_DIRS = {'.git', '.obsidian', 'node_modules'}


def strip_prefix(s):
    s = re.sub(r'^\d{4}-\d{2}-\d{2}_', '', s)
    s = re.sub(r'^\d{8}_', '', s)
    s = re.sub(r'^arXiv_', '', s)
    return s


def norm(s):
    s = unicodedata.normalize('NFC', strip_prefix(s))
    for ch in '：:／/　 _-．.、,（）()【】[]':
        s = s.replace(ch, '')
    return s.lower()


# ---- index every .md on disk -------------------------------------------
exact = collections.defaultdict(list)   # full basename (no ext) -> [rel]
bynorm = collections.defaultdict(list)  # normalized basename -> [rel]
for dp, dirs, fs in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    for f in fs:
        if f.endswith('.md'):
            rel = os.path.relpath(os.path.join(dp, f), ROOT)
            exact[f[:-3]].append(rel)
            bynorm[norm(f[:-3])].append(rel)


def targets_of(line):
    out = []
    for m in re.finditer(r'\[\[([^\]|]+?)(?:\|[^\]]*)?\]\]', line):
        out.append(('wiki', m.group(1)))
    for m in re.finditer(r'\]\(([^)]+)\)', line):
        out.append(('md', m.group(1)))
    return out


# ---- 1. reconstruct the 12-02 rewrite pairs -----------------------------
pairs = []
for tf in TARGET_FILES:
    raw = subprocess.run(
        ['git', '-C', ROOT, 'show', f'{REPAIR_COMMIT}^..{REPAIR_COMMIT}', '--unified=0', '--', tf],
        capture_output=True, text=True).stdout
    minus, plus = [], []
    for line in raw.split('\n'):
        if line.startswith('+++') or line.startswith('---'):
            continue
        if len(line) > 0 and line[0] == '-':
            minus.append(line[1:])
        elif len(line) > 0 and line[0] == '+':
            plus.append(line[1:])
    for a, b in zip(minus, plus):
        ta, tb = targets_of(a), targets_of(b)
        if len(ta) != len(tb) or not ta:
            continue
        for (k1, t1), (k2, t2) in zip(ta, tb):
            if t1 != t2:
                pairs.append((tf, t1, t2))

# ---- 2. mis-link detection ---------------------------------------------
mislinks = []
for tf, old, new in pairs:
    old_stem = old.split('/')[-1].replace('.md', '')
    new_stem = new.split('/')[-1].replace('.md', '')
    if old_stem == new_stem:
        continue                                   # pure path-only fix, safe
    cands = exact.get(old_stem, [])
    if not cands:
        continue                                   # truncated title; no exact file
    mislinks.append({
        'file': tf, 'old': old, 'new': new,
        'correct_candidates': cands,
        'chosen_exists': os.path.exists(os.path.join(ROOT, new)),
    })

# ---- 3. live check: is the mis-link still in the index today? -----------
# Pattern SSSS (2026-12-05): the OLD check was a plain substring test on the
# link's stem, which produced FALSE POSITIVES:
#   - stem "2026-12-03_News-Update" is a substring of the LIVE link
#     "2026-12-03_News-Update.md" -> reported as "still live" although the
#     mis-link was already removed by e01b5af84.
#   - stem "...0xwast3_anthropic-went-after-the-largest-bacteri" (09-26) is a
#     PREFIX of the 09-27 stem -> the 09-27 row was reported as a live
#     mis-link although it is a DIFFERENT tweet (status id 2104059521219834020
#     vs 2103793322934370742) in a DIFFERENT section ("## x-note 2026-09-27").
# Fix: compare the FULL link target path, and require the link to sit in a
# section whose date matches the target's own date prefix.
live = []
for m in mislinks:
    idx = os.path.join(ROOT, m['file'])
    if not os.path.exists(idx):
        continue
    txt = open(idx, encoding='utf-8').read()
    # exact full-target match (not a stem substring)
    if m['new'] not in txt:
        continue
    # section-date guard: the link must sit in a section whose date matches
    # the ORIGINAL stem's date (the day the link always named), NOT the
    # target's date. Otherwise a legitimate sibling row that happens to share
    # the 12-02 target path (the 09-27 0xwast3 row) is reported as the
    # surviving mis-link.
    old_stem = m['old'].split('/')[-1].replace('.md', '')
    tgt_date = re.match(r'^(\d{4}-\d{2}-\d{2})', old_stem)
    if tgt_date:
        bad_section = False
        cur = None
        for line in txt.split('\n'):
            if line.startswith('## '):
                cur = line
            if m['new'] in line and cur:
                sd = re.search(r'(\d{4}-\d{2}-\d{2})', cur)
                if sd and sd.group(1) != tgt_date.group(1):
                    bad_section = True
        if bad_section:
            continue
    live.append(m)

# ---- 4. independent sweep: date-prefix mismatch between link target ----
# and the date in the link's own display text / basename.
date_mismatch = []
for tf in TARGET_FILES:
    idx = os.path.join(ROOT, tf)
    if not os.path.exists(idx):
        continue
    for ln, line in enumerate(open(idx, encoding='utf-8'), 1):
        for kind, t in targets_of(line):
            raw = t.split('#')[0].split('|')[0].strip()
            if not raw or raw.startswith(('http://', 'https://', '#')):
                continue
            stem = raw.split('/')[-1].replace('.md', '')
            md = re.match(r'^(\d{4}-\d{2}-\d{2})', stem)
            if not md:
                continue
            cands = bynorm.get(norm(stem), [])
            same_date = [c for c in cands
                         if re.match(r'^(\d{4}-\d{2}-\d{2})', os.path.basename(c)[:-3])
                         and re.match(r'^(\d{4}-\d{2}-\d{2})', os.path.basename(c)[:-3]).group(1)
                         == md.group(1)]
            if same_date and not any(
                    os.path.basename(c)[:-3] == stem for c in same_date):
                date_mismatch.append({
                    'file': tf, 'line': ln, 'target': raw,
                    'date_matched_alternatives': same_date[:3],
                })

print("=" * 70)
print("A) 12-02 REPAIR produced N mis-links (exact-stem file existed):")
print("=" * 70)
for m in mislinks:
    print(f"\n  file: {m['file']}")
    print(f"  was: {m['old']}")
    print(f"  now: {m['new']}")
    print(f"  correct target(s) on disk: {m['correct_candidates']}")

print("\n" + "=" * 70)
print(f"B) STILL LIVE in the index today: {len(live)}")
print("=" * 70)
for m in live:
    print(f"\n  {m['file']}")
    print(f"  link points to : {m['new']}")
    print(f"  should point to: {m['correct_candidates']}")

print("\n" + "=" * 70)
print(f"C) Independent date-prefix mismatch sweep: {len(date_mismatch)}")
print("=" * 70)
for d in date_mismatch[:40]:
    print(f"  {d['file']}:{d['line']}  {d['target']}")
    print(f"      date-matched alternative: {d['date_matched_alternatives']}")

json.dump({'mislinks': mislinks, 'live': live, 'date_mismatch': date_mismatch},
          open('/tmp/vault-link-audit.json', 'w'), ensure_ascii=False, indent=1)
print(f"\nreport -> /tmp/vault-link-audit.json")
