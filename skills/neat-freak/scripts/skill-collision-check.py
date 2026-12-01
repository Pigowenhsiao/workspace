#!/usr/bin/env python3
"""
Skill Name Collision Guard

Detects same-tier duplicate `SKILL.md` frontmatter names with different file contents, which make Hermes refuse bare-name resolution. A cron is affected only when its explicit `skills` or `skill` binding includes that name; otherwise the collision may affect manual lookup without affecting scheduled jobs. A successful job status alone does not prove that its bound skill loaded.

The loader only auto-resolves when the same-root copies are byte-identical
(provably_same_skill), so an identical pair is NOT reported as a resolver ambiguity.
This check diagnoses name resolution only; before moving or merging a candidate,
compare its complete directory manifest because support files may still differ.

Usage:
    python3 ~/.hermes/skills/neat-freak/scripts/skill-collision-check.py
    python3 ... --root /home/pigo/.hermes/skills
    python3 ... --json

Exit codes:
    0 = no ambiguous collision (identical same-name copies are tolerated)
    1 = at least one ambiguous collision found (resolver risk; cron impact requires a matching explicit skill binding)

Must be run with the Hermes venv python when it needs the loader:
    ~/.hermes/hermes-agent/.venv/bin/python
"""
import argparse
import hashlib
import json
import os
import re
import sys
from collections import defaultdict

DEFAULT_ROOT = os.path.expanduser("~/.hermes/skills")

# Directories the loader never scans (mirrors agent/skill_utils.EXCLUDED_SKILL_DIRS)
EXCLUDED_PARTS = {
    ".git", ".github", ".hub", ".archive", ".curator_backups", ".locks",
    ".venv", "venv", "node_modules", "site-packages", "__pycache__",
    ".tox", ".nox", ".pytest_cache", ".mypy_cache", ".ruff_cache",
}

# Progressive-disclosure support dirs inside a skill package
SUPPORT_PARTS = {"references", "templates", "assets", "scripts"}

NAME_RE = re.compile(r"^name:\s*[\"']?([^\"'\n]+)", re.M)


def sha(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def declared_name(skill_md: str) -> str:
    try:
        head = open(skill_md, encoding="utf-8", errors="replace").read(4096)
    except OSError:
        return ""
    m = NAME_RE.search(head)
    return m.group(1).strip() if m else ""


def collect(root: str):
    """Return {name: [(skill_md_path, digest), ...]} for every SKILL.md under root.

    The loader (tools/skills_tool.locate_skill) compares only the SKILL.md
    content when it decides whether two same-name copies are the same skill
    (agent.skill_utils.provably_same_skill). A differing ``references/`` or
    ``scripts/`` payload does NOT create ambiguity, so it must not be counted
    here — otherwise the report overstates the risk.
    """
    by_name = defaultdict(list)
    for dirpath, dirnames, filenames in os.walk(root):
        parts = set(dirpath.split(os.sep))
        if parts & EXCLUDED_PARTS:
            dirnames[:] = []
            continue
        if "SKILL.md" not in filenames:
            continue
        # a SKILL.md inside a support dir of another skill is not a standalone skill
        parent = os.path.basename(dirpath)
        if parent in SUPPORT_PARTS:
            continue
        skill_md = os.path.join(dirpath, "SKILL.md")
        name = declared_name(skill_md) or os.path.basename(dirpath)
        try:
            digest = sha(skill_md)
        except OSError:
            continue
        by_name[name].append((skill_md, digest))
    return by_name


def mtime_of(skill_md: str) -> int:
    try:
        return int(os.path.getmtime(skill_md))
    except OSError:
        return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=DEFAULT_ROOT)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    root = os.path.expanduser(args.root)
    if not os.path.isdir(root):
        print(f"skills root not found: {root}")
        return 1

    by_name = collect(root)
    groups = {n: v for n, v in by_name.items() if len(v) > 1}

    ambiguous = []
    identical = []
    for name, entries in sorted(groups.items()):
        digests = {d for _, d in entries}
        if len(digests) == 1:
            identical.append(name)
        else:
            ambiguous.append((name, entries))

    if args.json:
        print(json.dumps({
            "root": root,
            "unique_names": len(by_name),
            "collision_groups": len(groups),
            "ambiguous": [{"name": n, "paths": [p for p, _ in e]} for n, e in ambiguous],
            "identical_copies": identical,
        }, ensure_ascii=False, indent=2))
    else:
        print(f"skills root: {root}")
        print(f"unique skill names: {len(by_name)}")
        print(f"same-name groups: {len(groups)}")
        print(f"identical SKILL.md groups (loader auto-resolves): {len(identical)}")
        print(f"AMBIGUOUS groups (loader refuses to guess): {len(ambiguous)}")
        for name, entries in ambiguous:
            ordered = sorted(entries, key=lambda e: mtime_of(e[0]))
            newest = ordered[-1][0]
            print(f"  AMBIG  {name}")
            for path, _ in ordered:
                mark = "  <- newest" if path == newest else ""
                print(f"          {path}{mark}")

    if ambiguous:
        print("")
        print("Next steps (read-only until Pigo approves an exact archive plan):")
        print("  1. Check explicit cron skills/skill bindings and skills.auto_load; a collision is not automatically a cron failure.")
        print("  2. Compare complete candidate directory manifests before judging a copy stale; this scanner hashes SKILL.md only.")
        print("  3. Test bare and root-relative names with skill_view; do not infer resolution from this scan alone.")
        print("  4. Never delete skills; propose an exact reversible move to .archive preserving source-relative paths, then obtain Pigo approval.")
        print("  5. After an approved move, re-run this scan and verify the affected bare/path-qualified lookups.")

    return 1 if ambiguous else 0


if __name__ == "__main__":
    sys.exit(main())
