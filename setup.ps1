################################################################################
# 一键部署开发环境 - Windows PowerShell 版本
################################################################################
#
# 功能: 检查 Docker 环境并启动默认基础设施
# 用法: .\setup.ps1
#

$ErrorActionPreference = "Stop"

# 颜色输出函数
function Write-Step($message) {
    Write-Host "`n[步骤] $message" -ForegroundColor Cyan
}

function Write-Success($message) {
    Write-Host "[完成] $message" -ForegroundColor Green
}

function Write-Error($message) {
    Write-Host "[错误] $message" -ForegroundColor Red
}

# 获取脚本所在目录
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Local Dev Kit 一键部署" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

$envFile = Join-Path $ScriptDir ".env"
if (-not (Test-Path $envFile)) {
    Write-Error "未找到 .env"
    Write-Host "  请先复制 .env.example 为 .env, 并替换其中的全部密码占位值" -ForegroundColor Yellow
    exit 1
}

# ============================================================
# 步骤 1: 检查 Docker 环境
# ============================================================
Write-Step "检查 Docker 环境..."

try {
    $dockerVersion = docker --version 2>&1
    Write-Success "Docker 已安装: $dockerVersion"
} catch {
    Write-Error "Docker 未安装或未启动"
    Write-Host "请先安装 Docker Desktop: https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
    exit 1
}

try {
    $composeVersion = docker compose version 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "Docker Compose 插件不可用"
    }
    Write-Success "Docker Compose 已安装: $composeVersion"
} catch {
    Write-Error "Docker Compose 未安装"
    exit 1
}

# ============================================================
# 步骤 2: 启动服务
# ============================================================
Write-Step "启动服务..."

$ErrorActionPreference = "Continue"
docker compose up -d
$upExitCode = $LASTEXITCODE
$ErrorActionPreference = "Stop"

if ($upExitCode -ne 0) {
    Write-Error "服务启动失败"
    exit 1
}

Write-Success "服务启动完成"

# ============================================================
# 步骤 3: 查看服务状态
# ============================================================
Write-Step "查看服务状态..."

docker compose ps
if ($LASTEXITCODE -ne 0) {
    Write-Error "查询服务状态失败"
    exit 1
}

# ============================================================
# 完成
# ============================================================
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  部署完成!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Redis 连接:" -ForegroundColor Cyan
Write-Host "  密码由 .env 的 REDIS_PASSWORD 配置, 连接命令见 README.md" -ForegroundColor White
Write-Host ""
