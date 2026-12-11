#!/usr/bin/env python3
"""verify-doc-snippets.py — audit executable snippets inside neat-freak's own docs.

Pattern SSSS-3 (2026-12-11): documentation code blocks are themselves code.
A snippet with a broken syntax makes copy-paste fail loudly; a snippet with
broken LOGIC produces plausible-but-wrong numbers, which is far worse.

This script mechanically checks the SKILL.md doc for:
  1. ```python blocks that fail compile()            -> real syntax errors
  2. ```python blocks that are not whole programs    -> incomplete fragments
  3. ```bash blocks using `python3 -c "..."`         -> quote/newline hazards
  4. loose row-count recipes                        -> Pattern RRRR regression

Exit codes: 0 = clean; 1 = findings.

Usage:
    python3 verify-doc-snippets.py [--path FILE] [--json]
"""
import argparse
import json
import os
import re
import sys

DEFAULT_PATH = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "SKILL.md")

# A snippet is only guaranteed runnable if it has an import or a def at the
# top level; fragments that start with an indented statement cannot compile
# standalone. Those are reported separately as FRAGMENT (usually benign).
TOP_LEVEL_START = re.compile(
    r'^\s*(import |from |def |class |@|for |while |if |with |try:|'
    r'[A-Za-z_][A-Za-z0-9_]*\s*=|print\(|assert |del |global |nonlocal )')

# The one row-count regex that is correct for Skill_Index.md pipe tables:
# anchor on "second cell is a path ending in .md".
STRICT_ROW_RE = r"\^\\\| \[\^\|\]\+\\\| \[\^\\s\|\]\+\\\.md\\s\\\+\\\|"

LOOSE_RECIPE_MARKERS = [
    re.compile(r"re\.match\(r'\^\\\| \[A-Za-z0-9\]'"),
    re.compile(r"re\.match\(r'\^\\\| \[a-z\]'"),
    re.compile(r"re\.match\(r'\^\\\| \[a-z0-9\]'"),
    re.compile(r"re\.match\(r'\^\\\| \[a-zA-Z\]'"),
    re.compile(r"re\.match\(r'\\\| \[a-z0-9\]'"),
    re.compile(r"re\.match\(r'\\\| \[a-z\]'"),
    re.compile(r"startswith\('\| '\)"),
]


def extract_blocks(text):
    """Return [(lang, start_line, code)] for every fenced block.

    Uses an explicit open/close state machine: a closing fence looks exactly
    like an opening fence with an empty language, so a naive scan would treat
    every closing fence as the start of a new block and silently skip the
    python ones.
    """
    lines = text.split('\n')
    blocks = []
    i = 0
    while i < len(lines):
        m = re.match(r'^```(\w*)\s*$', lines[i].strip())
        if not m:
            i += 1
            continue
        lang = m.group(1).lower()
        start = i + 1
        j = start
        while j < len(lines) and not re.match(r'^```\s*$', lines[j].strip()):
            j += 1
        blocks.append((lang, start + 1, '\n'.join(lines[start:j])))
        i = j + 1
    return blocks


def check_python(blocks):
    findings = []
    for lang, line, code in blocks:
        if lang != 'python':
            continue
        if not code.strip():
            continue
        try:
            compile(code, f'<snippet@{line}>', 'exec')
        except SyntaxError as e:
            first = code.split('\n')[max(0, (e.lineno or 1) - 1)]
            # A block that begins with an indented statement is a fragment,
            # not a real program: compile() fails on indentation, not syntax.
            if first[:1].isspace():
                findings.append({
                    'kind': 'FRAGMENT', 'line': line, 'msg': e.msg,
                    'excerpt': first.strip()[:120],
                })
            else:
                findings.append({
                    'kind': 'SYNTAX_ERROR', 'line': line, 'msg': e.msg,
                    'excerpt': first.strip()[:120],
                })
    return findings


def check_bash_quoting(blocks):
    """`python3 -c "..."` with a literal newline inside the quoted program."""
    findings = []
    for lang, line, code in blocks:
        if lang != 'bash':
            continue
        if 'python3 -c' not in code and 'python -c' not in code:
            continue
        # Find a split(' ... ') that spans a real newline.
        if re.search(r"split\('\s*\n\s*'\)", code):
            first = next(l for l in code.split('\n')
                         if 'python' in l and '-c' in l)
            findings.append({
                'kind': 'BASH_QUOTE_HAZARD', 'line': line,
                'msg': "python3 -c \"...\" contains a literal newline inside "
                       "split('...') -> unterminated string literal",
                'excerpt': first.strip()[:120],
            })
    return findings


def check_loose_recipes(blocks):
    """Pattern RRRR regression guard: loose row-count recipes must be gone.

    Only code inside fenced blocks is checked — prose that quotes the wrong
    pattern in order to warn about it is legitimate. A code line may opt out
    explicitly with the marker `nf-allow-loose` (used where the doc
    deliberately shows the broken form).
    """
    findings = []
    for lang, start_line, code in blocks:
        if lang not in ('python', 'bash'):
            continue
        for offset, line in enumerate(code.split('\n')):
            if 'nf-allow-loose' in line:
                continue
            for marker in LOOSE_RECIPE_MARKERS:
                if marker.search(line) and "'SKILL.md' in l" in line:
                    findings.append({
                        'kind': 'LOOSE_ROW_RECIPE', 'line': start_line + offset,
                        'msg': "loose row-count regex inflates the count by 1 "
                               "(Category Map row contains 'SKILL.md')",
                        'excerpt': line.strip()[:120],
                    })
                    break
    return findings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--path', default=DEFAULT_PATH)
    ap.add_argument('--json', action='store_true')
    args = ap.parse_args()

    if not os.path.exists(args.path):
        print(f'ERROR: not found: {args.path}')
        return 2

    text = open(args.path, encoding='utf-8').read()
    blocks = extract_blocks(text)

    py_blocks = [b for b in blocks if b[0] == 'python']
    findings = []
    findings += check_python(py_blocks)
    findings += check_bash_quoting(blocks)
    findings += check_loose_recipes(blocks)

    real = [f for f in findings if f['kind'] != 'FRAGMENT']

    if args.json:
        print(json.dumps({
            'path': args.path,
            'blocks_total': len(blocks),
            'python_blocks': len(py_blocks),
            'findings': findings,
            'real_findings': len(real),
        }, ensure_ascii=False, indent=2))
        return 1 if real else 0

    print('=' * 60)
    print('neat-freak doc snippet verification')
    print('=' * 60)
    print(f'  file:            {args.path}')
    print(f'  fenced blocks:   {len(blocks)} ({len(py_blocks)} python)')
    print(f'  findings:        {len(findings)} '
          f'({len(real)} real, {len(findings) - len(real)} fragment)')

    if findings:
        print()
        for f in findings:
            flag = '!!' if f['kind'] != 'FRAGMENT' else '..'
            print(f'  {flag} [{f["kind"]}] line {f["line"]}: {f["msg"]}')
            print(f'      {f["excerpt"]}')

    print()
    print(f'RESULT: {"FAIL" if real else "CLEAN"}')
    return 1 if real else 0


if __name__ == '__main__':
    sys.exit(main())
