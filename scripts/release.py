#!/usr/bin/env python3
"""Tag a dated release of the current main: YYYY-MM-DD, then YYYY-MM-DD.2, .3 … the same day.

Dry run by default; --publish creates and pushes the annotated tag and a GitHub release
with generated notes. Re-running --publish completes an interrupted push or release while
HEAD still carries the tag; delete a stale unpushed tag before releasing a newer main.
After the GitHub release, --publish starts the manual "Publish GitHub Pages" workflow on
main, which equals the tagged commit. Apply any new Supabase migration before publishing
(see docs/operations.md).
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

CHECKS: tuple[str, ...] = ("npm run check",)
TAG = re.compile(r"^(\d{4}-\d{2}-\d{2})(?:\.(\d+))?$")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout.strip()


def next_tag(day: str, existing: list[str]) -> str:
    numbers = [int(match[2] or 1) for tag in existing if (match := TAG.match(tag)) and match[1] == day]
    return day if not numbers else f"{day}.{max(numbers) + 1}"


def head_tag() -> str | None:
    return next((tag for tag in git("tag", "--points-at", "HEAD").split() if TAG.match(tag)), None)


def preflight() -> None:
    if not CHECKS:
        sys.exit("Release refused: CHECKS is empty; set this repository's checks in scripts/release.py")
    git("fetch", "--quiet", "--tags", "origin", "main")
    problems = []
    if git("branch", "--show-current") != "main":
        problems.append("not on main")
    if git("status", "--porcelain"):
        problems.append("working tree not clean")
    if git("rev-parse", "HEAD") != git("rev-parse", "origin/main"):
        problems.append("main differs from origin/main")
    if problems:
        sys.exit("Release refused: " + "; ".join(problems))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish", action="store_true", help="create and push the tag and GitHub release")
    arguments = parser.parse_args()
    os.chdir(Path(__file__).resolve().parents[1])
    preflight()
    existing = head_tag()
    if existing and not arguments.publish:
        print(f"HEAD is already tagged {existing}; --publish completes a missing push or GitHub release")
        return
    for check in CHECKS:
        subprocess.run(check, shell=True, check=True)
    today = datetime.now(ZoneInfo("Europe/Berlin")).date().isoformat()
    tag = existing or next_tag(today, git("tag", "--list").split())
    print(f"release {tag} at {git('rev-parse', '--short', 'HEAD')}")
    if arguments.publish:
        if not existing:
            git("tag", "--annotate", tag, "--message", f"Release {tag}")
        git("push", "--quiet", "origin", tag)
        if subprocess.run(["gh", "release", "view", tag], capture_output=True).returncode != 0:
            subprocess.run(["gh", "release", "create", tag, "--title", tag, "--generate-notes", "--verify-tag"], check=True)
        subprocess.run(["gh", "workflow", "run", "pages.yml", "--ref", "main"], check=True)
        print("Publish GitHub Pages started; follow it with: gh run list --workflow pages.yml")


if __name__ == "__main__":
    main()
