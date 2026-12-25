#!/usr/bin/env python3
"""Validate the need-to-know skill; with --build, rebuild its .skill package."""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

NAME = "need-to-know"
PACKAGE = f"dist/{NAME}.skill"
PACKAGED = ("LICENSE", "SKILL.md")
REQUIRED_FILES = ("LICENSE", "README.md", "SKILL.md", PACKAGE)
FIXED_DATE_TIME = (1980, 1, 1, 0, 0, 0)
FILE_MODE = 0o644

SNIPPET_RE = re.compile(r"^```markdown\n(## Reply style\n.*?)^```$", re.M | re.S)
SNIPPET_RULES = (
    "Answer first", "2 to 4 sentences", '"Shorter" means one tight line',
    "say which one wins", "Small table (3 columns where possible)",
    "A → B → C", "Concrete example", "Omit unused labels",
    "Never invent warnings", "**Need to know:**", "**Needed from you:**",
    "put a blocking ask ahead of background detail",
)
SCOPES = ("This reply only", "This conversation", "Moving forward")
CONTRACT = {
    "SKILL.md": SCOPES + (
        "Never choose a broader duration", "Non-interactive fallback",
        "Ask for confirmation before editing", "Verify that new sessions will load it",
        "persistence is unverified", "offer conversation scope", "changes nothing",
        "another client", "without approval", "never overrides",
        "only when the user types them directly",
    ),
    "README.md": SCOPES + (
        "asks for confirmation", "new sessions will load it", "unverified",
        "conversation scope", "alone saves nothing", "without your approval",
        "never overrides", f"npx skills add joshualwrnc/skills --skill {NAME}", PACKAGE,
    ),
}
LEAKS = {
    "local path": re.compile(r"(?:/Users/|/home/|/var/folders/|[A-Za-z]:\\Users\\)[\w.-]+"),
    "email address": re.compile(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}"),
    "credential": re.compile(
        r"(?i)(?:api[_ -]?key|access[_ -]?token|secret[_ -]?key|password|private[_ -]?key)"
        r"\s*[:=]\s*['\"][^'\"]+['\"]"
    ),
}


def build(root: Path) -> Path:
    """Write a reproducible package: sorted entries, fixed timestamps and modes."""
    archive = root / PACKAGE
    archive.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(archive, "w") as zf:
        for name in PACKAGED:
            info = zipfile.ZipInfo(f"{NAME}/{name}", date_time=FIXED_DATE_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3  # Unix, so builds match across platforms
            info.external_attr = FILE_MODE << 16
            zf.writestr(info, (root / name).read_bytes())
    return archive


def parse_frontmatter(text: str) -> dict[str, str]:
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return {}
    fields = {}
    for line in match.group(1).splitlines():
        key, separator, value = line.partition(":")
        if separator:
            fields[key.strip()] = value.strip().strip('"')
    return fields


def validate(root: Path) -> dict[str, object]:
    root = root.resolve()
    errors = [f"missing required file: {n}" for n in REQUIRED_FILES if not (root / n).is_file()]
    if errors:
        return {"ok": False, "errors": errors}

    texts = {
        str(p.relative_to(root)): p.read_text(encoding="utf-8", errors="replace")
        for p in sorted(root.rglob("*"))
        if p.is_file() and p.suffix not in (".skill", ".pyc")
        and p.relative_to(root).parts[0] != "tests"
    }

    fields = parse_frontmatter(texts["SKILL.md"])
    if fields.get("name") != NAME:
        errors.append(f"SKILL.md frontmatter name must be {NAME}")
    description = fields.get("description", "")
    if not (description.startswith("Use when") and len(description) <= 350):
        errors.append("SKILL.md description must start with 'Use when' and be at most 350 characters")
    if fields.get("license") != "MIT":
        errors.append("SKILL.md frontmatter license must be MIT")

    snippets = {n: SNIPPET_RE.findall(texts[n]) for n in ("README.md", "SKILL.md")}
    for name, found in snippets.items():
        if len(found) != 1:
            errors.append(f"{name} must contain exactly one '## Reply style' snippet")
            continue
        errors.extend(f"{name} snippet is missing: {rule}"
                      for rule in SNIPPET_RULES if rule not in " ".join(found[0].split()))
    if snippets["README.md"] != snippets["SKILL.md"]:
        errors.append("README.md and SKILL.md snippets differ")

    for name, phrases in CONTRACT.items():
        flat = " ".join(texts[name].split())
        errors.extend(f"{name} persistence/safety contract is missing: {p}"
                      for p in phrases if p not in flat)

    license_text = " ".join(texts["LICENSE"].split())
    for phrase in ("MIT License", "Copyright (c) 2026 Joshua Lawrence",
                   "Permission is hereby granted"):
        if phrase not in license_text:
            errors.append(f"LICENSE is missing: {phrase}")

    try:
        with zipfile.ZipFile(root / PACKAGE) as zf:
            expected = [f"{NAME}/{n}" for n in PACKAGED]
            if zf.namelist() != expected:
                errors.append(f"{PACKAGE} is stale: entries must be exactly {expected}")
            for info in zf.infolist():
                data = zf.read(info)
                texts[f"{PACKAGE}:{info.filename}"] = data.decode("utf-8", errors="replace")
                source = root / info.filename.removeprefix(f"{NAME}/")
                if info.filename in expected and data != source.read_bytes():
                    errors.append(f"{PACKAGE} is stale: {info.filename} differs; run --build")
                if info.date_time != FIXED_DATE_TIME or info.external_attr >> 16 != FILE_MODE:
                    errors.append(f"{PACKAGE} is not deterministic: {info.filename}")
    except zipfile.BadZipFile:
        errors.append(f"{PACKAGE} is not a valid zip archive")

    for name, text in texts.items():
        errors.extend(f"{name} contains a forbidden {kind}"
                      for kind, pattern in LEAKS.items() if pattern.search(text))

    return {"ok": not errors, "errors": errors}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--build", action="store_true", help=f"rebuild {PACKAGE} first")
    args = parser.parse_args(argv)
    if args.build:
        build(args.root)
    result = validate(args.root)
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
