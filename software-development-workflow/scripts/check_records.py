"""Read-only checks for local decisions, requests, rounds and CURRENT.md (Python 3.9+).

New decisions link to earlier ones with [修订 DEC-...](file.md).
Earlier decisions link back with [后继 DEC-...](file.md).
"""
import argparse
from datetime import date
from pathlib import Path
import posixpath
import re
import stat
import sys
from urllib.parse import unquote


NAME = re.compile(r"(\d{4}-\d{2}-\d{2}|UNKNOWN)-(\d{2,})-(.+)")
ROUND = re.compile(r"R(\d{3,})")
FIELD = re.compile(r"^\s*[-*]\s*(决策编号|决策日期|请求编号|轮次编号)\s*[：:]\s*(.*?)\s*$")
LINK = re.compile(r"""\[([^\]]*)\]\(\s*(?:<([^>]+)>|([^\s()]+))(?:\s+['"][^)]*['"])?\s*\)""")
REVERSE = {"修订": "后继", "后继": "修订"}


def mode(path):
    """Check one path component without traversing links or Windows junctions."""
    try:
        info = path.lstat()
    except (FileNotFoundError, NotADirectoryError):
        return 0
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError("unsafe path")
    return info.st_mode


def inspect(root, relative):
    path = root
    result = 0
    for part in relative.parts:
        path /= part
        result = mode(path)
        if not result:
            return 0
    return result if path != root else mode(root)


def documents(root):
    for folder, prefix in (("docs/product", "DEC"), ("docs/intent/prompts", "PRM"),
                           ("docs/intent/interviews", "INT")):
        base = Path(folder)
        if not inspect(root, base):
            continue
        for path in sorted((root / base).iterdir()):
            if prefix == "INT":
                if stat.S_ISDIR(mode(path)):
                    for item in sorted(path.iterdir()):
                        if item.suffix == ".md" and re.match(r"R\d", item.stem, re.I):
                            yield item.relative_to(root), prefix
            elif path.suffix == ".md" and path.name not in {"README.md", "AGENTS.md"}:
                yield path.relative_to(root), prefix
    current = Path("docs/progress/CURRENT.md")
    if inspect(root, current):
        yield current, None


def lines(path):
    """Exclude fenced user text, verbatim quotes and inline code."""
    fence = None
    with path.open(encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, 1):
            if fence:
                if re.fullmatch(fence[0] + "{%d,}" % len(fence), line.strip()):
                    fence = None
                continue
            opening = re.match(r"^\s*(`{3,}|~{3,})", line)
            if opening:
                fence = opening[1]
            elif not line.lstrip().startswith(">"):
                yield number, re.sub(r"`[^`]*`", "", line)


def expected(path, prefix):
    name = path.parent.name if prefix == "INT" else path.stem
    match = NAME.fullmatch(name)
    if not match:
        raise ValueError("name")
    day, seq, _ = match.groups()
    if day != "UNKNOWN":
        date.fromisoformat(day)
    if not int(seq) or seq != f"{int(seq):02d}":
        raise ValueError("sequence")
    key = f"{prefix}-{day.replace('-', '')}-{seq}"
    if prefix == "INT":
        rnd = ROUND.fullmatch(path.stem)
        if not rnd or not int(rnd[1]) or path.stem != f"R{int(rnd[1]):03d}":
            raise ValueError("round")
        key += "-" + path.stem
    return key, day if day != "UNKNOWN" else "日期未知"


def scan(root):
    if not stat.S_ISDIR(mode(root)):
        raise ValueError("invalid root")
    ids, edges = {}, {}
    errors = count = 0

    def error(where, message):
        nonlocal errors
        errors += 1
        print(f"ERROR {where} {message}")

    for path, prefix in documents(root):
        if not stat.S_ISREG(mode(root / path)):
            raise ValueError("irregular file")
        fields, links = {}, []
        for number, line in lines(root / path):
            field = FIELD.match(line)
            if field:
                fields.setdefault(field[1], []).append(field[2])
            for link in LINK.finditer(line):
                links.append((number, link[1], link[2] or link[3]))
        if prefix:
            label = {"DEC": "决策编号", "PRM": "请求编号", "INT": "轮次编号"}[prefix]
            if prefix != "INT" and label not in fields and not re.match(r"(?:\d{4}-\d\d-\d\d|UNKNOWN)-\d", path.stem):
                continue  # Older supporting documents need not follow the new format.
            try:
                key, day = expected(path, prefix)
            except ValueError:
                error(path, "文件名、日期或序号无效")
                continue
            if fields.get(label) != [key]:
                error(path, "编号缺失、重复或与文件名不符")
            if key in ids:
                error(path, f"编号重复，已用于 {ids[key]}")
            ids[key] = path
            if prefix == "DEC" and fields.get("决策日期") != [day]:
                error(path, "决策日期缺失、重复或与文件名不符")
        count += 1
        for number, label, url in links:
            raw = re.split(r"[?#]", url, 1)[0]
            if not raw or re.match(r"^[A-Za-z][\w+.-]*:", raw):
                continue
            where = f"{path}:{number}"
            raw = unquote(raw).replace("\\", "/")
            name = posixpath.normpath(posixpath.join(path.parent.as_posix(), raw))
            if ":" in raw or "\0" in raw or name.startswith("/") or ".." in Path(name).parts:
                error(where, "链接越出项目或路径无效")
                continue
            target = Path(name)
            if not inspect(root, target):
                error(where, "相对链接目标不存在")
                continue
            relation = re.fullmatch(r"(修订|后继)\s+(DEC-\S+)", label)
            if prefix == "DEC" and relation:
                edges[path, relation[1], target] = where, relation[2]
    for (source, relation, target), (where, key) in edges.items():
        if source == target or ids.get(key) != target:
            error(where, "修订链接与决策编号不符或指向自身")
        elif (target, REVERSE[relation], source) not in edges:
            error(where, "决策缺少反向链接")
    print(f"已检查记录 {count}，错误 {errors}")
    return int(bool(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=Path.cwd())
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    try:
        sys.exit(scan(args.root.absolute()))
    except (OSError, ValueError):
        print("BLOCKED 无法安全读取项目记录，检查目录、权限、链接和 UTF-8 编码", file=sys.stderr)
        sys.exit(2)
