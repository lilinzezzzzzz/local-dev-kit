from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts/vscode"))
from jsonc_settings import JsoncParser, load_settings


@unittest.skipUnless(shutil.which("bash"), "Shell 入口需要 Bash")
class ZedEntrypointTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="agent-task.")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.repository = self.root / "repository with spaces"
        self.config = self.repository / "tool-configs/zed"
        self.config.mkdir(parents=True)
        self.entrypoint = self.config / "apply-config.sh"
        for relative in (
            "tool-configs/zed/apply-config.sh",
            "scripts/zed/apply-settings.py",
            "scripts/vscode/jsonc_settings.py",
        ):
            destination = self.repository / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO_ROOT / relative, destination)

        self.user_template = self.config / "settings.json"
        self.user_template.write_text(
            '// 用户模板\n{"theme":"Ayu Dark","lsp":{"ruff":{"settings":{"lineLength":88}}}}\n',
            encoding="utf-8",
        )
        self.project_template = self.config / "tasks.json"
        self.tasks = [
            {"label": "同步依赖", "command": "uv", "args": ["sync", "--locked"]},
            {"label": "检查", "command": "ruff", "args": ["check", "."]},
        ]
        self.project_template.write_text(json.dumps(self.tasks), encoding="utf-8")

        self.cwd = self.root / "caller directory"
        self.cwd.mkdir()
        self.project = self.cwd / "project with spaces"
        self.project.mkdir()
        self.tasks_file = self.project / ".zed/tasks.json"
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        uv = bin_dir / "uv"
        uv.write_text(
            '#!/usr/bin/env bash\nset -eu\n'
            '[ "$1" = run ] && [ "$2" = --project ] && [ "$3" = "$TEST_REPOSITORY" ] '
            '&& [ "$4" = --locked ] && [ "$5" = python ] && [ "$6" = -B ] || exit 97\n'
            'shift 5\nexec "$TEST_PYTHON" "$@"\n',
            encoding="utf-8",
        )
        uv.chmod(0o755)
        self.environment = {
            **os.environ,
            "PATH": str(bin_dir) + os.pathsep + os.environ.get("PATH", ""),
            "TEST_REPOSITORY": str(self.repository),
            "TEST_PYTHON": sys.executable,
        }

    def run_entrypoint(
        self, *args: str, input_text: str = "",
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["bash", str(self.entrypoint), *args],
            input=input_text,
            cwd=self.cwd,
            env=self.environment,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_user_preview_and_merge_preserve_unrelated_values_and_comments(self) -> None:
        target = self.cwd / "user settings.json"
        original = (
            b'{\r\n  // local settings\r\n  "theme": "One Dark",\r\n'
            b'  "lsp": {"ruff":{"settings":{"lint": false}},"custom": {}},\r\n}\r\n'
        )
        target.write_bytes(original)

        preview = self.run_entrypoint("user", "--target", target.name, "--diff")
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertIn("One Dark", preview.stdout)
        self.assertIn("Ayu Dark", preview.stdout)
        self.assertEqual(target.read_bytes(), original)

        applied = self.run_entrypoint("user", "--target", target.name, "--write")
        self.assertEqual(applied.returncode, 0, applied.stderr)
        self.assertEqual(load_settings(target.read_text()), {
            "theme": "Ayu Dark",
            "lsp": {"ruff": {"settings": {"lint": False, "lineLength": 88}}, "custom": {}},
        })
        self.assertIn(b"// local settings\r\n", target.read_bytes())
        self.assertNotIn(b"\n", target.read_bytes().replace(b"\r\n", b""))

    def test_user_creates_settings_only_on_write(self) -> None:
        target = self.root / "custom config" / "settings.json"
        result = self.run_entrypoint("user", "--target", str(target))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(target.parent.exists())
        result = self.run_entrypoint("user", "--target", str(target), "--write")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(target.read_bytes(), self.user_template.read_bytes())

    def test_project_merges_tasks_by_label_and_does_not_rewrite_on_retry(self) -> None:
        self.tasks_file.parent.mkdir()
        self.tasks_file.write_text(
            '[\n  {"label":"Local","command":"pwd","env":{"MODE":"dev"}}, // keep\n'
            '  {"label":"同步依赖","command":"old","hooks":["create_worktree"]},\n]\n',
            encoding="utf-8",
        )
        command = ("project", self.project.name, "--write")
        applied = self.run_entrypoint(*command)
        self.assertEqual(applied.returncode, 0, applied.stderr)
        content = self.tasks_file.read_text()
        self.assertIn('// keep\n', content)
        node = JsoncParser(content).parse()
        assert node is not None
        self.assertEqual(node.value, [
            {"label": "Local", "command": "pwd", "env": {"MODE": "dev"}},
            *self.tasks,
        ])

        before = self.tasks_file.read_bytes(), self.tasks_file.stat().st_mtime_ns
        repeated = self.run_entrypoint(*command)
        self.assertEqual(repeated.returncode, 0, repeated.stderr)
        self.assertIn("无需写入", repeated.stdout)
        self.assertEqual((self.tasks_file.read_bytes(), self.tasks_file.stat().st_mtime_ns), before)

    def test_project_custom_source_is_relative_to_caller(self) -> None:
        source = self.cwd / "custom tasks.json"
        source.write_text('[{"label":"Custom","command":"pwd"}]\n', encoding="utf-8")
        result = self.run_entrypoint("project", self.project.name, "--source", source.name, "--write")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.tasks_file.read_bytes(), source.read_bytes())

    def test_interactive_project_requires_write_confirmation(self) -> None:
        menu = f"2\n{self.project.name}\n"
        cancelled = self.run_entrypoint(input_text=menu + "\n")
        self.assertEqual(cancelled.returncode, 0, cancelled.stderr)
        self.assertIn("是否写入以上变更", cancelled.stdout)
        self.assertFalse(self.tasks_file.parent.exists())
        applied = self.run_entrypoint(input_text=menu + "y\n")
        self.assertEqual(applied.returncode, 0, applied.stderr)
        self.assertEqual(json.loads(self.tasks_file.read_text()), self.tasks)

    def test_project_rejects_ambiguous_task_labels(self) -> None:
        self.tasks_file.parent.mkdir()
        original = json.dumps([self.tasks[0], self.tasks[0]])
        self.tasks_file.write_text(original, encoding="utf-8")
        result = self.run_entrypoint("project", self.project.name, "--write")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("多个同名任务", result.stderr)
        self.assertEqual(self.tasks_file.read_text(), original)

    @unittest.skipIf(os.name == "nt", "Windows 建立符号链接需要额外权限")
    def test_project_rejects_zed_directory_link_outside_project(self) -> None:
        outside = self.root / "outside"
        outside.mkdir()
        (self.project / ".zed").symlink_to(outside, target_is_directory=True)
        result = self.run_entrypoint("project", self.project.name, "--write")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("指向项目外", result.stderr)
        self.assertFalse((outside / "tasks.json").exists())
