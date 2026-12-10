#!/bin/bash
# 应用配置脚本
# 将仓库中的配置复制到系统对应位置
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_DIR="$SCRIPT_DIR/configs"
GUI_ENV_SOURCE="$CONFIG_DIR/environment.d/input-method.conf"
GUI_ENV_DIR="$HOME/.config/environment.d"
GUI_ENV_TARGET="$GUI_ENV_DIR/input-method.conf"
BACKUP_TIMESTAMP="$(date +%Y%m%d%H%M%S)"

NO_PROMPT=false
LAST_CHANGED=0
GHOSTTY_CHANGED=0
GUI_ENV_CHANGED=0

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

usage() {
    echo "用法: $0 [--no-prompt|-n] [--help|-h]"
    echo ""
    echo "选项:"
    echo "  -n, --no-prompt  非交互模式, 跳过重启 Ghostty 和重载 Shell 询问"
    echo "  -h, --help       显示帮助信息"
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        -n|--no-prompt)
            NO_PROMPT=true
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            print_error "未知参数: $1"
            usage
            exit 1
            ;;
    esac
done

apply_file() {
    local src="$1"
    local dest="$2"
    local label="$3"
    LAST_CHANGED=0

    if [ ! -f "$src" ]; then
        print_warning "未找到 $src"
        return 0
    fi

    mkdir -p "$(dirname "$dest")"
    if [ -f "$dest" ]; then
        if cmp -s "$src" "$dest"; then
            print_status "$label 已是最新, 跳过覆盖"
            return 0
        fi
        cp "$dest" "${dest}.backup.${BACKUP_TIMESTAMP}"
        print_status "已备份 $dest"
        cp "$src" "$dest"
        print_status "已更新 $label"
    else
        cp "$src" "$dest"
        print_status "已复制 $label"
    fi
    LAST_CHANGED=1
}

echo "======================================"
echo "       应用配置脚本"
echo "======================================"
echo ""
echo "将以下配置从仓库复制到系统:"
echo "  $CONFIG_DIR/zshrc           -> ~/.zshrc"
echo "  $CONFIG_DIR/ghostty.config  -> ~/.config/ghostty/config"
echo "  $CONFIG_DIR/tmux.conf       -> ~/.config/tmux/tmux.conf"
echo "  $CONFIG_DIR/starship.toml   -> ~/.config/starship.toml"
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "  $GUI_ENV_SOURCE  -> $GUI_ENV_TARGET"
fi
echo ""

# 应用 zshrc
apply_file "$CONFIG_DIR/zshrc" "$HOME/.zshrc" ".zshrc"

# 应用 Ghostty 配置
apply_file "$CONFIG_DIR/ghostty.config" "$HOME/.config/ghostty/config" "Ghostty 配置"
GHOSTTY_CHANGED="$LAST_CHANGED"
if [[ "$GHOSTTY_CHANGED" -eq 1 && "$NO_PROMPT" == false && "$OSTYPE" == "darwin"* ]]; then
    if pgrep -x "ghostty" > /dev/null 2>&1; then
        read -r -p "Ghostty 配置已变更, 是否重启 Ghostty 使配置生效? (也可在 Ghostty 内按 Cmd+Shift+, 热重载) [y/N]: " restart_ghostty
        if [[ "$restart_ghostty" =~ ^[Yy]$ ]]; then
            killall ghostty 2>/dev/null || true
            sleep 0.5
            open -a Ghostty
            print_status "已重启 Ghostty"
        fi
    fi
fi

# 应用 tmux 配置
apply_file "$CONFIG_DIR/tmux.conf" "$HOME/.config/tmux/tmux.conf" "tmux 配置"
if [ -f "$HOME/.tmux.conf" ]; then
    print_warning "检测到 ~/.tmux.conf, tmux 会优先读取该文件而忽略 ~/.config/tmux/tmux.conf"
elif command -v tmux > /dev/null 2>&1 && tmux list-sessions > /dev/null 2>&1; then
    if tmux source-file "$HOME/.config/tmux/tmux.conf" > /dev/null 2>&1; then
        print_status "已重载运行中的 tmux 配置"
    fi
fi

# 应用 Starship 配置
apply_file "$CONFIG_DIR/starship.toml" "$HOME/.config/starship.toml" "Starship 配置"

# 应用 Linux GUI 会话输入法环境配置
if [[ "$OSTYPE" != "darwin"* ]]; then
    apply_file "$GUI_ENV_SOURCE" "$GUI_ENV_TARGET" "GUI 会话输入法环境配置"
    GUI_ENV_CHANGED="$LAST_CHANGED"
    if [[ "$GUI_ENV_CHANGED" -eq 1 ]]; then
        print_warning "GUI 会话环境变更需要注销并重新登录后生效"
    fi
fi

echo ""
echo "======================================"
echo -e "${GREEN}  配置已应用!${NC}"
echo "======================================"
echo ""

if [[ "$NO_PROMPT" == true ]]; then
    exit 0
fi

# 询问是否重启 shell
read -r -p "是否重新加载 shell 使配置生效? [Y/n]: " reload_choice

if [[ ! "$reload_choice" =~ ^[Nn]$ ]]; then
    echo "重新加载 zsh..."
    exec zsh
else
    echo "请手动运行以下命令使配置生效:"
    echo "  source ~/.zshrc"
    if [[ "$OSTYPE" != "darwin"* && "$GUI_ENV_CHANGED" -eq 1 ]]; then
        echo "  # GUI 会话环境变更还需要注销并重新登录"
    fi
    echo ""
fi
