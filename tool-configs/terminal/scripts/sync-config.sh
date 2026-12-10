#!/bin/bash
# 配置同步脚本
# 将当前系统的终端配置同步回仓库目录
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_DIR="$SCRIPT_DIR/../configs"
GUI_ENV_SOURCE="$HOME/.config/environment.d/input-method.conf"
GUI_ENV_TARGET="$CONFIG_DIR/environment.d/input-method.conf"

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_status() {
    echo -e "${GREEN}[完成]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

sync_file() {
    local src="$1"
    local dest="$2"
    local label="$3"

    if [ ! -f "$src" ]; then
        print_warning "未找到 $src"
        return 0
    fi

    mkdir -p "$(dirname "$dest")"
    if [ -f "$dest" ] && cmp -s "$src" "$dest"; then
        print_status "$label 无变更"
        return 0
    fi

    cp "$src" "$dest"
    print_status "已同步 $label"
}

echo "======================================"
echo "       配置同步脚本"
echo "======================================"
echo ""
echo "将以下配置同步到: $CONFIG_DIR"
echo "  - ~/.zshrc"
echo "  - ~/.config/ghostty/config"
echo "  - ~/.config/tmux/tmux.conf"
echo "  - ~/.config/starship.toml"
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "  - ~/.config/environment.d/input-method.conf"
fi
echo ""

sync_file "$HOME/.zshrc" "$CONFIG_DIR/zshrc" ".zshrc"
sync_file "$HOME/.config/ghostty/config" "$CONFIG_DIR/ghostty.config" "Ghostty 配置"
sync_file "$HOME/.config/tmux/tmux.conf" "$CONFIG_DIR/tmux.conf" "tmux 配置"
if [ -f "$HOME/.tmux.conf" ]; then
    print_warning "检测到 ~/.tmux.conf, 当前同步源为 ~/.config/tmux/tmux.conf"
fi
sync_file "$HOME/.config/starship.toml" "$CONFIG_DIR/starship.toml" "Starship 配置"

if [[ "$OSTYPE" != "darwin"* ]]; then
    sync_file "$GUI_ENV_SOURCE" "$GUI_ENV_TARGET" "GUI 会话输入法环境配置"
fi

echo ""
echo "======================================"
echo -e "${GREEN}  同步完成!${NC}"
echo "======================================"
echo ""
echo "配置文件已保存到:"
echo "  $CONFIG_DIR/"
echo ""
echo "别忘了提交更改到 Git:"
echo "  git add $CONFIG_DIR/"
echo "  git commit -m 'chore(terminal): 更新终端配置'"
echo ""
