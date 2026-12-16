# Ruff 规则模板

[`ruff.toml`](ruff.toml) 保存 VS Code 用户模板使用的 Ruff 规则，可按需同步到不同项目。

## 用个人规则覆盖项目配置

如果项目已有 `ruff.toml` 或在 `pyproject.toml` 中定义了 `[tool.ruff]`，并且你希望终端或 CI 中的 `ruff check` 和 `ruff format` 使用个人规则，可将 `tool-configs/ruff/ruff.toml` 同步到目标项目根目录的 `.ruff.toml`。按默认方式查找配置的 Ruff 命令会优先读取这个文件。

从 `local-dev-kit` 仓库根目录运行以下命令，将 `/path/to/project` 换成目标项目路径。

```bash
cp -i tool-configs/ruff/ruff.toml "/path/to/project/.ruff.toml"
```

同一目录里的配置优先级为 `.ruff.toml` → `ruff.toml` → `pyproject.toml` 中的 `[tool.ruff]`。已有 `.ruff.toml` 时，`cp -i` 会在覆盖前询问。对要检查的 Python 文件运行 `ruff check --show-settings path/to/file.py` 并查看 `Settings path`，可以确认实际读取的配置。子目录里更近的配置和命令行显式指定的 `--config` 也会影响结果。 [Ruff 配置查找规则](https://docs.astral.sh/ruff/configuration/#config-file-discovery)

## 编辑器规则

应用 [VS Code 用户模板](../vscode/python/settings.jsonc) 后，Ruff 通过 `editorOnly` 使用模板内嵌的规则。修改 `ruff.toml` 时，同步更新模板中的 `ruff.configuration`。仓库测试会检查两处规则是否一致。
