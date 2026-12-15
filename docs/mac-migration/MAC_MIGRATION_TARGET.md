# 新 Mac 迁入清单

方案 A 由新 Mac 全面接替旧机。以新机本地 Codex 会话为主，先恢复办公能力，再配置开发工具，最后迁移 `~/Developer` 下的项目和数据。旧机负责备份、提供缺件和最终退役，见[旧 Mac 迁出清单](MAC_MIGRATION_SOURCE.md)。

| 数据来源 | 新机怎么取 |
| --- | --- |
| 个人云端资料 | 先等 iCloud 同步并抽查，避免重复导入 |
| 已推送的代码 | 从 GitHub 或 GitLab 重新克隆 |
| 旧机独有的普通文件和已导出的备份 | 新机用 rsync 经 SSH 分批拉取，先预览、再复制、最后校验 |
| 需要在旧机操作的应用或会话 | 可选 Codex 远程控制，或直接在旧机完成 |
| SSH 不便使用或仅需少量文件 | 采用只读 SMB 共享或隔空投送 |

**从零开始**时，先在浏览器或旧机上查看本文，按第 1～4 节准备好 Codex。所有命令均在新机上逐段运行，遇到错误先停在当前步骤。**已克隆仓库并安装 Codex** 时，直接从下面的消息开始。

## 新机接手

克隆后，在新机安装并登录 Codex，打开本仓库根目录（下文示例为 `~/Tools/local-dev-kit`），新建会话，发送下面这段话。即使新会话看不到旧机聊天记录，也可以从这里开始。

> 这是新 Mac。请读取 `docs/mac-migration/MAC_MIGRATION_TARGET.md`，在新机本地会话用中文主导换机。先确认执行主机和仓库根目录，检查 `.migration/inventory.md`、`.migration/progress.md`。若已交接，读取两份文件，复核实际进度后从最早缺口继续。若缺失，按照「接收私有清单」核对旧机来源，经我确认后只获取缺少的文档并校验。不要覆盖已有进度。先报告已验证、待确认和下一步，不自动开启远程访问、安装工具、修改仓库或删除数据。项目和数据库最后处理。

新机会话汇总进度。可直接通过已授权的 SSH 查询旧机指定目录。需要旧机界面或已有会话时，参照[选择执行主机](#选择执行主机)。无需同步整个 Codex 数据目录。

交接后，`.migration/inventory.md` 保存迁移范围，`.migration/progress.md` 是唯一持续更新的进度记录。每批验收后按已授权范围更新进度，写明实际证据和剩余缺口。公共指南的复选框只作模板。未交接或暂时无法写入时，在会话里保留以下摘要。

```text
本次设备与日期｜新机，核对时间
已验证｜清单节号、完成项和实际验证结果
仍待处理｜缺少的文件、未验证的账号或需要旧机配合的事项
下一步｜在哪台设备上做什么，怎样判断完成
```

进度记录只写结论，省略账号、口令、密钥、内部地址、客户资料和配置值。上次会话的进度供复核，不能代替本次授权。启用共享、修改访问权限、向远端写入、覆盖文件或抹盘前，分别确认具体目标和范围。

## 1. 开箱与系统偏好

- [ ] 按全新 Mac 设置，确认账户短名称和主目录，再更新 macOS。登录 Apple 账户，检查 Touch ID、“查找”、FileVault 和恢复方式。
- [ ] 配对键鼠和显示器，检查缩放、滚动方向、输入法和中英文切换。按需恢复豆包输入法、Logi Options+、NuPhyIO、Scroll Reverser。
- [ ] 按习惯调整系统显示。可参考深色外观、底部常显程序坞、关闭最近使用的应用、访达显示路径栏和隐藏文件（`⌘⇧.` 切换）。

## 2. 网络与 iCloud

- [ ] 确认 Wi-Fi、工作网络及需要的代理可用。若访问 GitHub 依赖 Hiddify，先从可信来源安装并恢复自己的配置。
- [ ] 按需启用 iCloud 密码与钥匙串、照片、云盘、通讯录、日历和备忘录。检查桌面与文稿同步范围，再决定哪些文件手动复制。
- [ ] 核对旧机是否已有可恢复的备份。若无法核实，先保留旧机原件，再继续不涉及覆盖的设置。

## 3. 配置 Git 和代码托管账号

- [ ] 用 Safari 或 Chrome 登录 GitHub，确认能打开 `local-dev-kit` 仓库页面。验证密码自动填充和双重认证。

打开系统自带的“终端”。先运行 `xcode-select --install`，按提示完成 [Command Line Tools 安装](https://developer.apple.com/documentation/xcode/installing-the-command-line-tools/)。如已安装，直接检查路径与 Git 版本。

```zsh
xcode-select -p
git --version
ls -la ~/.ssh
```

首次使用时 `~/.ssh` 不存在很正常。给 GitHub 专用密钥取名 `id_ed25519_github`。仓库根目录的 [setup.sh](../../setup.sh) 会将默认名称 `id_rsa`、`id_ed25519` 的私钥和对应公钥复制到仓库目录，专用名称可避开这一步。**若专用私钥或其公钥已经存在，先核实用途，切勿覆盖。**

- [ ] 按 [GitHub 密钥生成指南](https://docs.github.com/zh/authentication/connecting-to-github-with-ssh/generating-a-new-ssh-key-and-adding-it-to-the-ssh-agent)在新机单独生成密钥，设置口令。下面用设备标签作注释，并将口令加入 macOS 钥匙串。

```zsh
mkdir -p ~/.ssh
chmod 700 ~/.ssh
ssh-keygen -t ed25519 -C "MacBook Air M5" -f ~/.ssh/id_ed25519_github
```

- [ ] 用 `nano ~/.ssh/config` 编辑 SSH 配置。新文件写入下面这段，已有配置时合并到对应主机段，保留其他主机。保存用 `Ctrl-O`、回车，退出用 `Ctrl-X`。

```sshconfig
Host github.com
    AddKeysToAgent yes
    UseKeychain yes
    IdentityFile ~/.ssh/id_ed25519_github
    IdentitiesOnly yes
```

保存后，在终端将新密钥加入代理并复制公钥。

```zsh
chmod 600 ~/.ssh/config
/usr/bin/ssh-add --apple-use-keychain ~/.ssh/id_ed25519_github
pbcopy < ~/.ssh/id_ed25519_github.pub
```

- [ ] 在 [GitHub → SSH and GPG keys](https://github.com/settings/keys) 选择 **New SSH key**，类型选 **Authentication Key**，标题注明新机，粘贴公钥后保存。[添加公钥说明](https://docs.github.com/zh/authentication/connecting-to-github-with-ssh/adding-a-new-ssh-key-to-your-github-account)

只上传带 `.pub` 后缀的公钥。私钥 `~/.ssh/id_ed25519_github` 留在新机，不放进仓库的 `ssh-keys/`。旧机密钥先保留。GitLab 和其他服务器的访问权限分别处理。

- [ ] 单独执行 `ssh -T git@github.com`。首次连接时对照 [GitHub 官方主机指纹](https://docs.github.com/zh/authentication/keeping-your-account-and-data-secure/githubs-ssh-key-fingerprints)，匹配才接受。确认欢迎信息里的用户名属于目标账号。[认证成功也可能返回退出码 1](https://docs.github.com/zh/authentication/connecting-to-github-with-ssh/testing-your-ssh-connection)，不要用 `&&` 串接克隆命令。

- [ ] 核对 Git 提交身份、签名和全局忽略规则。参考旧机 `~/.gitconfig` 和 `~/.config/git/ignore`，按个人与工作账号分别设置。SSH 认证成功不能代替提交身份检查。
- [ ] 若使用公司 GitLab，按公司要求单独配置网络与新机访问权限，核对账号能访问目标仓库。公司网络暂不可用时，记为待确认并继续准备个人环境。

## 4. 克隆工具仓库并启动 Codex

先用独立目录存放工具仓库，避免提前混入待迁移的工作区。目标已存在时先检查已有副本。若文档仅在某个已推送分支上，克隆时在仓库地址前加入 `--branch 实际分支名`。

```zsh
mkdir -p ~/Tools
git clone git@github.com:lilinzezzzzzz/local-dev-kit.git ~/Tools/local-dev-kit
cd ~/Tools/local-dev-kit
git status --short --branch
ls docs/mac-migration/MAC_MIGRATION_TARGET.md
```

- [ ] 仓库分支符合预期，能打开本文并找到「新机接手」。如果缺少该节，先向旧机核对文档版本。
- [ ] 安装并登录 Codex，打开刚克隆的仓库根目录，发送[新机接手](#新机接手)中的消息，确认它能读到清单并列出下一步。

### 接收私有清单

普通 clone 只带来公共指南。先在新机仓库根目录检查 `.migration/`，不要因为没有目录就推断没有待迁移数据。**本批仅允许两份 Markdown**，项目文件到第 9 节再处理。

1. **先查现有文件。** 确认本地目录和文件不是软链接。两份文件齐全且已交接时直接续用，新机进度可以比旧机更新。若只缺一份，仅补缺项。遇到同名文件来源不明、版本冲突或仅部分传输时，保留各自副本，逐项核对，不整目录覆盖。
2. **确认来源。** 按[旧机准备步骤](MAC_MIGRATION_SOURCE.md#准备私有清单)核对旧机实际仓库位置、登录账户和两份文件的 SHA-256。按[连接说明](#从旧机按需取文件)核验主机。不要假定旧机路径与新机相同，也不要扫描整台旧机寻找文件。
3. **分开接收。** 确认来源、目标和传输方式后，在新机使用新的、仅本人可读写的临时接收目录。按[分批拉取流程](#按批拉取和校验)预览并拉取，把示例的 `MigrationExport/batch-01/` 替换为旧机实际仓库的 `.migration/` 路径，保留末尾斜杠。在预览、复制、校验三条 rsync 命令的源路径前都加上下方筛选参数。仅缺一份时去掉另一份的包含规则。若 SSH 尚不可用，按允许的渠道用隔空投送传这两份文件，或先继续与私有清单无关的系统设置。

```text
--include='/inventory.md' --include='/progress.md' --exclude='*'
```

4. **核对并放置。** 先验证收到的是预期的普通文件，逐份比对旧机提供的 SHA-256。确认根目录的 `.gitignore` 和 `.dockerignore` 都排除 `.migration/`，下方 Git 忽略检查应命中两份文件，跟踪检查应无输出。若缺规则或已被跟踪，先停止导入。仅当私有目录不存在时创建它，权限为 `700`。仅放入已校验且目标缺失的文件，权限为 `600`。禁止强制暂存。

```zsh
git check-ignore -v .migration/inventory.md .migration/progress.md
git ls-files -- .migration
```

5. **交接进度。** 在仓库根目录执行下方复核，核对新导入文件的校验值后再写入任何进度。已由新机维护的文件无需与旧版本相同。两份记录齐备后阅读清单和进度，记录接管日期和未完成项，通知旧机停止改写。清单里的历史决定只适用于对应项目，不等于本次操作授权。

```zsh
ls -ld .migration .migration/inventory.md .migration/progress.md
shasum -a 256 .migration/inventory.md .migration/progress.md
git status --short --ignored -- .migration
```

正常情况下最后一条仅显示 `!! .migration/`。传输失败或校验不一致时不标记完成，先查明原因，再换空目录重试。

### 选择执行主机

**复制、比对和恢复都从新机本地会话发起。** 连接到旧机的 Codex 会话使用旧机文件系统，在其中执行的命令也运行在旧机。即使从新机屏幕操作，远程会话中的 `$HOME` 仍指向旧机账户。切换会话后先核对主机和当前目录。

可选用桌面端 Settings → Connections → Control other devices 添加[已允许配对的旧机](MAC_MIGRATION_SOURCE.md#可选的-codex-远程控制)。需要旧机导出数据时，在旧机会话核对并准备，随后切回新机本地会话拉取。入口因客户端和账号而异，无法配对时不影响 SSH 传输。[OpenAI 远程连接说明](https://learn.chatgpt.com/docs/remote-connections)

## 5. 日常应用和个人资料

### 从旧机按需取文件

已经在 iCloud 同步的资料先在新机抽查。删除同步文件可能同时删除另一台设备上的副本，旧机退役前不要用逐个删除云端文件的方式清理。[Apple 的 iCloud 云盘说明](https://support.apple.com/zh-cn/109344)

只在需要旧机文件时执行。先按[旧机连接步骤](MAC_MIGRATION_SOURCE.md#允许新机通过-ssh-拉取)确认账户、授权和主机指纹。公司资料只走公司允许的渠道。下方示例仅用于已选定的普通文件或一致性备份，不直接搬运整个主目录、凭证、运行中的数据库、虚拟磁盘或应用资料库。

在新机终端把 `migrate@old-mac.local` 换成旧机显示的实际登录目标。第一次连接时在两台设备上对照同一算法的指纹，匹配才接受。若需要交互式登录，由本人在新机终端执行 Codex 准备的命令，密码只在终端提示中输入。指纹变化、主机不符或旧机不可达时，停止本批传输，先核查原因。

```zsh
old_mac='migrate@old-mac.local'
hostname
pwd
/usr/bin/rsync --version
ssh "$old_mac" 'hostname && whoami && /usr/bin/rsync --version'
```

### 按批拉取和校验

以下示例在**同一个新机本地终端**分段执行。来源相对于旧机登录账户的主目录，末尾的 `/` 表示复制目录内容。换批次时更新两端目录名。只使用已核实的路径，示例中的目录名避免了空格和特殊字符。若 Codex 分次执行命令时没有保留变量，需重新核对来源与目标，不能猜测路径。

**第一步，确认范围并预览。** 先列出本批来源、预计文件数和大小、目标及例外项。确认可创建独立接收目录后再执行。目录已存在时停下检查，另选新名称，不合并进现有项目。预览只列出会传输的内容。

```zsh
unset migration_dest
migration_src="${old_mac:?请先确认旧机}:MigrationExport/batch-01/"
inbox="$HOME/Mac-Import-01"
mkdir -m 700 "$inbox" &&
  /usr/bin/rsync -rtni --ignore-existing -e ssh "$migration_src" "$inbox/" &&
  migration_dest="$inbox"
```

**第二步，确认预览后复制。** 核对方向为旧机到新机，预览无报错、无意外文件、接收目录为空且空间足够。只复制本批缺少的文件，保留修改时间和旧机原件。不要加 `--delete` 或 `--remove-source-files`。

```zsh
/usr/bin/rsync -rti --ignore-existing -e ssh "${migration_src:?请先预览}" "${migration_dest:?请先预览}/"
```

**第三步，校验内容。** 本步保留只读预览，并去掉跳过已有文件的选项，用校验和发现同名异内容的文件。只看退出码不足以判断两端一致。

```zsh
/usr/bin/rsync -rtnic -e ssh "${migration_src:?请先预览}" "${migration_dest:?请先预览}/"
```

- [ ] 复制和校验均成功退出，校验没有列出待传输文件。若仅列出时间差异，先核实原因，不要为消除提示覆盖文件。另行核对两端普通文件数量与总字节数，抽样打开关键文件。单向比对不会报告目标独有的文件。
- [ ] 传输中断时先检查来源是否变化，再预览、补取缺件。若已有文件内容不同、校验失败或出现跳过项，保留两端原件，查明原因后改用新批次。未核实前不标记完成。
- [ ] 文件验证通过后再按用途导入。目标已有同名资料时先对比，覆盖前单独确认。记录本批结果并结束闲置连接。

这些示例只递归复制普通文件和目录，不保证保留符号链接、访问控制列表或扩展属性。依赖这些信息的资料应使用应用支持的迁移或备份方式。两机选项不兼容时停止，查阅各自的 `man rsync` 或采用备用方式。[rsync 选项参考](https://download.samba.org/pub/rsync/rsync.1)

### 备用传输方式

少量文件可隔空投送。若选择[旧机只读 SMB 共享](MAC_MIGRATION_SOURCE.md#备用传输方式)，在新机访达按 `⌘K`，输入旧机显示的 `smb://` 地址，先试读一个普通文件。分批复制到独立目录并核对，完成后推出共享卷，通知旧机关闭本次共享。[连接共享电脑](https://support.apple.com/zh-cn/guide/mac-help/mchlp1140/27/mac/27)

### 应用与数据验收

先装每天要用的应用，其他应用按需补装。优先使用 App Store 或厂商官网，按实际功能授予权限。下表按使用目的分组，不要求全部安装。

| 用途 | 候选应用 | 新机检查 |
| --- | --- | --- |
| 浏览器 | Chrome、Edge、Safari | 书签、扩展、工作账号、常用网站登录 |
| 沟通协作 | 微信、飞书、企业微信、钉钉、QQ、腾讯会议 | 历史附件、通知、麦克风、屏幕共享 |
| 文档与邮件 | Word、Excel、PowerPoint、Outlook、OneNote、Teams | 许可证、邮箱、本地归档和笔记同步 |
| 文件与行情 | 百度网盘、夸克、同花顺 | 同步目录、离线文件、自选列表 |
| 系统工具 | Stats、[Finder Menu](../../tool-configs/finder-menu/README.md) | 菜单栏、访达右键菜单、默认终端 |

- [ ] 在新机打开一张较早的照片原图和一段近期视频，抽查云盘、下载目录及手动迁移的文档。
- [ ] 按应用提供的方式恢复聊天记录，抽查一条旧消息和一个历史附件。飞书等应用的本地下载文件单独核对。
- [ ] 用日常账号完成一次会议设备测试，并打开一份常用 Office 文件。

## 6. 终端与开发工具链

后续命令均从 `~/Tools/local-dev-kit` 执行。**先不要运行根目录的 `setup.sh`**，它用于准备密钥并启动容器服务。只有 GitHub 专用密钥时，脚本的默认密钥检查不会通过。不要为通过检查而复制或重命名 GitHub 私钥。终端安装独立于 Docker、项目代码和数据库。

- [ ] 按 [Homebrew 官网](https://brew.sh/zh-cn/) 安装，按安装器的 Next steps 配置 `~/.zprofile`。重新打开终端，确认 `uname -m` 为 `arm64`，`brew --prefix` 为 `/opt/homebrew`。
- [ ] 阅读[终端安装脚本](../../tool-configs/terminal/scripts/install-macos.sh)。它会联网安装依赖和 Oh My Zsh，自动应用终端模板，必要时更改默认 Shell。已有自定义文件时先比较差异，避免覆盖。

```zsh
cd ~/Tools/local-dev-kit
./tool-configs/terminal/scripts/install-macos.sh
```

- [ ] 重开 Ghostty，确认 Zsh 无启动报错、Starship 图标正常。输入 `tm` 进入 tmux，按 `Ctrl-b` 后按 `d` 分离，再用 `tm` 接回。
- [ ] 按需补装基础工具。下列第一行用于日常开发，第二行是可选的编辑器字体。终端脚本另装 Meslo Nerd Font。

```zsh
brew install gh glab git-lfs ripgrep uv mise
brew install --cask font-jetbrains-mono-nerd-font font-source-code-pro
```

- [ ] 对照旧机的 `~/.zprofile`、`~/.zshenv`、`~/.zshrc.local` 逐项恢复必要设置。[终端模板](../../tool-configs/terminal/README.md)管理 Zsh、Ghostty、tmux、Starship，另行加载本机的 `~/.zshrc.local`。代理、令牌和私有源留在本机。

### 编辑器与运行环境

- [ ] 用 uv 准备本仓库环境。按下方命令运行，Python 应为 3.14 系列。其他项目需要的 Python 3.11、3.12 和 DVC 留到项目阶段。

```zsh
cd ~/Tools/local-dev-kit
uv sync --locked
uv run --locked python --version
```

- [ ] 按需恢复 mise 的 Node、pnpm、Go 和 Shell 初始化。旧环境同时有 nvm，建议只让一个管理器默认接管 Node。重开终端，用 `type -a node pnpm go` 核对查找顺序，再检查各自版本。具体版本按项目要求确定。
- [ ] 安装 Zed 和 VS Code，先完成需要的账号同步。对照 Zed 的 `~/.config/zed/` 以及 VS Code 的用户配置、快捷键、扩展和片段，保留模板之外的个人差异。

下面两条命令预览用户设置，不写编辑器用户配置。VS Code 入口会在仓库内生成被忽略的模板。确认后按 [Zed 说明](../../tool-configs/zed/README.md) 和 [VS Code 说明](../../tool-configs/vscode/README.md) 选择应用范围。预览可能含本机设置，勿公开粘贴。

```zsh
./tool-configs/zed/apply-config.sh user
./tool-configs/vscode/apply-config.sh user
```

## 7. AI 客户端、规则和技能

- [ ] 在已能使用 Codex 的基础上，按需安装 ChatGPT、OpenCode、Antigravity、Claude、Gemini、WorkBuddy。逐个检查账号、模型访问和需要的权限。
- [ ] 核对需要保留的本地会话、记忆和自动化。检查 `~/.codex/`、`~/.config/opencode/` 和 `~/.local/share/opencode/` 的恢复需求。优先使用客户端支持的同步或导出，避免整目录覆盖新机登录状态。
- [ ] 单独核对 MCP 配置、浏览器集成和可执行文件路径。规则与技能等对应仓库就绪后再同步，保留本机专属设置。每条自动化只在一台机器启用。

## 8. Docker 与本地基础设施

- [ ] 按需安装 Docker Desktop、Navicat Premium Lite、Attu、Apifox、阿里云客户端。先检查应用能打开和 `docker compose version` 能返回版本，服务数据与连接配置留到最后。
- [ ] 先确定哪些服务需要恢复旧数据、哪些可重新初始化。按[仓库说明](../../README.md)核对配置，等第 9 节确认恢复目标后再启动相关服务。

## 9. 恢复项目与数据

先重启新机，确认不依赖旧机也能登录、联网、办公、打开终端和访问 GitHub。项目逐个恢复，区分个人 GitHub 与公司 GitLab。两边独立验证仓库访问权限，公司代码、内部配置和数据不放入个人仓库或个人云盘。

| 恢复对象 | 处理方式 | 验收依据 |
| --- | --- | --- |
| 远端已有的源码 | 重新 clone，确认目标分支，按项目锁文件安装依赖 | 目标提交可达，项目能启动或通过最小测试 |
| 只有旧机保留的工作 | 按[旧机盘点结果](MAC_MIGRATION_SOURCE.md#3-核对代码和本地历史)确认保留方式，[分批拉取](#按批拉取和校验)确认过的文件或归档 | 关键文件和历史可读，未处理项有记录 |
| 本机配置 | 优先使用仓库模板，私有设置单独恢复，按新机修正路径 | 所需服务可连接，私有文件未进入版本控制 |
| 数据库和项目资料 | 使用各自支持的备份与恢复方式，单独核对被 Git 忽略的数据和外部存储 | 新机可读取有代表性的旧记录和附件 |

- [ ] 对照 `.migration/inventory.md` 和旧机的增量说明逐项核对。已明确放弃的旧版本不再导入，未确认的内容保留原副本。
- [ ] 按项目恢复数据库与 Docker 存储，验证关键记录和附件可读后再接入应用。若新建的空数据目录里没有预期记录，先核对挂载路径和备份，不要覆盖旧数据。
- [ ] 核对 `local-dev-kit` 的最终存放位置，避免两份副本混用。按新机路径重建私有配置，例如 `scripts/.workspace-root`。
- [ ] 用真实工作流程验收各项目，核对切换期间旧机新增或修改的文件。

## 10. 完成迁入

### 独立运行验收

- [ ] 退出旧机 SSH 和 Codex 远程会话，推出共享卷。仅用新机独立完成一次日常办公和开发流程，确认常用资料在本机可用。
- [ ] 不借助旧机完成账号登录、双重认证和所需的代码仓库访问。
- [ ] 完成新机第一份备份，并实际恢复一个样本文件。
- [ ] 核对 `.migration/progress.md` 的未完成项，将验收结论转给[旧机验收步骤](MAC_MIGRATION_SOURCE.md#7-等待新机验收)。只要还有需要旧机补取的资料，就明确注明暂缓退役。
