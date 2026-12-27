"""Exercise the installer with a disposable skill copy and project."""
import os
import runpy
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "software-development-workflow/scripts/init_project.py"
RULES = ("AGENTS.md", "docs/intent/AGENTS.md", "docs/product/AGENTS.md",
         "docs/progress/AGENTS.md", "docs/plans/AGENTS.md",
         "docs/evidence/AGENTS.md", "logs/AGENTS.md")


class ProjectInitialization(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.root = self.base / "demo 项目"
        self.root.mkdir()
        self.script = self.base / "skill/scripts/init_project.py"
        self.script.parent.mkdir(parents=True)
        shutil.copyfile(SCRIPT, self.script)
        self.templates = self.base / "skill/assets/templates"
        for name in RULES:
            path = self.templates / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(f"private-test-marker {name}\n".encode())

    def invoke(self, *args, status=0):
        result = subprocess.run([sys.executable, "-B", str(self.script), str(self.root), *args],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                encoding="utf-8", env=dict(os.environ, PYTHONUTF8="1"))
        self.assertEqual(result.returncode, status, result.stdout)
        self.assertNotIn(str(self.base), result.stdout)
        self.assertNotIn("private-test-marker", result.stdout)
        return result.stdout

    def test_preview_and_apply(self):
        self.assertEqual(self.invoke().count("PLAN "), len(RULES))
        self.assertEqual(list(self.root.iterdir()), [])
        self.assertEqual(self.invoke("--apply").count("CREATE "), len(RULES))
        self.assertEqual({p.relative_to(self.root).as_posix()
                          for p in self.root.rglob("*") if p.is_file()}, set(RULES))
        for name in RULES:
            self.assertEqual((self.root / name).read_bytes(), (self.templates / name).read_bytes())
        self.assertEqual(self.invoke("--apply").count("KEEP "), len(RULES))

    def test_selected_rules_and_existing_content(self):
        existing = self.root / "AGENTS.md"
        existing.write_bytes(b"private-test-marker local customization\n")
        child = "docs/product/AGENTS.md"
        result = self.invoke("--apply", "--only", child, "AGENTS.md", child)
        self.assertIn("KEEP AGENTS.md", result)
        self.assertEqual(result.count("CREATE "), 1)
        self.assertEqual(existing.read_bytes(), b"private-test-marker local customization\n")
        self.assertEqual((self.root / child).read_bytes(), (self.templates / child).read_bytes())
        self.assertFalse((self.root / "logs").exists())
        self.assertFalse((self.root / "docs/intent").exists())

    def test_refuse_unknown_and_missing_root(self):
        for arg in ("../AGENTS.md", str(self.base / "AGENTS.md"), "docs/AGENTS.md"):
            self.invoke("--apply", "--only", "AGENTS.md", arg, status=2)
            self.assertEqual(list(self.root.iterdir()), [])
        self.root = self.base / "absent"
        self.invoke("--apply", status=2)
        self.assertFalse(self.root.exists())

    def test_conflict_preflight(self):
        (self.root / "logs").write_bytes(b"private-test-marker")
        self.assertIn("BLOCKED logs/AGENTS.md", self.invoke("--apply", status=2))
        self.assertFalse((self.root / "AGENTS.md").exists())
        self.assertFalse((self.root / "docs").exists())

    def test_invalid_template_preflight(self):
        last = self.templates / RULES[-1]
        for value in (b"", b"\xff"):
            last.write_bytes(value)
            self.invoke("--apply", status=2)
            self.assertEqual(list(self.root.iterdir()), [])
        last.unlink()
        self.invoke("--apply", status=2)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_publish_does_not_replace_a_racing_file(self):
        target = self.root / "AGENTS.md"
        target.write_bytes(b"other work")
        publish = runpy.run_path(str(SCRIPT))["publish"]
        with self.assertRaises(OSError):
            publish(target, b"template")
        self.assertEqual(target.read_bytes(), b"other work")
        self.assertEqual(list(self.root.iterdir()), [target])

    def test_reject_link_to_other_directory(self):
        outside = self.base / "other"
        outside.mkdir()
        link = self.root / "logs"
        if os.name == "nt":
            import _winapi
            try:
                _winapi.CreateJunction(str(outside), str(link))
            except PermissionError:
                # Some Windows sandboxes deny creating junctions. Exercise
                # the same lstat branch with the OS attribute in that case.
                check_type = runpy.run_path(str(SCRIPT))["check_type"]
                info = SimpleNamespace(st_mode=stat.S_IFDIR,
                                       st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
                with patch.object(Path, "lstat", return_value=info):
                    with self.assertRaises(ValueError):
                        check_type(link, directory=True)
                return
        else:
            link.symlink_to(outside, target_is_directory=True)
        self.invoke("--apply", status=2)
        self.assertEqual(list(outside.iterdir()), [])
        self.assertFalse((self.root / "AGENTS.md").exists())
