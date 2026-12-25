#!/usr/bin/env python3
"""Shared helpers for the skill validator and packager.

One copy of the rules both scripts depend on, so the packager cannot ship files
the validator never inspected:

  * the skill's name and the packaging exclusion rules (`is_packaged`),
  * directory walking that never silently skips anything (`walk_files`),
  * repo-relative labels and the `<script> [skill]` CLI front end.

Standard library only, so CI needs no install step.
"""

from __future__ import annotations

import argparse
import fnmatch
import os
import sys
from pathlib import Path
from typing import Callable

# The skill's own folder. SKILL.md and its tooling live side by side here.
REPO_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_SKILL = "."
SKILL_FILENAME = "SKILL.md"

# A skill's `name` normally matches its folder. This one is published from a
# folder called `claude-delegate`, but the Skills API rejects names containing
# "claude", so the skill itself stays `delegate`.
FOLDER_SKILL_NAMES = {"claude-delegate": "delegate"}

# What never goes into a `.skill`: caches at any depth, plus the development
# files that sit beside SKILL.md at the skill root.
EXCLUDED_DIRS = {"__pycache__", "node_modules"}
ROOT_EXCLUDED_DIRS = {"dist", "evals", "scripts", "tests"}
ROOT_EXCLUDED_FILES = {"CHANGELOG.md", "LICENSE", "README.md", "install.sh"}
EXCLUDED_FILES = {".DS_Store"}
EXCLUDED_FILE_GLOBS = {"*.pyc"}


def skill_name(skill_dir: Path) -> str:
    """The `name` a skill in skill_dir must declare."""
    return FOLDER_SKILL_NAMES.get(skill_dir.name, skill_dir.name)


def is_packaged(rel_path: Path) -> bool:
    """True if rel_path (relative to the skill root) ends up in a `.skill`."""
    dir_parts = rel_path.parts[:-1]
    if any(part in EXCLUDED_DIRS for part in dir_parts):
        return False
    if dir_parts and dir_parts[0] in ROOT_EXCLUDED_DIRS:
        return False
    if not dir_parts and rel_path.name in ROOT_EXCLUDED_FILES:
        return False
    if rel_path.name in EXCLUDED_FILES:
        return False
    return not any(fnmatch.fnmatch(rel_path.name, pattern) for pattern in EXCLUDED_FILE_GLOBS)


def walk_files(root: Path, on_error: Callable[[OSError], None]) -> list[Path]:
    """List every file and symlink under root.

    Path.rglob swallows permission errors, which would let a check pass, or a
    package ship, without the files it could not see. Symlinked directories are
    listed (not followed) so the packager can refuse them.
    """
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root, onerror=on_error):
        parent = Path(dirpath)
        found.extend(parent / name for name in filenames)
        found.extend(parent / name for name in dirnames if (parent / name).is_symlink())
    return found


def rel_to_repo(path: Path, repo_root: Path | None = None) -> Path:
    """Path relative to repo_root for use in messages, or path itself."""
    try:
        return path.relative_to(repo_root or REPO_ROOT)
    except ValueError:
        return path


def build_parser(doc: str | None) -> argparse.ArgumentParser:
    """Argument parser with the `[skill]` positional both scripts accept."""
    summary = doc.splitlines()[0] if doc else None
    parser = argparse.ArgumentParser(description=summary)
    parser.add_argument("skill", nargs="?", default=DEFAULT_SKILL, help="skill directory")
    return parser


def resolve_skill_dir(skill: str) -> Path | None:
    """Resolve a `skill` argument against the repo root, or report and fail."""
    skill_dir = (REPO_ROOT / skill).resolve()
    if not skill_dir.is_dir():
        print(f"error: {skill_dir} is not a directory", file=sys.stderr)
        return None
    return skill_dir
