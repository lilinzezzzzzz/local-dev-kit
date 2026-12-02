# Ruff 规则模板

[`ruff.toml`](ruff.toml) 保存 VS Code 和 Zed 用户模板使用的 Ruff 规则，可以同步给不同项目使用。

## 用个人规则覆盖项目配置

如果项目已有 `ruff.toml` 或在 `pyproject.toml` 中定义了 `[tool.ruff]`，并且你希望终端里的 `ruff check`、`ruff format`、Zed 的 Ruff 检查任务及 CI 使用你的规则，就将 `tool-configs/ruff/ruff.toml` 同步到目标项目根目录的 `.ruff.toml`。按默认方式查找配置的 Ruff 命令会优先读取这个文件。

从 `dev-workspace` 仓库根目录运行以下命令，将 `/path/to/project` 换成目标项目路径。

```bash
cp -i tool-configs/ruff/ruff.toml "/path/to/project/.ruff.toml"
```

同一目录里的配置优先级为 `.ruff.toml` → `ruff.toml` → `pyproject.toml` 中的 `[tool.ruff]`。已有 `.ruff.toml` 时，`cp -i` 会在覆盖前询问。对要检查的 Python 文件运行 `ruff check --show-settings path/to/file.py` 并查看 `Settings path`，可以确认实际读取的配置。子目录里更近的配置和命令行显式指定的 `--config` 也会影响结果。 [Ruff 配置查找规则](https://docs.astral.sh/ruff/configuration/#config-file-discovery)

## 编辑器规则

应用 VS Code 和 Zed 的用户模板后，两边的 Ruff 会通过 `editorOnly` 直接使用各自内嵌的规则。更新 Ruff 规则时，同步更新这两个编辑器配置块。仓库中的一致性测试会比较三处规则。 [VS Code 配置](../vscode/python/settings.jsonc) · [Zed 配置](../zed/settings.json)
