# Ruff 个人规则

在 [ruff.toml](ruff.toml) 中维护个人规则。[VS Code 用户模板](../vscode/python/settings.jsonc) 用 `ruff.configuration` 指向本机软链接，设置 `ruff.configurationPreference` 为 `editorFirst`。项目中的 Ruff 配置仍然参与合并。

## 在 macOS 上建立软链接

在长期保留的 `local-dev-kit` 仓库根目录运行一次，再按 [VS Code 配置说明](../vscode/README.md#应用与迁移) 合并用户设置。若目标已存在，先检查它的内容和指向，保留需要的本机规则。

```bash
mkdir -p "$HOME/.config/ruff"
ln -s "$PWD/tool-configs/ruff/ruff.toml" "$HOME/.config/ruff/ruff.toml"
ls -l "$HOME/.config/ruff/ruff.toml"
```

确认链接指向当前仓库的 `tool-configs/ruff/ruff.toml`。仓库移动后需要更新链接。远程窗口或开发容器中的扩展也需要在其运行环境中读到这个路径。

## VS Code 的合并行为

- 个人行宽 88 优先于项目行宽。个人规则不固定 Python 目标版本和引号风格，项目可以提供这些设置。
- `lint.extend-select` 在项目已有的规则集上追加个人检查。没有指定基础规则集时沿用 Ruff 默认规则集。
- `lint.ignore` 保留个人的 `I001` 和 `E501` 忽略项。列表不会自动全部取并集，项目中的其他忽略项可能被覆盖。
- `lint.preview` 配合 `lint.explicit-preview-rules`，要求按完整编号选择预览规则，例如 `PLR6301`。
- 工作区中的 `ruff.*` 可覆盖 VS Code 用户设置。遇到差异时，先核对当前工作区的配置路径、优先级和所选 Python 环境。

## 终端与 CI

终端保留 Ruff 原生查找顺序。有项目配置时，CLI 优先采用最近的项目规则。没有项目配置时，Ruff 可能读取上述用户级文件。

本仓库的 [pyproject.toml](../../pyproject.toml) 通过 `extend` 引用这份规则，命令行检查无需依赖个人环境。修改 `ruff.toml` 会同时影响本仓库的检查和使用该链接的 VS Code 窗口。仅适用于本仓库的差异放在根目录的 `[tool.ruff]` 中。

可执行 `ruff check --show-settings path/to/file.py` 查看 CLI 加载的配置路径和行宽。该命令不反映 VS Code 合并后的设置。

[Ruff 编辑器设置](https://docs.astral.sh/ruff/editors/settings/#configurationpreference) · [规则选择](https://docs.astral.sh/ruff/linter/#rule-selection) · [配置查找顺序](https://docs.astral.sh/ruff/configuration/#config-file-discovery)
