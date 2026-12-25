#!/usr/bin/env python3
"""Package the skill into a distributable `.skill` file.

A `.skill` is a zip archive whose entries are rooted at the skill folder name
(`delegate/SKILL.md`, ...). Upload it to your Claude account under
Settings -> Capabilities -> Skills, or hand it to an org owner to provision
organization-wide.

Development files at the skill root (`evals/`, `scripts/`, `tests/`, `dist/`,
README and friends) are left out, as are `__pycache__`, `node_modules`, `*.pyc`,
and `.DS_Store` at any depth. Symlinks are refused.

Output is byte-reproducible: entries are sorted and timestamps fixed, so an
unchanged skill always produces an identical archive.

Usage:
    python3 scripts/package_skill.py                   # -> dist/delegate.skill
    python3 scripts/package_skill.py --out-dir build
    python3 scripts/package_skill.py . --out-dir dist
"""

from __future__ import annotations

import os
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from skill_common import (  # noqa: E402
    REPO_ROOT,
    SKILL_FILENAME,
    build_parser,
    is_packaged,
    rel_to_repo,
    resolve_skill_dir,
    skill_name,
    walk_files,
)
from validate_skill import validate  # noqa: E402

# Fixed timestamp for reproducible archives (zip epoch starts at 1980).
FIXED_DATE_TIME = (1980, 1, 1, 0, 0, 0)


def should_exclude(arcname: Path) -> bool:
    """Decide exclusion from an arcname rooted at the skill name."""
    return not is_packaged(Path(*arcname.parts[1:]))


def _raise(exc: OSError) -> None:
    raise exc


def package(skill_dir: Path, out_dir: Path, *, quiet: bool = False) -> Path:
    """Package skill_dir into out_dir/<name>.skill. Returns the archive path."""
    skill_dir = skill_dir.resolve()
    if not (skill_dir / SKILL_FILENAME).is_file():
        raise FileNotFoundError(f"{skill_dir}/{SKILL_FILENAME} not found")

    # Package only what would survive upload — catch problems here rather than
    # shipping an artifact guaranteed to be rejected.
    report = validate(skill_dir, for_upload=True)
    if not report.ok:
        report.render()
        raise ValueError(f"validation failed with {len(report.errors)} error(s)")

    name = skill_name(skill_dir)
    members: list[tuple[Path, Path]] = []
    for path in sorted(walk_files(skill_dir, _raise)):
        rel = path.relative_to(skill_dir)
        arcname = Path(name) / rel
        # A symlinked directory is judged as a directory, so that a link named
        # like an excluded one (e.g. `evals`) is still just skipped.
        probe = arcname / "_" if path.is_symlink() and path.is_dir() else arcname
        if should_exclude(probe):
            if not quiet:
                print(f"  skipped: {arcname}")
            continue
        # A symlink would be followed and its *target's* bytes embedded in a
        # shareable archive — an easy way to ship a host file. Refuse rather
        # than silently drop it, so the omission is never a surprise.
        if path.is_symlink():
            raise ValueError(
                f"{arcname} is a symlink; refusing to package (it would embed the "
                "target's contents). Replace it with a regular file or remove it."
            )
        members.append((path, arcname))

    if not members:
        raise ValueError("nothing to package")

    out_dir.mkdir(parents=True, exist_ok=True)
    archive = out_dir / f"{name}.skill"

    # Build beside the target and swap in only once verify() passes, so a
    # failure never leaves a half-written or invalid .skill behind.
    staged = archive.with_name(f"{archive.name}.tmp")
    try:
        with zipfile.ZipFile(staged, "w", zipfile.ZIP_DEFLATED) as zf:
            for path, arcname in members:
                info = zipfile.ZipInfo(arcname.as_posix(), date_time=FIXED_DATE_TIME)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                zf.writestr(info, path.read_bytes())
                if not quiet:
                    print(f"  added:   {arcname}")

        verify(staged, name, label=archive.name)
        os.replace(staged, archive)
    except BaseException:
        staged.unlink(missing_ok=True)
        raise

    return archive


def verify(archive: Path, name: str, *, label: str | None = None) -> None:
    """Re-open the archive and assert the invariants upload depends on.

    label names the archive in messages, so a staged file can be verified while
    errors still point at the path the caller asked for.
    """
    label = label or archive.name
    with zipfile.ZipFile(archive) as zf:
        bad = zf.testzip()
        if bad is not None:
            raise ValueError(f"{label}: corrupt entry {bad}")
        names = zf.namelist()

    expected_root = f"{name}/"
    stray = [n for n in names if not n.startswith(expected_root)]
    if stray:
        raise ValueError(f"{label}: entries outside {expected_root}: {stray}")

    if f"{name}/{SKILL_FILENAME}" not in names:
        raise ValueError(f"{label}: missing {name}/{SKILL_FILENAME}")

    skill_mds = [n for n in names if n.endswith(SKILL_FILENAME)]
    if len(skill_mds) != 1:
        raise ValueError(
            f"{label}: expected exactly one {SKILL_FILENAME}, "
            f"found {len(skill_mds)}: {skill_mds}"
        )

    leaked = [n for n in names if "/evals/" in f"/{n}"]
    if leaked:
        raise ValueError(f"{label}: evals must not be packaged: {leaked}")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser(__doc__)
    parser.add_argument("--out-dir", default="dist", help="output directory (default: dist)")
    parser.add_argument("--quiet", action="store_true", help="only print the result path")
    args = parser.parse_args(argv)

    skill_dir = resolve_skill_dir(args.skill)
    if skill_dir is None:
        return 2
    out_dir = (REPO_ROOT / args.out_dir).resolve()

    try:
        archive = package(skill_dir, out_dir, quiet=args.quiet)
        size = archive.stat().st_size
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"\npackaged {rel_to_repo(archive, REPO_ROOT)} ({size:,} bytes)")
    print("Upload it at claude.ai -> Settings -> Capabilities -> Skills.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
