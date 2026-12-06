# Zed 配置应用

本目录维护 [用户设置](settings.json) 和 [项目任务](tasks.json)。通过 [apply-config.sh](apply-config.sh) 从模板预览或应用配置。入口使用仓库的 uv 环境，可在任意工作目录运行，相对路径按调用时的工作目录解析。

## 使用方式

在仓库根目录运行以下命令。菜单会在写入前显示详细差异，在确认提示处直接回车会取消写入。

```bash
uv sync --locked
./tool-configs/zed/apply-config.sh
```

也可以直接指定配置和目标。命令行默认只预览，带 `--write` 时写入本次变更。

```bash
# 预览用户设置
./tool-configs/zed/apply-config.sh user --diff

# 应用到指定的 Zed 用户设置文件
./tool-configs/zed/apply-config.sh user --target /path/to/settings.json --write

# 预览项目任务
./tool-configs/zed/apply-config.sh project /path/to/project --diff

# 应用自备的项目任务模板
./tool-configs/zed/apply-config.sh project /path/to/project --source /path/to/tasks.json --write
```

## 合并行为

- `user` 将模板合并到 Zed 用户设置。macOS 默认使用 `~/.config/zed/settings.json`，Linux 和 FreeBSD 使用 `$XDG_CONFIG_HOME/zed/settings.json` 或 `~/.config/zed/settings.json`，Windows 使用 `%APPDATA%/Zed/settings.json`。自定义配置目录可用 `--target` 指定。嵌套对象逐项合并，显式设置的数组整体应用，目标中的额外设置和未编辑的注释保留。 [Zed 配置目录](https://zed.dev/faq#where-are-my-configuration-files-located)
- `project ROOT` 将任务合并到项目根目录的 `.zed/tasks.json`。同名任务整条应用，其他任务和未编辑的注释保留。默认模板包含本仓库的 `tests` 和 `scripts/vscode` 检查路径。用于其他项目时，可通过 `--source` 传入调整过的模板。应用后通过 Zed 的 `task: spawn` 运行这些任务。 [Zed Tasks](https://zed.dev/docs/tasks)
- 重复应用相同配置时保留目标文件的原文。目标文件须为普通文件或尚未创建，项目任务路径须位于项目内。

项目级 `.ruff.toml` 的同步方式见 [Ruff 配置说明](../ruff/README.md)。

## 验证入口

```bash
bash -n tool-configs/zed/apply-config.sh
uv run --locked python -B -m unittest discover -s tests -p test_zed_entrypoint.py
```
