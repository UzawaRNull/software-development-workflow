"""Exercise distributed templates together, without touching a real project."""
from pathlib import Path
import os
import re
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "software-development-workflow"
ASSETS = SKILL / "assets" / "templates"


class Workflow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "演示仓库"
        self.root.mkdir()

    def invoke(self, tool, *flags):
        result = subprocess.run(
            [sys.executable, "-B", str(SKILL / "scripts" / tool), str(self.root), *flags],
            capture_output=True, encoding="utf-8", env=dict(os.environ, PYTHONUTF8="1")
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def render(self, template, name, **values):
        text = (ASSETS / template).read_text(encoding="utf-8")
        data = {"YYYYMMDD": "20260310", "NN": "01", "NNN": "001",
                "YYYY-MM-DD 或 日期未知": "2026-03-10", **values}
        result = re.sub(r"\{\{([^{}]+)\}\}", lambda m: data.get(m[1], "示例"), text)
        dest = self.root / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(result, encoding="utf-8")
        return dest

    def test_setup_with_working_records_survives_reinitialization(self):
        self.invoke("init_project.py", "--apply")
        rules = list(self.root.rglob("AGENTS.md"))
        self.assertEqual(len(rules), 7)
        for rule in rules:
            content = rule.read_text(encoding="utf-8")
            self.assertNotRegex(content, r"[\u3400-\u9fff]")
            self.assertNotIn("{{", content)
        name = SKILL.name
        self.assertIn("$" + name, (self.root / "AGENTS.md").read_text(encoding="utf-8"))
        self.render("docs/intent/prompt.md", "docs/intent/prompts/2026-03-10-01-搜索.md")
        self.render("docs/intent/round.md", "docs/intent/interviews/2026-03-10-01-匹配/R001.md")
        self.render("docs/product/decision.md", "docs/product/2026-03-10-01-匹配.md")
        current = self.render("docs/progress/CURRENT.md", "docs/progress/CURRENT.md")
        with current.open("a", encoding="utf-8") as f:
            f.write("\n[当前决定](../product/2026-03-10-01-匹配.md)\n")
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.invoke("init_project.py", "--apply")
        self.assertIn("已检查记录 4", self.invoke("check_records.py"))
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})

    def test_unknown_date_can_be_retained(self):
        self.render("docs/product/decision.md", "docs/product/UNKNOWN-01-历史批准.md",
                    YYYYMMDD="UNKNOWN", **{"YYYY-MM-DD 或 日期未知": "日期未知"})
        self.assertIn("已检查记录 1", self.invoke("check_records.py"))

    def test_recovery_from_a_project_with_no_git(self):
        self.invoke("init_project.py", "--only", "AGENTS.md", "docs/progress/AGENTS.md", "--apply")
        self.assertFalse((self.root / ".git").exists())
        self.assertFalse((self.root / "docs/product").exists())
        self.assertFalse((self.root / "docs/intent").exists())
        self.assertFalse((self.root / "docs/progress/CURRENT.md").exists())
        self.assertIn("已检查记录 0", self.invoke("check_records.py"))
