# neat-freak session — 2026-11-24 06:00 CST (run on /home/x)

## Phase results

| Phase | Result |
|---|---|
| 1 Vault git | clean work tree, 0/0 with origin, `fsck --full` silent (last filing run a76f0c55a at ~00:00 today already committed+pushed) |
| 2 Memory | P0/P2 byte-identical; P1 diverges **by design** (Pattern MMMM two-host side-by-side) — canonical got 11-24 /home/x re-verification note added, repo copy untouched (its 11-22 note already covers /home/x) |
| 3 Skills | sync-check CLEAN; skill-index-check ALL CLEAN (760 三口徑, RRR semantic 0/760); collision 83 AMBIG groups unchanged; cron-declared skills 1/1 resolvable (`neat-freak`, UNRESOLVABLE=[]) |
| 4 Cron output | max 50 files (fb1b5c5151aa) — far under 500, no cleanup |
| 5 Backup | `hermes_2026-11-24_030039.tar.gz` (464MB, 25,017 entries) — spot-check confirmed `.env` + `profiles/analysis/.env` + `Documents/.env` + config + auth + neat-freak SKILL.md all inside |

## New fixes this run

1. **`scripts/mojibake-repair.py` was missing on this host** (referenced 3× in
   SKILL.md, absent from canonical + workspace scripts/ on /home/x — the
   2026-11-18 run that created it ran on the other host / under a different tree).
   Re-implemented per Pattern KKKK spec: fence-aware + inline-code-protected +
   encoding-only ftfy config + badness-drop & CJK-rise gate.
   - Negative test: injected latin-1 mojibake file → detected dry-run, repaired
     prose line, fence content untouched, exit 1. Re-run clean → exit 0.
   - Fixed own import bug: `from ftfy import badness` returns the *module*
     (`ftfy.badness` is a submodule) → TypeError. Use
     `from ftfy.badness import badness`.
2. **Gate false-positive calibration**: first live scan flagged 67/11,776 files;
   inspection showed the two repairable ones are *real* mojibake
   (`å’Œ`→`和` in research-to-diagram/README.md ×2, `â€"`→`—` in
   ppt-master-v2_revived charts README) — repaired with --apply (3 lines).
   Remaining 65 files: badness>0 but zero safe repairs = CJK-punctuation
   false positives (Pattern OOO appendix). `process_file()` now returns False
   for those; live scan exits 0.
3. **Agent repo dangling tree** `72523f104` cleared via
   `reflog expire --expire=now --all` + `gc --prune=now`, `fsck --full` now
   silent, `count-objects` count=0 (Pattern EEE/KKK).
4. **`__pycache__` sweep**: 6 dirs removed across both skill trees.
   ⚠️ Trap hit: `diff -rq … | grep "differ"` returns 0 under Chinese locale
   (diff prints 「不同」). Always prefix `LC_ALL=C` for script/grep parsing of
   git/diff output on this host.
5. canonical↔workspace divergent files = **35** (11-21 recorded 34; net stable
   once mojibake fixes are counted). Superset test: 0 safely syncable — all are
   Pattern TTT true divergences (x-note platform migration, Readme.md
   generated-vs-authored purpose). Left for Pigo ruling, unchanged.
6. Curator ledger: 53 category-qualified patches since 11-21 (Pattern VVV
   recurrence engine still active) but collision count unchanged at 83 — no new
   same-name groups appeared this window.

## Decision needed (unchanged backlog)
- 83 AMBIG same-name groups (mined list in `skill-collision-check.py` output).
- 35 canonical↔workspace true divergences (x-note / Readme.md family).
- Vault-side: 04_AI-Engineering-Tools vs 08-Learning dual track + X-Notes
  filing authority (from 11-24 00:00 run notes).
