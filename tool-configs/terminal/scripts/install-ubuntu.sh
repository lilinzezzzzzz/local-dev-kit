#!/bin/bash
# Ghostty + tmux + Zsh + Starship 快速安装脚本
# 适用于 Ubuntu 24.04
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APPLY_SCRIPT="$SCRIPT_DIR/../apply-config.sh"
CONFIG_DIR="$SCRIPT_DIR/../configs"

echo "======================================"
echo "  Ghostty + tmux + Zsh + Starship 安装脚本"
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

# 检查是否为 Ubuntu
if ! grep -qi "ubuntu" /etc/os-release 2>/dev/null; then
    print_warning "此脚本针对 Ubuntu 优化, 其他发行版可能需要手动调整"
fi

# ==================== 1. 安装基础依赖 ====================
echo ""
echo ">>> 安装基础依赖..."
sudo apt update
sudo apt install -y zsh git curl fzf tmux

# ==================== 2. 安装 Oh My Zsh ====================
echo ""
echo ">>> 安装 Oh My Zsh..."
if [ -d "$HOME/.oh-my-zsh" ]; then
    print_status "Oh My Zsh 已安装, 跳过"
else
    sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)" "" --unattended
    print_status "Oh My Zsh 安装完成"
fi

# ==================== 3. 安装 Zsh 插件 ====================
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

# ==================== 4. 安装 Starship ====================
echo ""
echo ">>> 安装 Starship..."
if command -v starship &> /dev/null; then
    print_status "Starship 已安装: $(starship --version | head -1)"
else
    curl -sS https://starship.rs/install.sh | sh -s -- -y
    print_status "Starship 安装完成"
fi

# ==================== 5. 安装 zoxide ====================
echo ""
echo ">>> 安装 zoxide..."
if command -v zoxide &> /dev/null || [ -x "$HOME/.local/bin/zoxide" ]; then
    print_status "zoxide 已安装"
else
    curl -sSfL https://raw.githubusercontent.com/ajeetdsouza/zoxide/main/install.sh | sh
    print_status "zoxide 安装完成"
fi

# ==================== 6. 安装 Ghostty ====================
echo ""
echo ">>> 安装 Ghostty..."
if command -v ghostty &> /dev/null; then
    print_status "Ghostty 已安装: $(ghostty --version | head -1)"
else
    echo "从 GitHub 下载 Ghostty deb 包..."
    DEB_URL="https://github.com/mkasberg/ghostty-ubuntu/releases/download/1.3.1-0-ppa2/ghostty_1.3.1-0.ppa2_amd64_24.04.deb"
    tmp_dir="$(mktemp -d)"
    trap 'rm -rf "$tmp_dir"' EXIT
    curl -fL -o "$tmp_dir/ghostty.deb" "$DEB_URL"
    sudo dpkg -i "$tmp_dir/ghostty.deb" || sudo apt install -f -y
    rm -rf "$tmp_dir"
    trap - EXIT
    print_status "Ghostty 安装完成"
fi

# ==================== 7. 安装字体 ====================
echo ""
echo ">>> 安装 Nerd 字体..."
FONT_DIR="$HOME/.local/share/fonts"
mkdir -p "$FONT_DIR"

if [ -f "$FONT_DIR/MesloLGS NF Regular.ttf" ]; then
    print_status "MesloLGS NF 字体已安装"
else
    curl -fLo "$FONT_DIR/MesloLGS NF Regular.ttf" https://github.com/romkatv/powerlevel10k-media/raw/master/MesloLGS%20NF%20Regular.ttf
    curl -fLo "$FONT_DIR/MesloLGS NF Bold.ttf" https://github.com/romkatv/powerlevel10k-media/raw/master/MesloLGS%20NF%20Bold.ttf
    fc-cache -fv > /dev/null 2>&1
    print_status "MesloLGS NF 字体安装完成"
fi

# ==================== 8. 应用配置文件 ====================
echo ""
echo ">>> 应用配置文件..."
"$APPLY_SCRIPT" --no-prompt

# ==================== 9. 设置默认 Shell ====================
echo ""
echo ">>> 设置默认 Shell..."
zsh_path="$(command -v zsh)"
if [ "${SHELL:-}" != "$zsh_path" ]; then
    chsh -s "$zsh_path"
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
echo "  1. 注销并重新登录, 使默认 Shell 与 GUI 输入法环境生效"
echo "  2. 打开 Ghostty 终端 (已默认配置 'MesloLGS NF', 回退 'JetBrains Mono')"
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
echo "配置同步命令:"
echo "  从仓库复制到系统: $APPLY_SCRIPT"
echo "  从系统同步到仓库: $SCRIPT_DIR/sync-config.sh"
echo ""
echo "配置文件目录: $CONFIG_DIR"
echo ""
