#!/usr/bin/env python3
"""
sync-check.py — Verify neat-freak canonical vs workspace sync copy integrity.

Runs in ~1s, replaces the manual 5-step ls/diff inspection.
Exit codes: 0 = clean, 1 = drift detected, 2 = error.

Usage:
    python3 sync-check.py
"""

import os
import re
import sys
import subprocess
from pathlib import Path

def get_files(dir_path):
    """Return sorted list of relative file paths under dir_path, recursive."""
    files = []
    for root, _, filenames in os.walk(dir_path):
        for f in filenames:
            rel = Path(root).relative_to(dir_path)
            files.append(str(rel / f) if str(rel) != '.' else f)
    return sorted(files)

def get_dirs(dir_path):
    """Return sorted list of immediate subdirectories."""
    try:
        return sorted([d.name for d in Path(dir_path).iterdir() if d.is_dir()])
    except FileNotFoundError:
        return []

# Backup artifacts are excluded from file-set comparisons (both sides).
BACKUP_RE = re.compile(r"(\.bak($|[._-])|\.orig$|~$|\.swp$)", re.IGNORECASE)


def git_tracked(path: Path, rel: str) -> bool:
    """True if `rel` is tracked in the git repo containing `path`.

    Pattern S / Z: a file that exists only in the workspace copy but IS tracked by
    git is upstream's legitimate expansion (origin/main grew it), NOT pollution.
    Only files that git does not track are candidates for removal.
    """
    repo = path
    # walk up to the nearest repo root
    while repo != repo.parent and not (repo / ".git").exists():
        repo = repo.parent
    if not (repo / ".git").exists():
        return False
    # rel must be relative to the REPO ROOT, not to the file's own directory
    try:
        rel_to_repo = str(path.resolve().relative_to(repo.resolve()))
    except ValueError:
        rel_to_repo = rel
    import subprocess
    try:
        r = subprocess.run(
            ["git", "-C", str(repo), "ls-files", "--error-unmatch", "--", rel_to_repo],
            capture_output=True, text=True,
            env=dict(os.environ, LC_ALL="C"))
        return r.returncode == 0
    except OSError:
        return False

def canonical_dir():
    return Path.home() / ".hermes" / "skills" / "neat-freak"

def openclaw_workspace_dir():
    """The OpenClaw agent workspace (a *different* tree from the Agent repo).

    OpenClaw keeps its own copy of the skill under ~/.openclaw/workspace/skills/,
    plus a repo-root mirror at ~/.openclaw/workspace/neat-freak/SKILL.md.

    Pattern FFFFF (2026-12-09): the repo-root mirror of the OpenClaw workspace was
    the FIFTH copy of SKILL.md and NO checker had ever looked at it -- it silently
    fell 44 lines behind. Fixing the copy is not enough; the checker must cover
    the path, or the next divergence goes unnoticed again.
    """
    return Path(os.environ.get(
        "OPENCLAW_WORKSPACE_DIR", str(Path.home() / ".openclaw" / "workspace")))

def openclaw_root_copy():
    """OpenClaw workspace repo-root mirror: <oc-ws>/neat-freak/SKILL.md.

    The fifth copy. Covered by sync-check.py only as of 2026-12-10.
    """
    return openclaw_workspace_dir() / "neat-freak" / "SKILL.md"

def workspace_dir():
    # Default workspace for OpenClaw; override via WORKSPACE_DIR env var
    return Path(os.environ.get("WORKSPACE_DIR", str(Path.home() / "Documents" / "Agent" / "skills" / "neat-freak")))

def workspace_root_dir():
    """Repo root of the Agent workspace (parent of the skills/ dir)."""
    return Path(os.environ.get("WORKSPACE_ROOT", str(Path.home() / "Documents" / "Agent")))

def repo_root_copy():
    """The second, easily-forgotten copy of SKILL.md at <workspace-root>/neat-freak/SKILL.md.

    This copy is NOT covered by the canonical-vs-workspace directory comparison above
    (it lives outside skills/neat-freak/). It has silently fallen behind canonical
    three times (2026-10-27, 2026-10-29a, 2026-10-29b) precisely because no check
    looked at it. See session reference 2026-10-29b.
    """
    return workspace_root_dir() / "neat-freak" / "SKILL.md"

def check_pycache(dir_path, label):
    """Check for __pycache__ directories under dir_path."""
    issues = []
    for root, dirs, _ in os.walk(dir_path):
        if "__pycache__" in dirs:
            issues.append(str(Path(root) / "__pycache__"))
    return issues

def run():
    canonical = canonical_dir()
    workspace = workspace_dir()

    errors = []
    pycache_issues = []
    missing_in_ws = []
    extra_in_ws = []
    dir_mismatch = []

    # --- Directory structure check ---
    canonical_subdirs = get_dirs(canonical)
    workspace_subdirs = get_dirs(workspace)

    for d in set(canonical_subdirs + workspace_subdirs):
        in_canonical = d in canonical_subdirs
        in_workspace = d in workspace_subdirs
        if in_canonical and not in_workspace:
            missing_in_ws.append(d)
        elif in_workspace and not in_canonical:
            extra_in_ws.append(d)

    # --- Per-directory file comparison ---
    for subdir in sorted(set(canonical_subdirs)):
        canonical_sub = canonical / subdir
        workspace_sub = workspace / subdir
        canonical_files = get_files(canonical_sub)
        workspace_files = get_files(workspace_sub)

        for f in canonical_files:
            if f not in workspace_files:
                missing_in_ws.append(f"{subdir}/{f}")
        for f in workspace_files:
            if f not in canonical_files:
                extra_in_ws.append(f"{subdir}/{f}")

    # --- Top-level file comparison (canonical vs workspace copy) ---
    # get_dirs()/the per-subdir loop only compare files INSIDE subdirectories.
    # A file sitting at the top level of the skill dir (e.g. SKILL.md) is compared
    # by content_consistency below, but a top-level file that exists in canonical
    # and is MISSING from the workspace copy was never reported at all -- which is
    # exactly how SKILL.md.bak-20261110 stayed canonical-only for a month.
    content_drift = []
    top_level_missing = []
    top_level_extra = []
    top_level_extra_untracked = []
    if canonical.exists() and workspace.exists():
        # Backup artifacts (*.bak*, *.orig, *~) are NOT content to sync. A stale
        # backup sitting in canonical would otherwise report MISSING forever,
        # training readers to ignore the checker. They are excluded from the
        # comparison on BOTH sides.
        canonical_top = {p.name for p in canonical.iterdir()
                         if p.is_file() and not BACKUP_RE.search(p.name)}
        workspace_top = {p.name for p in workspace.iterdir()
                         if p.is_file() and not BACKUP_RE.search(p.name)}
        top_level_missing = sorted(canonical_top - workspace_top)
        for name in sorted(workspace_top - canonical_top):
            if git_tracked(workspace / name, name):
                top_level_extra.append(name)          # upstream-tracked: legitimate
            else:
                top_level_extra_untracked.append(name)  # real pollution candidate
                content_drift.append(f"untracked top-level file in workspace: {name}")

    # --- __pycache__ check ---
    if workspace.exists():
        pycache_issues.extend(check_pycache(workspace, "workspace"))

    # --- Content consistency check (canonical vs skills/neat-freak copy) ---
    # sync-check.py historically only compared *existence*, never *content*, so a
    # stale-but-present file passed as "clean" (Pattern H item 9, Pattern AAA).
    content_drift = []
    if canonical.exists() and workspace.exists():
        for f in get_files(canonical):
            c_path = canonical / f
            w_path = workspace / f
            if not w_path.exists():
                continue
            try:
                if c_path.read_bytes() != w_path.read_bytes():
                    content_drift.append(f)
            except OSError:
                content_drift.append(f)

    # --- Repo-root copy check (canonical vs <workspace-root>/neat-freak/SKILL.md) ---
    repo_root_status = None
    rr = repo_root_copy()
    canon_skill = canonical / "SKILL.md"
    if rr.exists() and canon_skill.exists():
        try:
            if rr.read_bytes() == canon_skill.read_bytes():
                repo_root_status = "in sync ✓"
            else:
                c_lines = len(canon_skill.read_text(encoding="utf-8", errors="replace").splitlines())
                r_lines = len(rr.read_text(encoding="utf-8", errors="replace").splitlines())
                repo_root_status = (f"STALE — canonical {c_lines} lines vs repo-root copy {r_lines} lines")
                content_drift.append("neat-freak/SKILL.md (repo-root copy)")
        except OSError as e:
            repo_root_status = f"unreadable: {e}"
    elif canon_skill.exists() and not rr.exists():
        repo_root_status = "MISSING — no repo-root copy present"
    else:
        repo_root_status = "not applicable"

    # --- OpenClaw workspace copies (Pattern FFFFF: the 5th copy was never checked) ---
    oc_ws = openclaw_workspace_dir()
    oc_ws_skill = oc_ws / "skills" / "neat-freak"
    oc_root_skill = openclaw_root_copy()
    canon_skill_bytes = None
    if canonical.exists() and (canonical / "SKILL.md").exists():
        canon_skill_bytes = (canonical / "SKILL.md").read_bytes()

    oc_copies = []
    for label, path in (("skills/neat-freak/SKILL.md", oc_ws_skill / "SKILL.md"),
                        ("neat-freak/SKILL.md (repo-root mirror)", oc_root_skill)):
        if not path.exists():
            oc_copies.append((label, str(path), "MISSING"))
            content_drift.append(f"openclaw-workspace {label}")
        elif canon_skill_bytes is not None and path.read_bytes() != canon_skill_bytes:
            c_lines = len(canon_skill_bytes.decode("utf-8", "replace").splitlines())
            r_lines = len(path.read_text(encoding="utf-8", errors="replace").splitlines())
            oc_copies.append((label, str(path), f"STALE — canonical {c_lines} lines vs copy {r_lines} lines"))
            content_drift.append(f"openclaw-workspace {label}")
        else:
            oc_copies.append((label, str(path), "in sync ✓"))

    # --- Report ---
    print("=== Canonical:", canonical)
    print("=== Workspace:", workspace)
    print()
    print("--- Directory structure ---")
    if missing_in_ws:
        print(f"  MISSING in workspace ({len(missing_in_ws)}):")
        for f in missing_in_ws:
            print(f"    - {f}")
    else:
        print("  All canonical subdirs/files present in workspace ✓")

    if extra_in_ws:
        print(f"  EXTRA in workspace ({len(extra_in_ws)}):")
        for f in extra_in_ws:
            print(f"    + {f}")
    else:
        print("  No extra files in workspace ✓")

    print()
    print("--- Content consistency (canonical vs workspace copy) ---")
    if content_drift:
        print(f"  CONTENT DIFFERS ({len(content_drift)}):")
        for f in content_drift:
            print(f"    ! {f}")
        print("  → sync with: cp <canonical>/<file> <workspace>/<file>")
    else:
        print("  All files byte-identical ✓")

    print()
    print("--- Repo-root copy (<workspace-root>/neat-freak/SKILL.md) ---")
    print(f"  {repo_root_status}")

    print()
    print("--- Top-level files (canonical vs workspace copy) ---")
    if top_level_extra:
        print(f"  EXTRA in workspace, git-tracked upstream content ({len(top_level_extra)}) — OK:")
        for f in top_level_extra:
            print(f"    + {f}")
    else:
        print("  No extra top-level files in workspace ✓")
    if top_level_extra_untracked:
        print(f"  EXTRA in workspace, NOT tracked by git ({len(top_level_extra_untracked)}) — pollution:")
        for f in top_level_extra_untracked:
            print(f"    ! {f}")
    if top_level_missing:
        print(f"  MISSING in workspace ({len(top_level_missing)}):")
        for f in top_level_missing:
            print(f"    - {f}")
    else:
        print("  All canonical top-level files present in workspace ✓")

    print()
    print("--- OpenClaw workspace copies (Pattern FFFFF: the 5th copy) ---")
    for label, path, status in oc_copies:
        print(f"  {status} — {label}")
        print(f"      {path}")

    print()
    print("--- __pycache__ check ---")
    if pycache_issues:
        print(f"  FOUND ({len(pycache_issues)}):")
        for p in pycache_issues:
            print(f"    ! {p}")
    else:
        print("  Clean ✓")

    has_issues = bool(missing_in_ws or extra_in_ws or pycache_issues or content_drift)
    print()
    if has_issues:
        print("RESULT: DRIFT DETECTED")
        return 1
    else:
        print("RESULT: CLEAN")
        return 0

if __name__ == "__main__":
    sys.exit(run())
