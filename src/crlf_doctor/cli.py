"""命令行入口：check 查，fix 修。

判定规则只有一条：Windows 脚本文件里的换行，必须是 CRLF。
纯 LF 或者混着来的，都算坏——因为双击那一刻才会报错，编辑器里看不出来。
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from . import __version__

DEFAULT_EXTS = (".vbs", ".vbe", ".ps1", ".psm1", ".bat", ".cmd", ".reg", ".inf")
SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".tox"}

# 每个扩展名坏掉时的具体后果，比干巴巴的 "wrong EOL" 有用
HINTS = {
    ".vbs": "VBScript '_' continuation needs CRLF",
    ".vbe": "VBScript '_' continuation needs CRLF",
    ".ps1": "some hosts mis-parse LF scripts",
    ".psm1": "module import may fail",
    ".bat": "batch labels/loops break on LF",
    ".cmd": "batch labels/loops break on LF",
    ".reg": "registry import may fail",
    ".inf": "driver INF parsing fails",
}

OK = "ok"
LF_ONLY = "lf-only"
MIXED = "mixed"
SKIPPED = "skipped"


def iter_script_files(root, exts, skip_dirs):
    """按扩展名收集文件；目录递归时跳过明显无关的目录。"""
    p = Path(root)
    if p.is_file():
        if p.suffix.lower() in exts:
            yield p
        return
    for dirpath, dirnames, filenames in os.walk(p):
        dirnames[:] = sorted(d for d in dirnames if d not in skip_dirs)
        for name in sorted(filenames):
            fp = Path(dirpath) / name
            if fp.suffix.lower() in exts:
                yield fp


def analyze(path):
    """返回 (状态, CRLF 个数, 裸 LF 个数)。"""

    data = Path(path).read_bytes()
    if not data:
        return SKIPPED, 0, 0
    if b"\x00" in data[:8192]:
        return SKIPPED, 0, 0
    lf = data.count(b"\n")
    crlf = data.count(b"\r\n")
    bare_lf = lf - crlf
    if lf == 0:
        return SKIPPED, crlf, bare_lf
    if crlf == 0:
        return LF_ONLY, crlf, bare_lf
    if bare_lf > 0:
        return MIXED, crlf, bare_lf
    return OK, crlf, bare_lf


def to_crlf(path):
    """把文件里的换行统一改成 CRLF，返回改了几处。"""
    path = Path(path)
    data = path.read_bytes()
    normalized = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    if normalized == data:
        return 0
    path.write_bytes(normalized)
    return data.count(b"\n") - data.count(b"\r\n")


def _display(path, base):
    try:
        return str(Path(path).resolve().relative_to(Path(base).resolve()))
    except (ValueError, OSError):
        return str(path)


def build_parser():
    ap = argparse.ArgumentParser(
        prog="crlf-doctor",
        description="Find and fix LF line endings that break Windows .vbs / .ps1 / .bat scripts.",
    )
    ap.add_argument("--version", action="version", version="%(prog)s " + __version__)
    sub = ap.add_subparsers(dest="command")

    for name, help_text in (("check", "只检查，不修改（有坏文件时退出码 1）"), ("fix", "就地修好，改成 CRLF")):
        sp = sub.add_parser(name, help=help_text)
        sp.add_argument("paths", nargs="*", default=["."], help="文件或目录，默认当前目录")
        sp.add_argument("--ext", default="", help="逗号分隔的扩展名，默认 " + ",".join(DEFAULT_EXTS))
        sp.add_argument("--quiet", action="store_true", help="只输出有问题的文件")

    return ap


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 2

    exts = tuple(e.strip().lower() if e.startswith(".") else "." + e.strip().lower()
                 for e in args.ext.split(",")) if args.ext else DEFAULT_EXTS

    targets = []
    for raw in args.paths:
        if not Path(raw).exists():
            print("crlf-doctor: no such path: %s" % raw, file=sys.stderr)
            return 2
        targets.extend(iter_script_files(raw, exts, SKIP_DIRS))

    if not targets:
        print("crlf-doctor: no script files found (extensions: %s)" % ", ".join(exts))
        return 0

    base = args.paths[0] if len(args.paths) == 1 else "."
    broken = []
    fixable = []

    print("crlf-doctor: scanning %d file(s) in %s" % (len(targets), base))
    for path in targets:
        status, crlf, bare_lf = analyze(path)
        rel = _display(path, base)
        if status == SKIPPED:
            if not args.quiet:
                print("  skip  %-28s binary or no line endings" % rel)
            continue
        if status == OK:
            if not args.quiet:
                print("  ok    %-28s CRLF" % rel)
            continue

        broken.append(rel)
        hint = HINTS.get(Path(path).suffix.lower(), "")
        detail = "LF only" if status == LF_ONLY else "mixed (%d bare LF)" % bare_lf
        if hint:
            detail += "  (%s)" % hint
        print("  FAIL  %-28s %s" % (rel, detail))

        if args.command == "fix":
            changed = to_crlf(path)
            if changed:
                fixable.append(rel)
                print("  fix   %-28s LF -> CRLF (%d line(s))" % (rel, changed))

    if not broken:
        print("all good: every script already uses CRLF")
        return 0

    if args.command == "fix":
        print("fixed %d of %d broken script(s)" % (len(fixable), len(broken)))
        return 0 if len(fixable) == len(broken) else 1

    print("%d of %d script(s) will break on double-click. Run: crlf-doctor fix ." % (len(broken), len(targets)))
    return 1