"""Read-only checks for tracked project files. Requires Python 3.9+ and Git."""
import argparse
import os
import posixpath
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

SECRET = re.compile(
    r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|"
    r"\b(?:gh[pousr]_|github_pat_)[a-zA-Z0-9_]{20,}|"
    r"(?i:\b[a-z]:[\\/]users[\\/][^\\/\s]+[\\/]|/(?:Users|home)/[^/\s]+/)"
)
IDENT = re.compile(r"^\s*(?:[-*]\s+|#{1,6}\s+)?\*\*([A-Z][A-Z0-9_-]*-\d+)\*\*")
LINK = re.compile(r"\]\(\s*(?:<([^>]+)>|([^\s()]+))(?:\s+['\"][^)]*['\"])?\s*\)")
LIMIT = 4 * 1024 * 1024


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def scan(root, staged):
    if git(root, "rev-parse", "--show-prefix").strip():
        raise ValueError("请指定 Git 项目根目录")
    paths = set()
    objects = {}
    warnings = errors = 0
    for record in git(root, "ls-files", "--stage", "-z").split(b"\0"):
        if not record:
            continue
        meta, raw = record.split(b"\t", 1)
        mode, oid, stage = meta.split()
        name = raw.decode("utf-8")
        if stage != b"0":
            raise ValueError("索引存在未解决的合并冲突")
        path = root / name
        if not staged and not os.path.lexists(path):
            continue
        paths.add(name)
        # Never follow tracked symlinks or read the contents of submodules.
        if mode not in (b"100644", b"100755"):
            continue
        if not staged and (path.is_symlink() or not path.is_file()
                           or not path.resolve().is_relative_to(root)):
            raise ValueError(f"非常规路径，无法安全检查 {name}")
        objects[name] = oid.decode("ascii")

    targets = paths | {str(p) for n in paths for p in PurePosixPath(n).parents}
    definitions = {}
    for name in sorted(paths):
        p = PurePosixPath(name)
        leaf = p.name.lower()
        if (leaf in {".env", "local.properties", "credentials.json"}
                or (leaf.startswith(".env.") and leaf not in {".env.example", ".env.sample"})
                or leaf.endswith((".pem", ".key", ".keystore", ".pfx", ".p12", ".jks", ".log"))
                or name.startswith(("target/", "artifacts/", "logs/build/", "logs/device/",
                                    "logs/test/", "logs/runtime/"))):
            print(f"ERROR {name} 禁止跟踪的敏感文件或产物")
            errors += 1
        if len(p.parts) == 1 and leaf.endswith((".bak", ".tmp", "~")):
            print(f"WARN {name} 根目录临时文件")
            warnings += 1
        if name not in objects:
            continue
        oid = objects[name]
        size = int(git(root, "cat-file", "-s", oid)) if staged else (root / name).stat().st_size
        if size > LIMIT:
            print(f"WARN {name} 超过 4 MiB，跳过内容")
            warnings += 1
            continue
        raw = git(root, "cat-file", "blob", oid) if staged else (root / name).read_bytes()
        if b"\0" in raw:
            continue
        md = leaf.endswith(".md")
        fence = None
        for i, line in enumerate(raw.decode("utf-8-sig", errors="replace").splitlines(), 1):
            where = f"{name}:{i}"
            if SECRET.search(line):
                print(f"ERROR {where} 疑似密钥或个人路径，请本地核查")
                errors += 1
            if not md:
                continue
            if fence:
                if re.fullmatch(re.escape(fence[0]) + "{%d,}" % len(fence), line.strip()):
                    fence = None
                continue
            opening = re.match(r"^\s*(`{3,}|~{3,})", line)
            if opening:
                fence = opening[1]
                continue
            match = IDENT.match(line) if name == "PRODUCT_SPEC.md" else None
            if match:
                key = match[1]
                if key in definitions:
                    print(f"ERROR {where} 重复定义 {key}，首次在第 {definitions[key]} 行")
                    errors += 1
                definitions.setdefault(key, i)
            for link in LINK.finditer(re.sub(r"`[^`]*`", "", line)):
                url = re.split(r"[?#]", link[1] or link[2])[0]
                if not url or re.match(r"^(?:[a-zA-Z][\w+.-]*:|/)", url):
                    continue
                target = posixpath.normpath(posixpath.join(str(p.parent), unquote(url)))
                if target not in targets:
                    print(f"ERROR {where} 相对链接目标未跟踪或不存在")
                    errors += 1
    print(f"跟踪路径 {len(paths)}，错误 {errors}，警告 {warnings}")
    return int(bool(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=Path.cwd())
    parser.add_argument("--staged", action="store_true", help="检查完整 Git 索引")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    try:
        sys.exit(scan(args.root.resolve(), args.staged))
    except (OSError, ValueError, subprocess.CalledProcessError) as err:
        print(f"BLOCKED {err}", file=sys.stderr)
        sys.exit(2)
