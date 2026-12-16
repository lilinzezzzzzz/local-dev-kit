# VS Code 用户设置与项目覆盖

本目录采用“统一用户默认设置 + 项目少量覆盖”的方式维护 Python、Go 开发配置。共享的编辑偏好只维护一份；环境文件、导入路径、测试目录和构建条件由项目决定。

生成脚本只更新本目录的生成文件，不读取或覆盖本机用户设置，也不修改任何项目的 `.vscode/`。应用配置需要另行对比、合并。

## 目录与职责

```text
vscode/
├── common/
│   ├── settings.jsonc         # 用户通用默认：界面、Git、终端等
│   ├── project-settings.jsonc # 项目共享覆盖：原有 YAML 自定义标签
│   ├── extensions.jsonc          # 日常推荐扩展
│   ├── extensions-optional.jsonc # 按需选用的扩展
│   └── keybindings.jsonc      # 用户快捷键
├── python/
│   ├── settings.jsonc         # 用户 Python 默认：Ruff、Pylance、编辑体验
│   ├── project-settings.jsonc # Python 项目：环境、分析路径、测试、文件关联
│   └── launch.jsonc           # Python / FastAPI 项目调试模板
├── golang/
│   ├── settings.jsonc         # 用户 Go 默认：工具、编辑体验、gopls、Delve
│   └── project-settings.jsonc # Go 项目：构建、测试、文件关联、终端环境
├── apply-config.sh               # 统一入口：可选生成，再进入应用流程
├── settings-user.jsonc           # 统一用户默认设置（自动生成）
├── settings-project-python.jsonc # Python 项目覆盖（自动生成）
└── settings-project-golang.jsonc # Go 项目覆盖（自动生成）
```

源模板统一使用 `.jsonc`，保留分类标题和中文注释，避免按严格 JSON 检查注释。生成文件只保留标题、来源说明和格式化后的正文，不复制逐项注释；三份产物均被 `.gitignore` 忽略，不应手工编辑或强制加入版本控制。

Python 实现位于仓库的 `scripts/vscode/`：`merge-settings.py` 负责生成，`apply-settings.py` 负责应用，`jsonc_settings.py` 负责保留未改动字段注释的 JSONC 编辑。实现始终定位到本配置目录，不依赖调用者的工作目录。

## 拆分原则

| 位置 | 内容 | 更新方式 |
| --- | --- | --- |
| 用户通用默认 | 字体、主题、图标、Git、SCM、终端显示、搜索习惯、通用目录排除、数据文件编辑偏好 | 修改 `common/settings.jsonc` |
| 用户 Python 默认 | 新终端环境激活、`[python]` 编辑行为、Ruff 个人规则优先级、Pylance 类型检查与补全 | 修改 `python/settings.jsonc` |
| 用户 Go 默认 | `[go]` 等语言块、工具选择、gopls 分析与补全、Inlay Hints、Delve 显示和覆盖率偏好 | 修改 `golang/settings.jsonc` |
| 共享项目覆盖 | `yaml.customTags` 中的 `!reference sequence` | 修改 `common/project-settings.jsonc`；项目不用相应标签时可不保留 |
| Python 项目覆盖 | `.env`、分析路径与排除、pytest / unittest 选择、测试目录与参数、文件关联 | 按项目调整 `python/project-settings.jsonc` |
| Go 项目覆盖 | 构建标记、gopls 环境、测试参数、文件关联和目录排除 | 按项目调整 `golang/project-settings.jsonc` |

### 保证范围与跨项目生效

用户设置对所有项目生效。Python 和 Go 的专用编辑设置分别放在 `[python]` 和 `[go]` 等语言块中。同一个项目使用多种语言时，各文件按其语言模式应用设置。

- Makefile 使用 Tab，显示宽度为 4。Dockerfile 使用 4 个空格缩进。
- 通用模板中的文件排除与监听排除适用于所有项目，项目可按需覆盖。
- 用户模板不设置 Notebook 保存动作。Python 项目的保存后测试发现使用包含 `${workspaceFolder}` 的绝对路径模式，兼容父路径包含 `.codex` 等隐藏目录的工作区。

### 编辑与保存

- 编辑器失去焦点时自动保存（`files.autoSave` 为 `onFocusChange`）。切换到终端等操作也可能写入文件，触发热重载和语言专属的保存动作。文本默认使用 UTF-8 和 LF，保存时补齐文件末尾换行、清理多余空行，保留行尾空格。
- 括号和引号按语言规则闭合。补全默认使用插入模式，Enter 键仅在建议会改变文本时接受补全。
- JSON 和 JSONC 使用内置格式化器，保存时格式化。JSON、JSONC、YAML 和 TOML 的默认缩进宽度为 2。YAML 扩展使用 Compose 规范校验 `compose.yml`、`compose.yaml`、`docker-compose.yml` 和 `docker-compose.yaml`。

### 窗口、搜索与终端

- 使用 Dark Modern 原生配色，默认显示辅助侧边栏。关闭单击和快速打开预览，每个编辑器组独立设置 12 个编辑器的上限。
- 资源管理器保留 `.spec`、`.venv`、`venv` 和 `node_modules`。搜索跟随符号链接，跳过依赖目录、虚拟环境和常见构建产物。搜索仍尊重项目和全局忽略规则，若共享文档未出现在结果中，可临时关闭搜索视图的“使用排除设置和忽略文件”。
- 集成终端保留会话恢复功能，分屏继承当前目录。各平台的 `terminal.integrated.env.*` 设置 Python 标准流编码为 UTF-8，并关闭字节码文件写入。

### 多仓库与工作树

通用模板将 `scm.repositories.selectionMode` 设为 `single`，“更改”列表只显示选中的仓库或工作树。活动栏“源代码管理”图标只统计当前聚焦项的更改（`scm.countBadge` 为 `focused`）。存储库列表中，各仓库和工作树仅在有更改时显示各自的数量（`scm.providerCountBadge` 为 `auto`）。

`window.title` 在文件名和工作区名称后追加活动分支名（`${activeRepositoryBranchName}`），方便区分打开了同名目录的窗口。

- 存储库按路径排序，`scm.repositories.visible` 为 `0` 时可拖动分隔线调节面板高度。
- VS Code 自动从默认远端抓取更新，抓取时不主动清理旧的远程跟踪引用。若 Git 自身配置了 `fetch.prune` 或 `remote.<name>.prune`，仍应核对其行为。
- 内置 Git 扩展关闭智能提交和跳过钩子的提交选项，同步前询问。向 `main` 或 `master` 提交时额外提示。此提醒仅适用于 VS Code 内置 Git 操作。

### 用户级与项目级的优先级

同一项、同一语言层级下，项目设置优先于用户设置。对象设置会合并，数组会整体替换。

语言专用设置优先于普通编辑器设置。例如用户默认中的 `[python].editor.formatOnSave`，应通过项目的 `[python]` 块覆盖，不能只在项目顶层写 `editor.formatOnSave`。

因此，已有项目内的完整旧配置不会因为生成了用户配置就自动失效。迁移时要逐项移除重复设置，保留真实的项目差异，不能直接删除整个 `.vscode`。

### 本机工具路径与远程环境

- 不把个人绝对路径、凭证和机器私有配置写进模板。
- `go.alternateTools.go` 保留原模板的 `~/.local/share/mise/shims/go` 默认值，以保持工具选择；这不是对目标机器的自动探测。机器未使用 mise 时应在实际用户设置中按需调整。
- 模板不固定 `todo-tree.ripgrep.ripgrep`；本机已有的 Homebrew ripgrep 路径应在合并用户设置时保留。
- SSH 主机或开发容器可以有独立的远程设置，工具路径应匹配实际运行环境，不应照搬本机绝对路径。
- 通过 `chat.disableAIFeatures` 关闭内置 AI。模板不指定 `http.proxy` 或 `http.proxySupport`，保留 VS Code 默认代理行为，TUN 分流由本机网络工具管理。模板不更改证书验证。
- 应用脚本保留模板之外的已有设置。迁移旧版本时，可按需清理旧的 `http.proxySupport: "off"`、颜色覆盖和排除规则，尤其是 `files.exclude` 和 `search.exclude` 中的 `**/.spec`。

## 生成配置

在仓库根目录执行：

```bash
# 生成统一用户设置及两份项目覆盖
./tool-configs/vscode/apply-config.sh --generate-only
```

也可选择目标，多个选项可以组合：

```bash
# 只更新共享用户配置
./tool-configs/vscode/apply-config.sh --generate-only --user

# 只更新 Python 或 Go 项目覆盖
./tool-configs/vscode/apply-config.sh --generate-only --project-python --project-golang

```

| 产物 | 合并顺序（后面的覆盖前面的） | 用途 |
| --- | --- | --- |
| `settings-user.jsonc` | common 用户默认 → Python 用户默认 → Go 用户默认 | 对比并合并到 VS Code 用户设置 |
| `settings-project-python.jsonc` | common 项目覆盖 → Python 项目覆盖 | Python 项目 `.vscode/settings.json` 的起点 |
| `settings-project-golang.jsonc` | common 项目覆盖 → Go 项目覆盖 | Go 项目 `.vscode/settings.json` 的起点 |

统一用户文件同时包含 Python、Go 默认设置，以及跨项目生效的 Makefile、Dockerfile 等偏好，具体范围见“保证范围与跨项目生效”。它不包含项目环境、测试目录和构建条件；这些内容由对应项目覆盖提供。

## 应用与迁移

应用 Python 用户设置前，先按 [Ruff 说明](../ruff/README.md) 建立 `~/.config/ruff/ruff.toml` 软链接。VS Code 应用脚本只合并设置，不创建该链接。

### 使用应用脚本

在仓库根目录准备开发环境，然后启动统一入口：

```bash
uv sync --locked
./tool-configs/vscode/apply-config.sh
```

本仓库的本地开发环境由 `.python-version` 固定为 Python 3.14；脚本最低要求 Python 3.11，以兼容现有容器。开发依赖和锁定版本由仓库根目录的 `pyproject.toml`、`uv.lock` 管理。

Shell 入口根据自身位置定位仓库，并通过 `uv run --project <仓库根目录> --locked` 使用仓库环境。从其他目录调用时不会切换当前工作目录，相对项目路径仍相对调用位置解析。首次运行可能按锁文件准备仓库环境；目标项目的环境和依赖另行管理。

无参数启动时先询问 `是否生成配置? [y/N]`：`y` 刷新三份配置，回车或 `n` 跳过生成并使用现有文件，随后进入应用菜单。跳过时不会自动补生成缺失文件；选择应用后若缺少对应配置，会提示先生成。带应用参数的命令行模式仍自动生成。选择生成后，即使随后取消或只预览，仓库内的生成文件仍已更新，用户和项目的 `settings.json` 不会因此写入。`--generate-only` 只生成，不进入应用流程；`--help` 和子命令帮助不生成文件。参数及退出状态原样转发，生成失败时停止。

应用流程隐藏生成日志，完成生成选择后显示菜单；带应用参数时直接显示应用预览；生成错误仍正常显示。需要查看生成结果时使用 `--generate-only`。

Python 交互输入在提供 `readline` / libedit 的环境中启用终端行编辑，支持中文退格和光标编辑，不记录输入历史；缺少该模块时回退为普通输入。

交互问题使用 `[?]` 标记，输入位于下一行的 `>` 后；配置摘要和详细差异使用独立标题，执行结果使用 `[完成]` / `[结果]`，提醒和错误使用 `[!]` / `[错误]`，不依赖终端颜色。

入口及相关 Python 脚本的提示、帮助、摘要和错误信息保留中文内容，标点统一使用 ASCII 半角符号，如 `: `、`, `、`; `、`?` 和 `()`；短提示省略句末句号，标题分隔线使用 `-`。路径、配置值和差异内容按原文显示，不转换其中的标点。

菜单顺序为 `1. Python 项目配置 (默认)`、`2. Go 项目配置`、`3. 用户配置`、`0. 取消`；回车选择 Python。项目根目录必填且输入后立即检查，路径无效时直接报错退出。Python 根目录留空使用项目根目录。

输入完成后先统计“新增设置”和“同名值不同”的数量，不重复计算冲突与修改。然后展示全部建议的“当前值 → 应用后值”，再选择处理方式：

- `1. 全部应用`（默认）：选中全部新增项及不同值，仍需最后确认才写入。
- `2. 逐项处理`：每项展示当前值和建议值；默认选项 1 保留当前值或跳过新增，选项 2 使用建议值或新增此项。
- `0. 取消`：直接退出，不写入。

嵌套对象按子项统计和选择，数组作为一项整体处理；相同值不询问。全部选择都在内存中进行，不会逐项写入。最后统一显示新增、修改、保留和跳过新增的数量，逐项模式还展示最终选中项的“当前值 → 应用后值”，全部应用模式不重复明细。随后询问是否写入 `[Y/n]`，回车或 `y` 写入，输入 `n` 不写入；全部保留或跳过时不创建或改写文件。中途取消或输入结束不会应用任何选择。预览可能包含本机配置值。

- 用户配置读取 `settings-user.jsonc`；Python 项目读取 `settings-project-python.jsonc` 并根据目录和显式参数产生建议；Go 项目读取 `settings-project-golang.jsonc`，不推断模块布局或运行 Go 命令。
- 三种模式不再使用“模板优先 / 已有值优先”的自动冲突策略，`--conflicts` 参数已移除。模板及项目识别结果作为建议，由批量确认或逐项选择决定是否应用；模板之外的额外键及嵌套子键保留。
- 用户设置默认定位到 VS Code 稳定版的默认 Profile。其他 Profile、Insiders、远程设置或自定义位置必须提供实际路径；脚本不推测当前活动 Profile。
- 应用脚本只写目标 `settings.json`。环境创建、依赖安装，以及快捷键、扩展推荐和调试入口的应用另行处理。

也可以使用命令行，默认统计全部建议且只预览，`--diff` 查看原始文本差异；增加 `--write` 表示明确应用全部建议，不再另行交互确认。需要逐项处理时使用无参数入口：

```bash
# 用户设置：预览；确认后使用同一命令加 --write
./tool-configs/vscode/apply-config.sh user

# 指定另一个 Profile 的实际用户设置文件
./tool-configs/vscode/apply-config.sh user \
  --target "/path/to/profile/settings.json" --write

# 项目根目录始终必填
./tool-configs/vscode/apply-config.sh project-python "/path/to/project"

# Go 项目：预览；确认全部建议后加 --write
./tool-configs/vscode/apply-config.sh project-golang "/path/to/go-project"

# 手动指定后端布局；模板之外的项目设置继续保留
./tool-configs/vscode/apply-config.sh project-python "/path/to/project" \
  --python-root backend --source-dir backend/src --test-dir backend/tests \
  --test-framework pytest --env-file backend/.env --write
```

Shell 入口适用于有 Bash 的环境。需要直接调用 Python 时，可从仓库根目录执行 `uv run python -B scripts/vscode/apply-settings.py` 或 `uv run python -B scripts/vscode/merge-settings.py`；直接调用应用实现不会先生成配置。

Python 项目的自动识别只检查目录和 TOML 元数据，不导入项目代码或运行应用：

| 内容 | 自动处理 | 手动指定 |
| --- | --- | --- |
| Python 根目录 | 通常是 `pyproject.toml` 所在目录，不是源码包目录，例如选择 `backend/` 而非 `backend/src/docflow/`；留空使用项目根目录，不自动切换到 `backend/` | `--python-root backend` |
| 源码路径 | 优先使用 Python 根目录下的 `src/`，否则使用 Python 根目录 | `--source-dir`，相对项目根目录，可重复 |
| 测试目录 | 优先保留可定位的已有 pytest 目标，其次读取 TOML 的 `testpaths`，再检查 `tests/`、`test/`、`dev/tests/`；候选不明确时停止 | `--test-dir`，相对项目根目录，可重复 |
| 测试体系 | 沿用已有启用状态；否则有测试目录时按模板使用 pytest，没有则关闭测试发现 | `--test-framework pytest`、`unittest` 或 `none` |
| 环境文件 | 检查 Python 根目录和项目根目录的 `.env`；多个文件时要求指定，不读取其内容 | `--env-file` 或 `--no-env` |
| 默认解释器 | 只检查 Python 根目录下的 `.venv/bin/python`，存在时写入相对工作区的 `.venv/bin/python` 可执行文件路径，避免 Ruff 将 `.venv` 目录当作程序执行；未找到时在预览、写入或无需写入的流程结束后提示 | 已选过解释器时仍需在 VS Code 中检查选择 |

未找到解释器时，不自动创建虚拟环境，也不新增解释器设置；已有解释器配置继续保留。不再检查 `.venv/Scripts/python.exe`。

目录和环境文件参数须位于项目根目录内且已存在。测试保存后的自动发现始终使用 `${workspaceFolder}` 前缀；多测试目录生成 brace 模式。目录存在不能证明测试依赖已安装，脚本也不据此推断所有测试框架，非 pytest 项目应显式选择框架。

已有文件按变更字段编辑，未改动字段的注释、额外键和换行风格保留；被整体替换的数组或值内部注释可能随值替换。重复键、无效 JSONC、目标文件符号链接、指向项目外的 `.vscode` 目录链接，或预览后目标内容及链接位置发生变化时拒绝写入。相同配置重复应用不改写文件。命令行 `--diff` 保留原始 unified diff 格式并显示文本值，按需使用；默认预览只列键名和路径。不自动创建备份，也不删除模板之外的旧设置；不再启用的测试参数可能保留但不会运行。

### 手动应用

也可按以下步骤手动迁移；运行生成脚本本身不会执行这些操作。

1. 用命令面板的 `Preferences: Open User Settings (JSON)` 打开实际用户设置，将 `settings-user.jsonc` 与其对比合并。保留本机工具路径、已有私有配置和有意选择的个人覆盖，不要整份直接替换。
2. 检查项目现有 `.vscode/settings.json`。先保留项目专有设置，再清理已由用户默认提供的重复项。
3. 对照相应 `settings-project-*.jsonc`，只保留项目实际需要的覆盖。`tests/`、`${workspaceFolder}` 和 `.env` 是现有模板的默认约定，不保证适合所有项目。
4. 按需将 `python/launch.jsonc` 合并到 `.vscode/launch.json`，将 `common/extensions.jsonc` 合并到 `.vscode/extensions.json`。项目已有的调试项和扩展推荐应保留。
5. 先在一个项目验证补全、Ruff、测试发现和调试，再逐步迁移其他项目。

`python/project-settings.jsonc` 的行尾注释标明了需要按项目检查的环境文件、源码路径、分析排除范围、测试体系、测试工作目录与参数，以及文件类型关联。测试保存后的自动发现规则匹配文件绝对路径，默认使用 `${workspaceFolder}/tests/**/*.py`；后端位于 `backend/` 时可改为 `${workspaceFolder}/backend/tests/**/*.py`。显式的工作区前缀在变量展开后包含完整路径，避免 `**/` 无法跨过隐藏父目录的问题。`pytestArgs` 中的相对路径仍以 `python.testing.cwd` 为基准。注释不会复制到生成文件，调整项目覆盖时应同时参考源模板。

同一项目如同时使用 Python、Go，应合并两份项目覆盖并审查冲突，特别是文件关联、排除目录、构建条件和测试参数；脚本不自动决定项目采用哪套规则。没有特殊配置的项目可以不创建 `settings.json`。

`settings-user.jsonc` 不是含个人配置的最终用户文件：每次更新都需要对比合并一次。完成迁移后，共享设置的后续调整不再需要复制到每个项目。更换 Profile 或远程环境时，也应检查对应设置层级是否有覆盖。

### 配置文件的应用位置

仓库源模板和生成文件使用 `.jsonc`；应用到 VS Code 时，目标文件仍使用下表中的约定名称，这些 `.json` 配置文件本身支持注释。按内容对比合并，并保留目标中已有的本机设置和项目差异。

| 内容 | 位置 |
| --- | --- |
| 用户设置：`settings-user.jsonc` | 用户 `settings.json` |
| 项目设置：`settings-project-*.jsonc` | `.vscode/settings.json`，或多根工作区对应的设置层级 |
| 快捷键：`common/keybindings.jsonc` | 用户级 `keybindings.json`，不支持项目级 |
| 扩展推荐：`common/extensions.jsonc` | `.vscode/extensions.json`，或 `.code-workspace` 的 `extensions.recommendations` |
| 项目调试：`python/launch.jsonc` | `.vscode/launch.json` |
| 通用调试项 | 可手工合并到用户 `settings.json` 的 `launch` 对象；不直接复制用户级 `launch.json` |

本仓库的快捷键面向 VS Code：导航和格式化使用 PyCharm 风格的按键，全部折叠 / 展开使用 VS Code 默认按键，并显式保留在 `common/keybindings.jsonc` 中方便查阅。

macOS 修饰键按键盘布局顺序 `Control → Option → Command` 书写，JSONC 中对应 `ctrl → alt → cmd`。这只是书写顺序，不改变实际组合键；例如 `alt+cmd+l` 与 `cmd+alt+l` 等效。

macOS 配置中的 `alt` 对应键盘上的 **Option（⌥）** 键。VS Code 使用 `alt` 作为配置名称，不使用 `opt`；例如 `alt+cmd+l` 就是同时按 `Option（⌥）+ Command（⌘）+ L`。
每条 `alt+cmd+…` 绑定的 `key` 上方均附有 `opt+cmd+…` 注释，方便对照 Mac 键盘；`opt` 仅用于注释。

| 操作 | macOS | Windows / Linux |
| --- | --- | --- |
| 后退 | `Option+Cmd+Left` | `Ctrl+Alt+Left` |
| 前进 | `Option+Cmd+Right` | `Ctrl+Alt+Right` |
| 格式化 | `Option+Cmd+L` | `Ctrl+Alt+L` |
| 收起所有代码 | `Cmd+K` 后按 `Cmd+0` | `Ctrl+K` 后按 `Ctrl+0` |
| 展开所有代码 | `Cmd+K` 后按 `Cmd+J` | `Ctrl+K` 后按 `Ctrl+J` |

全部折叠 / 展开是连续两组按键，先按第一组，再按第二组；`0` 是数字零。JSONC 的 `key` 字符串用空格分隔两组按键。规则仅在代码编辑器文本获得焦点且启用折叠（`editorTextFocus && foldingEnabled`）时生效，只读文档也可使用，不占用加减号组合的默认缩放或导航快捷键。

格式化仅在可编辑文本获得焦点且存在对应 formatter 时生效：无选区时格式化全文，有选区时格式化选区。若 formatter 不支持选区格式化，则该选区快捷键不生效，不回退为格式化全文。按键对齐不代表不同 formatter 的格式化结果完全一致。

保留 VS Code 默认格式化快捷键；macOS 的 `Option+Cmd+Left/Right` 会改为导航历史的后退/前进，覆盖这两个按键原有的编辑器标签切换行为。

应用时，在 VS Code 中运行 `Preferences: Open Keyboard Shortcuts (JSON)`，将 `common/keybindings.jsonc` 对比合并到当前 Profile 的用户快捷键文件，保留其他自定义快捷键。已有旧版规则时，替换原来的两条格式化绑定，并删除旧的 `shift+alt+f`、`shift+cmd+f` 对 `-editor.action.formatDocument` 的解绑规则。应用脚本不会自动同步快捷键。

## Python 行为与项目差异

用户默认中的 Python 编辑行为摘录：

```json
{
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.formatOnSave": false,
    "editor.codeActionsOnSave": {
      "source.fixAll.ruff": "never",
      "source.organizeImports.ruff": "never"
    }
  },
  "ruff.enable": true,
  "ruff.importStrategy": "fromEnvironment",
  "ruff.configuration": "~/.config/ruff/ruff.toml",
  "ruff.configurationPreference": "editorFirst",
  "python.analysis.typeCheckingMode": "basic",
  "python.analysis.diagnosticMode": "openFilesOnly"
}
```

- Python Environments 扩展在新终端中通过 `command` 激活所选环境。Python 扩展启动时保留已打开终端的环境。切换解释器后可新建终端验证。
- Ruff 优先使用所选 Python 环境中的可执行文件，找不到时回退到扩展内置版本。VS Code 通过 `editorFirst` 优先采用[个人 Ruff 规则](../ruff/README.md)，并通过 `extend-select` 追加检查，保留项目定义的其他规则。个人行宽为 88，目标 Python 版本由项目决定。终端继续按 Ruff 的原生顺序查找配置。
- Pylance 使用基础类型检查，只对打开的文件报告诊断。保留自动导入、函数括号补全和行内提示，用户层不统一屏蔽诊断。项目的 Pyright 配置可以调整检查策略。
- Python 文件保存时不自动格式化、修复或整理导入。需要时手动调用 Ruff。
- Python 项目覆盖默认开启 pytest、关闭 unittest，使用 `${workspaceFolder}/tests/**/*.py` 在保存测试目录中的 Python 文件后触发重新发现；初始或手动测试发现及运行仍由 `python.testing.cwd` 和 `pytestArgs` 决定，原有参数不变。环境文件仍为 `${workspaceFolder}/.env`。
- 模板不固定 Python 解释器。通过 `Python: Select Interpreter` 选择项目环境；uv 的建环境和依赖安装通过终端执行，不由模板自动完成。

**从旧模板迁移**时，将内嵌的 `ruff.configuration` 对象替换为上述文件路径，将 `editorOnly` 改为 `editorFirst`。工作区级别的同名设置可能覆盖用户设置。应用脚本会保留模板之外的键，请按来源核对已废弃的 `ruff.nativeServer`、旧的 `python.terminal.activateEnvironment`、`python.analysis.diagnosticSeverityOverrides` 和 Notebook 保存动作。

### FastAPI 调试

`python/launch.jsonc` 保留 FastAPI、当前 Python 文件及当前测试文件三项调试配置。FastAPI 参数为：

```jsonc
{
  "args": [
    "main:app",
    "--host", "0.0.0.0", // 监听所有 IPv4 网络接口
    "--port", "8000"     // 默认端口
  ]
}
```

调试器使用工作区当前解释器，默认读取项目 `.env`，不启用 Uvicorn 热重载。应用入口、端口和环境按项目调整。`0.0.0.0` 便于容器端口映射和其他设备访问，实际访问范围取决于端口发布与防火墙；只需本机访问时可改为 `127.0.0.1`。

## Go 行为与项目差异

- 通过 mise 的 Go shim 选择工具链，关闭扩展自动升级工具。使用 `go.formatTool: "default"` 让 gopls 格式化 Go 文件，显式保存时整理导入。80、120 列标尺只作视觉参考。
- gopls 使用默认的 Staticcheck 集合并保留选定的分析器。通过 `go.inlayHints.*` 显示复合字面量字段、常量值、参数名和隐式丢弃的错误。覆盖率显示偏好保持不变，调试使用 `dlv-dap`。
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

## 推荐扩展

[默认清单](common/extensions.jsonc) 推荐以下 9 个扩展。应用设置脚本不会安装或卸载扩展，也不会删除用户已有的扩展设置。

| 类别 | 扩展 ID |
| --- | --- |
| 界面语言 | `ms-ceintl.vscode-language-pack-zh-hans` |
| Python | `ms-python.python`、`charliermarsh.ruff`、`ms-python.vscode-pylance` |
| Go | `golang.go` |
| 配置文件 | `redhat.vscode-yaml`、`tamasfe.even-better-toml` |
| 文件图标与界面图标 | `pkief.material-icon-theme`、`pkief.material-product-icons` |

默认使用 VS Code 内置的 Dark Modern 颜色主题。Material Icon Theme 提供文件图标，Material Product Icons 提供界面图标。编辑器和集成终端均首选 Source Code Pro，缺失的字形优先回退到 MesloLGS Nerd Font。字体需在本机另行安装。

用 `code --list-extensions` 查看已安装项。Python 扩展可能额外安装调试器和环境管理扩展，实际数量可以超过 9 个。

### 按需安装

[可选清单](common/extensions-optional.jsonc) 单独保留以下 7 个扩展。按项目需要选取 ID，追加到项目 `.vscode/extensions.json` 的 `recommendations` 数组中，保留已有条目并去重。

| 使用场景 | 扩展 ID |
| --- | --- |
| 连接远程主机 | `ms-vscode-remote.remote-ssh` |
| 在容器内开发 | `ms-vscode-remote.remote-containers` |
| 管理容器和镜像 | `ms-azuretools.vscode-containers` |
| 编辑 Dockerfile、Compose 或 Bake 文件 | `docker.docker` |
| 使用 Protobuf 和 Buf | `bufbuild.vscode-buf` |
| 遵循项目的 `.editorconfig` | `editorconfig.editorconfig` |
| 检查 Markdown 格式 | `davidanson.vscode-markdownlint` |

默认模板使用 YAML 扩展校验 Compose 文件。加装 Docker DX 后，如遇重复提示，可将 `docker.extension.enableComposeLanguageServer` 设为 `false`。需要用 Markdownlint 格式化文档时，在 `[markdown]` 中将 `editor.defaultFormatter` 设为 `DavidAnson.vscode-markdownlint`。

## 验证

在仓库根目录运行：

```bash
python3 -B -m unittest tests/test_merge_vscode_settings.py
./tool-configs/vscode/apply-config.sh --generate-only
```

应用脚本和 JSONC 编辑器使用独立临时目标验证，运行：

```bash
uv run python -B -m unittest tests/test_apply_vscode_settings.py tests/test_merge_vscode_settings.py tests/test_vscode_entrypoint.py
uv run ruff check scripts/vscode tests/test_apply_vscode_settings.py tests/test_merge_vscode_settings.py tests/test_vscode_entrypoint.py
bash -n tool-configs/vscode/apply-config.sh
```

测试覆盖用户配置批量应用、额外设置与注释保留、项目目录必填、菜单预览与取消、后端布局、无测试项目、显式参数、错误输入、符号链接、幂等和目标变更保护；不会应用到测试机的真实用户配置或现有项目。

Go 应用测试覆盖预览、逐项保留、嵌套额外设置保留、重复应用、菜单确认、空路径与不存在路径；测试仅使用临时项目。

统一入口还覆盖从其他工作目录启动、仓库及项目路径包含空格、参数转发、只生成模式、帮助、缺少 uv、生成失败中止和应用退出状态传递。测试夹具使用独立的实现目录与配置目录。

测试验证源模板的合并顺序、Ruff 个人规则路径、优先级和追加检查策略、Pylance 类型检查、Go 工具和提示配置，以及 Makefile、Dockerfile 等用户偏好的跨项目继承和局部覆盖。自动发现模式的回归测试展开 `${workspaceFolder}` 后，在普通、带空格及隐藏父目录的临时工作区中执行文件系统 glob，检查测试目录直属、多层嵌套文件的匹配，并验证非 Python 文件、源码文件及其他测试目录不会误匹配；同时覆盖根目录和 `backend/` 两种测试布局。

此外，测试覆盖生成目标、用户与项目边界、嵌套对象和数组覆盖、选择性生成及保护用户/项目文件。这些是配置组合与生成流程的验证；已有项目的实际迁移仍应在目标 VS Code 窗口验证，生成成功不代表项目已应用。

## 参考资料

- [VS Code 设置优先级](https://code.visualstudio.com/docs/configure/settings#_settings-precedence)
- [全局调试配置](https://code.visualstudio.com/docs/debugtest/debugging-configuration#_global-launch-configuration)
- [Ruff 编辑器设置](https://docs.astral.sh/ruff/editors/settings/)
- [Python 环境管理](https://code.visualstudio.com/docs/python/environments)
- [Go 扩展设置](https://github.com/golang/vscode-go/wiki/settings)
- [golangci-lint 命令行参数](https://golangci-lint.run/docs/configuration/cli/)
