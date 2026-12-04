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


def is_archive(rel):
    return any(m in rel for m in ARCHIVE_MARKERS)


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


def resolve(raw):
    """Return (relpath, reason) for a dead link target, or (None, reason)."""
    bn = os.path.basename(raw)
    bn = bn[:-3] if bn.endswith('.md') else bn
    k = norm(bn)
    old_id = numeric_id(bn)

    def pick(cands):
        """Prefer active (non-archive) candidates; then newest mtime.

        HARD GUARD: if the dead link carries a numeric id, only a candidate
        with the SAME id may be chosen. Truncated titles can collide across
        different tweets -- pointing at the wrong note is worse than leaving
        the link dead.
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
        pool.sort(key=lambda p: os.path.getmtime(os.path.join(ROOT, p)), reverse=True)
        return pool[0]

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
                    return (None, 'date-guard')
        return (pick(sorted(hits)), 'exact')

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
    return (None, 'unresolvable')


MD_LINK = re.compile(r'(\[[^\]]*\]\(\s*<?)([^)>]+?)(>?\s*\))')
WIKI_LINK = re.compile(r'(\[\[)([^\]|]+?)((?:\|[^\]]*)?\]\])')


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
            rel, reason = resolve(raw)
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
            rel, reason = resolve(raw)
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
