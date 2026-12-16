# Local Dev Kit

Local Dev Kit 用于搭建本地开发环境、启动常用服务并复用开发工具配置。

换机时，旧机按[迁出清单](docs/mac-migration/MAC_MIGRATION_SOURCE.md)准备资料，新机按[迁入清单](docs/mac-migration/MAC_MIGRATION_TARGET.md)从零配置。已安装 Codex 并克隆仓库后，可直接从[新机接手](docs/mac-migration/MAC_MIGRATION_TARGET.md#新机接手)开始，无需先启动 Docker 服务。

Python 开发环境由本机的 [uv](docs/UV_USAGE.md) 管理。Docker Compose 提供本地基础设施，启动时无需构建镜像或准备 SSH 密钥。

## 当前服务

根目录的 [docker-compose.yml](docker-compose.yml) 管理以下服务。需要向量数据库时，单独启动 [Milvus](#按需启动-milvus)。

| 服务 | 容器名 | 默认端口 | 说明 |
| --- | --- | --- | --- |
| `redis` | `redis` | `6379` | Redis 6，密码由 `.env` 配置 |
| `mysql` | `mysql` | `3306` | MySQL 8，root 密码由 `.env` 配置 |
| `postgres` | `postgres` | `5432` | PostgreSQL 17，按 `jsontype-postgres` profile 启动，用于 `JSONType` 方言测试 |

## 快速开始

### 前置条件

安装 Docker Desktop 或 Docker Engine 和 Compose 插件，确认 `docker compose version` 可运行。

首次部署先克隆仓库，再创建环境文件，并将其中所有占位值替换为强密码。

```bash
git clone https://github.com/lilinzezzzzzz/local-dev-kit.git
cd local-dev-kit
cp .env.example .env
```

`.env` 不纳入版本控制。即使不启用 PostgreSQL，Compose 解析配置时仍需要
`POSTGRES_PASSWORD`。

已有 MySQL 或 PostgreSQL 数据时，仅修改 `.env` 不会自动更新库内密码。

### 启动基础设施

在仓库根目录运行以下命令，默认只启动 Redis 和 MySQL，项目名为 `local-dev-kit`。无需配置 MinIO 密码。

```bash
docker compose up -d
docker compose ps
```

也可以在 macOS / Linux 上运行 `./setup.sh`，或在 PowerShell 中运行 `.\setup.ps1`。两个脚本都会检查 `.env` 和 Docker 环境，启动默认服务并显示容器状态。

需要验证 `JSONType` 的 PostgreSQL 方言时，单独启动测试库。

```bash
docker compose --profile jsontype-postgres up -d postgres
```

### 按需启动 Milvus

[Milvus 编排](infras/milvus/docker-compose.yml) 使用独立项目 `local-dev-kit-milvus`，包含 `milvus-standalone`、`milvus-etcd`、`milvus-minio` 和 `attu`。可以单独运行，无需先启动根目录的服务。

首次使用时从仓库根目录进入 Milvus 目录。仅在没有本地配置时复制模板，然后将 `.env` 中的 `MINIO_ROOT_PASSWORD` 替换为强密码。

```bash
cd infras/milvus
cp -n .env.example .env
```

从旧版迁移时，沿用原根目录 `.env` 中的 MinIO 密码。数据仍位于 `infras/milvus/` 下的 `etcd/`、`minio/` 和 `standalone/`。若旧项目仍有同名容器，先核对挂载和备份，再停用并移除旧容器，保留数据目录。

在 `infras/milvus/` 中管理这组服务。

```bash
docker compose up -d
docker compose ps

# 使用完毕后停止并移除这组容器
docker compose down
```

宿主机仍通过 `localhost:19530` 连接 Milvus，管理端口为 `9091`，浏览器打开 [Attu](http://localhost:18000)。

默认使用独立网络。如果其他容器需要在 `common-network` 上通过 `milvus-standalone:19530` 连接，先启动根目录服务以创建共享网络，再在 `infras/milvus/` 中改用以下命令。关闭时先关闭 Milvus，再关闭根目录服务。

```bash
docker compose -f docker-compose.yml -f compose.shared.yml up -d
docker compose -f docker-compose.yml -f compose.shared.yml down
```

## 常用连接方式

以下命令假设当前终端已设置对应的密码环境变量。

### Redis

```bash
REDISCLI_AUTH="$REDIS_PASSWORD" redis-cli -h localhost -p 6379
```

### MySQL

```bash
mysql -h localhost -P 3306 -u root -p"$MYSQL_ROOT_PASSWORD"
```

### PostgreSQL

```bash
PGPASSWORD="$POSTGRES_PASSWORD" psql -h localhost -p 5432 -U postgres -d postgres
```

## 常用 Docker 命令

在仓库根目录运行以下命令，只操作 `local-dev-kit` 项目。

```bash
# 查看默认服务状态和日志
docker compose ps
docker compose logs --tail 100

# 停止并移除默认服务容器
docker compose down
```

### Docker 日志与磁盘监控

Milvus、etcd 和 MinIO 的 `json-file` 日志按单文件 `50 MB`、最多 `3` 个文件轮转，并使用 `unless-stopped` 重启策略。宿主机也应在 `/etc/docker/daemon.json` 中配置相同的默认日志上限，避免其他新建容器产生无限增长的日志文件。

Linux 主机可以安装仓库提供的磁盘检查 timer。

```bash
sudo install -m 0755 scripts/check_disk_usage.sh /usr/local/sbin/local-dev-kit-disk-usage-check
sudo install -m 0644 systemd/local-dev-kit-disk-usage.service /etc/systemd/system/
sudo install -m 0644 systemd/local-dev-kit-disk-usage.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now local-dev-kit-disk-usage.timer
```

timer 每 5 分钟检查一次根文件系统。使用率达到 `80%` 时，检查单元失败并通过 `logger` 写入 `daemon.err`；可使用以下命令查看：

```bash
journalctl -u local-dev-kit-disk-usage.service
```

## 目录结构

```text
.
├── docker-compose.yml
├── setup.sh
├── setup.ps1
├── scripts/
│   ├── check_disk_usage.sh
│   └── vscode/       # VS Code 配置生成、应用及 JSONC 编辑实现
├── systemd/
│   ├── local-dev-kit-disk-usage.service
│   └── local-dev-kit-disk-usage.timer
├── ssh-keys/
│   └── README.md
├── tool-configs/
│   ├── finder-menu/
│   ├── gitignore/
│   ├── ruff/
│   ├── terminal/
│   └── vscode/
├── docs/
└── infras/
    ├── milvus/
    ├── mongodb/
    ├── mq/
    ├── mysql/
    └── redis/
```

补充说明：

- `infras/milvus/` 下的编排和环境变量模板纳入版本控制，本地 `.env` 和数据目录由 Git 忽略
- `infras/mq/docker-compose.yml` 提供 Kafka 相关独立编排
- `tool-configs/vscode/README.md`、`tool-configs/terminal/README.md`、`ssh-keys/README.md` 分别说明对应配置的使用方式
- macOS Finder 右键菜单工具的安装与使用见 [Finder Menu 说明](tool-configs/finder-menu/README.md)
- AI assistant rules、skills 和 Codex/Qoder 同步入口已迁移到独立项目 `agent-workbench`

## 仓库维护脚本的开发环境

本地使用 uv 管理 Python 3.14 环境；`.python-version` 固定本地版本，`pyproject.toml` 保留 Python 3.11+ 的脚本兼容范围。Ruff 和 pytest 是开发依赖，测试内容使用标准库 unittest；pytest 同时支持现有 VS Code 测试配置。

在仓库根目录运行 `uv run --locked ruff check scripts tests` 检查 Python 脚本和测试。[pyproject.toml](pyproject.toml) 通过 `extend` 继承[仓库内的 Ruff 规则](tool-configs/ruff/ruff.toml)，无需配置本机软链接。Ruff 从 `requires-python` 推断最低兼容版本。本项目额外检查未指定规则编号的 `noqa`（`PGH004`）和不再需要的 `noqa`（`RUF100`）。

```bash
uv sync --locked
uv run python -B -m unittest discover -s tests
./tool-configs/vscode/apply-config.sh
```

VS Code 统一入口无参数启动时先选择是否生成配置，再提供用户或项目配置菜单，项目模式必须输入项目根目录。Python 实现位于 `scripts/vscode/`。行为、预览和写入规则见 [VS Code 配置说明](tool-configs/vscode/README.md)。

### 脚本输出约定

`setup.sh`、`setup.ps1` 和 `scripts/` 下脚本的自有提示、帮助及错误信息保留原有语言，标点统一使用 ASCII 半角符号；冒号、逗号和分号后接文字时保留空格，短提示省略句末句号。部署脚本使用 `[步骤]`、`[完成]`、`[错误]` 和 `[!]` 标记，保留原有颜色；其他脚本继续使用各自的状态标签。路径、版本信息、配置内容以及 Git、Docker 等外部工具返回的文本按原文显示。

仓库更新脚本仍只从 `scripts/.workspace-root` 读取扫描根目录，并在显示该目录后询问 `[CONFIRM] 执行快进更新? [y/N]`；回车、否定回答或输入结束均不执行更新。仅明确输入 `y` 或 `yes`（忽略大小写及首尾空格）后才继续，汇总仍使用 `[SUMMARY] total=... updated=... skipped=... timeout=...` 格式。该配置是本机私有文件，不纳入版本控制。
