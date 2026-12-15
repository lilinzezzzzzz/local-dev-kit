"""为已停止写入的迁移目录生成可比对的普通文件清单，不修改源目录。"""

from __future__ import annotations

import argparse
import hashlib
import os
import stat
import sys
from pathlib import Path


def fingerprint(info: os.stat_result) -> tuple[int, ...]:
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def manifest(root: Path, only: list[str] | None = None) -> bytes:
    """输出 SHA-256、字节数和以 ./ 开头的相对路径。失败时不返回部分清单。"""
    if only and any(
        Path(name).name != name or name in ("", ".", "..") for name in only
    ):
        raise ValueError("--only 只接受根目录中的普通文件名")
    rows: list[str] = []

    def visit(directory: Path) -> None:
        before = directory.lstat()
        if not stat.S_ISDIR(before.st_mode):
            raise ValueError("来源必须是真实目录")
        names = sorted(set(only)) if only else sorted(os.listdir(directory))
        for name in names:
            # macOS openrsync 远程读取文件列表时会把这两种顶层路径当成注释。
            if directory == root and name.startswith(("#", ";")):
                raise ValueError("顶层名称以 # 或 ; 开头，请单独处理")
            if any(ord(char) < 32 or ord(char) == 127 for char in name):
                raise ValueError("文件名含控制字符，请单独处理")
            path = directory / name
            info = path.lstat()
            if not only and stat.S_ISDIR(info.st_mode):
                visit(path)
                continue
            if not stat.S_ISREG(info.st_mode):
                raise ValueError(
                    f"请单独处理非普通文件或链接：{path.relative_to(root)}"
                )
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
                if fingerprint(info) != fingerprint(os.fstat(stream.fileno())):
                    raise ValueError("读取期间文件发生变化，请暂停写入后重试")
            rows.append(
                f"{digest.hexdigest()}\t{info.st_size}\t./{path.relative_to(root)}\n"
            )
        if fingerprint(before) != fingerprint(directory.lstat()):
            raise ValueError("扫描期间目录发生变化，请暂停写入后重试")

    visit(root)
    if not rows:
        raise ValueError("没有可迁移的普通文件")
    return "".join(rows).encode("utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="已核准的来源或接收目录")
    parser.add_argument("--only", nargs="+", help="仅列出指定的顶层普通文件")
    args = parser.parse_args()
    try:
        sys.stdout.buffer.write(manifest(args.root, args.only))
    except (OSError, ValueError) as error:
        print(f"清单生成失败：{error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
