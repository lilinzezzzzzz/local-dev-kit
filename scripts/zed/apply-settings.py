"""预览或应用 Zed 用户设置与项目任务。"""

from __future__ import annotations

import argparse
import difflib
import os
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "vscode"))
from jsonc_settings import (
    JsoncParser,
    collect_changes,
    edit_array,
    edit_settings,
    load_settings,
    read_text,
    same_value,
    selected_settings,
    write_settings,
)

CONFIG_DIR = Path(__file__).resolve().parents[2] / "tool-configs/zed"


def user_settings_path() -> Path:
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA")
        if not appdata:
            raise ValueError("未找到 APPDATA, 请通过 --target 指定用户设置")
        return Path(appdata) / "Zed/settings.json"
    if sys.platform.startswith(("linux", "freebsd")):
        config_home = Path(os.environ.get("XDG_CONFIG_HOME", ""))
        if config_home.is_absolute():
            return config_home / "zed/settings.json"
    return Path.home() / ".config/zed/settings.json"


def load_tasks(text: str, *, allow_empty: bool = False) -> list[dict[str, Any]]:
    node = JsoncParser(text).parse()
    if node is None and allow_empty:
        return []
    if node is None or not isinstance(node.value, list):
        raise ValueError("项目任务文件的根值必须为数组")
    for task in node.value:
        if not (
            isinstance(task, dict)
            and isinstance(task.get("label"), str)
            and isinstance(task.get("command"), str)
        ):
            raise TypeError("每个项目任务都必须包含字符串类型的 label 和 command")
    return node.value


def merge_tasks(
    existing: list[dict[str, Any]],
    template: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], int, int]:
    remaining = {task["label"]: task for task in template}
    if len(remaining) != len(template):
        raise ValueError("任务模板存在重复的 label")
    matched = set()
    updated = existing.copy()
    changed = 0
    for index, task in enumerate(existing):
        label = task["label"]
        if label in matched:
            raise ValueError(f"目标中有多个同名任务: {label}")
        if label not in remaining:
            continue
        matched.add(label)
        replacement = remaining.pop(label)
        if not same_value(task, replacement):
            updated[index] = replacement
            changed += 1
    updated.extend(remaining.values())
    return updated, len(remaining), changed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="apply-config.sh", description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    user = subcommands.add_parser("user", help="合并 Zed 用户设置")
    user.add_argument("--target", type=Path, help="指定用户 settings.json 的路径")
    project = subcommands.add_parser("project", help="合并项目 .zed/tasks.json")
    project.add_argument("root", type=Path, help="已有的项目根目录")
    project.add_argument("--source", type=Path, help="使用按项目调整的任务模板")
    for command in (user, project):
        command.add_argument("--diff", action="store_true", help="显示配置文件差异")
        command.add_argument("--write", action="store_true", help="写入预览中的变更")
    return parser


def ask(question: str) -> str:
    print(f"\n[?] {question}")
    return input("  > ").strip()


def interactive_args(parser: argparse.ArgumentParser) -> argparse.Namespace | None:
    print("\n1. 用户设置 (默认)\n2. 项目任务\n0. 取消")
    while True:
        choice = ask("选择要应用的配置") or "1"
        if choice == "1":
            return parser.parse_args(["user"])
        if choice == "2":
            root = ask("请输入项目根目录")
            if not root:
                raise ValueError("项目根目录不能为空")
            return parser.parse_args(["project", "--", root])
        if choice == "0":
            return None
        print("[!] 请输入 1, 2 或 0")


def confirm_write() -> bool:
    while True:
        choice = ask("是否写入以上变更? [y/N]").lower()
        if choice in {"", "n", "no"}:
            return False
        if choice in {"y", "yes"}:
            return True
        print("[!] 请输入 y 或 n (回车默认不写入)")


def apply(args: argparse.Namespace, *, interactive: bool) -> None:
    project = None
    if args.command == "user":
        source = CONFIG_DIR / "settings.json"
        target = (args.target or user_settings_path()).expanduser().absolute()
    else:
        project = args.root.expanduser().resolve()
        if not project.is_dir():
            raise ValueError(f"项目根目录不存在: {project}")
        source = (args.source or CONFIG_DIR / "tasks.json").expanduser().absolute()
        target = project / ".zed/tasks.json"

    if not source.is_file():
        raise ValueError(f"找不到配置模板: {source}")
    if target.is_symlink() or (target.exists() and not target.is_file()):
        raise ValueError(f"目标必须为普通文件或尚未创建: {target}")
    location = target.resolve()
    if project is not None and not location.is_relative_to(project):
        raise ValueError(f"项目任务路径指向项目外: {target}")

    template = read_text(source)
    previous = read_text(target) if target.exists() else None
    if args.command == "user":
        existing = load_settings(previous or "", allow_empty=True)
        changes = collect_changes(existing, load_settings(template))
        added = sum(not change.exists for change in changes)
        changed = len(changes) - added
        desired = selected_settings(existing, changes)
        content = template if previous is None else edit_settings(previous, desired)
    else:
        existing_tasks = load_tasks(previous or "", allow_empty=True)
        desired_tasks, added, changed = merge_tasks(existing_tasks, load_tasks(template))
        content = template if previous is None else edit_array(previous, desired_tasks)

    print(f"\n-- 配置预览 --\n来源: {source}\n目标: {target}")
    print(f"新增: {added} 项; 同名值不同: {changed} 项")
    if not (added or changed):
        print("[结果] 配置已一致, 无需写入")
        return
    if interactive or args.diff:
        lines = difflib.unified_diff(
            (previous or "").splitlines(),
            content.splitlines(),
            fromfile=str(target),
            tofile=f"{target} (应用后)",
            n=0,
            lineterm="",
        )
        print("\n".join(lines))
    if interactive and not confirm_write():
        print("[结果] 已取消, 未写入")
    elif interactive or args.write:
        write_settings(target, previous, content, expected_location=location)
        print("[完成] 已写入")
    else:
        print("[结果] 仅预览, 加 --write 写入")


def main() -> int:
    parser = build_parser()
    arguments = sys.argv[1:]
    try:
        args = parser.parse_args(arguments) if arguments else interactive_args(parser)
        if args is None:
            print("[结果] 已取消, 未写入")
        else:
            apply(args, interactive=not arguments)
        return 0
    except EOFError:
        print("\n[结果] 已取消, 未写入")
        return 0
    except KeyboardInterrupt:
        print("\n[结果] 操作已中断")
        return 130
    except (OSError, ValueError, TypeError, RuntimeError) as error:
        print(f"[错误] {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
