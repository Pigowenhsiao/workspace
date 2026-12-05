#!/usr/bin/env python3
"""Rewrite stale Vault index links to point at existing files.

Only links that are CURRENTLY DEAD are touched. Each rewrite must resolve to
exactly one existing .md file (ambiguous candidates are skipped).
Zero deletions: this only rewrites link targets.
"""
import os, re, sys, json, unicodedata, collections

ROOT = "/home/pigo/Documents/Pigo_Obsidian"
APPLY = "--apply" in sys.argv

# file -> base convention: 'dir' (relative to the file's own dir) or 'root'
TARGETS = {
    "00-Inbox/index.md": "dir",
    "08-Learning/99_Maintenance/status/LLM-Wiki-Index.md": "root",
    "08-Learning/99_Maintenance/status/LLM-Wiki-Ingest-Log.md": "root",
    "08-Learning/08_Creative-Applications/index.md": "root",
}

SKIP_DIRS = {'.git', '.obsidian', 'node_modules'}

# Paths that are archive / retired / vendored copies. A link that resolves to
# one of these AND to an active file should prefer the active one.
ARCHIVE_MARKERS = (
    '04-Archive/', '04_AI-Engineering-Tools/', 'Skills-Library/',
    'legacy-root-', 'source-retired/', 'duplicate-source-retired/',
    'xnote-snapshot-', 'x-note-legacy-', 'root-folder-retirements/',
    'inbox-dedup', 'score-batch-', 'title-dup-', 'xnotes-unclassified/',
    'legacy-root-AI/', '.claude/', '.codex/', '99-transcripts/',
    'source-digests/', '12-Meta/backups/',
)

# ---------------------------------------------------------------------------
# Pattern SSSS (2026-12-05): archive detection must match PATH SEGMENTS,
# not raw substrings.
#
# The old ARCHIVE_MARKERS list used raw substrings like '04_AI-Engineering-Tools/'
# and 'Skills-Library/'. Because those markers are matched ANYWHERE in the
# relative path, a LIVE note under
#   08-Learning/04_AI-Engineering-Tools/x-note/<file>.md
# was classified as "archive" -- the substring '04_AI-Engineering-Tools/'
# occurs inside '08-Learning/04_AI-Engineering-Tools/'.
#
# Consequence: for every candidate set where ALL members live under
# 08-Learning/04_AI-Engineering-Tools/, the active pool was empty and the
# resolver fell through to `pool = list(cands)` and then to an mtime tiebreak
# -- which picked the RETIRED root mirror
# 04_AI-Engineering-Tools/x-note/<file>.md (a 425-file stale mirror).
#
# Measured on 2026-12-05: the Dogi1313 link resolved to the retired mirror
# instead of the live 08-Learning copy. `99-transcripts/` had the same bug:
# '09-Article-Notes/99-transcripts/' is an ACTIVE transcript area (52 .md,
# actively written), but was treated as archive.
#
# Fix: match archive zones by exact PATH SEGMENT, and treat only genuinely
# retired roots / zones as archive. '08-Learning/...' is always active.
# ---------------------------------------------------------------------------

# Directory names that mark an ARCHIVE / RETIRED zone wherever they appear.
ARCHIVE_SEGMENTS = {
    '04-Archive',
    'source-retired',
    'duplicate-source-retired',
    'retired-learning-root',
    'root-folder-retirements',
    'source-digests',
    'inbox-dedup',
    'score-batch',
    'title-dup',
    'xnotes-unclassified',
    'x-note-legacy-2026-06-13',
    'legacy-root-AI',
    'legacy-root-04_AI-Engineering-Tools',
    '.claude',
    '.codex',
}

# Retired ROOT-level zones (per 12-Meta/vault-structure.md "Retired Root Zones").
RETIRED_ROOT_ZONES = {
    '04_AI-Engineering-Tools',   # stale root mirror of 08-Learning/04_AI-Engineering-Tools
    'Skills-Library',            # retired root copy of the skill library
    'X-Notes',                   # retired 2026-10-31
    'CodexDocs', 'Daily', 'AI', 'study', 'PigoVault', 'NousResearch',
}


def is_archive(rel):
    """True when `rel` lives in an archive / retired zone.

    Segment-exact: '08-Learning/04_AI-Engineering-Tools/x-note/x.md' is ACTIVE
    even though it contains the substring '04_AI-Engineering-Tools'.
    """
    parts = rel.split('/')
    for p in parts:
        if p in ARCHIVE_SEGMENTS:
            return True
    # Retired root zones: only when they are the TOP-level directory.
    if parts and parts[0] in RETIRED_ROOT_ZONES:
        return True
    return False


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


# ---- index the vault -------------------------------------------------------
files = []          # (relpath, basename_no_ext)
by_norm = collections.defaultdict(set)
author_idx = collections.defaultdict(list)

for dp, dirs, fs in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    for f in fs:
        if not f.endswith('.md'):
            continue
        full = os.path.join(dp, f)
        rel = os.path.relpath(full, ROOT)
        base = f[:-3]
        files.append((rel, base))
        by_norm[norm(base)].add(rel)
        m = re.match(r'x[-_]note[_-]([A-Za-z0-9_]+?)_(.{12,})', strip_prefix(base))
        if m:
            author_idx[m.group(1).lower()].append((rel, m.group(2)))

norm_keys = list(by_norm.keys())

# --- GUARD (2026-12-04, Pattern AAAA-2): date-aware exact match ----------
# The index above keys notes by their DATE-STRIPPED basename, so every
# "*_News-Update.md" note (112 of them) collapses into ONE bucket and the
# mtime tiebreak then lands on the NEWEST note instead of the day the link
# named. That produced 5 wrong-note links on 2026-12-02.
#
# Rule: if the dead link's own stem carries a date prefix, the candidate must
# carry the SAME date prefix. Date-stripped fallback is only allowed when the
# link stem itself has no date.
by_date = collections.defaultdict(set)
for rel, base in files:
    m = re.match(r'^(\d{4}-\d{2}-\d{2})_', base)
    if m:
        by_date[m.group(1)].add(rel)


def date_of(stem):
    m = re.match(r'^(\d{4}-\d{2}-\d{2})_', stem)
    return m.group(1) if m else None


def numeric_id(name):
    """Extract a trailing numeric id (tweet id / post id) from a filename."""
    m = re.search(r'_(\d{15,})', name)
    return m.group(1) if m else None


def resolve(raw, sib=None):
    """Return (relpath, reason) for a dead link target, or (None, reason)."""
    bn = os.path.basename(raw)
    bn = bn[:-3] if bn.endswith('.md') else bn
    k = norm(bn)
    old_id = numeric_id(bn)

    def pick(cands):
        """Resolve to a UNIQUE active candidate, or None.

        HARD GUARD 1 (numeric id): if the dead link carries a numeric id, only
        a candidate with the SAME id may be chosen. Truncated titles can
        collide across different tweets -- pointing at the wrong note is worse
        than leaving the link dead.

        HARD GUARD 2 (Pattern SSSS): among multiple live candidates the
        choice is ambiguous -> return None. An mtime tiebreak is a guess;
        the newer mtime has nothing to do with which note the link meant.
        """
        if not cands:
            return None
        if old_id:
            same = [c for c in cands if numeric_id(os.path.basename(c)) == old_id]
            if not same:
                return None
            cands = same
        active = [c for c in cands if not is_archive(c)]
        pool = active or list(cands)
        if len(pool) == 1:
            return pool[0]
        # Pattern SSSS (2026-12-05): an mtime tiebreak among MULTIPLE live
        # candidates is a guess, not a resolution. Two distinct notes can share
        # a basename (e.g. 18-Wealth/Finance/... and 03-Resources/Finance/...
        # both hold '2026-10-21_KAW_索羅斯1997台灣金融風暴.md'), and the newer
        # mtime has nothing to do with which one the link meant. Pointing at
        # the wrong note is worse than leaving the link dead.
        # => Only pick when the candidate set is unambiguous.
        return None

    # 1) exact basename (ignoring date/arxiv prefix + punctuation)
    hits = by_norm.get(k)
    if hits:
        # GUARD: a link that names a specific day must land on that day.
        d = date_of(bn)
        if d:
            same_day = {c for c in hits if date_of(os.path.basename(c)[:-3]) == d}
            if same_day:
                hits = same_day
            else:
                # the day-specific file is gone; only a date-stripped fallback
                # is acceptable here, and only if it is UNIQUE.
                stripped = {c for c in hits if not date_of(os.path.basename(c)[:-3])}
                if len(stripped) == 1:
                    hits = stripped
                else:
                    # Ambiguous by date -> try the sibling-link disambiguation
                    # before giving up (Pattern SSSS).
                    if sib:
                        rel, reason = resolve_sibling(bn, sib)
                        if rel is not None:
                            return (rel, reason)
                    return (None, 'date-guard')
        chosen = pick(sorted(hits))
        if chosen is None:
            # Multiple live candidates share this basename -> disambiguate via
            # a unique live sibling link in the same file (Pattern SSSS).
            if sib:
                rel, reason = resolve_sibling(bn, sib)
                if rel is not None:
                    return (rel, reason)
            return (None, 'exact')
        return (chosen, 'exact')

    # 2) target title is a truncation of the real filename
    hits = [kk for kk in norm_keys if kk.startswith(k) and len(kk) > len(k)]
    if hits:
        cand = set()
        for kk in hits:
            cand |= by_norm[kk]
        chosen = pick(sorted(cand))
        if chosen is None:
            return (None, 'id-guard')
        return (chosen, 'truncated-title')

    # 3) same author + title prefix (date drift)
    m = re.match(r'x[-_]note[_-]([A-Za-z0-9_]+?)_(.{12,})', strip_prefix(bn))
    if m:
        a, title = m.group(1).lower(), m.group(2)
        nt = norm(title)[:15]
        cand = {rel for rel, t2 in author_idx.get(a, []) if norm(t2).startswith(nt)}
        if cand:
            chosen = pick(sorted(cand))
            if chosen is None:
                return (None, 'id-guard')
            return (chosen, 'date-drift')

    # 4) ambiguous basename -> disambiguate via a unique LIVE sibling link
    # already present in the same index file (Pattern SSSS).
    if sib:
        rel, reason = resolve_sibling(bn, sib)
        if rel is not None:
            return (rel, reason)
    return (None, 'unresolvable')


MD_LINK = re.compile(r'(\[[^\]]*\]\(\s*<?)([^)>]+?)(>?\s*\))')
WIKI_LINK = re.compile(r'(\[\[)([^\]|]+?)((?:\|[^\]]*)?\]\])')


def sibling_targets(text, file_rel):
    """Map normalized stem -> set of LIVE link targets already used in this file.

    Pattern SSSS (2026-12-05): when two distinct notes share a basename, the
    index file itself usually disambiguates them -- one copy is already
    linked with a full path elsewhere in the same file. If exactly ONE live
    sibling link points at one of the ambiguous candidates, that is the
    intended target, and it is a fact read from the file (not an mtime guess).

    Returns {norm_stem: set(live_relpaths)}.
    """
    out = collections.defaultdict(set)
    d = os.path.dirname(file_rel)
    for m in list(MD_LINK.finditer(text)) + list(WIKI_LINK.finditer(text)):
        raw = m.group(2).strip().split('#')[0].split('|')[0].strip()
        if not raw or raw.startswith(('http://', 'https://', '#', 'mailto:')):
            continue
        p1 = os.path.normpath(os.path.join(ROOT, raw))
        p2 = os.path.normpath(os.path.join(ROOT, d, raw))
        hit = next((p for p in (p1, p1 + '.md', p2, p2 + '.md') if os.path.exists(p)), None)
        if hit is None:
            continue
        rel = os.path.relpath(hit, ROOT)
        stem = os.path.basename(rel)[:-3] if rel.endswith('.md') else os.path.basename(rel)
        out[norm(stem)].add(rel)
    return out


def resolve_sibling(stem, sib):
    """Resolve an ambiguous stem via a unique live sibling link in the file.

    Returns (relpath, reason) or (None, 'ambiguous-sibling').
    """
    cands = sib.get(norm(stem))
    if not cands or len(cands) != 1:
        return (None, 'ambiguous-sibling')
    return (next(iter(cands)), 'sibling-link')


def rel_for(rel, mode, file_rel):
    """Render rel path in the base convention of the containing file."""
    if mode == 'root':
        return rel
    # dir-relative: relative from the containing file's directory
    base_dir = os.path.dirname(file_rel)
    return os.path.relpath(rel, base_dir).replace(os.sep, '/')


def main():
    report = []
    state = {'fixed': 0}
    total_skipped = collections.Counter()
    skipped_examples = collections.defaultdict(list)

    for file_rel, mode in TARGETS.items():
        full = os.path.join(ROOT, file_rel)
        if not os.path.exists(full):
            continue
        original = open(full, encoding='utf-8').read()
        text = original
        file_dir = os.path.dirname(file_rel)
        # Pattern SSSS: live sibling links in this file disambiguate duplicate
        # basenames. Computed from the ORIGINAL text so it is stable across
        # the rewrite pass.
        sib = sibling_targets(original, file_rel)

        def fix_md(m):
            target = m.group(2).strip()
            if target.startswith(('http://', 'https://', '#', 'mailto:')):
                return m.group(0)
            raw = target.split('#')[0].split('|')[0].strip()
            if not raw:
                return m.group(0)
            p1 = os.path.normpath(os.path.join(ROOT, raw))
            p2 = os.path.normpath(os.path.join(ROOT, file_dir, raw))
            if any(os.path.exists(p) for p in (p1, p1 + '.md', p2, p2 + '.md')):
                return m.group(0)
            rel, reason = resolve(raw, sib)
            if rel is None:
                total_skipped[reason] += 1
                if len(skipped_examples[reason]) < 6:
                    skipped_examples[reason].append((file_rel, raw))
                return m.group(0)
            new = rel_for(rel, mode, file_rel)
            state['fixed'] += 1
            report.append((file_rel, raw, new, reason))
            return m.group(1) + new + m.group(3)

        def fix_wiki(m):
            target = m.group(2).strip()
            raw = target.split('#')[0].split('|')[0].strip()
            if not raw:
                return m.group(0)
            p1 = os.path.normpath(os.path.join(ROOT, raw))
            p2 = os.path.normpath(os.path.join(ROOT, file_dir, raw))
            if any(os.path.exists(p) for p in (p1, p1 + '.md', p2, p2 + '.md')):
                return m.group(0)
            rel, reason = resolve(raw, sib)
            if rel is None:
                total_skipped[reason] += 1
                if len(skipped_examples[reason]) < 6:
                    skipped_examples[reason].append((file_rel, raw))
                return m.group(0)
            new = rel_for(rel, mode, file_rel)
            state['fixed'] += 1
            report.append((file_rel, raw, new, reason))
            return m.group(1) + new + m.group(3)

        text = MD_LINK.sub(fix_md, text)
        text = WIKI_LINK.sub(fix_wiki, text)

        if text != original:
            if APPLY:
                open(full, 'w', encoding='utf-8', newline='').write(text)
            print(f"[{'WROTE' if APPLY else 'WOULD-WRITE'}] {file_rel}")

    total_fixed = state['fixed']
    print(f"\nfixed candidates: {total_fixed}")
    print("skipped:")
    for k, v in total_skipped.most_common():
        print(f"   {k}: {v}")
        for fr, raw in skipped_examples[k]:
            print(f"        [{fr.split('/')[-1]}] {raw[:100]}")
    reasons = collections.Counter(r[3] for r in report)
    print("\nby reason:", dict(reasons))
    with open('/tmp/vault-link-fix-report.json', 'w') as fh:
        json.dump([{'file': a, 'old': b, 'new': c, 'reason': d} for a, b, c, d in report], fh, ensure_ascii=False, indent=1)


main()
