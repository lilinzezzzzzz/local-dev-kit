"""读取 JSONC，并只编辑发生变化的设置，保留其余注释和文本。"""

from __future__ import annotations

import json
import os
import re
import stat
import tempfile
from collections.abc import Iterable
from copy import deepcopy
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class JsonNode:
    value: Any
    start: int
    end: int
    members: dict[str, JsonNode] = field(default_factory=dict)
    key_start: int | None = None
    trailing_comma: bool = False
    items: list[JsonNode] = field(default_factory=list)


def _reject_constant(value: str) -> None:
    raise ValueError(f"JSONC 不支持常量 {value}")


class JsoncParser:
    def __init__(self, text: str) -> None:
        self.text = text
        self.position = 1 if text.startswith("\ufeff") else 0
        self.decoder = json.JSONDecoder(parse_constant=_reject_constant)

    def skip_trivia(self) -> None:
        while self.position < len(self.text):
            if self.text[self.position] in " \t\r\n":
                self.position += 1
            elif self.text.startswith("//", self.position):
                end = self.text.find("\n", self.position)
                self.position = len(self.text) if end < 0 else end
            elif self.text.startswith("/*", self.position):
                end = self.text.find("*/", self.position + 2)
                if end < 0:
                    raise ValueError("JSONC 块注释未结束")
                self.position = end + 2
            else:
                return

    def parse(self) -> JsonNode | None:
        self.skip_trivia()
        if self.position == len(self.text):
            return None
        node = self.parse_value()
        self.skip_trivia()
        if self.position != len(self.text):
            raise ValueError(f"JSONC 根值之后存在额外内容, 位置 {self.position}")
        return node

    def parse_value(self) -> JsonNode:
        self.skip_trivia()
        if self.position >= len(self.text):
            raise ValueError("JSONC 值不完整")
        start = self.position
        char = self.text[start]
        if char == "{":
            return self.parse_object()
        if char == "[":
            return self.parse_array()
        value, self.position = self.decoder.raw_decode(self.text, self.position)
        return JsonNode(value, start, self.position)

    def expect(self, char: str) -> None:
        self.skip_trivia()
        if self.position >= len(self.text) or self.text[self.position] != char:
            raise ValueError(f"JSONC 位置 {self.position} 应为 {char}")
        self.position += 1

    def parse_array(self) -> JsonNode:
        start = self.position
        self.position += 1
        items = []
        trailing_comma = False
        self.skip_trivia()
        while self.position < len(self.text) and self.text[self.position] != "]":
            items.append(self.parse_value())
            self.skip_trivia()
            if self.text[self.position:self.position + 1] != ",":
                break
            self.position += 1
            self.skip_trivia()
            trailing_comma = self.text[self.position:self.position + 1] == "]"
        self.expect("]")
        return JsonNode(
            [item.value for item in items],
            start,
            self.position,
            trailing_comma=trailing_comma,
            items=items,
        )

    def parse_object(self) -> JsonNode:
        start = self.position
        self.position += 1
        members: dict[str, JsonNode] = {}
        trailing_comma = False
        self.skip_trivia()
        while self.position < len(self.text) and self.text[self.position] != "}":
            key_start = self.position
            key, self.position = self.decoder.raw_decode(self.text, self.position)
            if not isinstance(key, str):
                raise TypeError("JSONC 对象的键必须为字符串")
            if key in members:
                raise ValueError(f"JSONC 存在重复键: {key}")
            self.expect(":")
            node = self.parse_value()
            node.key_start = key_start
            members[key] = node
            self.skip_trivia()
            if self.position < len(self.text) and self.text[self.position] == ",":
                self.position += 1
                self.skip_trivia()
                trailing_comma = self.text[self.position:self.position + 1] == "}"
            else:
                break
        self.expect("}")
        return JsonNode(
            {key: node.value for key, node in members.items()},
            start,
            self.position,
            members=members,
            trailing_comma=trailing_comma,
        )


def load_settings(text: str, *, allow_empty: bool = False) -> dict[str, Any]:
    node = JsoncParser(text).parse()
    if node is None:
        if allow_empty:
            return {}
        raise ValueError("设置文件为空, 请先生成配置")
    if not isinstance(node.value, dict):
        raise TypeError("设置文件的根值必须为对象")
    return node.value


def same_value(left: Any, right: Any) -> bool:
    return json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True)


@dataclass
class SettingChange:
    path: tuple[str, ...]
    exists: bool
    previous: Any
    proposed: Any


def collect_changes(
    existing: dict[str, Any],
    proposed: dict[str, Any],
    prefix: tuple[str, ...] = (),
) -> list[SettingChange]:
    changes = []
    for key, value in proposed.items():
        path = (*prefix, key)
        exists = key in existing
        if exists and same_value(existing[key], value):
            continue
        if isinstance(value, dict) and ((exists and isinstance(existing[key], dict)) or (not exists and value)):
            changes.extend(collect_changes(existing.get(key, {}), value, path))
        else:
            changes.append(SettingChange(path, exists, existing.get(key), value))
    return changes


def selected_settings(existing: dict[str, Any], changes: list[SettingChange]) -> dict[str, Any]:
    result = deepcopy(existing)
    for change in changes:
        parent = result
        for key in change.path[:-1]:
            parent = parent.setdefault(key, {})
        parent[change.path[-1]] = deepcopy(change.proposed)
    return result


def read_text(path: Path) -> str:
    with path.open(encoding="utf-8", newline="") as stream:
        return stream.read()


def write_settings(
    target: Path,
    previous: str | None,
    content: str,
    *,
    expected_location: Path | None = None,
) -> None:
    location = expected_location or target.resolve()
    if target.is_symlink() or target.resolve() != location:
        raise ValueError("目标为符号链接, 请使用真实文件路径; 项目设置请先人工处理链接")
    current = read_text(target) if target.exists() else None
    if current != previous:
        raise ValueError("目标在预览后发生变化, 未写入, 请重新运行")
    target.parent.mkdir(parents=True, exist_ok=True)
    mode = stat.S_IMODE(target.stat().st_mode) if target.exists() else 0o600
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=target.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.chmod(mode)
        current = read_text(target) if target.exists() else None
        if current != previous or target.is_symlink() or target.resolve() != location:
            raise ValueError("目标在预览后发生变化, 未写入, 请重新运行")
        os.replace(temporary, target)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


TextEdit = tuple[int, int, str]


def _indent(text: str, position: int) -> str:
    line_start = text.rfind("\n", 0, position) + 1
    return re.match(r"[ \t]*", text[line_start:position]).group()


def _render(value: Any, indent: str) -> str:
    lines = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False).splitlines()
    return lines[0] + "".join("\n" + indent + line for line in lines[1:])


def _child_indent(text: str, node: JsonNode, positions: Iterable[int | None]) -> str:
    for position in positions:
        assert position is not None
        line_start = text.rfind("\n", 0, position) + 1
        if not text[line_start:position].strip():
            return text[line_start:position]
    return _indent(text, node.start) + "  "


def _append_entries(
    text: str,
    node: JsonNode,
    last: JsonNode | None,
    entries: list[str],
    edits: list[TextEdit],
) -> None:
    close = node.end - 1
    line_start = text.rfind("\n", 0, close) + 1
    insert = line_start if not text[line_start:close].strip() else close
    leading_comma = ""
    if last is not None and not node.trailing_comma:
        if last.end == insert:
            leading_comma = ","
        else:
            edits.append((last.end, last.end, ","))
    prefix = "" if insert and text[insert - 1] == "\n" else "\n"
    suffix = _indent(text, node.start) if insert == close else ""
    trailing_comma = "," if node.trailing_comma else ""
    content = leading_comma + prefix + ",\n".join(entries) + trailing_comma + "\n" + suffix
    edits.append((insert, insert, content))


def _apply_edits(text: str, edits: list[TextEdit]) -> str:
    newline = "\r\n" if "\r\n" in text else "\n"
    for start, end, replacement in sorted(edits, reverse=True):
        text = text[:start] + replacement.replace("\n", newline) + text[end:]
    return text


def _fill_empty(text: str, desired: dict[str, Any] | list[Any]) -> str:
    prefix = "\n" if text and not text.endswith("\n") else ""
    content = prefix + json.dumps(desired, ensure_ascii=False, indent=2) + "\n"
    return _apply_edits(text, [(len(text), len(text), content)])


def edit_settings(text: str, desired: dict[str, Any]) -> str:
    root = JsoncParser(text).parse()
    if root is None:
        return _fill_empty(text, desired)
    if not isinstance(root.value, dict):
        raise TypeError("设置文件的根值必须为对象")
    edits: list[TextEdit] = []

    def update(node: JsonNode, value: Any) -> None:
        if same_value(node.value, value):
            return
        if not isinstance(node.value, dict) or not isinstance(value, dict):
            position = node.key_start if node.key_start is not None else node.start
            edits.append((node.start, node.end, _render(value, _indent(text, position))))
            return
        if not node.value.keys() <= value.keys():
            raise ValueError("应用设置不会删除已有键")
        for key, child in node.members.items():
            update(child, value[key])
        additions = [(key, item) for key, item in value.items() if key not in node.members]
        if not additions:
            return
        indent = _child_indent(text, node, (child.key_start for child in node.members.values()))
        entries = [
            indent + json.dumps(key, ensure_ascii=False) + ": " + _render(item, indent)
            for key, item in additions
        ]
        _append_entries(text, node, next(reversed(node.members.values()), None), entries, edits)

    update(root, desired)
    text = _apply_edits(text, edits)
    if not same_value(load_settings(text), desired):
        raise ValueError("JSONC 编辑结果校验失败, 未写入")
    return text


def edit_array(text: str, desired: list[Any]) -> str:
    """按索引替换或追加根数组中的值，保留未编辑的条目。"""
    root = JsoncParser(text).parse()
    if root is None:
        return _fill_empty(text, desired)
    if not isinstance(root.value, list):
        raise TypeError("JSONC 根值必须为数组")
    if len(desired) < len(root.items):
        raise ValueError("JSONC 数组编辑不支持删除条目")
    edits: list[TextEdit] = []
    for index, item in enumerate(root.items):
        value = desired[index]
        if not same_value(item.value, value):
            edits.append((item.start, item.end, _render(value, _indent(text, item.start))))
    if len(desired) > len(root.items):
        indent = _child_indent(text, root, (item.start for item in root.items))
        entries = [indent + _render(value, indent) for value in desired[len(root.items):]]
        _append_entries(text, root, next(reversed(root.items), None), entries, edits)
    text = _apply_edits(text, edits)
    edited = JsoncParser(text).parse()
    if edited is None or not same_value(edited.value, desired):
        raise ValueError("JSONC 编辑结果校验失败, 未写入")
    return text
