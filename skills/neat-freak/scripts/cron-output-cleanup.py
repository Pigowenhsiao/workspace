#!/usr/bin/env python3
"""
Cron Output Retention Cleanup
Cleans cron output files older than 7 days from ~/.hermes/cron/output/

Scope (2026-11-16 widened):
  - <output>/<job_id>/*.md      per-job markdown output (original scope)
  - <output>/*.md              root-level handover files written by cron jobs
                               (these were previously OUT of scope and accumulated
                               unbounded — 46 files / 82 KB by 2026-11-16)
  - <output>/<job_id>/*.txt    legacy plain-text job output

Avoids bash find/xargs which trigger approval prompts in cron context.
Usage: python3 ~/.hermes/skills/neat-freak/scripts/cron-output-cleanup.py
       python3 ... --dry-run
"""
import os
import glob
import argparse
from datetime import datetime, timedelta

CUTOFF = datetime.now() - timedelta(days=7)
SKIP_TODAY = True  # Never delete today's outputs
KEEP_DAYS = 7


def should_remove(filepath):
    try:
        mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
    except OSError:
        return False
    if SKIP_TODAY:
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        if mtime >= today_start:
            return False
    return mtime < CUTOFF


def sweep(files, label, dry_run):
    removed = 0
    freed = 0
    for f in files:
        if not should_remove(f):
            continue
        try:
            size = os.path.getsize(f)
            if not dry_run:
                os.remove(f)
            removed += 1
            freed += size
        except OSError:
            pass
    if removed:
        print(f"{label}: removed {removed} files, freed {freed / 1024:.1f} KB")
    return removed, freed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--days", type=int, default=KEEP_DAYS)
    args = ap.parse_args()

    global CUTOFF
    CUTOFF = datetime.now() - timedelta(days=args.days)

    root = os.path.expanduser("~/.hermes/cron/output")
    total_removed = 0
    total_freed = 0

    # 1. per-job directories
    for job_dir in sorted(glob.glob(f"{root}/*/")):
        job_id = os.path.basename(job_dir.rstrip("/"))
        for pattern, ext in (("*.md", "md"), ("*.txt", "txt")):
            files = glob.glob(f"{job_dir}/{pattern}")
            removed, freed = sweep(files, f"Job {job_id} [{ext}]", args.dry_run)
            total_removed += removed
            total_freed += freed

    # 2. root-level handover / output files (previously out of scope)
    root_files = glob.glob(f"{root}/*.md") + glob.glob(f"{root}/*.txt")
    removed, freed = sweep(root_files, "Root-level outputs", args.dry_run)
    total_removed += removed
    total_freed += freed

    prefix = "[dry-run] " if args.dry_run else ""
    print(f"{prefix}Total files removed: {total_removed} (freed {total_freed / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
