import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
TESTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS_DIR))

import validate_repo  # noqa: E402

SKILL_DIR = TESTS_DIR.parent


class ValidatorTests(unittest.TestCase):
    def make_copy(self):
        temp = Path(tempfile.mkdtemp(prefix="need-to-know-"))
        self.addCleanup(shutil.rmtree, temp)
        root = temp / "need-to-know"
        shutil.copytree(SKILL_DIR, root, ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
        return root

    def edit(self, root, name, old, new):
        path = root / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def assert_fails(self, root, expected):
        result = validate_repo.validate(root)
        self.assertFalse(result["ok"])
        self.assertIn(expected, "\n".join(result["errors"]))

    def test_repository_passes(self):
        self.assertEqual([], validate_repo.validate(SKILL_DIR)["errors"])

    def test_missing_file_fails(self):
        root = self.make_copy()
        (root / "LICENSE").unlink()
        self.assert_fails(root, "missing required file: LICENSE")

    def test_wrong_name_fails(self):
        root = self.make_copy()
        self.edit(root, "SKILL.md", "name: need-to-know", "name: other")
        self.assert_fails(root, "frontmatter name")

    def test_snippet_drift_fails(self):
        root = self.make_copy()
        self.edit(root, "README.md", "one tight line.", "a short line.")
        self.assert_fails(root, "snippets differ")

    def test_missing_snippet_fails(self):
        root = self.make_copy()
        self.edit(root, "README.md", "## Reply style\n", "## Style\n")
        self.assert_fails(root, "exactly one '## Reply style' snippet")

    def test_renamed_labels_fail(self):
        for label in ("**Need to know:**", "**Needed from you:**"):
            with self.subTest(label=label):
                root = self.make_copy()
                self.edit(root, "SKILL.md", label, "**Note:**")
                self.assert_fails(root, f"SKILL.md snippet is missing: {label}")

    def test_persistence_contract_fails_without_confirmation(self):
        root = self.make_copy()
        self.edit(root, "SKILL.md", "Ask for confirmation before editing", "Edit")
        self.assert_fails(root, "contract is missing")

    def test_stale_package_fails(self):
        root = self.make_copy()
        with (root / "SKILL.md").open("a", encoding="utf-8") as handle:
            handle.write("\nchanged\n")
        self.assert_fails(root, "is stale")

    def test_extra_package_entry_fails(self):
        root = self.make_copy()
        with zipfile.ZipFile(root / validate_repo.PACKAGE, "a") as zf:
            zf.writestr("need-to-know/extra.md", "extra")
        self.assert_fails(root, "is stale")

    def test_build_is_reproducible(self):
        root = self.make_copy()
        first = validate_repo.build(root).read_bytes()
        (root / "SKILL.md").touch()
        self.assertEqual(first, validate_repo.build(root).read_bytes())

    def test_leaks_fail(self):
        # Assembled at run time so this file holds no literal match.
        samples = {
            "local path": "/" + "Users/example/notes.md",
            "email address": "someone" + "@" + "example.com",
            "credential": "pass" + 'word = "hunter2"',
        }
        for kind, sample in samples.items():
            with self.subTest(kind=kind):
                root = self.make_copy()
                (root / "notes.md").write_text(sample, encoding="utf-8")
                self.assert_fails(root, f"forbidden {kind}")


if __name__ == "__main__":
    unittest.main()
