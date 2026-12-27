"""Exercise the records checker against disposable directories without Git."""
import os
from pathlib import Path
import runpy
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "software-development-workflow/scripts/check_records.py"
OLD = "docs/product/2026-03-11-01-先前决定.md"
NEW = "docs/product/2026-03-12-01-撤销一项.md"
PRM = "docs/intent/prompts/2026-03-10-01-导出.md"
ROUND = "docs/intent/interviews/2026-03-10-01-交互/R001.md"
CURRENT = "docs/progress/CURRENT.md"


def decision(day):
    return f"# 归档\n- 决策编号：DEC-202603{day}-01\n- 决策日期：2026-03-{day}\n"


class Records(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(content, encoding="utf-8")

    def check(self, status):
        proc = subprocess.run([sys.executable, "-B", str(SCRIPT), str(self.root)],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
                              env=dict(os.environ, PYTHONUTF8="1"))
        self.assertEqual(status, proc.returncode, proc.stdout)
        self.assertNotIn("private-text", proc.stdout)
        return proc.stdout

    def test_optional_layout_and_older_documents(self):
        self.check(0)
        self.write("docs/product/历史说明.md", "[说明](missing.md)")
        self.write("docs/product/UNKNOWN-01-离线.md", "- 决策编号：DEC-UNKNOWN-01\n- 决策日期：日期未知")
        self.check(0)

    def test_request_round_and_resume_without_modification(self):
        self.write(PRM, "- 请求编号：PRM-20260310-01\n````text\n```\n[private-text](missing.md)"
                        "\n- 请求编号：PRM-99999999-01\n```\n````\n")
        self.write(ROUND, "- 轮次编号：INT-20260310-01-R001\n~~~\n[private-text](missing.md)\n~~~\n"
                          "> [private-text](missing.md)\n[请求](../../prompts/2026-03-10-01-导出.md)")
        self.write(CURRENT, "[轮次](../intent/interviews/2026-03-10-01-交互/R001.md#回答)")
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.check(0)
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})

    def test_duplicate_and_disagreement(self):
        self.write(OLD, decision(11))
        self.write(OLD.replace("先前", "另一"), decision(11))
        self.assertIn("编号重复", self.check(1))
        self.write(NEW, decision(11))
        self.write(PRM, "- 请求编号：PRM-20260310-02")
        self.write(ROUND, "- 轮次编号：INT-20260310-01-R002")
        output = self.check(1)
        for path in [NEW, PRM, ROUND]:
            self.assertIn(Path(path).name, output)

    def test_malformed_names_and_missing_metadata(self):
        self.write("docs/product/2026-02-29-01-未命名.md", decision(11))
        self.write(PRM, "# 请求\n```\n- 请求编号：PRM-20260310-01\n```")
        self.write(ROUND.replace("R001", "R01"), "- 轮次编号：INT-20260310-01-R001")
        output = self.check(1)
        for name in ("2026-02-29", "R01.md", Path(PRM).name):
            self.assertIn(name, output)

    def test_successor_must_link_back_and_identify_target(self):
        self.write(OLD, decision(11))
        self.write(NEW, decision(12) + f"[修订 DEC-20260311-01]({Path(OLD).name})")
        self.assertIn("反向链接", self.check(1))
        self.write(OLD, decision(11) + f"[后继 DEC-20260312-02]({Path(NEW).name})")
        self.check(1)
        self.write(OLD, decision(11) + f"[后继 DEC-20260312-01]({Path(NEW).name})")
        self.check(0)

    def test_broken_or_outside_resume_link(self):
        self.write(CURRENT, "[任务](private-text.md)\n[外部](%2E%2E/../../private-text)")
        output = self.check(1)
        self.assertIn("CURRENT.md:1", output)
        self.assertIn("CURRENT.md:2", output)

    def test_invalid_encoding_blocks_without_content(self):
        self.write(CURRENT, "")
        (self.root / CURRENT).write_bytes(b"private-text\xff")
        self.assertIn("BLOCKED", self.check(2))

    def test_refuse_linked_directory(self):
        self.write("other/CURRENT.md", "private-text")
        (self.root / "docs").mkdir()
        try:
            (self.root / "docs/progress").symlink_to(self.root / "other", target_is_directory=True)
        except (OSError, NotImplementedError):
            # Windows may deny creation. Simulate just the link metadata at lstat.
            scan = runpy.run_path(str(SCRIPT))["scan"]
            original = Path.lstat
            def lstat(path):
                if path == self.root / "docs/progress":
                    return os.stat_result((stat.S_IFLNK,) + (0,) * 9)
                return original(path)

            with patch.object(Path, "lstat", lstat), self.assertRaisesRegex(ValueError, "unsafe path"):
                scan(self.root)
            return
        self.assertIn("BLOCKED", self.check(2))
