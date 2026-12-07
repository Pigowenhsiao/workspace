#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""neat-freak 2026-12-07: repair doubled path-prefix link targets in the Vault.

REGRESSION SOURCE: vault commit 68fc87ecd (2026-12-07 01:16 UTC, Hermes Agent)
"refactor(vault): retire root 04_AI-Engineering-Tools zombie mirror ..."
That commit rewrote 224 files' mirror refs to the 08-Learning canonical but
produced REPEATED path prefixes:

    [[08-Learning/04_AI-Engineering-Tools/x-note/X.md]]
 -> [[08-Learning/08-Learning/08-Learning/04_AI-Engineering-Tools/x-note/X.md]]

The rewrite prefixed an already-prefixed path. Every such link is now DEAD.

SAFETY RULES (mirrors of the established neat-freak discipline):
  * ONLY link TARGETS are rewritten. Display text and alias are untouched.
  * Byte-level edits -> the file's dominant line terminator is preserved
    (8,239 CRLF-dominant vs 11,351 LF files in this vault).
  * Zero deletions: no file is removed, no note content is dropped.
  * A repair candidate must resolve to EXACTLY ONE existing file, verified
    per-occurrence before it is applied. Ambiguous targets stay dead.
  * Only .md files that are tracked by git are touched.

Modes:
  --plan   report only (default when no --apply)
  --apply  write the repair
  --report-json <path>  dump per-file repair detail
"""
import os, re, sys, json, subprocess, collections

VAULT = "/home/pigo/Documents/Pigo_Obsidian"
SKIP_DIRS = {'.git', '.obsidian', '.trash', 'node_modules', '.vault-index',
             '__pycache__', '.pi-subagents', '.codex', '.claude', '.baoyu-skills',
             '.playwright-mcp', '.pi', '.gstack', '.github'}

APPLY = "--apply" in sys.argv
REPORT = None
for i, a in enumerate(sys.argv):
    if a == "--report-json" and i + 1 < len(sys.argv):
        REPORT = sys.argv[i + 1]

MD_LINK = re.compile(r'(\[[^\]]*\]\(\s*<?)([^)>]+?)(>?\s*\))')
WIKI_LINK = re.compile(r'(\[\[)([^\]|]+?)((?:\|[^\]]*)?\]\])')


# ---------------------------------------------------------------------------
# Transform rules. Each rule maps a DEAD target to a candidate target; the
# candidate is only accepted when it resolves to exactly one existing file.
# ---------------------------------------------------------------------------

def collapse_repeated_segments(target, seg):
    """Collapse a run of >=2 identical consecutive path segments into one.

    '08-Learning/08-Learning/08-Learning/X' -> '08-Learning/X'
    Only collapses when the collapsed form resolves; the caller verifies.
    """
    parts = target.split('/')
    out = []
    i = 0
    changed = False
    while i < len(parts):
        if parts[i] == seg:
            j = i
            while j + 1 < len(parts) and parts[j + 1] == seg:
                j += 1
            if j > i:
                out.append(seg)
                changed = True
                i = j + 1
                continue
        out.append(parts[i])
        i += 1
    return ('/'.join(out), changed) if changed else (target, False)


# Rules tried in order. Each entry: (predicate, transformer)
def rule_doubled_08_learning(t):
    """08-Learning/08-Learning/... -> 08-Learning/... (the 68fc87ecd regression)."""
    return collapse_repeated_segments(t, '08-Learning')


def rule_doubled_inbox(t):
    """inbox/inbox/index -> 00-Inbox/index (2026-10-11 auto-sync regression).

    The vault's inbox was renamed to 00-Inbox; a path-prefixing rewrite
    doubled the segment. '00-Inbox/index.md' is the ONLY Inbox index on disk.
    """
    low = t.lower()
    if low in ('inbox/inbox/index', 'inbox/inbox/index.md'):
        return ('00-Inbox/index.md', True)
    if low in ('00-inbox/00-inbox/index', '00-inbox/00-inbox/index.md'):
        return ('00-Inbox/index.md', True)
    return (t, False)


RULES = [rule_doubled_08_learning, rule_doubled_inbox]


def candidates_for(target, file_dir):
    """Paths to test, in Obsidian resolution order for this vault.

    Obsidian semantics used here (established 2026-12-06):
      * a target containing '/' resolves RELATIVE TO THE VAULT ROOT and
        gets NO basename fallback;
      * a target without '/' is matched against every basename in the vault.
    Markdown links additionally resolve relative to the containing file.
    """
    out = []
    root_rel = os.path.normpath(os.path.join(VAULT, target))
    out.append(root_rel)
    dir_rel = os.path.normpath(os.path.join(VAULT, file_dir, target))
    if dir_rel != root_rel:
        out.append(dir_rel)
    for p in list(out):
        out.append(p + '.md')
    return out


def resolve_unique(target, file_dir):
    """Return the unique existing path for `target`, or None."""
    hits = []
    for c in candidates_for(target, file_dir):
        if os.path.exists(c):
            rel = os.path.relpath(c, VAULT)
            if rel not in hits:
                hits.append(rel)
    if len(hits) == 1:
        return hits[0]
    return None


def new_target_for(target, file_dir):
    """Return (new_target, reason) or (None, None) when no rule applies."""
    for rule in RULES:
        cand, changed = rule(target)
        if not changed:
            continue
        if resolve_unique(cand, file_dir):
            return cand, rule.__name__
    return None, None


# ---------------------------------------------------------------------------
# Byte-level editing helpers
# ---------------------------------------------------------------------------

def dominant_eol(b):
    crlf = b.count(b"\r\n")
    lf = b.count(b"\n") - crlf
    return b"\r\n" if crlf >= lf else b"\n"


def apply_byte_edits(data, edits, eol):
    """edits: list of (old_str, new_str) literal replacements on the decoded
    text (using \\n); translated to the file's dominant EOL.

    IMPORTANT (2026-12-07): replacements are applied LONGEST-FIRST.
    '08-Learning/08-Learning/X' is a SUBSTRING of
    '08-Learning/08-Learning/08-Learning/X'. Applying the shorter pattern
    first leaves the 3x case half-repaired (it collapses to 2x and is then
    no longer matched). Longest-first collapses 3x -> 1x directly.
    """
    total = 0
    for old, new in sorted(edits, key=lambda e: -len(e[0])):
        o = old.replace("\n", eol.decode()).encode("utf-8")
        n = new.replace("\n", eol.decode()).encode("utf-8")
        c = data.count(o)
        if c == 0:
            continue
        data = data.replace(o, n)
        total += c
    return data, total


def main():
    # NOTE (2026-12-07): use -z so git does NOT quote non-ASCII paths.
    # `git ls-files` quotes paths containing unusual characters
    # ("05-People/...\360\235\230\200...md"), which would make every
    # CJK/emoji-named note look "untracked" and be silently skipped.
    tracked = set()
    try:
        out = subprocess.run(
            ['git', '-C', VAULT, '-c', 'core.quotepath=false',
             'ls-files', '-z', '--', '*.md'],
            capture_output=True, timeout=180).stdout.decode('utf-8', 'surrogateescape')
        for line in out.split('\0'):
            line = line.strip()
            if line:
                tracked.add(line)
    except Exception as e:
        print('git ls-files failed:', e)
        return 1

    files = []
    for dp, dirs, fs in os.walk(VAULT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in fs:
            if not f.endswith('.md'):
                continue
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, VAULT)
            if rel not in tracked:
                continue          # only tracked files
            files.append((full, rel))
    files.sort()

    per_file = {}
    total_links = 0
    total_fixed = 0
    skipped_ambiguous = collections.Counter()
    reasons = collections.Counter()

    for full, rel in files:
        raw = open(full, 'rb').read()
        eol = dominant_eol(raw)
        text = raw.decode('utf-8', errors='replace')
        text = text.replace('\r\n', '\n')
        file_dir = os.path.dirname(rel)
        edits = []          # (old_target, new_target)
        seen = set()
        n_links = 0
        n_fixed = 0

        def handle(m, kind):
            nonlocal n_links, n_fixed
            target = m.group(2).strip()
            n_links += 1
            if not target or target.startswith(('http://', 'https://', '#',
                                                'mailto:', 'data:', 'file:')):
                return
            if '08-Learning/08-Learning' not in target and \
               target.lower() not in ('inbox/inbox/index', 'inbox/inbox/index.md',
                                      '00-inbox/00-inbox/index', '00-inbox/00-inbox/index.md'):
                return
            nt, reason = new_target_for(target, file_dir)
            if nt is None:
                skipped_ambiguous[reason or 'unresolved'] += 1
                return
            if nt == target:
                return
            key = (target, nt)
            if key in seen:
                return
            seen.add(key)
            edits.append((target, nt))
            reasons[reason] += 1
            n_fixed += 1

        for m in MD_LINK.finditer(text):
            handle(m, 'md')
        for m in WIKI_LINK.finditer(text):
            handle(m, 'wiki')

        if not edits:
            continue
        per_file[rel] = {
            'edits': edits,
            'links_scanned': n_links,
            'links_fixed': n_fixed,
            'eol': eol.decode().replace('\r', 'CR').replace('\n', 'LF'),
            'size': len(raw),
        }
        total_links += n_links
        total_fixed += n_fixed

    print(f'tracked .md files scanned : {len(files)}')
    print(f'files needing repair      : {len(per_file)}')
    print(f'link targets rewritten    : {total_fixed}  (by reason: {dict(reasons)})')
    if skipped_ambiguous:
        print(f'left dead (ambiguous)     : {dict(skipped_ambiguous)}')
    print()

    if APPLY:
        written = 0
        for rel, info in per_file.items():
            full = os.path.join(VAULT, rel)
            raw = open(full, 'rb').read()
            eol = dominant_eol(raw)
            newdata, n = apply_byte_edits(raw, info['edits'], eol)
            if n == 0:
                print(f'  !! no bytes replaced in {rel} -- skipped')
                continue
            with open(full, 'wb') as fh:
                fh.write(newdata)
            written += 1
        print(f'files written: {written}')

    if REPORT:
        with open(REPORT, 'w', encoding='utf-8') as fh:
            json.dump(per_file, fh, ensure_ascii=False, indent=2)
        print(f'report -> {REPORT}')

    # Print the biggest offenders for review
    top = sorted(per_file.items(), key=lambda kv: -kv[1]['links_fixed'])[:12]
    print()
    print('top files by rewritten links:')
    for rel, info in top:
        print(f'  {info["links_fixed"]:5d}  {rel}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
