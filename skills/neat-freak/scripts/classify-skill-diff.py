#!/usr/bin/env python3
"""Classify canonical<->workspace skills tree 'differ' files (Pattern TTT).

Usage: classify-skill-diff.py [CANON_ROOT] [WS_ROOT]
  Defaults: ~/.hermes/skills  and  ~/Documents/Agent/skills

For each file present in both trees with different content:
  - ws_superset:    every canonical non-empty line appears in workspace
                    (workspace strict superset -> mechanically syncable)
  - canon_superset: every workspace non-empty line appears in canonical
  - true_diverge:   both sides have unique lines (Pattern TTT -> human call)
Old-path markers (/home/pigo, /Users/pigo, C:\\Users) among unique lines hint
at stale branch state (run 48's synthesis-damage signature).
"""
import subprocess, os, re, sys

CANON = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/.hermes/skills')
WS = sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser('~/Documents/Agent/skills')
env = dict(os.environ, LC_ALL='C')
out = subprocess.run(['diff', '-rq', CANON + '/', WS + '/'],
                     capture_output=True, text=True, env=env).stdout
diffs = []
for line in out.splitlines():
    m = re.match(r'(?:Files|Binary files) (.*) and (.*) differ', line)
    if m:
        diffs.append((m.group(1), m.group(2)))
print('total differ:', len(diffs))

OLD = re.compile(r'/home/pigo|/Users/pigo|C:\\Users|C:/Users')

def nonempty(p):
    with open(p, encoding='utf-8', errors='replace') as f:
        return [l.strip() for l in f if l.strip()]

cats = {'ws_superset': [], 'canon_superset': [], 'true_diverge': [], 'other': []}
for a, b in diffs:
    ra = os.path.relpath(a, CANON)
    try:
        la, lb = nonempty(a), nonempty(b)
    except Exception as e:
        cats['other'].append((ra, repr(e)))
        continue
    sa, sb = set(la), set(lb)
    canon_only = [l for l in la if l not in sb]
    ws_only = [l for l in lb if l not in sa]
    old_cn = sum(1 for l in canon_only if OLD.search(l))
    old_ws = sum(1 for l in ws_only if OLD.search(l))
    if not canon_only and ws_only:
        cats['ws_superset'].append((ra, 'ws_only=%d old=%d' % (len(ws_only), old_ws)))
    elif not ws_only and canon_only:
        cats['canon_superset'].append((ra, 'canon_only=%d old=%d' % (len(canon_only), old_cn)))
    else:
        cats['true_diverge'].append((ra, 'cn_only=%d ws_only=%d old_cn=%d old_ws=%d'
                                     % (len(canon_only), len(ws_only), old_cn, old_ws)))

for k in ('ws_superset', 'canon_superset', 'true_diverge', 'other'):
    v = cats[k]
    print('== %s: %d' % (k, len(v)))
    for item in v:
        print('   ', item)
