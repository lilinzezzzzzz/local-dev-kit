# Terminal Configuration

Ghostty + tmux + Zsh + Starship 终端环境配置，支持 Ubuntu 和 macOS 快速部署。

## 目录结构

```text
terminal/
├── configs/                    # 配置文件
│   ├── environment.d/
│   │   └── input-method.conf   # Linux GUI 会话输入法环境变量
│   ├── ghostty.config          # Ghostty 终端配置
│   ├── starship.toml           # Starship 提示符配置
│   ├── tmux.conf               # tmux 终端复用与分屏配置
│   └── zshrc                   # Zsh + Oh My Zsh 配置
├── apply-config.sh             # 仓库 → 系统（支持 --no-prompt）
└── scripts/                    # 其他脚本
    ├── install-ubuntu.sh       # Ubuntu 一键安装
    ├── install-macos.sh        # macOS 一键安装
    └── sync-config.sh          # 系统 → 仓库
```

## 快速开始

### 新机器安装

**Ubuntu:**

```bash
./scripts/install-ubuntu.sh
```

**macOS:**

```bash
./scripts/install-macos.sh
```

两个安装脚本在安装完依赖后会自动调用 `./apply-config.sh --no-prompt` 应用仓库配置。

### 配置同步

**从仓库应用到系统：**

```bash
./apply-config.sh
# 非交互模式（跳过重启 Ghostty 与重载 Shell 询问）：
./apply-config.sh --no-prompt
```

说明：

- 仅当目标文件存在且内容与仓库不同时才生成 `*.backup.<timestamp>` 备份，避免无变更时产生多余备份文件。
- macOS 上仅在 `ghostty.config` 发生变更且 Ghostty 正在运行时询问是否重启（也可在 Ghostty 中按 `Cmd+Shift+,` 热重载）。
- 若 `tmux` 正在运行且本机不存在优先级更高的 `~/.tmux.conf`，会自动执行 `tmux source-file ~/.config/tmux/tmux.conf` 热重载。
- `environment.d/input-method.conf` 仅在非 macOS（Linux）环境应用与同步。

**从系统同步到仓库：**

```bash
./scripts/sync-config.sh
```

## 输出约定

应用、同步及 macOS / Ubuntu 安装脚本保留中文提示，脚本自有输出中的标点统一使用 ASCII 半角符号，如 `:`、`,`、`?`、`!` 和 `()`；冒号、逗号后接文字时保留一个空格，短提示省略句末句号。

成功、提醒和错误分别使用 `[完成]`、`[!]`、`[错误]` 标记，保留原有颜色。路径、版本信息和外部工具的输出按原文显示，不转换其中的标点。配置文件中的内容和注释不受此约定影响。

## 组件说明

| 组件 | 说明 |
|------|------|
| [Ghostty](https://ghostty.org/) | GPU 加速终端模拟器 |
| [tmux](https://github.com/tmux/tmux) | 终端复用器（后台会话保活与分屏管理） |
| [Zsh](https://www.zsh.org/) + [Oh My Zsh](https://ohmyz.sh/) | Shell 及插件框架 |
| [Starship](https://starship.rs/) | 跨 Shell 低噪声单行提示符（预置多语言模块样式） |
| [zoxide](https://github.com/ajeetdsouza/zoxide) | 智能目录跳转 |
| [fzf](https://github.com/junegunn/fzf) | 模糊搜索 |
| [zsh-autosuggestions](https://github.com/zsh-users/zsh-autosuggestions) | 命令自动补全 |
| [zsh-syntax-highlighting](https://github.com/zsh-users/zsh-syntax-highlighting) | 语法高亮 |

## 自定义与配置说明

### Ghostty (`configs/ghostty.config` → `~/.config/ghostty/config`)

- **主题**: 修改 `theme`，可用主题列表：`ghostty +list-themes`
- **字体**: 默认按 `MesloLGS NF` → `JetBrains Mono` 回退，按需修改 `font-family` 和 `font-size`

### tmux (`configs/tmux.conf` → `~/.config/tmux/tmux.conf`)

- **前缀键**: 保持默认 `Ctrl-b`（若本机存在 `~/.tmux.conf`，`tmux` 会优先读取该文件而忽略 `~/.config/tmux/tmux.conf`）
- **基础体验**: 启用鼠标滚动/拖拽、`tmux-256color` 真彩色、OSC 52 系统剪贴板同步（配合 Ghostty 跨 macOS / Linux / SSH 复制）、扩展按键协议（`extended-keys on`，支持 Ghostty 下 `Shift+Enter` 等组合键）、透传能力（`allow-passthrough on`，支持终端通知与超链接）、Vi 复制模式（`v` 选择、`y` 复制）、`escape-time 0` 与 `focus-events on`
- **常用增强键位**: 新建窗口（`Ctrl-b c`）和分屏（默认 `Ctrl-b %` / `Ctrl-b "`，以及补充的 `Ctrl-b |` 左右分屏、`Ctrl-b -` 上下分屏）均继承当前工作目录；`Ctrl-b R` 热重载配置
- **按需进入会话**: `configs/zshrc` 提供 `tm [session]` 函数（默认连接或创建 `main`，在 `tmux` 内执行则切换会话，新建会话继承当前目录）；不在 Shell 启动时自动拉起 `tmux`，避免在 IDE 内置终端或 Rex 中产生嵌套

### Zsh (`configs/zshrc` → `~/.zshrc`)

- **插件与编辑器**: 修改 `plugins=(...)` 调整插件；默认按 `nvim` → `vim` → `vi` 设置 `EDITOR` / `VISUAL`
- **PATH**: 自动去重并加入 Homebrew、Go、Cargo、`$HOME/bin`、`$HOME/.local/bin` 和 Ghostty 等常用路径
- **Python 本地开发环境变量**: 默认设置 `PYTHONDONTWRITEBYTECODE`、`PYTHONFAULTHANDLER`、`PIP_REQUIRE_VIRTUALENV`、`PIP_DISABLE_PIP_VERSION_CHECK` 和 `UV_LINK_MODE`，用于减少缓存文件、提升崩溃诊断能力、避免误装系统 Python 包，并提升 `uv` 在跨文件系统场景下的兼容性
- **本机私有扩展**: 支持在 `~/.zshrc.local` 放置单机专属配置（如 `nvm`、`mise`、本机代理等），由 `configs/zshrc` 自动加载且不纳入仓库同步；该加载块位于 Rex 路径钩子之前，避免影响 Rex CLI 优先级
- **Rex 并行试用**: 可与 Ghostty 共用现有 Zsh、Oh My Zsh 插件和 Starship 配置。Rex 使用账户默认登录 Shell；在 Rex 终端中，`configs/zshrc` 会将 `REX_BIN_DIR` 放回 `PATH` 首位，并在每次提示符显示前恢复该顺序，使 `rex` 命令与启动该终端的服务器版本对应。字体、配色和快捷键需在 Rex 中单独设置；本仓库安装脚本不安装 Rex

### Starship (`configs/starship.toml` → `~/.config/starship.toml`)

- 默认使用单行布局：左侧显示当前目录与长耗时命令时间（`$directory$cmd_duration $character`），右侧显示 Git 分支与状态（`$git_branch$git_status`）
- 文件内已预置 `username`、`hostname`、`python`、`nodejs`、`golang`、`rust`、`docker_context` 模块样式，按需加入 `format` 或 `right_format` 即可启用
- `git_status.stashed` 中的 `$` 必须写成 `"\\$"`，以避免被解析为变量

### Linux GUI 输入法 (`configs/environment.d/input-method.conf` → `~/.config/environment.d/input-method.conf`)

- 仅适用于 Linux 桌面环境，修改后需注销并重新登录生效
