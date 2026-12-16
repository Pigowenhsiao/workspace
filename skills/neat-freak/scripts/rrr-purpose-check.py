#!/usr/bin/env python3
"""RRR semantic check: Skill_Index purpose cell vs SKILL.md frontmatter description."""
import os, re, sys
import yaml

ROW = re.compile(r'^\| [^|]+\| ([^\s|]+\.md)\s+\|')
ROOT = os.path.expanduser('~/Documents/Agent')

def norm(s):
    s = re.sub(r'[*_`>#\\]', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

idx = open(os.path.join(ROOT, 'docs/Skill_Index.md'), encoding='utf-8').read().splitlines()
checked = mism = 0
examples = []
for line in idx:
    m = ROW.match(line)
    if not m:
        continue
    rel = m.group(1).strip()
    full = os.path.join(ROOT, rel)
    if not os.path.exists(full):
        continue
    raw = open(full, encoding='utf-8', errors='replace').read()
    if not raw.startswith('---'):
        continue
    try:
        fm = yaml.safe_load(raw.split('---', 2)[1]) or {}
    except Exception:
        continue
    desc = fm.get('description') or ''
    if isinstance(desc, list):
        desc = ' '.join(str(x) for x in desc)
    cells = re.split(r'(?<!\\)\|', line.strip().strip('|'))
    if len(cells) < 3:
        continue
    purpose = cells[2].strip()
    checked += 1
    d, p = norm(str(desc)), norm(purpose)
    if not d or not p:
        continue
    # lenient: purpose may be a summary; pass if either contains the other's head
    if d[:50] in p or p[:50] in d:
        continue
    mism += 1
    if len(examples) < 8:
        examples.append((rel, d[:70], p[:70]))

print(f'checked={checked} mismatches={mism}')
for rel, d, p in examples:
    print('---', rel)
    print('  fm :', d)
    print('  idx:', p)
