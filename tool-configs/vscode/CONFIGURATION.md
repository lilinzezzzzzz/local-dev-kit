# VS Code 配置行为与设计说明

[使用指南](README.md)介绍如何预览和应用配置。[维护规则](AGENTS.md)列出源模板、修改边界和验证命令。

## 设置的生效范围

生成器将用户级设置合并成一份文件，供当前 Profile 下的项目共享。项目级设置按语言分别生成，用于保留环境文件、源码布局、测试及构建差异。

| 生成文件 | 源模板合并顺序 |
| --- | --- |
| `settings-user.jsonc` | [通用](common/settings.jsonc) → [Python](python/settings.jsonc) → [Go](golang/settings.jsonc) |
| `settings-project-python.jsonc` | [项目共享](common/project-settings.jsonc) → [Python 项目](python/project-settings.jsonc) |
| `settings-project-golang.jsonc` | [项目共享](common/project-settings.jsonc) → [Go 项目](golang/project-settings.jsonc) |

生成时同名对象递归合并，数组和其他值以后面的模板为准。项目共享模板提供 GitLab CI 的 `!reference sequence` 标签，不使用该标签的项目可以跳过此项。

### 用户级与项目级的优先级

同一项、同一语言层级下，项目设置优先于用户设置。对象设置会合并，数组会整体替换。

语言专用设置优先于普通编辑器设置。例如用户默认中的 `[python].editor.formatOnSave`，应通过项目的 `[python]` 块覆盖，不能只在项目顶层写 `editor.formatOnSave`。

若应用用户配置后行为没有变化，检查项目的 `.vscode/settings.json`、当前 Profile 和远程环境中是否仍有覆盖。

### 跨项目生效的偏好

用户模板中的 `[python]`、`[go]` 等语言块会按文件语言模式生效。Makefile 和 Dockerfile 的规则虽然放在 Go 用户模板中，但所有项目都能使用。

- Makefile 使用 Tab，显示宽度为 4。Dockerfile 使用 4 个空格缩进。
- Makefile 缩进规则无需安装扩展。[通用用户模板](common/settings.jsonc)将 `makefile.configureOnOpen` 设为 `true`。[按需安装 Makefile Tools](README.md#按需安装) 后，扩展会在打开 Makefile 项目目录时自动配置项目。需要手动配置的项目可在 `.vscode/settings.json` 中将该项设为 `false`。
- 通用模板中的文件排除与监听排除适用于所有项目，项目可按需覆盖。
- 用户模板不设置 Notebook 保存动作。Python 测试发现由项目覆盖控制。

### 编辑与保存

- 编辑器失去焦点时自动保存（`files.autoSave` 为 `onFocusChange`）。切换到终端等操作也可能写入文件，触发热重载和语言专属的保存动作。文本默认使用 UTF-8 和 LF，保存时补齐文件末尾换行、清理多余空行，保留行尾空格。
- 括号和引号按语言规则闭合。补全默认使用插入模式，Enter 键仅在建议会改变文本时接受补全。
- JSON 和 JSONC 使用内置格式化器，保存时格式化。JSON、JSONC、YAML 和 TOML 的默认缩进宽度为 2。YAML 扩展使用 Compose 规范校验 `compose.yml`、`compose.yaml`、`docker-compose.yml` 和 `docker-compose.yaml`。

### 窗口、搜索与终端

- 使用 Dark Modern 原生配色，默认显示辅助侧边栏。关闭单击和快速打开预览，每个编辑器组独立设置 12 个编辑器的上限。
- 资源管理器保留 `.spec`、`.venv`、`venv` 和 `node_modules`。搜索跟随符号链接，跳过依赖目录、虚拟环境和常见构建产物。搜索仍尊重项目和全局忽略规则，若共享文档未出现在结果中，可临时关闭搜索视图的“使用排除设置和忽略文件”。
- 集成终端保留会话恢复功能，分屏继承当前目录。各平台的 `terminal.integrated.env.*` 设置 Python 标准流编码为 UTF-8，并关闭字节码文件写入。
- [通用模板](common/settings.jsonc)保留三个平台的终端环境变量。macOS 本地终端使用 `terminal.integrated.env.osx`，本机可省略 `terminal.integrated.env.windows` 和 `terminal.integrated.env.linux`。这项[检查规则](AGENTS.md#macos-本地终端的预期平台差异)不改变配置生成或应用行为。

### 多仓库与工作树

通用模板将 `scm.repositories.selectionMode` 设为 `single`，“更改”列表只显示选中的仓库或工作树。活动栏“源代码管理”图标只统计当前聚焦项的更改（`scm.countBadge` 为 `focused`）。存储库列表中，各仓库和工作树仅在有更改时显示各自的数量（`scm.providerCountBadge` 为 `auto`）。

`window.title` 在文件名和工作区名称后追加活动分支名（`${activeRepositoryBranchName}`），方便区分打开了同名目录的窗口。

- 存储库按路径排序，`scm.repositories.visible` 为 `0` 时可拖动分隔线调节面板高度。
- VS Code 自动从默认远端抓取更新，抓取时不主动清理旧的远程跟踪引用。若 Git 自身配置了 `fetch.prune` 或 `remote.<name>.prune`，仍应核对其行为。
- 内置 Git 扩展关闭智能提交和跳过钩子的提交选项，同步前询问。向 `main` 或 `master` 提交时额外提示。此提醒仅适用于 VS Code 内置 Git 操作。

### 本机工具路径与远程环境

- 不把个人绝对路径、凭证和机器私有配置写进模板。
- `go.alternateTools.go` 固定为 `~/.local/share/mise/shims/go`，不会自动探测本机工具链。未使用 mise 时，在实际用户设置中按需调整。
- 模板不固定 `todo-tree.ripgrep.ripgrep`。本机已有的 Homebrew ripgrep 路径应在合并用户设置时保留。
- SSH 主机或开发容器可以有独立的远程设置，工具路径应匹配实际运行环境，不应照搬本机绝对路径。
- 模板不指定 `http.proxy` 或 `http.proxySupport`，保留 VS Code 默认代理行为，TUN 分流由本机网络工具管理。模板不更改证书验证。
- 应用脚本保留模板之外的已有设置。迁移旧版本时，可按需清理旧的 `http.proxySupport: "off"`、颜色覆盖和排除规则，尤其是 `files.exclude` 和 `search.exclude` 中的 `**/.spec`。

## 内置扩展禁用范围

[通用设置](common/settings.jsonc)通过 `chat.disableAIFeatures` 关闭内置 AI 功能，通过 `chat.agent.enabled` 关闭聊天的 Agent 模式。VS Code 1.151.1 中，仅关闭这些功能后，JS/TS 聊天扩展仍可能在启动完成后激活。

按[禁用清单](common/extensions-disabled.jsonc)在目标 Profile 中全局禁用 GitHub Copilot Chat（`GitHub.copilot-chat`）和 JS/TS 聊天扩展（`TypeScriptTeam.jsts-chat-features`）。保留提供补全、跳转和类型检查的 `vscode.typescript-language-features`。禁用聊天扩展不会阻止 Agent Host 启动。

清单中的 `disabled` 仅约束目标 Profile 的全局禁用状态。移除条目只解除管理要求，不自动启用扩展。工作区覆盖另行核对。使用[扩展视图持久禁用](https://code.visualstudio.com/docs/configure/extensions/extension-marketplace#disable-an-extension)，操作见[恢复步骤](README.md#恢复内置扩展禁用状态)。`code --disable-extension` 只对新窗口临时生效。

## 脚本如何处理配置

[统一入口](apply-config.sh) 按自身位置定位仓库，用 `uv run --project <仓库根目录> --locked` 运行脚本。仓库的 `.python-version` 固定 Python 3.14，脚本兼容 Python 3.11 及以上版本。首次运行可能准备仓库环境。调用者的工作目录不变，相对项目路径仍从调用位置解析。

生成阶段仅更新仓库内的产物。应用阶段读取对应产物和目标文件，结合项目识别结果提出建议。用户模式默认定位 VS Code 稳定版的默认 Profile，不探测活动 Profile。Go 模式不推断模块布局，也不运行 Go 命令。

交互和命令行的写入条件见[快速开始](README.md#快速开始)。应用流程隐藏正常的生成日志，错误仍会显示。可用 `--generate-only` 查看生成结果。主入口和子命令的帮助均不会触发生成。

在没有 Bash 的环境中，可以从仓库根目录直接运行 Python 实现。直接进入应用菜单会读取已有产物，需要先完成生成。

```bash
uv run --locked python -B scripts/vscode/merge-settings.py
uv run --locked python -B scripts/vscode/apply-settings.py
```

### 合并与写入保护

- **变更预览**按新增和同名值不同分别计数。已有对象按子项比较，数组作为整体。相同值不询问。交互模式先展示全部建议，逐项模式还会展示最终选中的差异。`--conflicts` 已移除。
- **保留本地内容**。只改选中的字段，保留其他键、未修改字段的注释和原换行风格。整体替换数组或值时，其内部注释可能随之丢失。已停用的测试参数可能保留，但不会由已禁用的框架运行。
- **拒绝写入**。先修复重复键或无效 JSONC。目标文件为符号链接、项目 `.vscode` 链接指向项目外、预览后文件内容或实际位置发生变化时，脚本拒绝写入。核实路径和当前内容后重新预览。
- **重复应用**。目标内容一致时不改写文件。交互选择先保存在内存中，最后统一写入。支持 `readline` 或 libedit 时可用光标编辑和中文退格，脚本关闭输入历史记录。缺少模块时使用普通输入。

## 快捷键

导航和格式化使用 PyCharm 风格的按键，全部折叠 / 展开使用 VS Code 默认按键，并显式保留在 `common/keybindings.jsonc` 中方便查阅。

macOS 修饰键按键盘布局顺序 `Control → Option → Command` 书写，JSONC 中对应 `ctrl → alt → cmd`。这只是书写顺序，不改变实际组合键。例如 `alt+cmd+l` 与 `cmd+alt+l` 等效。

macOS 配置中的 `alt` 对应键盘上的 **Option（⌥）** 键。VS Code 使用 `alt` 作为配置名称，不使用 `opt`。例如 `alt+cmd+l` 就是同时按 `Option（⌥）+ Command（⌘）+ L`。
每条 `alt+cmd+…` 绑定的 `key` 上方均附有 `opt+cmd+…` 注释，方便对照 Mac 键盘。`opt` 仅用于注释。

| 操作 | macOS | Windows / Linux |
| --- | --- | --- |
| 后退 | `Option+Cmd+Left` | `Ctrl+Alt+Left` |
| 前进 | `Option+Cmd+Right` | `Ctrl+Alt+Right` |
| 格式化 | `Option+Cmd+L` | `Ctrl+Alt+L` |
| 收起所有代码 | `Cmd+K` 后按 `Cmd+0` | `Ctrl+K` 后按 `Ctrl+0` |
| 展开所有代码 | `Cmd+K` 后按 `Cmd+J` | `Ctrl+K` 后按 `Ctrl+J` |

全部折叠 / 展开是连续两组按键，先按第一组，再按第二组。`0` 是数字零。JSONC 的 `key` 字符串用空格分隔两组按键。规则仅在代码编辑器文本获得焦点且启用折叠（`editorTextFocus && foldingEnabled`）时生效，只读文档也可使用，不占用加减号组合的默认缩放或导航快捷键。

格式化仅在可编辑文本获得焦点且存在对应 formatter 时生效。无选区时格式化全文，有选区时格式化选区。若 formatter 不支持选区格式化，则该选区快捷键不生效，不回退为格式化全文。按键对齐不代表不同 formatter 的格式化结果完全一致。

保留 VS Code 默认格式化快捷键。macOS 的 `Option+Cmd+Left/Right` 会改为导航历史的后退/前进，覆盖这两个按键原有的编辑器标签切换行为。

应用时，在 VS Code 中运行 `Preferences: Open Keyboard Shortcuts (JSON)`，将 `common/keybindings.jsonc` 对比合并到当前 Profile 的用户快捷键文件，保留其他自定义快捷键。已有旧版规则时，替换原来的两条格式化绑定，并删除旧的 `shift+alt+f`、`shift+cmd+f` 对 `-editor.action.formatDocument` 的解绑规则。应用脚本不会自动同步快捷键。

## Python 行为与项目差异

[用户模板](python/settings.jsonc) 决定编辑体验，[项目模板](python/project-settings.jsonc) 提供可调整的初始建议。手动合并时查看源模板的行尾注释，生成文件不包含这些注释。

- Python Environments 扩展在新终端中通过 `command` 激活所选环境。Python 扩展启动时保留已打开终端的环境。切换解释器后可新建终端验证。
- 在受信任的工作区，`ruff.path` 依次查找工作区根目录下的 `.venv/bin/ruff` 和 `backend/.venv/bin/ruff`。两者都不存在时，`fromEnvironment` 继续查找所选 Python 环境和 `PATH`，最后回退到扩展内置版本。VS Code 通过 `editorFirst` 优先采用[个人 Ruff 规则](../ruff/README.md)，通过 `extend-select` 追加检查。个人行宽为 88，目标 Python 版本由项目决定。终端继续按 Ruff 的原生顺序查找配置。
- Pylance 使用基础类型检查（`python.analysis.typeCheckingMode` 为 `basic`），只对打开的文件报告诊断（`python.analysis.diagnosticMode` 为 `openFilesOnly`）。用户级模板在内置排除基础上显式追加 `python.analysis.exclude`（覆盖常见虚拟环境、依赖、构建产物、缓存及 `.git`；项目级 `python.analysis.exclude` 会整体替换该数组），将 `python.analysis.userFileIndexingLimit` 限制为 `500` 并关闭 `python.analysis.autoImportCompletions`（与 Pylance 默认一致），保留 `python.analysis.indexing`（用于添加导入快捷修复与工作区符号）、函数括号补全和行内提示。若大型项目因第三方库索引仍占用较高内存，可在用户或项目级将 `python.analysis.indexing` 设为 `false`。项目的 Pyright 配置可以调整检查策略。
- Python 的默认格式化器为 `charliermarsh.ruff`。保存时关闭自动格式化，`source.fixAll.ruff` 和 `source.organizeImports.ruff` 均为 `never`。需要时手动调用 Ruff。

项目模板默认开启 pytest、关闭 unittest，并以 `${workspaceFolder}/.env` 为环境文件。应用脚本会根据下列规则调整建议。模板未固定解释器，仍可通过 `Python: Select Interpreter` 选择项目环境。虚拟环境和依赖由项目自行管理。

### Python 项目识别

脚本读取已有设置，检查目录、文件是否存在以及 `pyproject.toml` 元数据，不导入项目代码，也不读取 `.env` 内容。显式指定的目录和环境文件必须已存在且位于项目根目录内。

| 项目 | 默认行为 | 如何调整 |
| --- | --- | --- |
| Python 根目录 | 默认使用项目根目录，不自动切换到 `backend/` | 用 `--python-root backend` 指向通常含 `pyproject.toml` 的目录，避免指向源码包 |
| 源码路径 | 优先使用 Python 根目录下的 `src/`，否则使用 Python 根目录 | `--source-dir` 可重复 |
| 测试目录 | 未指定 `--python-root` 时先尝试沿用已启用的 pytest 目录，再读取 TOML 的 `testpaths`，最后检查 `tests/`、`test/`、`dev/tests/` | 多个候选无法确定时用 `--test-dir`，可重复。unittest 只接受一个起始目录 |
| 测试框架 | `auto` 沿用已有启用状态。两者均显式禁用时保持禁用。未指定状态且找到测试目录时选 pytest，否则关闭测试发现 | 用 `--test-framework` 指定 `pytest`、`unittest` 或 `none`。两个框架同时启用或已启用却找不到目录时需明确选择 |
| 环境文件 | 检查 Python 根目录和项目根目录的 `.env`。没有时关闭终端自动加载，多个文件时停止 | 用 `--env-file` 指定文件或 `--no-env` 关闭加载 |
| 默认解释器 | 只检查 Python 根目录下的 `.venv/bin/python`，使用相对工作区的可执行文件路径，避免 Ruff 将目录当成程序运行 | 找不到时保留已有设置并提示。已选过解释器时在 VS Code 中核对 |

### 测试发现

保存后的自动发现使用带 `${workspaceFolder}` 前缀的绝对路径模式，避免 `**/` 无法跨过 `.codex` 等隐藏父目录。多目录模式用花括号组合。初始发现、手动发现和实际运行仍受 `python.testing.cwd` 和测试参数控制。

| 布局 | 保存后触发发现的路径 | `python.testing.cwd` | pytest 目录参数 |
| --- | --- | --- | --- |
| 测试在项目根目录下 | `${workspaceFolder}/tests/**/*.py` | `${workspaceFolder}` | `tests` |
| Python 根目录为 `backend` | `${workspaceFolder}/backend/tests/**/*.py` | `${workspaceFolder}/backend` | `tests` |

目录存在不代表测试依赖已安装。请在目标项目中确认解释器、框架和测试发现结果。

### 从旧版 Python 模板迁移

将内嵌的 `ruff.configuration` 对象替换为 `~/.config/ruff/ruff.toml`，将 `ruff.configurationPreference` 从 `editorOnly` 改为 `editorFirst`。核对工作区是否覆盖了相同的用户设置。按来源检查旧的 `ruff.nativeServer`、`python.terminal.activateEnvironment`、`python.analysis.diagnosticSeverityOverrides` 和 Notebook 保存动作。

### FastAPI 调试

`python/launch.jsonc` 保留 FastAPI、当前 Python 文件及当前测试文件三项调试配置。FastAPI 使用以下参数。

```jsonc
{
  "args": [
    "main:app",
    "--host", "0.0.0.0", // 监听所有 IPv4 网络接口
    "--port", "8000"     // 默认端口
  ]
}
```

调试器使用工作区当前解释器，默认读取项目 `.env`，不启用 Uvicorn 热重载。应用入口、端口和环境按项目调整。`0.0.0.0` 便于容器端口映射和其他设备访问，实际访问范围取决于端口发布与防火墙。只需本机访问时可改为 `127.0.0.1`。

## Go 行为与项目差异

- 通过 mise 的 Go shim 选择工具链，关闭扩展自动升级工具。使用 `go.formatTool: "default"` 让 gopls 格式化 Go 文件，显式保存时整理导入。80、120 列标尺只作视觉参考。
- gopls 使用默认的 Staticcheck 集合并保留选定的分析器。通过 `go.inlayHints.*` 显示复合字面量字段、常量值、参数名和隐式丢弃的错误。保存时不显示覆盖率，单个测试或单个测试文件运行时显示覆盖率，调试使用 `dlv-dap`。
- 用户设置关闭保存时的额外 Lint，gopls 仍提供诊断。项目模板不预选 Lint 工具或参数。若项目使用 golangci-lint v2 并需要保存时快速检查，可在该项目的 `.vscode/settings.json` 中合并以下设置。

```json
{
  "go.lintTool": "golangci-lint-v2",
  "go.lintOnSave": "package",
  "go.lintFlags": ["--fast-only"]
}
```

- Go 项目模板保留构建参数、gopls 环境、文件关联、目录排除和测试示例（`-v`、`-race`、30 秒超时）。按项目选择测试参数。模板不再设置 `GOFLAGS`，由项目决定模块和 vendor 策略。
- 迁移旧配置时，核对原有的 `go.lintTool`、`go.lintFlags`（v2 不接受 `--fast`）、终端环境中的 `GOFLAGS=-mod=mod` 和空的 `go.toolsGopath`。检查 `gopls` 中的 `staticcheck`、`ui.inlayhint.hints`、旧分析器 `useany`、`nonewreturns`、`undeclaredname`，以及 `go.delveConfig` 下的 `dlvLoadConfig` 和 `apiVersion`。只移除旧模板遗留且已不需要的设置。

## 参考资料

- [VS Code 设置优先级](https://code.visualstudio.com/docs/configure/settings#_settings-precedence)
- [全局调试配置](https://code.visualstudio.com/docs/debugtest/debugging-configuration#_global-launch-configuration)
- [Ruff 编辑器设置](https://docs.astral.sh/ruff/editors/settings/)
- [Python 环境管理](https://code.visualstudio.com/docs/python/environments)
- [Go 扩展设置](https://github.com/golang/vscode-go/wiki/settings)
- [golangci-lint 命令行参数](https://golangci-lint.run/docs/configuration/cli/)
