#!/usr/bin/env bash
# 使用仓库的 uv 环境预览或应用 Zed 配置。
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd -P)"

case "${1:-}" in
    -h|--help)
        cat <<'HELP'
用法: apply-config.sh [应用参数]

不带参数: 选择用户设置或项目任务, 预览后确认写入
应用参数: user [--target PATH] [--diff] [--write]
          project ROOT [--source PATH] [--diff] [--write]

带应用参数时默认仅预览, 使用 --write 写入。
更多帮助: apply-config.sh user --help
          apply-config.sh project --help
HELP
        exit 0
        ;;
esac

if ! command -v uv >/dev/null 2>&1; then
    echo "[错误] 未找到 uv, 请先安装 uv" >&2
    exit 127
fi

exec uv run --project "$REPO_ROOT" --locked python -B \
    "$REPO_ROOT/scripts/zed/apply-settings.py" "$@"
