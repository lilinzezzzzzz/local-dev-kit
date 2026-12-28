# VS Code 用户设置与项目覆盖

先将通用编辑偏好、Python 和 Go 的默认设置合并到用户配置，再按项目补充环境、源码路径、测试和构建参数。没有特殊需求的项目可以不创建 `.vscode/settings.json`。

- 查阅[设置优先级](CONFIGURATION.md#用户级与项目级的优先级)、[快捷键](CONFIGURATION.md#快捷键)、[Python](CONFIGURATION.md#python-行为与项目差异) 和 [Go](CONFIGURATION.md#go-行为与项目差异) 的配置行为。
- 修改模板或排查生成、应用脚本，见[维护规则与验证命令](AGENTS.md)。

## 让 AI 检查配置

升级 VS Code、更新扩展或发现设置不生效时，可以在仓库里直接发送下面这句话。

> 请按 `tool-configs/vscode/AGENTS.md` 的「按需检查配置」完成四项只读检查，核对设置和内置扩展禁用状态，列出差异、依据和建议。不要写入配置或更改扩展状态。

默认检查仓库模板和本机稳定版默认 Profile。检查其他 Profile 时附上设置文件路径，检查项目时附上项目根目录和语言。若有上次的检查摘要或已确认的应用记录，也可一起提供，便于[比较变化](AGENTS.md#按需检查配置)。

在 macOS 上，本地用户设置缺少 Windows 或 Linux 的终端环境变量配置属于[预期平台差异](AGENTS.md#macos-本地终端的预期平台差异)，无需补齐。检查时仍会核对 macOS 的终端设置。

## 快速开始

以下命令在仓库根目录执行，需要 Bash 和 uv。首次使用先准备仓库环境。应用 Python 用户设置前，按 [Ruff 说明](../ruff/README.md) 创建个人规则软链接。

```bash
uv sync --locked

# 预览默认 Profile 的用户设置变更
./tool-configs/vscode/apply-config.sh user --diff
```

检查输出中的目标路径和差异。预览可能包含本机配置值，请勿公开粘贴。脚本只合并 `settings.json`，不会安装扩展、创建项目虚拟环境或同步快捷键。

| 使用方式 | 生成配置 | 何时写入目标文件 |
| --- | --- | --- |
| 带 `user`、`project-python` 或 `project-golang` 参数 | 自动生成三份配置 | 默认只预览。加 `--write` 直接应用全部建议，不再询问 |
| 无参数交互 | 首先询问，默认跳过 | 最后询问 `[Y/n]`，**回车即写入**，输入 `n` 放弃 |
| `--generate-only` | 生成全部或指定配置 | 不写入用户或项目设置 |

## 应用与迁移

### 交互选择

```bash
./tool-configs/vscode/apply-config.sh
```

1. 首次使用或模板更新后，在 `是否生成配置? [y/N]` 输入 `y`。跳过时沿用已有生成文件，缺少文件会提示先生成。
2. 选择 Python 项目（默认）、Go 项目或用户配置。项目根目录必填。Python 代码在子目录时，另填 Python 根目录，例如 `backend`。
3. 查看全部建议，选择全部应用（默认）、逐项处理或取消。逐项模式下，回车会保留当前值或跳过新增，选 `2` 才接受建议。
4. 核对最终摘要后决定是否写入。取消、输入结束或没有选中任何改动时，目标文件保持不变。已生成的仓库文件仍会保留。

### 命令行预览

将示例路径替换为实际路径。默认显示目标、项目识别结果和变更数量，加 `--diff` 查看文本差异。确认要接受全部建议后，在同一命令末尾加 `--write`。

```bash
# 其他 Profile、Insiders 或远程设置要指定实际文件
./tool-configs/vscode/apply-config.sh user --target "/path/to/profile/settings.json"

# 按项目选择一种
./tool-configs/vscode/apply-config.sh project-python "/path/to/project"
./tool-configs/vscode/apply-config.sh project-golang "/path/to/go-project"

# Python 后端在子目录中，路径相对项目根目录
./tool-configs/vscode/apply-config.sh project-python "/path/to/project" \
  --python-root backend --source-dir backend/src --test-dir backend/tests \
  --test-framework pytest --env-file backend/.env --diff
```

不确定如何选择测试目录、解释器或环境文件时，查看 [Python 项目识别规则](CONFIGURATION.md#python-项目识别) 或运行 `./tool-configs/vscode/apply-config.sh project-python --help`。

### 迁移已有设置

- 先选一个项目验证补全、格式化、测试发现和调试。用户设置更新后，旧项目覆盖仍然有效，逐项检查重复配置，保留本机路径和项目差异。
- 同一项目使用 Python 和 Go 时，分别预览并核对文件关联、排除目录、测试与构建参数。嵌套对象按子项处理，数组整体替换。
- 脚本保留模板之外的设置，不自动清理过时的键，也不创建备份。遇到写入被拒绝时，先检查[合并与写入保护](CONFIGURATION.md#合并与写入保护)。

## 生成配置

仅需查看合并结果或手动迁移时，选择下列命令之一。生成文件位于 `tool-configs/vscode/`，再次生成会覆盖对应产物。

```bash
# 全部生成
./tool-configs/vscode/apply-config.sh --generate-only

# 只生成用户设置
./tool-configs/vscode/apply-config.sh --generate-only --user

# 生成选项可以组合
./tool-configs/vscode/apply-config.sh --generate-only --project-python --project-golang
```

### 配置文件的应用位置

手动应用时，用 `Preferences: Open User Settings (JSON)` 打开当前 Profile 的用户设置，对比合并需要的字段。仓库文件使用 `.jsonc`，目标文件沿用 VS Code 的 `.json` 文件名。

| 来源 | 目标 | 应用方式 |
| --- | --- | --- |
| `settings-user.jsonc` | 用户 `settings.json` | `user` 或手动合并 |
| `settings-project-python.jsonc`、`settings-project-golang.jsonc` | 项目 `.vscode/settings.json` | 对应项目子命令或手动合并，多根工作区按实际层级选择 |
| [快捷键](common/keybindings.jsonc) | 用户 `keybindings.json` | [手动合并快捷键](CONFIGURATION.md#快捷键) |
| [扩展推荐](common/extensions.jsonc) | `.vscode/extensions.json` 或 `.code-workspace` 的 `extensions.recommendations` | 合并推荐列表并去重 |
| [Python 调试](python/launch.jsonc) | `.vscode/launch.json` | 保留已有调试项，按项目调整 [FastAPI 参数](CONFIGURATION.md#fastapi-调试) |

通用调试项也可手动合并到用户 `settings.json` 的 `launch` 对象。

Go 项目需要在保存时额外检查代码，可参考 [golangci-lint v2 配置示例](CONFIGURATION.md#go-行为与项目差异)。

## 只拉取代码

在「源代码管理 → 存储库」中，找到目标仓库或工作树，点击该行的「… → 拉取」。拉取不会推送本地提交。需要推送时，单独选择「推送」。

通用配置将 `git.enableStatusBarSync` 设为 `false`，隐藏仓库行和底部状态栏的同步按钮，也会隐藏未发布分支的发布按钮。菜单里的同步命令仍会拉取并推送。

## 恢复内置扩展禁用状态

新机迁移或切换 Profile 后，按[内置扩展禁用清单](common/extensions-disabled.jsonc)分别核对 GitHub Copilot Chat 和 JS/TS 聊天扩展的全局禁用状态。清单仅供人工恢复和按需检查使用，应用脚本不会处理它。不要将它复制到项目的 `.vscode/extensions.json`。

1. 在目标 Profile 打开扩展视图，输入 `@builtin`，按清单中的 ID 核对发布者和扩展名。只处理清单列出的扩展。
2. 对仍启用的条目选择「禁用」，避免选择「禁用（工作区）」。已禁用的跳过，找不到的记录下来，不安装同名替代品。
3. 按编辑器提示重启扩展宿主，在同一 Profile 的详情页确认扩展已全局禁用。可再让 [AI 只读复查](#让-ai-检查配置)。

清单之外的禁用项保持原状。恢复单个扩展时，在同一 Profile 选择「启用」。详见[管理边界](CONFIGURATION.md#内置扩展禁用范围)。

## 推荐扩展

[默认清单](common/extensions.jsonc) 推荐以下 11 个扩展。应用设置脚本不会安装或卸载扩展，也不会删除用户已有的扩展设置。

| 类别 | 扩展 ID |
| --- | --- |
| 界面语言 | `ms-ceintl.vscode-language-pack-zh-hans` |
| Python | `ms-python.python`、`charliermarsh.ruff`、`ms-python.vscode-pylance`、`ms-python.vscode-python-envs`、`ms-python.debugpy` |
| Go | `golang.go` |
| 配置文件 | `redhat.vscode-yaml`、`tamasfe.even-better-toml` |
| 文件图标与界面图标 | `pkief.material-icon-theme`、`pkief.material-product-icons` |

默认使用 VS Code 内置的 Dark Modern 颜色主题。Material Icon Theme 提供文件图标，Material Product Icons 提供界面图标。编辑器和集成终端均首选 Source Code Pro，缺失的字形优先回退到 MesloLGS Nerd Font。字体需在本机另行安装。

[通用配置](common/settings.jsonc) 通过 `workbench.colorCustomizations` 为当前文件标签设置深紫底、白字和浅粉色顶边。未聚焦的编辑器组用暗紫底、淡紫色文字和灰紫色顶边标出当前文件。标签底边、其他标签、标签悬停配色和分隔线沿用主题默认值。

资源管理器获得焦点时，选中项显示深紫底和白字。焦点移到编辑器后，选中项改用暗紫底和淡紫色文字。`list.*` 还设置了暗紫色悬停背景和灰紫色焦点轮廓。这些配色也适用于搜索结果、源代码管理等共用列表或树形控件的视图。

安装 [Python 扩展](https://marketplace.visualstudio.com/items?itemName=ms-python.python) 时，VS Code 默认会一并安装 Pylance、Python Environments 和 Python Debugger。这三个扩展已计入上述 11 个推荐项。用 `code --list-extensions` 查看已安装项。

### 按需安装

[可选清单](common/extensions-optional.jsonc) 单独保留以下 8 个扩展。按项目需要选取 ID，追加到项目 `.vscode/extensions.json` 的 `recommendations` 数组中，保留已有条目并去重。

| 使用场景 | 扩展 ID |
| --- | --- |
| 连接远程主机 | `ms-vscode-remote.remote-ssh` |
| 在容器内开发 | `ms-vscode-remote.remote-containers` |
| 管理容器和镜像 | `ms-azuretools.vscode-containers` |
| 编辑 Dockerfile、Compose 或 Bake 文件 | `docker.docker` |
| 使用 Makefile Tools 选择并构建 Makefile 目标 | `ms-vscode.makefile-tools` |
| 使用 Protobuf 和 Buf | `bufbuild.vscode-buf` |
| 遵循项目的 `.editorconfig` | `editorconfig.editorconfig` |
| 检查 Markdown 格式 | `davidanson.vscode-markdownlint` |

安装 Makefile Tools 并应用用户模板后，打开 Makefile 项目目录时会自动配置项目。需要关闭自动配置时，参见 [`makefile.configureOnOpen` 的项目覆盖方式](CONFIGURATION.md#跨项目生效的偏好)。

默认模板使用 YAML 扩展校验 Compose 文件。加装 Docker DX 后，如遇重复提示，可将 `docker.extension.enableComposeLanguageServer` 设为 `false`。需要用 Markdownlint 格式化文档时，在 `[markdown]` 中将 `editor.defaultFormatter` 设为 `DavidAnson.vscode-markdownlint`。
