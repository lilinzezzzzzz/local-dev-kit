#!/bin/bash
################################################################################
# 一键部署开发环境 - Linux/Mac 版本
################################################################################
#
# 功能: 检查 Docker 环境并启动默认基础设施
# 用法: ./setup.sh
#

set -eo pipefail

# 颜色定义
GREEN='\033[0;32m'
CYAN='\033[0;36m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
GRAY='\033[0;90m'
NC='\033[0m'

# 输出函数
print_step() {
    echo -e "\n${CYAN}[步骤] $1${NC}"
}

print_success() {
    echo -e "${GREEN}[完成] $1${NC}"
}

print_error() {
    echo -e "${RED}[错误] $1${NC}"
}

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  Local Dev Kit 一键部署${NC}"
echo -e "${GREEN}========================================${NC}"

if [ ! -f "$SCRIPT_DIR/.env" ]; then
    print_error "未找到 .env"
    echo "  请先执行 cp .env.example .env, 并替换其中的全部密码占位值"
    exit 1
fi

# ============================================================
# 步骤 1: 检查 Docker 环境
# ============================================================
print_step "检查 Docker 环境..."

if ! command -v docker &> /dev/null; then
    print_error "Docker 未安装"
    echo -e "${YELLOW}请先安装 Docker: https://docs.docker.com/get-docker/${NC}"
    exit 1
fi

docker_version=$(docker --version 2>&1)
print_success "Docker 已安装: $docker_version"

if ! docker compose version &> /dev/null; then
    print_error "Docker Compose 未安装"
    exit 1
fi

compose_version=$(docker compose version 2>&1)
print_success "Docker Compose 已安装: $compose_version"

# ============================================================
# 步骤 2: 启动服务
# ============================================================
print_step "启动服务..."

if docker compose up -d 2>&1 | while read line; do echo -e "  ${GRAY}$line${NC}"; done; then
    print_success "服务启动完成"
else
    print_error "服务启动失败"
    exit 1
fi

# ============================================================
# 步骤 3: 查看服务状态
# ============================================================
print_step "查看服务状态..."

docker compose ps --format "table {{.Name}}\t{{.Status}}" | while read line; do
    if echo "$line" | grep -q "running\|Up"; then
        echo -e "  ${GREEN}[完成] $line${NC}"
    else
        echo -e "  ${GRAY}$line${NC}"
    fi
done

# ============================================================
# 完成
# ============================================================
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  部署完成!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${CYAN}Redis 连接:${NC}"
echo "  密码由 .env 的 REDIS_PASSWORD 配置, 连接命令见 README.md"
echo ""
