#!/usr/bin/env python3
"""Repair the mis-links produced by the 12-02 neat-freak run (commit 4f859b165).

ROOT CAUSE
----------
The resolver indexed notes by their date-STRIPPED basename. All 112
`*_News-Update.md` notes (and 72 `*_finance-cron-summary.md`, ...) collapsed
into a single bucket, and the resolver then picked the NEWEST candidate by
mtime. A link naming a specific day landed on a different day's note.

REPAIR RULE (strict, evidence-based)
------------------------------------
For every link the 12-02 commit rewrote, the correct target is the file whose
basename EXACTLY equals the ORIGINAL (pre-repair) link stem, when such a file
exists on disk.

THREE GUARDS (all required)
---------------------------
1. HUNK-LOCAL PAIRING — minus/plus lines are paired WITHIN each diff hunk.
   A global zip misaligns when hunks have unequal minus/plus counts and can
   invent phantom repairs.
2. EXACT-LINE MATCHING — a repair candidate only fires on the EXACT rewritten
   line the 12-02 commit produced. Matching on stem alone creates false
   positives (a later commit legitimately added a different row with the same
   basename).
3. SECTION GUARD — the enclosing `## x-note YYYY-MM-DD` header's date must
   match the ORIGINAL stem's date. Two sections can contain the identical
   line (the `0xwast3` note sits under both 2026-09-26 and 2026-09-27); only
   the section whose date matches the original stem may be rewritten.

Safety:
  - only link TARGETS are rewritten; display text and aliases untouched
  - zero deletions, zero new files
  - archive copies never preferred over active ones
  - refuses to write when the resolved target does not exist
  - idempotent: re-running makes no further changes
"""
import os, re, sys, subprocess, collections

ROOT = "/home/pigo/Documents/Pigo_Obsidian"
REPAIR_COMMIT = "4f859b165"
APPLY = "--apply" in sys.argv

SKIP_DIRS = {'.git', '.obsidian', 'node_modules'}
ARCHIVE_MARKERS = ('04-Archive/', '04_AI-Engineering-Tools/', 'Skills-Library/',
                   'legacy-root-', 'source-retired/', 'duplicate-source-retired/')

TARGET_FILES = [
    '00-Inbox/index.md',
    '08-Learning/99_Maintenance/status/LLM-Wiki-Index.md',
    '08-Learning/99_Maintenance/status/LLM-Wiki-Ingest-Log.md',
    '08-Learning/08_Creative-Applications/index.md',
]


def is_archive(rel):
    return any(m in rel for m in ARCHIVE_MARKERS)


def link_targets(line):
    out = []
    for m in re.finditer(r'(\[[^\]]*\]\(\s*<?)([^)>]+?)(>?\s*\))', line):
        out.append(('md', m.group(1), m.group(2), m.group(3), m.span(2)))
    for m in re.finditer(r'(\[\[)([^\]|]+?)((?:\|[^\]]*)?\]\])', line):
        out.append(('wiki', m.group(1), m.group(2), m.group(3), m.span(2)))
    return out


def build_exact_index():
    idx = collections.defaultdict(list)
    for dp, dirs, fs in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in fs:
            if f.endswith('.md'):
                idx[f[:-3]].append(os.path.relpath(os.path.join(dp, f), ROOT))
    return idx


def hunks_minus_plus(diff_text):
    """Yield (minus_lines, plus_lines) per diff hunk."""
    cur_minus, cur_plus = [], []
    for line in diff_text.split('\n'):
        if line.startswith('@@'):
            if cur_minus or cur_plus:
                yield cur_minus, cur_plus
            cur_minus, cur_plus = [], []
            continue
        if line.startswith('+++') or line.startswith('---'):
            continue
        if len(line) > 0 and line[0] == '-':
            cur_minus.append(line[1:])
        elif len(line) > 0 and line[0] == '+':
            cur_plus.append(line[1:])
    if cur_minus or cur_plus:
        yield cur_minus, cur_plus


SECTION_DATE = re.compile(r'^#{1,4}\s*x-note\s+(\d{4}-\d{2}-\d{2})', re.I)
STEM_DATE = re.compile(r'^(\d{4}-\d{2}-\d{2})')


def section_date_for(lines, idx):
    for j in range(idx - 1, max(idx - 40, -1), -1):
        m = SECTION_DATE.match(lines[j])
        if m:
            return m.group(1)
    return None


def main():
    exact = build_exact_index()

    # (file) -> list of (exact_current_line, original_stem, correct_target)
    wanted = collections.defaultdict(list)
    for tf in TARGET_FILES:
        raw = subprocess.run(
            ['git', '-C', ROOT, 'show', REPAIR_COMMIT, '--unified=0', '--', tf],
            capture_output=True, text=True).stdout
        for minus, plus in hunks_minus_plus(raw):
            if len(minus) != len(plus):
                print(f"[WARN] {tf}: hunk with {len(minus)} minus / {len(plus)} plus — skipped")
                continue
            for a, b in zip(minus, plus):
                ta, tb = link_targets(a), link_targets(b)
                if len(ta) != len(tb) or not ta:
                    continue
                for (_, _, t1, _, _), (_, _, t2, _, _) in zip(ta, tb):
                    if t1 == t2:
                        continue
                    s1 = t1.split('/')[-1].replace('.md', '')
                    s2 = t2.split('/')[-1].replace('.md', '')
                    if s1 == s2:
                        continue                    # pure path fix -> safe
                    cands = exact.get(s1, [])
                    if not cands:
                        continue                    # truncated title, no exact file
                    active = [c for c in cands if not is_archive(c)]
                    target = (active or cands)[0]
                    wanted[tf].append((b, s1, s2, target))

    total = 0
    for tf, items in wanted.items():
        path = os.path.join(ROOT, tf)
        if not os.path.exists(path):
            continue
        original = open(path, encoding='utf-8').read()
        lines = original.split('\n')
        mode = 'dir' if tf == '00-Inbox/index.md' else 'root'
        file_dir = os.path.dirname(tf)
        changed = 0

        for i, ln in enumerate(lines):
            for cur_line, s1, s2, target in items:
                if ln != cur_line:
                    continue                        # EXACT-LINE guard
                for kind, pre, raw, post, span in link_targets(ln):
                    if raw.split('/')[-1].replace('.md', '') != s2:
                        continue
                    d_orig = STEM_DATE.match(s1)
                    d_sec = section_date_for(lines, i)
                    if d_orig and d_sec and d_orig.group(1) != d_sec:
                        print(f"[SKIP] {tf}:{i+1} section {d_sec} != orig {d_orig.group(1)}")
                        break
                    new = target if mode == 'root' else os.path.relpath(
                        target, file_dir).replace(os.sep, '/')
                    # existence check: 'root' mode targets are vault-root
                    # relative; 'dir' mode targets are relative to the file's dir
                    if mode == 'root':
                        probe = os.path.normpath(os.path.join(ROOT, new))
                    else:
                        probe = os.path.normpath(os.path.join(ROOT, file_dir, new))
                    if not (os.path.exists(probe) or os.path.exists(probe + '.md')):
                        print(f"[SKIP] {tf}:{i+1} target missing on disk: {new}")
                        break
                    lines[i] = ln[:span[0]] + new + ln[span[1]:]
                    changed += 1
                    print(f"[FIX] {tf}:{i+1}  {s2}  ->  {new.split('/')[-1]}")
                    ln = lines[i]
                    break

        text = '\n'.join(lines)
        if text != original:
            if APPLY:
                open(path, 'w', encoding='utf-8', newline='').write(text)
            print(f"[{'WROTE' if APPLY else 'WOULD-WRITE'}] {tf}  ({changed} link(s))")
            total += changed
        else:
            print(f"[NO-CHANGE] {tf}")

    print(f"\nlinks rewritten: {total}")


main()
