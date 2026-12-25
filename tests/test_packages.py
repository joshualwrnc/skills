"""Test the unslop and deepen packages; run this file with --build to rebuild them."""
import io
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SKILLS_DIR = Path(__file__).resolve().parent.parent / "skills"
# Only the files a skill needs at run time go into its package.
PACKAGED = {
    "deepen": ("LICENSE", "SKILL.md"),
    "unslop": ("LICENSE", "SKILL.md", "references/tells.md", "scripts/slop_check.py"),
}
FIXED_DATE_TIME = (1980, 1, 1, 0, 0, 0)
FILE_MODE = 0o644
LEAKS = re.compile(
    r"/Users/\w|/home/\w|~/\.agents|~/Documents|[\w.+-]+@[\w-]+\.[A-Za-z]{2,}"
)


def package_path(name):
    return SKILLS_DIR / name / "dist" / f"{name}.skill"


def render(name):
    """Return reproducible package bytes: fixed order, timestamps and modes."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for file in PACKAGED[name]:
            info = zipfile.ZipInfo(f"{name}/{file}", date_time=FIXED_DATE_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3  # Unix, so builds match across platforms
            info.external_attr = FILE_MODE << 16
            archive.writestr(info, (SKILLS_DIR / name / file).read_bytes())
    return buffer.getvalue()


class PackageTests(unittest.TestCase):
    def test_frontmatter(self):
        for name in PACKAGED:
            with self.subTest(name=name):
                text = (SKILLS_DIR / name / "SKILL.md").read_text(encoding="utf-8")
                head = re.match(r"---\n(.*?)\n---\n", text, re.S)
                self.assertIsNotNone(head)
                fields = dict(line.split(": ", 1) for line in head[1].splitlines())
                self.assertEqual(name, fields["name"])
                expected = "MIT" if name == "deepen" else "MIT (original work), CC BY-SA 4.0 (adapted vocabulary list)"
                self.assertEqual(expected, fields["license"])
                description = fields["description"].strip('"')
                self.assertTrue(0 < len(description) <= 1024)
                self.assertNotRegex(description, "[<>]")

    def test_links_are_packaged(self):
        for name, files in PACKAGED.items():
            text = (SKILLS_DIR / name / "SKILL.md").read_text(encoding="utf-8")
            targets = re.findall(r"\]\((?!https?:)([^)#]+)\)", text)
            targets += re.findall(r"<skill-dir>/([\w./-]+)", text)
            for target in targets:
                with self.subTest(name=name, target=target):
                    self.assertIn(target, files)

    def test_no_local_or_private_references(self):
        for name in PACKAGED:
            for path in (SKILLS_DIR / name).rglob("*"):
                if path.is_file() and path.suffix not in (".skill", ".pyc"):
                    with self.subTest(path=path.relative_to(SKILLS_DIR)):
                        self.assertNotRegex(path.read_text(encoding="utf-8"), LEAKS)

    def test_committed_packages_are_current(self):
        # Compare entries, not compressed bytes, which vary between zlib builds.
        def entries(source):
            with zipfile.ZipFile(source) as archive:
                return [
                    (i.filename, i.date_time, i.external_attr, archive.read(i))
                    for i in archive.infolist()
                ]

        for name in PACKAGED:
            with self.subTest(name=name):
                self.assertEqual(
                    entries(io.BytesIO(render(name))),
                    entries(package_path(name)),
                    "stale package: run python3 tests/test_packages.py --build",
                )
                self.assertEqual(render(name), render(name))

    def test_unpacked_packages_run(self):
        temp = Path(tempfile.mkdtemp(prefix="skills-"))
        self.addCleanup(shutil.rmtree, temp)
        for name, files in PACKAGED.items():
            with zipfile.ZipFile(package_path(name)) as archive:
                archive.extractall(temp)
            for file in files:
                self.assertTrue((temp / name / file).is_file())
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(temp / "unslop/scripts/slop_check.py"), "-"],
            input="Just checking in.",
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("Total tells: 1", result.stdout)


if __name__ == "__main__":
    if sys.argv[1:] == ["--build"]:
        for skill in PACKAGED:
            package_path(skill).parent.mkdir(exist_ok=True)
            package_path(skill).write_bytes(render(skill))
            print(package_path(skill))
    else:
        unittest.main()
