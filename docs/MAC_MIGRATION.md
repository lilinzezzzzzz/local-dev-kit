# Mac 换机清单

适用于从旧 Mac 换到 Apple 芯片新机，选择全新设置、按需恢复。先让新机能独立办公，再搭建开发工具，最后单独迁移 `~/Developer`。以下命令除特别说明外都在**新机**执行，逐段运行，遇到错误先停在当前步骤。

**还没克隆仓库时**，在旧机打开本文，或用新机浏览器查看 GitHub 上包含本文的分支。下面的普通克隆命令假设文档已进入远端默认分支。只在本地修改的文件不会随克隆出现。

## 1. 旧机先留好恢复途径

- [ ] 在旧机确认 Apple 账户、GitHub 和工作账号的双重认证可用，换机后仍有独立的验证或恢复方式。
- [ ] 完成一次[加密的时间机器备份](https://support.apple.com/zh-cn/104984)或等效备份，检查排除项，并从备份中恢复一份样本到其他位置验证。工作资料使用获准的存储位置。
- [ ] 在旧机检查照片图库的同步状态，未同步的原片另行备份。抽查桌面、文稿、下载、影片、音乐、网盘和应用导出目录，确认仅存本地的文件有副本。
- [ ] 在微信、企业微信等应用中确认可用的聊天记录迁移或备份方式。先保留旧机登录和数据，重点另存无法重新下载的附件。
- [ ] 记录需要重新授权的软件、网络配置和本地定时任务。密码、恢复码、私钥和订阅链接只放在安全的私有位置。

此时保留旧机全部工作目录，暂不清理缓存、容器、工作树或本地账号。整机备份完成后，仍需在最后一阶段单独核对项目数据。

## 2. 新机开箱与日常设置

- [ ] 按全新 Mac 设置，确认账户短名称和主目录，再更新 macOS。登录 Apple 账户，检查 Touch ID、“查找”、FileVault 和恢复方式。
- [ ] 确认 Wi-Fi、工作网络及需要的代理可用。若访问 GitHub 依赖 Hiddify，先从可信来源安装并恢复自己的配置。
- [ ] 按需启用 iCloud 密码与钥匙串、照片、云盘、通讯录、日历和备忘录。检查桌面与文稿同步范围，再决定哪些文件手动复制。
- [ ] 用 Safari 或 Chrome 登录 GitHub，确认能打开 `local-dev-kit` 仓库页面。验证密码自动填充和双重认证。
- [ ] 配对键鼠和显示器，检查缩放、滚动方向、输入法和中英文切换。按需恢复豆包输入法、Logi Options+、NuPhyIO、Scroll Reverser。
- [ ] 按习惯调整系统显示。可参考深色外观、底部常显程序坞、关闭最近使用的应用、访达显示路径栏和隐藏文件（`⌘⇧.` 切换）。

## 3. 配好 GitHub，再克隆这份仓库

打开系统自带的“终端”。先运行 `xcode-select --install`，按提示完成 [Command Line Tools 安装](https://developer.apple.com/documentation/xcode/installing-the-command-line-tools/)。如已安装，直接检查路径与 Git 版本。

```zsh
xcode-select -p
git --version
ls -la ~/.ssh
```

首次使用时 `~/.ssh` 不存在很正常。给 GitHub 专用密钥取名 `id_ed25519_github`。仓库根目录的 [setup.sh](../setup.sh) 会将默认名称 `id_rsa`、`id_ed25519` 的私钥和对应公钥复制到仓库目录，专用名称可避开这一步。**若专用私钥或其公钥已经存在，先核实用途，切勿覆盖。**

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

先用独立目录存放工具仓库，避免提前混入待迁移的工作区。目标已存在时先检查已有副本。若文档仅在某个已推送分支上，克隆时在仓库地址前加入 `--branch 实际分支名`。

```zsh
mkdir -p ~/Tools
git clone git@github.com:lilinzezzzzzz/local-dev-kit.git ~/Tools/local-dev-kit
cd ~/Tools/local-dev-kit
git status --short --branch
ls docs/MAC_MIGRATION.md
```

- [ ] 仓库分支符合预期，能打开本文。要记录个人进度，可在仓库外保存一份清单副本。
- [ ] 核对 Git 提交身份、签名和全局忽略规则。参考旧机 `~/.gitconfig` 和 `~/.config/git/ignore`，按个人与工作账号分别设置。SSH 认证成功不能代替提交身份检查。

## 4. 恢复日常应用和个人资料

先装每天要用的应用，其他应用按需补装。优先使用 App Store 或厂商官网，按实际功能授予权限。下表按使用目的分组，不要求全部安装。

| 用途 | 候选应用 | 新机检查 |
| --- | --- | --- |
| 浏览器 | Chrome、Edge、Safari | 书签、扩展、工作账号、常用网站登录 |
| 沟通协作 | 微信、飞书、企业微信、钉钉、QQ、腾讯会议 | 历史附件、通知、麦克风、屏幕共享 |
| 文档与邮件 | Word、Excel、PowerPoint、Outlook、OneNote、Teams | 许可证、邮箱、本地归档和笔记同步 |
| 文件与行情 | 百度网盘、夸克、同花顺 | 同步目录、离线文件、自选列表 |
| 系统工具 | Stats、[Finder Menu](../tool-configs/finder-menu/README.md) | 菜单栏、访达右键菜单、默认终端 |

- [ ] 在新机打开一张较早的照片原图和一段近期视频，抽查云盘、下载目录及手动迁移的文档。
- [ ] 按应用提供的方式恢复聊天记录，抽查一条旧消息和一个历史附件。飞书等应用的本地下载文件单独核对。
- [ ] 用日常账号完成一次会议设备测试，并打开一份常用 Office 文件。

## 5. 安装终端和基础工具

后续命令均从 `~/Tools/local-dev-kit` 执行。**先不要运行根目录的 `setup.sh`**，它用于准备密钥并启动容器服务。只有 GitHub 专用密钥时，脚本的默认密钥检查不会通过。不要为通过检查而复制或重命名 GitHub 私钥。终端安装独立于 Docker、项目代码和数据库。

- [ ] 按 [Homebrew 官网](https://brew.sh/zh-cn/) 安装，按安装器的 Next steps 配置 `~/.zprofile`。重新打开终端，确认 `uname -m` 为 `arm64`，`brew --prefix` 为 `/opt/homebrew`。
- [ ] 阅读[终端安装脚本](../tool-configs/terminal/scripts/install-macos.sh)。它会联网安装依赖和 Oh My Zsh，自动应用终端模板，必要时更改默认 Shell。已有自定义文件时先比较差异，避免覆盖。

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

- [ ] 对照旧机的 `~/.zprofile`、`~/.zshenv`、`~/.zshrc.local` 逐项恢复必要设置。[终端模板](../tool-configs/terminal/README.md)管理 Zsh、Ghostty、tmux、Starship，另行加载本机的 `~/.zshrc.local`。代理、令牌和私有源留在本机。

## 6. 开发工具与 AI 客户端

- [ ] 用 uv 准备本仓库环境。按下方命令运行，Python 应为 3.14 系列。其他项目需要的 Python 3.11、3.12 和 DVC 留到项目阶段。

```zsh
cd ~/Tools/local-dev-kit
uv sync --locked
uv run --locked python --version
```

- [ ] 按需恢复 mise 的 Node、pnpm、Go 和 Shell 初始化。旧环境同时有 nvm，建议只让一个管理器默认接管 Node。重开终端，用 `type -a node pnpm go` 核对查找顺序，再检查各自版本。具体版本按项目要求确定。
- [ ] 安装 Zed 和 VS Code，先完成需要的账号同步。对照 Zed 的 `~/.config/zed/` 以及 VS Code 的用户配置、快捷键、扩展和片段，保留模板之外的个人差异。

下面两条命令预览用户设置，不写编辑器用户配置。VS Code 入口会在仓库内生成被忽略的模板。确认后按 [Zed 说明](../tool-configs/zed/README.md) 和 [VS Code 说明](../tool-configs/vscode/README.md) 选择应用范围。预览可能含本机设置，勿公开粘贴。

```zsh
./tool-configs/zed/apply-config.sh user
./tool-configs/vscode/apply-config.sh user
```

- [ ] 安装并登录常用的 ChatGPT、Codex、OpenCode、Antigravity，按需补装 Claude、Gemini、WorkBuddy。逐个检查账号、模型访问和需要的权限。
- [ ] 核对需要保留的本地会话、记忆和自动化。检查 `~/.codex/`、`~/.config/opencode/` 和 `~/.local/share/opencode/` 的恢复需求。优先使用客户端支持的同步或导出，避免整目录覆盖新机登录状态。
- [ ] 单独核对 MCP 配置、浏览器集成和可执行文件路径。规则与技能等对应仓库就绪后再同步，保留本机专属设置。每条自动化只在一台机器启用。
- [ ] 按需安装 Docker Desktop、Navicat Premium Lite、Attu、Apifox、阿里云客户端。先检查应用能打开和 `docker compose version` 能返回版本，服务数据与连接配置留到最后。

## 7. 最后再迁移工作区

**这里是本轮清单的交接点。** 先重启新机，确认不依赖旧机也能登录、联网、办公、打开终端和访问 GitHub。以下事项另行处理，完成前保留旧机和备份。

- [ ] 单独盘点 `~/Developer` 和目录外关联的工作树（包括 `~/.codex/worktrees/`）。核对没有远端的目录、本地提交、未提交文件、stash（搁置的改动）与被忽略的私有文件。
- [ ] 分别制定项目数据、数据库与 Docker 存储的恢复方案，验证能从备份读取关键数据后再启动相关服务。不要用新建的空数据目录替代旧数据。
- [ ] 核对 `local-dev-kit` 的最终存放位置，避免两份副本混用。按新机路径重建私有配置，例如 `scripts/.workspace-root`。
- [ ] 用真实工作流程验收各项目，核对两机之间的增量文件，并完成新机首份可恢复备份。最后再决定旧机退出登录、撤销旧密钥和抹盘的时间。
