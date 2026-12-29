# Zed 用户配置

基于 macOS 上的 Zed 1.33.0，保留常用的 VS Code 键位和编辑习惯。界面、编辑器、终端和 Markdown 预览中的代码使用 Source Code Pro。模板启用 Display P3，使用 macOS Classic Dark 和 Material Icon Theme。要复现这套外观，在系统中安装字体，并在 Zed 的扩展面板安装 **macOS Classic Theme** 和 **Material Icon Theme**。已经有喜欢的外观时，可以保留自己的 `theme` 和 `icon_theme`。

## 手动合并

1. 在 Zed 按 `⌘⇧P`，运行 `zed: open settings file` 打开 `~/.config/zed/settings.json`。按需合并 [settings.jsonc](settings.jsonc) 的设置。已有 `terminal`、`languages`、`git` 等对象时逐项合并。遇到 `file_scan_exclusions` 等已有数组时，核对并保留项目所需的条目。列表中的 `"..."` 用于继承 Zed 的默认排除项。
2. 运行 `zed: open keymap file` 打开 `~/.config/zed/keymap.json`，将 [keymap.jsonc](keymap.jsonc) 中需要的绑定合并到现有数组。相同上下文里已有同一按键时，选择要保留的动作。
3. 保存后在一个常用项目中试文件跳转、编辑器导航、格式化和 Git 面板。项目需要专用的设置时，在其根目录使用 `.zed/settings.json`。字体、终端和快捷键等偏好放在用户配置里，项目解释器通过 Zed 的工具链选择器设置，工作区信任按打开的目录决定。

[Zed 设置文档](https://zed.dev/docs/configuring-zed) · [Zed 键位文档](https://zed.dev/docs/key-bindings)

## 快捷键

| 操作 | macOS 键位 | 说明 |
| --- | --- | --- |
| 导航后退 / 前进 | `⌥⌘←` / `⌥⌘→` | 模板将这组键从切换标签页改为导航历史。切换标签页仍可用 `⌘{` / `⌘}`。 |
| 格式化全文 | `⌥⌘L` | 使用当前语言的格式化器。有选区时，此键也会格式化全文。 |
| 格式化选区 | `⌘K` 后按 `⌘F` | 使用 VS Code 基础键位已有的选区格式化。 |
| 全部折叠 / 展开 | `⌘K` 后按 `⌘0` / `⌘J` | 使用 Zed 已有的绑定。 |

## Python 项目检查

- 打开项目的 Python 文件，在状态栏确认所选工具链指向项目的虚拟环境。新开一个内置终端，用 `python -c 'import sys; print(sys.executable)'` 检查终端解释器。
- Zed 默认使用 Basedpyright 和 Ruff。如果选定环境装有 Ruff，Zed 会使用该版本。检查跳转、诊断或格式结果时，先核对环境里的 `ruff --version` 和项目规则，再和 VS Code 对照。
- 模板中的 Python 保存动作关闭了自动格式化，手动格式化也关闭了 Ruff 的自动整理导入。可以选一份 Python 文件分别试保存、全文格式化和选区格式化，确认改动符合预期。
- 个人 Ruff 规则统一维护在 [Ruff 配置](../ruff/README.md)。VS Code 的 `editorFirst` 属于编辑器设置。如果希望 Zed 也优先采用这份个人规则，在 Zed 用户设置的 `lsp.ruff.initialization_options.settings` 中指定规则文件的本机路径（`configuration`）和 `configurationPreference: "editorFirst"`。

[Zed Python 文档](https://zed.dev/docs/languages/python) · [Ruff 编辑器设置](https://docs.astral.sh/ruff/editors/settings/#configurationpreference)
