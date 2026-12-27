"""Preview the project rules to install. Use --apply to create missing files only."""
import argparse
import os
import stat
import sys
import tempfile
from pathlib import Path


RULES = ("AGENTS.md", "docs/intent/AGENTS.md", "docs/product/AGENTS.md",
         "docs/progress/AGENTS.md", "docs/plans/AGENTS.md",
         "docs/evidence/AGENTS.md", "logs/AGENTS.md")
SKILL = Path(__file__).resolve().parents[1]


def check_type(path, directory):
    """Inspect one path component without following links or Windows junctions."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if (stat.S_ISLNK(info.st_mode)
            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise ValueError("拒绝链接或重解析点")
    expected = stat.S_ISDIR if directory else stat.S_ISREG
    if not expected(info.st_mode):
        raise ValueError("路径类型不符")
    return True


def inspect_file(base, relative, create_dirs=False):
    current = base
    path = Path(relative)
    for part in path.parts[:-1]:
        current = current / part
        if not check_type(current, directory=True):
            if not create_dirs:
                return False
            current.mkdir()
            if not check_type(current, directory=True):
                raise ValueError("目录已改变，请核对后重试")
    return check_type(current / path.name, directory=False)


def publish(path, data):
    # Publish complete files only. Both operations refuse a racing destination.
    tmp = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    moved = False
    try:
        with tmp:
            tmp.write(data)
        if os.name == "nt":
            os.rename(tmp.name, path)
            moved = True
        else:
            os.link(tmp.name, path)
    finally:
        if not moved:
            Path(tmp.name).unlink(missing_ok=True)


def initialize(root, selected, apply):
    name = "PROJECT_ROOT"
    try:
        if not check_type(root, directory=True):
            raise ValueError("请指定已存在的项目根目录")
        root = root.resolve(strict=True)
        # Validate the entire selection before creating the first directory.
        planned = {}
        for name in dict.fromkeys(selected):
            if inspect_file(root, name):
                print(f"KEEP {name} 已存在，差异请手动合并")
                continue
            template = Path("assets/templates") / name
            if not inspect_file(SKILL, template):
                raise ValueError("缺少规则模板")
            data = (SKILL / template).read_bytes()
            if not data.decode("utf-8-sig").strip():
                raise ValueError("规则模板为空")
            planned[name] = data
        for name, data in planned.items():
            if not apply:
                print(f"PLAN {name}")
                continue
            if inspect_file(root, name, create_dirs=True):
                raise ValueError("目标刚刚出现，请核对后重试")
            publish(root / name, data)
            print(f"CREATE {name}")
        return 0
    except (OSError, ValueError, RuntimeError) as exc:
        reason = str(exc) if type(exc) is ValueError else type(exc).__name__
        print(f"BLOCKED {name} {reason}。已创建的规则会保留，修复后可重试。", file=sys.stderr)
        return 2


class Parser(argparse.ArgumentParser):
    def error(self, message):
        # Invalid arguments can contain private paths. Show only the safe usage.
        self.print_usage(sys.stderr)
        self.exit(2, "BLOCKED 参数有误，请用 --help 查看可选相对路径。\n")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    parser = Parser(prog="init_project.py", description=__doc__, allow_abbrev=False)
    parser.add_argument("root", type=Path, metavar="PROJECT_ROOT")
    parser.add_argument("--only", nargs="+", choices=RULES, default=RULES)
    parser.add_argument("--apply", action="store_true", help="Create missing rules")
    args = parser.parse_args()
    sys.exit(initialize(args.root, args.only, args.apply))
