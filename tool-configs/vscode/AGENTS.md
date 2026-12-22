# VS Code 配置维护规则

本文件适用于 `tool-configs/vscode/` 下的配置模板、入口脚本和文档。关联实现和测试位于目录外，以下链接用于追踪影响范围。单独修改目录外的文件时，不假设本文件会自动加载。

## 按需检查配置

用户要求检查时执行以下四项。只在对话里报告，不创建定时任务、脚本或本机状态文件，不安装、升级、启用或禁用扩展，不改写模板、生成文件及目标设置。修复、应用和清理分开处理，检查请求本身不授权这些操作。

默认检查本目录的源模板和本机 VS Code 稳定版默认 Profile 的 `settings.json` 和内置扩展禁用状态。明确目标后才检查其他 Profile、远程环境或项目。区分目标文件中的显式值与窗口实际生效值。如果只读到文件，说明未验证运行效果。

### 1. 核对版本和有效性

- 记录 VS Code、相关扩展的实际版本和检查范围。有上次报告时标出版本变化。分别核对默认推荐与按需扩展，区分已安装、已启用和无法确认。未安装可选扩展无需补装。
- 按[合并顺序](CONFIGURATION.md#设置的生效范围)从源模板在内存中重建三份设置。可复用 [JSONC 解析器](../../scripts/vscode/jsonc_settings.py) 和[生成器](../../scripts/vscode/merge-settings.py)的读取、合并函数。已有产物只用于比对。不要运行会刷新产物的 Shell 入口，即使应用命令省略了 `--write`。
- 对照目标版本的内置设置定义和扩展 [configuration 声明](https://code.visualstudio.com/api/references/contribution-points#contributes.configuration)，查重复键、废弃提示、类型、合法值、范围和作用域。检查语言块和可解析的子属性。区分配置键中的点号与对象层级，注意多种合法类型。缺少声明、动态注册或只有字符串匹配时标为未确认。

### 2. 比较模板与本机差异

以同一目标上次实际接受的设置为基线，按字段比较基线、本机和当前模板。项目模式先结合[项目布局](CONFIGURATION.md#python-项目识别)调整建议。区分缺失、`null` 和空值，对象逐项比较，数组整体比较。

| 观察结果 | 建议 |
| --- | --- |
| 本机与当前模板相同 | 无需处理 |
| 仅模板改值，本机仍等于已接受的旧值 | 建议更新，列出影响 |
| 仅本机改动，包括主动移除 | 保留本机选择 |
| 两边改成不同值，或基线没有该项且两边新增值不同 | 列为冲突，解释取舍 |
| 模板移除旧项 | 转入迁移审查，先核实归属 |

首次检查、换 Profile 或缺少可信基线时，只做两方比较。单列本机独有项和模板独有项，考虑平台、远程环境和项目差异。Git 旧版本、生成文件和上次检查摘要只能提供线索，不能证明用户接受过某项设置。

#### macOS 本地终端的预期平台差异

检查 macOS 本地用户设置时，若模板中的 `terminal.integrated.env.windows` 或 `terminal.integrated.env.linux` 在本机缺失，将缺失的键单列为「预期平台差异」，不计入待同步项，不建议补齐。两方和三方比较均适用。

本机已存在的键（包括显式 `null` 或空对象）和 `terminal.integrated.env.osx` 仍按常规规则比较。检查远程环境、开发容器或其他操作系统时，按终端实际运行的平台判断。

#### 核对内置扩展禁用状态

- 读取[禁用清单](common/extensions-disabled.jsonc)的 `disabled` 数组，按 `publisher.name` 忽略大小写比较。核对目标版本随包扩展的清单或扩展视图，单独报告确认不存在的 ID。`code --list-extensions` 不能证明内置扩展的启用状态。
- 在目标 Profile 的扩展视图核实全局状态。也可只读查询对应的存储。macOS 稳定版默认数据目录的默认 Profile 可用 `sqlite3 -readonly "$HOME/Library/Application Support/Code/User/globalStorage/state.vscdb" "SELECT value FROM ItemTable WHERE key='extensionsIdentifiers/disabled';"`，仅提取返回数组内的 `id`。这是内部实现，禁止写库。其他 Profile 不套用该路径。目标不明、缺行、结构变化或读取失败时，改查界面，仍无证据则标为「无法确认」。
- 对存在的条目区分「已禁用」「待禁用」。单列本机额外禁用项并保留，包含已从清单移除的项。工作区禁用不能代替全局禁用。需要核实运行情况时，检查同一窗口当前会话的扩展宿主激活日志。已禁用但有激活记录时，复核禁用时间、宿主重启和工作区覆盖。无激活记录不能证明已禁用。

### 3. 审查旧配置迁移

结合模板历史、[旧配置说明](CONFIGURATION.md#从旧版-python-模板迁移)及实际废弃提示，检查删除、改名、替换值、调整作用域和需要人工复核的项。逐项给出旧键、目标键或值、适用版本、证据和风险。模板删除不等于上游废弃。

旧键不存在或迁移已完成时跳过。新旧键并存、原值有本机改动、目标已被占用或来源不明时保留并提示。普通应用不会删除旧键，清理或移动前需单独确认具体目标。

### 4. 复查版本说明并报告

有上次版本时检查升级区间，首次检查聚焦已装版本和可疑设置。查看随包变更记录或官方发布说明，关注默认值、优先级、作用域和仍合法但行为变化的设置。区分已安装版本、后续稳定版和预发布版。只用公开版本号和公开设置名查询，不上传本机配置。

优先查阅 [VS Code](https://code.visualstudio.com/updates)、[Python](https://github.com/microsoft/vscode-python/releases)、[Pylance](https://github.com/microsoft/pylance-release/blob/main/CHANGELOG.md)、[Ruff](https://github.com/astral-sh/ruff-vscode/releases) 和 [Go](https://github.com/golang/vscode-go/blob/master/CHANGELOG.md) 的对应版本。无法取得确切版本的记录时说明缺口。

先列需要处理的项，再列建议保留的差异和未确认的范围。给出文件位置、键名、证据、影响及最小修复建议。省略凭证、私有路径和无关设置值。附一行可供下次比较的日期、版本和模板修订摘要，注明未提交的模板改动及未实际应用的建议。

## 选择源文件

先判断设置应对所有项目生效，还是由每个项目决定。归属按设置的作用范围划分。

| 修改内容 | 源文件 |
| --- | --- |
| 编辑器、界面、搜索、Git、终端及通用文件偏好 | [通用用户模板](common/settings.jsonc) |
| Python 编辑、环境激活、Ruff 和 Pylance | [Python 用户模板](python/settings.jsonc) |
| Go 编辑、工具、gopls、Delve，以及 Makefile 和 Dockerfile 的缩进 | [Go 用户模板](golang/settings.jsonc) |
| 跨语言共享的项目设置，如 YAML 自定义标签 | [共享项目模板](common/project-settings.jsonc) |
| Python 环境文件、分析路径、测试布局和文件关联 | [Python 项目模板](python/project-settings.jsonc) |
| Go 构建条件、测试、gopls 环境、文件关联和排除目录 | [Go 项目模板](golang/project-settings.jsonc) |
| 用户快捷键和项目调试入口 | [快捷键](common/keybindings.jsonc)、[Python 调试](python/launch.jsonc) |

- 保留 JSONC 分类标题和中文注释。使用支持注释的解析方式，避免用严格 JSON 解析器直接检查源模板。
- 修改设置源模板后重新生成。扩展清单不参与设置生成。`settings-user.jsonc`、`settings-project-python.jsonc` 和 `settings-project-golang.jsonc` 由 Git 忽略，不手改、不强制提交。生成文件仅保留标题、来源和格式化后的正文。
- 不把凭证、本机私有配置或个人绝对路径写入模板。修改模板时不要顺带应用到本机或其他项目。
- 区分[日常推荐](common/extensions.jsonc)和[按需安装](common/extensions-optional.jsonc)。按项目选用的扩展保留在可选清单中。[内置扩展禁用清单](common/extensions-disabled.jsonc)独立维护。核对三份清单的 ID、重复项、推荐与禁用冲突及使用场景。

## 维护生成和应用流程

- [Shell 入口](apply-config.sh) 根据自身位置定位仓库。保留调用者的工作目录、参数、退出状态及生成失败时中止的行为。帮助命令不生成文件。
- [生成器](../../scripts/vscode/merge-settings.py) 只写所选产物。核对[合并顺序](CONFIGURATION.md#设置的生效范围)，保留嵌套对象递归合并和数组整体替换的语义。
- [应用脚本](../../scripts/vscode/apply-settings.py) 区分生成、预览和目标写入。保留[各模式的确认行为](README.md#快速开始)，交互选择统一提交，取消或输入结束不写入目标。
- [JSONC 编辑器](../../scripts/vscode/jsonc_settings.py) 保留额外键、未修改字段的注释和换行风格。维持[写入保护](CONFIGURATION.md#合并与写入保护)，相同结果不重复改写。
- Python 项目识别只检查布局和配置，不导入项目代码、不读取环境文件内容。保留含空格及隐藏父目录的路径支持。Go 项目应用不运行 Go 命令。
- 保留中文提示和 ASCII 半角标点。交互问题用 `[?]`，下一行用 `>` 接收输入。结果用 `[完成]` 或 `[结果]`，提醒和错误用 `[!]` 或 `[错误]`。标题用 `-` 分隔，短提示省略句末句号。路径、配置值和差异文本保持原样。

## 验证

按修改范围选择检查，在仓库根目录执行。用临时目标验证写入，避免改动真实用户设置或项目的 `.vscode/`。预览和差异中可能包含私有值。

### 模板和生成

```bash
./tool-configs/vscode/apply-config.sh --generate-only
uv run --locked python -B -m unittest tests/test_merge_vscode_settings.py
```

核对受影响产物的来源、合并结果和用户与项目边界。修改 Python 测试发现时，覆盖项目根目录、`backend/`、多层测试目录及隐藏父目录。修改共享偏好时，检查跨语言继承和项目覆盖。

### 应用与入口

```bash
uv run --locked python -B -m unittest tests/test_apply_vscode_settings.py tests/test_vscode_entrypoint.py
uv run --locked ruff check scripts/vscode tests/test_apply_vscode_settings.py tests/test_merge_vscode_settings.py tests/test_vscode_entrypoint.py
bash -n tool-configs/vscode/apply-config.sh
```

- [应用测试](../../tests/test_apply_vscode_settings.py) 关注用户与项目预览、逐项保留、显式参数、无测试项目、注释保护、非法输入、链接、目标变更和幂等。
- [入口测试](../../tests/test_vscode_entrypoint.py) 关注工作目录、参数转发、生成选择、帮助、取消、缺少 uv、生成失败和退出状态。
- 生成和测试通过只能确认对应流程。要确认编辑器内的行为，还需在目标窗口验证解释器、格式化、测试发现或调试等受影响功能。

## 同步文档

模板变更时同步核对 [README.md](README.md) 中的使用方式和扩展清单。设置效果、设计依据、项目差异和迁移说明维护在 [CONFIGURATION.md](CONFIGURATION.md)。维护约束和验证命令留在本文件。

仅重排文档时，检查相对链接、外部引用的标题锚点、示例参数和文件名。保留 Ruff 指南引用的[应用与迁移](README.md#应用与迁移)入口。
