# 新 Mac 迁入清单

方案 A 由新 Mac 全面接替旧机。以新机本地 Codex 会话为主，先恢复办公能力，再配置开发工具，最后迁移 `~/Developer` 下的项目和数据。旧机负责备份、提供缺件和最终退役，见[旧 Mac 迁出清单](MAC_MIGRATION_SOURCE.md)。

| 数据来源 | 新机怎么取 |
| --- | --- |
| 个人云端资料 | 先等 iCloud 同步并抽查，避免重复导入 |
| 个人项目 | 从 GitHub 重新克隆 |
| 暂时无法访问 GitLab 的公司项目 | 通过同一 Wi-Fi 下的 SSH 连接恢复旧机已有源码。完整仓库用 Git bundle，浅克隆单独处理。回到公司内网再对齐远端 |
| 旧机独有的普通文件和已导出的备份 | 新机用 rsync 经 SSH 分批拉取，先预览、再复制、最后校验 |
| 需要在旧机操作的应用或会话 | 可选 Codex 远程控制，或直接在旧机完成 |
| SSH 不便使用或仅需少量文件 | 采用只读 SMB 共享或隔空投送 |

**从零开始**时，先在旧机查看本文。新机完成基础设置后，用 Safari 从飞书云盘下载两个安装包。先装 Hiddify、验证网络，再装 ChatGPT 并登录，之后配置 Git 和克隆仓库。所有命令均在新机上逐段运行，遇到错误先停在当前步骤。**已克隆仓库并能使用 Codex** 时，直接从下面的消息开始。

## 新机接手

克隆后，在新机 Codex 中打开本仓库根目录（下文示例为 `~/Tools/local-dev-kit`），新建会话，发送下面这段话。即使新会话看不到旧机聊天记录，也可以从这里开始。

> 这是新 Mac。请读取 `docs/mac-migration/MAC_MIGRATION_TARGET.md`，在新机本地会话用中文主导换机。先确认执行主机和仓库根目录，检查 `.migration/inventory.md`、`.migration/progress.md`。若已交接，读取两份文件，复核实际进度后从最早缺口继续。若缺失，按照「接收私有清单」核对旧机来源，经我确认后只获取缺少的文档并校验。不要覆盖已有进度。先报告已验证、待确认和下一步，不自动开启远程访问、安装工具、修改仓库或删除数据。项目和数据库最后处理。

新机会话汇总进度。两机同一 Wi-Fi，先验证[局域网连接](#从旧机按需取文件)。公司 GitLab 暂不可达时继续[离线恢复公司项目](#公司项目离线恢复)，把远端核验和数据拉取列为待办。需要旧机界面或已有会话时，参照[选择执行主机](#选择执行主机)。无需同步整个 Codex 数据目录。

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

## 2. 网络、首装应用与 iCloud

### 首装顺序

这一步由本人在新机上完成，无需先安装飞书桌面端、开通 SSH 或克隆仓库。

- [ ] 连接 Wi-Fi，用 Safari 登录飞书云盘，确认进入上传时使用的账号和组织。分别下载[旧机准备的两个安装包](MAC_MIGRATION_SOURCE.md#开机前准备安装包)到 `~/Downloads/`。若登录或下载依赖尚未配置的网络，直接改用隔空投送或可信移动存储。
- [ ] 确认两个文件下载完成。若浏览器为重名文件添加了后缀，按实际下载路径调整命令，避免校验旧副本。运行下方命令，对照旧机原件逐项核验 SHA-256。摘要不同则停止，重新获取对应文件。

```zsh
shasum -a 256 ~/Downloads/Hiddify-MacOS.dmg ~/Downloads/ChatGPTInstaller.dmg
```

- [ ] **先安装 Hiddify**。打开 `Hiddify-MacOS.dmg`，按镜像提示安装并启动。本人从可信来源恢复连接配置，确认连接可用。
- [ ] 用新机 Safari 实际打开 GitHub 和 ChatGPT，确认所需网络可用。若访问失败，先排查网络，暂缓后续在线安装。
- [ ] **再安装 ChatGPT**。打开 `ChatGPTInstaller.dmg`，保持联网并按提示完成安装。本人登录后，确认可进入 Codex。若入口尚不可用，先检查客户端版本、账号和工作区。

### 核对云端资料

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
- [ ] 单独记录公司 GitLab 的新机授权状态。公司内网不可用时，延后 GitLab 验证、私有依赖安装和 DVC 拉取，不阻塞本地迁移。

## 4. 克隆工具仓库并启动 Codex

先用独立目录存放工具仓库，避免提前混入待迁移的工作区。目标已存在时先检查已有副本。若文档仅在某个已推送分支上，克隆时在仓库地址前加入 `--branch 实际分支名`。

```zsh
mkdir -p ~/Tools
git clone git@github.com:lilinzezzzzzz/local-dev-kit.git ~/Tools/local-dev-kit
cd ~/Tools/local-dev-kit
git status --short --branch
ls docs/mac-migration/MAC_MIGRATION_TARGET.md
```

- [ ] 核对版本。旧版也有「新机接手」，还要检查下方两节、[清单工具](../../scripts/migration_manifest.py)和脚本摘要。若缺失，先让旧机核对已发布的版本，不用旧版步骤接收私有资料。两机提交号可能因合并而不同，以实际文件和功能为准。

```zsh
git rev-parse HEAD
grep -Fx '### 接收私有清单' docs/mac-migration/MAC_MIGRATION_TARGET.md
grep -Fx '### 公司项目离线恢复' docs/mac-migration/MAC_MIGRATION_TARGET.md
shasum -a 256 scripts/migration_manifest.py
```

- [ ] 在已登录的 Codex 中打开刚克隆的仓库根目录，发送[新机接手](#新机接手)中的消息，确认它能读到清单并列出下一步。

### 接收私有清单

普通 clone 只带来公共指南。先在新机仓库根目录检查 `.migration/`，不要因为没有目录就推断没有待迁移数据。**本批仅允许两份 Markdown**，项目文件到第 9 节再处理。

1. **先查现有文件。** 确认本地目录和文件不是软链接。两份文件齐全且已交接时直接续用，新机进度可以比旧机更新。若只缺一份，仅补缺项。遇到同名文件来源不明、版本冲突或仅部分传输时，保留各自副本，逐项核对，不整目录覆盖。
2. **确认来源。** 从[旧机定位卡](MAC_MIGRATION_SOURCE.md#旧机定位卡)取得旧机仓库路径和工具摘要。按[连接说明](#从旧机按需取文件)核验主机。不要猜测路径或扫描主目录。没有 SSH 时可单独隔空投送缺失的文件，再执行第 4 步。
3. **分开接收。** 按[分批拉取流程](#按批拉取和校验)的首次交接示例操作。只请求 `inventory.md` 和 `progress.md`，仅缺一份时从 `--only` 后去掉已有文件的名称。即使临时目录里出现其他文件也不要导入。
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

两台 Mac 连接同一个可信 Wi-Fi。新机终端中，将 `migrate@old-mac.local` 换成旧机显示的登录目标，或使用旧机授权账户名和当前局域网 IP。首次连接对照两机显示的同一算法主机指纹，匹配才接受。若需要交互式登录，由本人在新机终端执行 Codex 准备的命令，密码只在终端提示中输入。

```zsh
old_mac='migrate@old-mac.local'
hostname
pwd
/usr/bin/rsync --version
ssh "$old_mac" 'hostname && whoami && /usr/bin/rsync --version'
```

- [ ] 确认返回旧机主机名、指定账户和 rsync 版本，再试读获准路径。同一 Wi-Fi 不保证设备互通，能访问互联网也不能证明已连上公司内网。
- [ ] 若 `.local` 名称无法解析，先核对旧机当前局域网 IP。连接超时时检查旧机唤醒、远程登录范围、访客网络隔离及代理的局域网路由。指纹异常或主机不符立即停止，不关闭校验或向公网开放端口。仍不通时仅使用获准的备用渠道。

### 按批拉取和校验

在**新机本地仓库根目录的同一个 Zsh 终端**分段执行。两机都要有 Python 3.9+，只用标准库。用独立的非云盘目录接收，确认父目录符合数据存储要求。每批先确定允许读取的旧机范围，执行下方预览后再批准复制。所有命令均须成功，任一步失败就停下，不沿用此前的变量、文件或批准结果。

**第一步，确定批次。** 将 `old_kit` 改成定位卡上的真实绝对路径。以下是首次交接。后续迁移普通资料或源码包时，将 `source_dir` 改为旧机独立批次目录的绝对路径，并改为 `selection=''`，包含其中所有普通文件。不要对整个仓库或主目录使用空筛选。远程目录参数限英文字母、数字、点、斜杠、连字符与下划线，内部文件可以有中文、空格或以点开头。

```zsh
unset migration_dest
old_kit='/absolute/path/to/local-dev-kit'
source_dir="$old_kit/.migration"
selection='--only inventory.md progress.md'
scan_source() {
  [[ "$old_kit" == /* && "$source_dir" == /* && "$source_dir" != / ]] || return 1
  [[ "$old_kit$source_dir" != *[^a-zA-Z0-9_./-]* ]] || return 1
  case "$selection" in
    ''|'--only inventory.md progress.md'|'--only inventory.md'|'--only progress.md') ;;
    *) return 1 ;;
  esac
  [[ "$source_dir" != "$old_kit/.migration" || -n "$selection" ]] || return 1
  ssh "${old_mac:?请先核验旧机}" "python3 -IB '$old_kit/scripts/migration_manifest.py' '$source_dir' $selection"
}
```

**第二步，固定预览。** 获准后创建私有接收目录。清单每行包括 SHA-256、字节数及相对路径。在本机查看清单和预览，确认路径范围、条数、空间和跳过项，首批尤其要核对文件名及旧机给出的摘要。目录内不应有链接、特殊文件或文件名控制字符，空目录不迁移。顶层名称以 `#` 或 `;` 开头时，工具会停止，改用单独传输并独立校验。

```zsh
umask 077
unset migration_dest
batch=$(mktemp -d "$HOME/Mac-Import.XXXXXX") &&
  mkdir "$batch/files" &&
  scan_source > "$batch/approved.tsv" &&
  test -s "$batch/approved.tsv" &&
  batch_hash=$(shasum -a 256 "$batch/approved.tsv") &&
  batch_source="$old_mac:$source_dir/" &&
  cut -f3 "$batch/approved.tsv" > "$batch/paths" &&
  /usr/bin/rsync -tni --ignore-existing --files-from="$batch/paths" -e ssh "$batch_source" "$batch/files/" &&
  echo "$batch_hash" &&
  migration_dest="$batch/files"
```

**第三步，复核后复制。** 确认本批预览及清单摘要后执行。复扫结果须与批准时逐字节相同。只传清单中的路径，不递归扩大范围，不覆盖目标文件。不要加 `--delete` 或 `--remove-source-files`。

```zsh
test "${migration_dest:?请先预览}" = "$batch/files" &&
  test "$batch_source" = "$old_mac:$source_dir/" &&
  test "$batch_hash" = "$(shasum -a 256 "$batch/approved.tsv")" &&
  scan_source > "$batch/before.tsv" &&
  cmp "$batch/approved.tsv" "$batch/before.tsv" &&
  cut -f3 "$batch/approved.tsv" > "$batch/paths" &&
  /usr/bin/rsync -ti --ignore-existing --files-from="$batch/paths" -e ssh "$batch_source" "$migration_dest/"
```

**第四步，分别校验源和目标。** 在导入任何文件前，重新扫描旧机来源和新机整个接收子目录。两者都要与原清单相同，不能只比两端的最新状态。

```zsh
test "${migration_dest:?请先预览}" = "$batch/files" &&
  test "$batch_source" = "$old_mac:$source_dir/" &&
  test "$batch_hash" = "$(shasum -a 256 "$batch/approved.tsv")" &&
  scan_source > "$batch/after.tsv" &&
  cmp "$batch/approved.tsv" "$batch/after.tsv" &&
  python3 -IB scripts/migration_manifest.py "$migration_dest" > "$batch/received.tsv" &&
  cmp "$batch/approved.tsv" "$batch/received.tsv" &&
  echo "本批普通文件校验通过"
```

- [ ] 看见通过提示后，抽样打开关键文件。校验失败、来源变更或传输中断时保留原件，查清后重新预览新批次。清单核对不能阻止正在发生的写入，关联数据须先按[旧机冻结步骤](MAC_MIGRATION_SOURCE.md#关联数据使用同一冻结点)停写。
- [ ] 文件验证通过后再按用途导入。目标已有同名资料时先对比，覆盖前单独确认。记录本批结果并结束闲置连接。

清单和接收副本包含私有路径，核验后按本人确认的保留范围处理。文件内容检查不涵盖权限、访问控制列表或扩展属性，依赖这些信息的资料应使用应用支持的迁移或备份方式。两机选项不兼容时停止，查阅各自的 `man rsync` 或采用备用方式。[rsync 选项参考](https://download.samba.org/pub/rsync/rsync.1)

### 备用传输方式

少量文件可隔空投送。若选择[旧机只读 SMB 共享](MAC_MIGRATION_SOURCE.md#备用传输方式)，在新机访达按 `⌘K`，输入旧机显示的 `smb://` 地址，先试读一个普通文件。分批复制到独立目录并核对，完成后推出共享卷，通知旧机关闭本次共享。[连接共享电脑](https://support.apple.com/zh-cn/guide/mac-help/mchlp1140/27/mac/27)

### 应用与数据验收

**在旧机仍能正常访问时决定保留范围。** 每类在私有进度中记录「新机已验证」「仅保留可读导出」「本人确认放弃」或「待处理」。仅有安装成功、登录成功或新消息到达，不能证明历史资料已经恢复。

| 资料 | 旧机准备 | 新机验收 |
| --- | --- | --- |
| 微信和工作沟通 | 登录新机前先确认应用支持的备份或迁移方式，选好早期会话、工作群文件和本地独有附件 | 打开对应旧消息、图片和附件，检查独立保存的文件。无法恢复时保留旧机 |
| 照片与云盘 | 核对同步完成状态，确认未上传的原片、视频和仅本地文件已有独立备份 | 下载并打开早期原图和近期视频，核对本机独有文件，不以缩略图代替验证 |
| Codex 和 OpenCode | 分别标出必须继续的项目会话、记忆和自动化。先核实客户端实际支持的转移或导出范围，不整目录搬运凭证和活动数据库 | 断开旧机后复查旧会话是否能续聊、指定记忆是否可用。仅有摘要时标为可读交接；核对自动化只在一端运行 |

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

- [ ] 在已能使用 ChatGPT 和 Codex 的基础上，按需安装 OpenCode、Antigravity、Claude、Gemini、WorkBuddy。逐个检查账号、模型访问和需要的权限。
- [ ] 核对需要保留的本地会话、记忆和自动化。检查 `~/.codex/`、`~/.config/opencode/` 和 `~/.local/share/opencode/` 的恢复需求。优先使用客户端支持的同步或导出，避免整目录覆盖新机登录状态。
- [ ] 单独核对 MCP 配置、浏览器集成和可执行文件路径。规则与技能等对应仓库就绪后再同步，保留本机专属设置。每条自动化只在一台机器启用。

## 8. Docker 与本地基础设施

- [ ] 按需安装 Docker Desktop、Navicat Premium Lite、Attu、Apifox、阿里云客户端。先检查应用能打开和 `docker compose version` 能返回版本，服务数据与连接配置留到最后。
- [ ] 先确定哪些服务需要恢复旧数据、哪些可重新初始化。按[仓库说明](../../README.md)核对配置，等第 9 节确认恢复目标后再启动相关服务。

## 9. 恢复项目与数据

先重启新机，确认不依赖旧机也能登录、联网、办公、打开终端和访问 GitHub。个人项目按远端恢复。公司项目先验收旧机已有版本，再单独验收 GitLab 和内部服务。公司代码、归档、配置和数据均不放入个人仓库或个人云盘。

| 恢复对象 | 处理方式 | 验收依据 |
| --- | --- | --- |
| 当前可访问的远端源码 | 重新 clone，确认目标分支，按项目锁文件安装依赖 | 目标提交可达，项目能启动或通过最小测试 |
| 只有旧机保留的工作 | 按[旧机盘点结果](MAC_MIGRATION_SOURCE.md#3-核对代码和本地历史)确认保留方式，[分批拉取](#按批拉取和校验)确认过的文件或归档 | 关键文件和历史可读，未处理项有记录 |
| 本机配置 | 优先使用仓库模板，私有设置单独恢复，按新机修正路径 | 所需服务可连接，私有文件未进入版本控制 |
| 数据库和项目资料 | 使用各自支持的备份与恢复方式，单独核对被 Git 忽略的数据和外部存储 | 新机可读取有代表性的旧记录和附件 |

- [ ] 对照 `.migration/inventory.md` 和旧机的增量说明逐项核对。已明确放弃的旧版本不再导入，未确认的内容保留原副本。
- [ ] 按项目恢复数据库与 Docker 存储，验证关键记录和附件可读后再接入应用。若新建的空数据目录里没有预期记录，先核对挂载路径和备份，不要覆盖旧数据。
- [ ] 核对 `local-dev-kit` 的最终存放位置，避免两份副本混用。按新机路径重建私有配置，例如 `scripts/.workspace-root`。
- [ ] 用真实工作流程验收各项目，核对切换期间旧机新增或修改的文件。

### 公司项目离线恢复

只处理公司允许迁往新机的项目。按[旧机离线迁出步骤](MAC_MIGRATION_SOURCE.md#公司仓库离线迁出)取得每个项目的分支和提交清单。下文命令均在新机本地终端执行，`branch` 为原工作分支，`target` 为新机上尚不存在的项目绝对路径。先核对变量和父目录，不覆盖已有仓库。每个项目重新设置变量。

**完整仓库**按[分批拉取和校验](#按批拉取和校验)接收同一项目的 bundle 与同名 `.refs` 清单。将 `bundle` 设为新机收到的归档绝对路径，执行第一段，核对两份 SHA-256、目标分支和提交号后再执行第二段。

```zsh
set -o pipefail
shasum -a 256 "${bundle:?请指定收到的归档}" "$bundle.refs" &&
  git bundle list-heads "$bundle" | awk '$2 != "HEAD"' | LC_ALL=C sort | cmp "$bundle.refs" -
```

```zsh
test ! -e "${target:?请指定新项目路径}" && test ! -L "$target" &&
  git clone --origin offline --branch "${branch:?请核对旧机分支}" "${bundle:?请核对归档}" "$target" &&
  git -C "$target" branch --unset-upstream
```

**恢复旧机远端跟踪引用。** 普通克隆只把旧机本地分支映射为 `offline/<分支>`。即使对象检查成功，旧远端跟踪记录仍可能缺失。以下操作仅适用于刚从已核实的本地 bundle 新建的仓库。先确认 `offline` 指向该文件，且 `old-origin` 名称和引用空间均未使用。命令只读本地归档，写入新仓库的独立命名空间，保留旧记录，不代表 GitLab 最新状态。

```zsh
restore_cached_refs() {
  local repo="${target:?请确认新仓库}" archive="${bundle:?请确认归档}"
  test "$(git -C "$repo" remote get-url offline)" = "$archive" || return 1
  test -s "$archive.refs" || return 1
  if grep -q ' refs/remotes/origin/' "$archive.refs"; then
    test -z "$(git -C "$repo" for-each-ref refs/remotes/old-origin)" || return 1
    git -C "$repo" fetch --no-tags --no-recurse-submodules offline \
      'refs/remotes/origin/*:refs/remotes/old-origin/*' || return 1
  fi
}
restore_cached_refs
```

**逐条验收。** 独立运行下面的只读检查。用旧机完整对象号逐个核对本地分支、标签和旧远端引用。曾中断或重复执行时先核对现状，不强制改写引用。任一缺失或不符，保留旧机和两份归档文件，暂停该仓库的交付。

```zsh
verify_migrated_refs() {
  local oid ref mapped actual
  test -s "${bundle:?请确认归档}.refs" || return 1
  while read -r oid ref; do
    case "$ref" in
      refs/heads/*) mapped="refs/remotes/offline/${ref#refs/heads/}" ;;
      refs/tags/*) mapped="$ref" ;;
      refs/remotes/origin/*) mapped="refs/remotes/old-origin/${ref#refs/remotes/origin/}" ;;
      *) return 1 ;;
    esac
    actual=$(git -C "${target:?请确认新仓库}" show-ref --hash --verify "$mapped") || return 1
    test "$actual" = "$oid" || { echo "引用不一致 $ref"; return 1; }
  done < "$bundle.refs"
  echo "归档引用逐项核对通过"
}
verify_migrated_refs
```

### 恢复浅克隆

对仅需当前分支的浅仓库，经确认后直接通过 SSH 从旧机克隆。将 `old_repo` 设为旧机登录账户可访问的实际仓库绝对路径。保留已有历史边界，不在断网时请求补全历史。若 SSH 访问仅限导出目录，先延后此项目，不为克隆扩大权限。

```zsh
test ! -e "${target:?请指定新项目路径}" && test ! -L "$target" &&
  git clone --origin offline --single-branch --branch "${branch:?请核对旧机分支}" \
    "${old_mac:?请先核验旧机}:${old_repo:?请指定旧机仓库路径}" "$target" &&
  git -C "$target" branch --unset-upstream
```

### 离线验收

每个仓库都要与旧机记录逐项比对。若克隆中断、提交不符或检查报错，保留两端现状，先核对失败步骤，不在已有目录重复克隆。

```zsh
git -C "${target:?请核对新项目路径}" status --short --branch
git -C "$target" rev-parse HEAD --is-shallow-repository
git -C "$target" rev-list --count HEAD
git -C "$target" branch -a
git -C "$target" tag --list
GIT_NO_LAZY_FETCH=1 git -C "$target" fsck --full --no-dangling
```

核对选定分支的完整 HEAD、所需分支、标签、浅历史边界和工作区状态后，仅标记「源码已离线恢复」。`offline` 指向归档或旧机，不向它推送。未提交内容、私有配置、DVC 数据与需要内网的依赖分别处理。

### 回到公司内网后

- [ ] 先核实新机独立密钥、GitLab 身份和项目权限。逐库核对原仓库地址和推送地址，不使用包含令牌的 URL。确认目标及配置变更后再添加公司 `origin`。已经存在时先比对，不覆盖。
- [ ] 经确认抓取公司远端，比较本地与真实远端分支，确认对应关系后再设置 upstream。分支已删除或历史分叉时保留本地提交，另行处理。需要完整历史时再对浅仓库补全。不得用旧机记录直接覆盖公司分支。
- [ ] 按项目锁文件恢复内部依赖，按对应提交的 DVC 指针拉取并校验数据，完成最小启动或业务验证。记录离线期间新增改动的处理结果。
- [ ] 确认脱离旧机仍能访问所需历史。处置 `offline`、`old-origin` 或归档前，分别确认仅由它们保留的提交有其他可恢复副本或明确放弃。不要把旧缓存推到公司。仍有缺件时通知旧机暂缓退役。

## 10. 完成迁入

### 独立运行验收

- [ ] 退出旧机 SSH 和 Codex 远程会话，推出共享卷。仅用新机独立完成一次日常办公和开发流程，确认常用资料在本机可用。
- [ ] 不借助旧机完成账号登录、双重认证和所需的代码仓库访问。
- [ ] 完成新机第一份备份，并实际恢复一个样本文件。
- [ ] 核对 `.migration/progress.md` 的未完成项，将验收结论转给[旧机验收步骤](MAC_MIGRATION_SOURCE.md#7-等待新机验收)。只要还有需要旧机补取的资料，就明确注明暂缓退役。
