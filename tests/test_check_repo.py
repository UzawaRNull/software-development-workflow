"""Integration tests use disposable Git repositories only."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "software-development-workflow/scripts/check_repo.py"


class Checks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args])

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(content, encoding="utf-8")
        self.git("add", "--", name)

    def check(self, status, *args):
        before = self.git("ls-files", "--stage"), self.git("diff", "--no-ext-diff")
        proc = subprocess.run([sys.executable, str(SCRIPT), str(self.root), *args],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              encoding="utf-8", env=dict(os.environ, PYTHONUTF8="1"))
        self.assertEqual(proc.returncode, status, proc.stdout)
        self.assertEqual(before, (self.git("ls-files", "--stage"), self.git("diff", "--no-ext-diff")))
        return proc.stdout

    def test_index_and_worktree_differ(self):
        self.write("README.md", "[旧](missing.md)")
        (self.root / "README.md").write_text("ok", encoding="utf-8")
        self.check(0)
        self.assertIn("README.md:1", self.check(1, "--staged"))

    def test_links_and_exclusions(self):
        self.write("docs/a b.md", "ok")
        self.write("README.md", "[有空格](docs/a%20b.md#x)\n[目录](docs/)\n"
                   "[网页](https://example.org)\n~~~\n[示例](none)\n~~~\n")
        self.check(0)
        self.check(0, "--staged")

    def test_duplicate_requirement(self):
        self.write("PRODUCT_SPEC.md", "- **REQ-01** A\n引用 REQ-01\n- **REQ-01** B\n")
        self.assertIn("REQ-01", self.check(1))

    def test_secret_is_redacted(self):
        fake = "ghp_" + "a" * 30
        self.write("config.txt", fake)
        self.assertNotIn(fake, self.check(1))

    def test_artifact_and_temp(self):
        self.write("notes.tmp", "scratch")
        self.assertIn("WARN", self.check(0))
        self.write("logs/device/result.txt", "test")
        self.assertIn("ERROR", self.check(1, "--staged"))

    def test_non_root_blocked(self):
        self.root = self.root / "child"
        self.root.mkdir()
        self.assertIn("BLOCKED", self.check(2))
