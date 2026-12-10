from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).parents[1]
TERMINAL_DIR = REPO_ROOT / "tool-configs/terminal"
FULLWIDTH_PUNCTUATION = re.compile(r"[：，？！（）。”“]")


@unittest.skipUnless(shutil.which("bash"), "终端脚本测试需要 Bash")
class TerminalScriptsTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="agent-task.")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.fake_home = self.root / "home"
        self.fake_home.mkdir()
        self.terminal_copy = self.root / "terminal"
        shutil.copytree(TERMINAL_DIR, self.terminal_copy)
        self.apply_script = self.terminal_copy / "apply-config.sh"
        self.sync_script = self.terminal_copy / "scripts/sync-config.sh"

    def run_script(
        self,
        script: Path,
        *args: str,
        extra_env: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        env = {
            **os.environ,
            "HOME": str(self.fake_home),
            **(extra_env or {}),
        }
        return subprocess.run(
            ["bash", str(script), *args],
            cwd=self.terminal_copy,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_shell_syntax_and_ascii_punctuation(self) -> None:
        shell_scripts = (
            TERMINAL_DIR / "apply-config.sh",
            TERMINAL_DIR / "scripts/sync-config.sh",
            TERMINAL_DIR / "scripts/install-macos.sh",
            TERMINAL_DIR / "scripts/install-ubuntu.sh",
        )
        for script in shell_scripts:
            result = subprocess.run(
                ["bash", "-n", str(script)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, f"{script}: {result.stderr}")

            for line_no, line in enumerate(
                script.read_text(encoding="utf-8").splitlines(),
                start=1,
            ):
                stripped = line.lstrip()
                if stripped.startswith("#"):
                    continue
                if any(
                    token in stripped
                    for token in (
                        "echo ",
                        "print_status ",
                        "print_warning ",
                        "print_error ",
                        "read ",
                    )
                ):
                    self.assertIsNone(
                        FULLWIDTH_PUNCTUATION.search(stripped),
                        f"{script}:{line_no} 包含全角标点: {stripped}",
                    )

        if shutil.which("zsh"):
            zsh_result = subprocess.run(
                ["zsh", "-n", str(TERMINAL_DIR / "configs/zshrc")],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(zsh_result.returncode, 0, zsh_result.stderr)

    def test_apply_config_copies_is_idempotent_and_backs_up_only_on_diff(self) -> None:
        first = self.run_script(self.apply_script, "--no-prompt")
        self.assertEqual(first.returncode, 0, first.stderr)
        expected_targets = (
            self.fake_home / ".zshrc",
            self.fake_home / ".config/ghostty/config",
            self.fake_home / ".config/tmux/tmux.conf",
            self.fake_home / ".config/starship.toml",
        )
        for target in expected_targets:
            self.assertTrue(target.is_file(), f"缺少目标文件: {target}")
        self.assertEqual(list(self.fake_home.rglob("*.backup.*")), [])

        second = self.run_script(self.apply_script, "--no-prompt")
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("已是最新, 跳过覆盖", second.stdout)
        self.assertEqual(list(self.fake_home.rglob("*.backup.*")), [])

        zshrc_path = self.fake_home / ".zshrc"
        zshrc_path.write_text(
            zshrc_path.read_text(encoding="utf-8") + "\n# local edit\n",
            encoding="utf-8",
        )
        (self.fake_home / ".tmux.conf").write_text("# legacy\n", encoding="utf-8")

        third = self.run_script(self.apply_script, "--no-prompt")
        self.assertEqual(third.returncode, 0, third.stderr)
        self.assertIn("已备份", third.stdout)
        self.assertIn("检测到 ~/.tmux.conf", third.stdout)
        backups = list(self.fake_home.rglob("*.backup.*"))
        self.assertEqual(len(backups), 1)
        self.assertTrue(backups[0].name.startswith(".zshrc.backup."))

    def test_apply_config_rejects_unknown_flag(self) -> None:
        result = self.run_script(self.apply_script, "--unknown-flag")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("未知参数", result.stdout)

    def test_sync_config_round_trip_detects_changes(self) -> None:
        applied = self.run_script(self.apply_script, "--no-prompt")
        self.assertEqual(applied.returncode, 0, applied.stderr)

        unchanged = self.run_script(self.sync_script)
        self.assertEqual(unchanged.returncode, 0, unchanged.stderr)
        self.assertIn("无变更", unchanged.stdout)
        if os.uname().sysname == "Darwin":
            self.assertNotIn("input-method.conf", unchanged.stdout)

        tmux_target = self.fake_home / ".config/tmux/tmux.conf"
        tmux_target.write_text(
            tmux_target.read_text(encoding="utf-8") + "\n# synced edit\n",
            encoding="utf-8",
        )
        synced = self.run_script(self.sync_script)
        self.assertEqual(synced.returncode, 0, synced.stderr)
        self.assertIn("已同步 tmux 配置", synced.stdout)
        self.assertIn(
            "# synced edit",
            (self.terminal_copy / "configs/tmux.conf").read_text(encoding="utf-8"),
        )


if __name__ == "__main__":
    unittest.main()
