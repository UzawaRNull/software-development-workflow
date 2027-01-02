"""Read-only REQ and T coverage check for explicitly selected Markdown files (Python 3.9+)."""
import argparse
from pathlib import Path
import re
import stat
import sys


IDENT = re.compile(r"^\s*(?:[-+*]\s+|#{1,6}\s+)?\*\*((?:REQ|T)-[0-9]+)\*\*")
REF = re.compile(r"(?<![A-Za-z0-9_-])REQ-[0-9]+(?![A-Za-z0-9_-])")
CODE = re.compile(r"(`+).*?\1")
HIDDEN = re.compile(r"(?<=\])(?:\((?:[^()]|\([^()]*\))*\)|\[[^\]]*\])|<[^>]*>")


def check_type(path, expected):
    info = path.lstat()
    if (not expected(info.st_mode)
            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise ValueError("unsafe path")


def document(root, name):
    relative = Path(name.replace("\\", "/"))
    if (relative.anchor or ":" in name or relative.suffix.lower() != ".md"
            or any(part == ".." or part.endswith((" ", ".")) for part in relative.parts)):
        raise ValueError("invalid filename")
    path = root
    for part in relative.parts[:-1]:
        path /= part
        check_type(path, stat.S_ISDIR)
    path /= relative.name
    check_type(path, stat.S_ISREG)
    return path


def definitions(path):
    fence = None
    comment = False
    with path.open(encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, 1):
            if fence:
                if re.fullmatch(fence[0] + "{%d,}" % len(fence), line.strip()):
                    fence = None
                continue
            opening = not comment and re.match(r"^\s*(`{3,}|~{3,})", line)
            if opening:
                fence = opening[1]
                continue
            # Comments may hide definitions or references across several lines.
            if comment:
                _, end, line = line.partition("-->")
                if not end:
                    continue
                comment = False
            line = CODE.sub(" ", line)
            line = re.sub(r"<!--.*?-->", " ", line)
            line, start, _ = line.partition("<!--")
            comment = bool(start)
            match = IDENT.match(line)
            if match:
                body = HIDDEN.sub(" ", line[match.end():])
                yield number, match[1], set(REF.findall(body))


def scan(root, names):
    for directory in (*reversed(root.parents), root):
        check_type(directory, stat.S_ISDIR)
    files = dict.fromkeys(document(root, name) for name in names)
    ids, tests = {}, {}
    errors = 0
    for path in files:
        for number, key, refs in definitions(path):
            where = f"{path.relative_to(root).as_posix()}:{number}"
            if key in ids:
                print(f"ERROR {where} 重复定义 {key}，首次定义在 {ids[key]}")
                errors += 1
                continue
            ids[key] = where
            if key.startswith("T-"):
                tests[key] = refs
    if not ids:
        print("BLOCKED 未识别到适用的 REQ 或 T 定义，未检查覆盖关系", file=sys.stderr)
        return 2
    covered = set()
    for key, refs in tests.items():
        if not refs:
            print(f"ERROR {ids[key]} {key} 同行缺少需求编号")
            errors += 1
        for req in sorted(refs):
            if req not in ids:
                print(f"ERROR {ids[key]} {key} 引用未定义的 {req}")
                errors += 1
        covered.update(refs)
    for req in sorted(ids.keys() - tests.keys() - covered):
        print(f"ERROR {ids[req]} {req} 缺少对应验收")
        errors += 1
    print(f"仅核对编号关联。文件 {len(files)}，需求 {len(ids)-len(tests)}，验收 {len(tests)}，错误 {errors}")
    return int(bool(errors))


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(2, "BLOCKED 参数有误，详见 --help。\n")


if __name__ == "__main__":
    parser = Parser(prog="check_requirements.py", description=__doc__, allow_abbrev=False)
    parser.add_argument("root", type=Path, metavar="PROJECT_ROOT")
    parser.add_argument("--file", nargs="+", action="extend", metavar="RELPATH",
                        help="指定一组项目相对 Markdown 路径，替代默认的 PRODUCT_SPEC.md")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    try:
        sys.exit(scan(args.root.absolute(), args.file or ["PRODUCT_SPEC.md"]))
    except (OSError, ValueError):
        print("BLOCKED 未完成检查，请核对项目目录、相对路径、权限、链接和 UTF-8 编码", file=sys.stderr)
        sys.exit(2)
