#!/usr/bin/env python3
"""
Create a fresh fix worktree for an oncall incident.

The goal is to make the safe path the easy path:
- branch from the repo's base branch (auto-detected unless overridden),
- keep the operator's current checkout untouched,
- and print the chosen worktree path and branch so the skill can continue with
  validation and PR creation without guessing names.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path


def run(cmd: list[str], *, cwd: Path | None = None, capture: bool = False) -> str:
    """Run a git command and optionally return trimmed stdout."""

    result = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        check=True,
        text=True,
        capture_output=capture,
    )
    return result.stdout.strip() if capture else ""


def slugify(raw: str) -> str:
    """Normalize the incident slug so it is safe for both branches and paths."""

    slug = re.sub(r"[^a-z0-9]+", "-", raw.strip().lower()).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    if not slug:
        raise ValueError("incident slug must contain at least one letter or digit")
    return slug


def detect_base_branch(repo_root: Path) -> str | None:
    """Resolve the remote default branch (origin/HEAD), or None if unknown."""

    result = subprocess.run(
        ["git", "symbolic-ref", "--short", "refs/remotes/origin/HEAD"],
        cwd=str(repo_root),
        check=False,
        text=True,
        capture_output=True,
    )
    if result.returncode == 0 and result.stdout.strip():
        # symbolic-ref returns e.g. "origin/main"; strip the remote prefix.
        return result.stdout.strip().split("/", 1)[-1]
    return None


def unique_worktree_path(parent: Path, base_name: str) -> Path:
    """Avoid colliding with an existing worktree path by adding a numeric suffix."""

    candidate = parent / base_name
    counter = 2
    while candidate.exists():
        candidate = parent / f"{base_name}-{counter}"
        counter += 1
    return candidate


def branch_exists(repo_root: Path, branch_name: str) -> bool:
    """Refuse to create a branch twice, because that usually means stale state."""

    result = subprocess.run(
        ["git", "show-ref", "--verify", "--quiet", f"refs/heads/{branch_name}"],
        cwd=str(repo_root),
        check=False,
    )
    return result.returncode == 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Create an oncall incident worktree")
    parser.add_argument("slug", help="Short incident slug, e.g. duplicate-scenario-panic")
    parser.add_argument(
        "--repo-root",
        type=Path,
        help="Repo root. Defaults to the current git toplevel.",
    )
    parser.add_argument(
        "--base-branch",
        help="Remote base branch to branch from. Defaults to the repo's default branch.",
    )
    parser.add_argument(
        "--branch-prefix",
        default="first-responder",
        help="Prefix for the created branch name. Default: first-responder",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the chosen branch and path without creating the worktree.",
    )
    args = parser.parse_args()

    repo_root = args.repo_root
    if repo_root is None:
        repo_root = Path(run(["git", "rev-parse", "--show-toplevel"], capture=True))
    repo_root = repo_root.resolve()

    base_branch = args.base_branch or detect_base_branch(repo_root)
    if base_branch is None:
        # Guessing (e.g. assuming `main`) could silently branch a fix off the
        # wrong base; surface the gap so the operator decides.
        print(
            "error: could not derive the default branch from origin/HEAD; pass --base-branch",
            file=sys.stderr,
        )
        return 1

    slug = slugify(args.slug)
    # Tolerate a trailing slash in the prefix so `--branch-prefix acme/` does
    # not produce an invalid `acme//slug` ref.
    branch_name = f"{args.branch_prefix.rstrip('/')}/{slug}"
    repo_name = repo_root.name
    worktree_path = unique_worktree_path(repo_root.parent, f"{repo_name}-incident-{slug}")

    if branch_exists(repo_root, branch_name):
        print(f"error: local branch already exists: {branch_name}", file=sys.stderr)
        return 1

    if not args.dry_run:
        # Refresh the base branch first so the new worktree starts from an
        # explicit remote ref rather than whatever happens to be cached locally.
        run(["git", "fetch", "origin", base_branch], cwd=repo_root)
        run(
            [
                "git",
                "worktree",
                "add",
                "-b",
                branch_name,
                str(worktree_path),
                f"origin/{base_branch}",
            ],
            cwd=repo_root,
        )

    print(f"repo_root={repo_root}")
    print(f"base_branch={base_branch}")
    print(f"branch={branch_name}")
    print(f"worktree={worktree_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
