#!/usr/bin/env python3
"""mojibake-repair.py — fence-aware, encoding-only mojibake gate (Pattern KKKK).

Scan markdown files for double-encoded UTF-8 (cp1252/latin-1 mojibake) and,
with --apply, repair ONLY prose text:

  * code fences (``` blocks) are never touched — they may contain deliberate
    mojibake examples (Pattern II teaching material);
  * inline code spans (`...`) are never touched;
  * ftfy is called with an encoding-only config: uncurl_quotes /
    fix_character_width / fix_latin_ligatures / normalization are all OFF,
    otherwise legitimate full-width CJK punctuation gets rewritten (Pattern KKKK);
  * a line is only rewritten if ftfy badness DROPS and CJK char count RISES
    (or the line shrinks — one broken 3-byte CJK char occupies 3 codepoints).

Gate semantics (Pattern 11-04): default scan roots are the live skill trees
(canonical ~/.hermes/skills, hermes-agent/profiles runtime copies, and the
Agent workspace skills/). Sealed/archive zones — vendor/, skill-backups/,
_dead-skills/, _archived/, Unused_Codex_Skills/ — are excluded by default
(run 49: the PR #4 merge imported ~1,600 branch-snapshot files whose legacy
mojibake sat mostly in these zones; 35 of 91 hits were sealed-zone noise).

Usage:
  python3 mojibake-repair.py [--apply] [--root DIR]...
Exit code: 0 = clean; 1 = mojibake found (dry-run) or repaired (--apply).

NOTE: requires ftfy. It is installed under /usr/bin/python3 (3.12+),
NOT in the Hermes venv. Run with the system python3.
"""
import argparse
import os
import re
import sys

try:
    from ftfy import fix_text, TextFixerConfig
    from ftfy.badness import badness
except ImportError:
    sys.stderr.write("ftfy missing — run with /usr/bin/python3 "
                     "(pip install ftfy if needed)\n")
    sys.exit(2)

CFG = TextFixerConfig(uncurl_quotes=False, fix_character_width=False,
                      fix_latin_ligatures=False, fix_line_breaks=False,
                      normalization=None)

SKIP_DIRS = {'.git', '.archive', '__pycache__', '.hub', '.curator_backups',
             'vendor', 'skill-backups', 'node_modules', '.dreams', 'dreaming',
             '_dead-skills', '_archived', 'Unused_Codex_Skills'}
CJK = re.compile(r'[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]')
INLINE_CODE = re.compile(r'(`[^`\n]*`)')


def in_fence(line: str, state: bool) -> bool:
    """Return new fence state after seeing this line."""
    if line.lstrip().startswith('```'):
        return not state
    return state


def repair_prose(line: str) -> str:
    """Fix one prose line: outside inline-code spans only."""
    parts = INLINE_CODE.split(line)
    # split() with one group -> even indices are prose, odd are code spans
    out = []
    for i, part in enumerate(parts):
        if i % 2 == 1:
            out.append(part)  # inline code span: untouched
            continue
        fixed = fix_text(part, config=CFG)
        if fixed != part:
            before_cjk = len(CJK.findall(part))
            after_cjk = len(CJK.findall(fixed))
            # A single double-encoded 3-byte char (e.g. 'â€”') collapses to 1
            # codepoint, so the line shrinks by only 2 chars — the old
            # `len(fixed) < len(part)*0.8` threshold rejected it (Pattern OOO-2).
            # Accept when the line shrank at all AND badness strictly dropped.
            shorter = len(fixed) < len(part)
            if badness(fixed) < badness(part) and (after_cjk > before_cjk or shorter):
                # Guard against ftfy's latin-1 round-trip false positives, e.g.
                # 'Å³' -> 'ų' (a legitimate angstrom-cubed sign). Real
                # double-encoding of CJK / win-1252 punctuation always shows a
                # sloppy-windows-1252 encode step or gains CJK. (Pattern OOO-3)
                if _is_real_mojibake(part, fixed):
                    part = fixed
        out.append(part)
    return ''.join(out)


def _is_real_mojibake(before: str, after: str) -> bool:
    """True when the before->after change is genuine double-encoding.

    ftfy can 'fix' legitimate text by round-tripping through latin-1
    (e.g. 'Å³' -> 'ų'). Those are NOT mojibake and must be rejected.

    Real double-encoding always leaves a recognizable marker in the source
    text: the UTF-8 bytes of CJK / cp1252 punctuation read back as cp1252
    produce the sequences 'â€', 'â„', 'Ã©', 'ðŸ', 'Â°', ...
    A line that contains none of these markers is treated as a false
    positive and left untouched (Pattern OOO-3).
    """
    before_cjk = len(CJK.findall(before))
    after_cjk = len(CJK.findall(after))
    if after_cjk > before_cjk:
        return True
    # Recognisable double-encoding markers (cp1252 mojibake of UTF-8 bytes).
    # NB: bare latin letters like 'é'/'ç' are NOT markers — legitimate
    # French/Spanish text contains them. Their mojibake form always carries
    # the 'Ã' prefix, which is already listed.
    for marker in ('â€', 'â„', 'âˆ', 'Ã', 'ðŸ', 'Â°', 'Â©', 'Â«', 'Â»',
                   'Â§', 'Â¶', 'ï¼', 'å…'):
        if marker in before:
            return True
    try:
        from ftfy import fix_and_explain
        _fixed, explanation = fix_and_explain(before)
        for action, encoding in explanation or []:
            if action == 'encode' and encoding == 'sloppy-windows-1252':
                return True
    except Exception:
        pass
    return False


EXEMPT_MARKER = 'mojibake-exempt'  # substring: matches `<!-- mojibake-exempt: ... -->`


def process_file(path: str, apply_changes: bool) -> bool:
    """Returns True only if a SAFE repair was available (badness>0 alone is
    a known false positive on CJK punctuation — Pattern OOO appendix)."""
    try:
        text = open(path, encoding='utf-8').read()
    except (UnicodeDecodeError, OSError):
        return False
    if badness(text) <= 0:
        return False
    # Teaching material that deliberately contains mojibake strings
    # (e.g. the Pattern OOO-3 session reference demoing false positives)
    # must never be "repaired" — doing so silently corrupts legitimate
    # content (Å³ -> ų). Files opting out carry the EXEMPT_MARKER.
    if EXEMPT_MARKER in text:
        return False
    lines = text.split('\n')
    fence = False
    changed = False
    out = []
    for line in lines:
        if fence:
            out.append(line)
            fence = in_fence(line, fence)
            continue
        was_fencing_open = line.lstrip().startswith('```')
        out.append(line if was_fencing_open else repair_prose(line))
        fence = in_fence(line, fence)
    new = '\n'.join(out)
    if new == text:
        # badness>0 but nothing safely repairable -> almost always a CJK
        # punctuation false positive (Pattern OOO appendix). Not a gate hit.
        return False
    if apply_changes:
        open(path, 'w', encoding='utf-8', newline='').write(new)
        changed = True
    print(f"{'REPAIRED' if changed else 'MOJIBAKE'} badness {badness(text):.0f} -> {badness(new):.0f}  {path}")
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true', help='write fixes (default dry-run)')
    ap.add_argument('--root', action='append', default=None,
                    help='scan root (repeatable); default: two live skill trees')
    args = ap.parse_args()

    # Default roots must cover EVERY live skill tree, not just the two
    # canonical ones: the loader also serves `~/.hermes/hermes-agent/skills/`
    # and `~/.hermes/profiles/<name>/skills/`. Omitting them made every prior
    # run report "0 hits" while stale runtime copies carried real
    # double-encoding (Pattern OOO-2).
    roots = args.root or [os.path.expanduser('~/.hermes/skills'),
                          os.path.expanduser('~/.hermes/hermes-agent/skills'),
                          os.path.expanduser('~/.hermes/profiles'),
                          os.path.expanduser('~/Documents/Agent/skills')]
    hits = 0
    total = 0
    for root in roots:
        if not os.path.isdir(root):
            sys.stderr.write(f"skip missing root: {root}\n")
            continue
        for dp, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for fn in files:
                if not fn.endswith('.md'):
                    continue
                total += 1
                if process_file(os.path.join(dp, fn), args.apply):
                    hits += 1
    print(f"scanned {total} md files, {'applied' if args.apply else 'found'} {hits}")
    return 1 if hits else 0


if __name__ == '__main__':
    sys.exit(main())
