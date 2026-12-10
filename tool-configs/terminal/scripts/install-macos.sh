#!/bin/bash
# Ghostty + tmux + Zsh + Starship 快速安装脚本
# 适用于 macOS
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APPLY_SCRIPT="$SCRIPT_DIR/../apply-config.sh"
CONFIG_DIR="$SCRIPT_DIR/../configs"

echo "======================================"
echo "  Ghostty + tmux + Zsh + Starship 安装脚本"
echo "           (macOS 版本)"
echo "======================================"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_status() {
    echo -e "${GREEN}[完成]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

print_error() {
    echo -e "${RED}[错误]${NC} $1"
}

# 检查是否为 macOS
if [[ "$(uname)" != "Darwin" ]]; then
    print_error "此脚本仅适用于 macOS"
    echo "如果你使用的是 Ubuntu, 请运行 ./scripts/install-ubuntu.sh"
    exit 1
fi

# ==================== 1. 安装 Homebrew ====================
echo ""
echo ">>> 检查 Homebrew..."
if ! command -v brew &> /dev/null; then
    echo "正在安装 Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

    # 安装器会根据架构放到不同路径，安装后立即注入当前 shell 的 PATH
    if [[ -x "/opt/homebrew/bin/brew" ]]; then
        eval "$(/opt/homebrew/bin/brew shellenv)"
    elif [[ -x "/usr/local/bin/brew" ]]; then
        eval "$(/usr/local/bin/brew shellenv)"
    fi

    if ! command -v brew &> /dev/null; then
        print_error "Homebrew 安装后仍未找到 brew, 请重新打开终端后再运行脚本"
        exit 1
    fi

    print_status "Homebrew 安装完成"
else
    print_status "Homebrew 已安装"
fi

# ==================== 2. 安装基础依赖 ====================
echo ""
echo ">>> 安装基础依赖..."
brew install git curl fzf tmux

# ==================== 3. 安装 Oh My Zsh ====================
echo ""
echo ">>> 安装 Oh My Zsh..."
# macOS 自带 Zsh，无需额外安装
if [ -d "$HOME/.oh-my-zsh" ]; then
    print_status "Oh My Zsh 已安装, 跳过"
else
    sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)" "" --unattended
    print_status "Oh My Zsh 安装完成"
fi

# ==================== 4. 安装 Zsh 插件 ====================
echo ""
echo ">>> 安装 Zsh 插件..."

ZSH_CUSTOM="${ZSH_CUSTOM:-$HOME/.oh-my-zsh/custom}"

# zsh-autosuggestions
if [ -d "$ZSH_CUSTOM/plugins/zsh-autosuggestions" ]; then
    print_status "zsh-autosuggestions 已安装"
else
    git clone https://github.com/zsh-users/zsh-autosuggestions "$ZSH_CUSTOM/plugins/zsh-autosuggestions"
    print_status "zsh-autosuggestions 安装完成"
fi

# zsh-syntax-highlighting
if [ -d "$ZSH_CUSTOM/plugins/zsh-syntax-highlighting" ]; then
    print_status "zsh-syntax-highlighting 已安装"
else
    git clone https://github.com/zsh-users/zsh-syntax-highlighting "$ZSH_CUSTOM/plugins/zsh-syntax-highlighting"
    print_status "zsh-syntax-highlighting 安装完成"
fi

# ==================== 5. 安装 Starship ====================
echo ""
echo ">>> 安装 Starship..."
if command -v starship &> /dev/null; then
    print_status "Starship 已安装: $(starship --version | head -1)"
else
    brew install starship
    print_status "Starship 安装完成"
fi

# ==================== 6. 安装 zoxide ====================
echo ""
echo ">>> 安装 zoxide..."
if command -v zoxide &> /dev/null; then
    print_status "zoxide 已安装"
else
    brew install zoxide
    print_status "zoxide 安装完成"
fi

# ==================== 7. 安装 Ghostty ====================
echo ""
echo ">>> 安装 Ghostty..."
if [ -d "/Applications/Ghostty.app" ] || command -v ghostty &> /dev/null; then
    print_status "Ghostty 已安装"
else
    brew install --cask ghostty
    print_status "Ghostty 安装完成"
fi

# ==================== 8. 安装字体 ====================
echo ""
echo ">>> 安装 Nerd 字体..."
if brew list --cask font-meslo-lg-nerd-font &> /dev/null; then
    print_status "MesloLGS NF 字体已安装"
else
    brew install --cask font-meslo-lg-nerd-font
    print_status "MesloLGS NF 字体安装完成"
fi

# ==================== 9. 应用配置文件 ====================
echo ""
echo ">>> 应用配置文件..."
"$APPLY_SCRIPT" --no-prompt

# ==================== 10. 设置默认 Shell ====================
echo ""
echo ">>> 检查默认 Shell..."
# macOS 自带 Zsh 且默认就是 Zsh (从 Catalina 开始)
if [ "${SHELL:-}" != "/bin/zsh" ]; then
    chsh -s /bin/zsh
    print_status "默认 Shell 已设置为 Zsh"
else
    print_status "默认 Shell 已经是 Zsh"
fi

# ==================== 完成 ====================
echo ""
echo "======================================"
echo -e "${GREEN}  安装完成!${NC}"
echo "======================================"
echo ""
echo "后续步骤:"
echo "  1. 重新打开终端或运行 'source ~/.zshrc'"
echo "  2. 打开 Ghostty 应用 (已默认配置 'MesloLGS NF', 回退 'JetBrains Mono')"
echo "  3. 运行 'tm' 连接或创建默认 tmux 会话 (默认前缀键 Ctrl-b)"
echo ""
echo "已安装组件:"
echo "  - Ghostty 深色终端配置"
echo "  - tmux 后台会话保活与分屏配置 (默认前缀 Ctrl-b)"
echo "  - Zsh + Oh My Zsh + zsh-autosuggestions + zsh-syntax-highlighting"
echo "  - Starship 低噪声单行提示符"
echo "  - zoxide (智能目录跳转)"
echo "  - fzf (模糊搜索)"
echo ""
echo "提示: 如果 Homebrew 命令找不到, 请运行:"
echo '  eval "$(/opt/homebrew/bin/brew shellenv)"  # Apple Silicon'
echo '  eval "$(/usr/local/bin/brew shellenv)"     # Intel Mac'
echo ""
echo "配置同步命令:"
echo "  从仓库复制到系统: $APPLY_SCRIPT"
echo "  从系统同步到仓库: $SCRIPT_DIR/sync-config.sh"
echo ""
echo "配置文件目录: $CONFIG_DIR"
echo ""
