# SSH 密钥复制工具

本目录的脚本可按需将本机 `~/.ssh` 下的默认 RSA 和 ED25519 密钥、`config`、`known_hosts` 和 `known_hosts.old` 复制到此目录。Docker Compose 和根目录的启动脚本均不使用这些文件。

**仅在确实需要额外副本时运行。** 确认前请检查目标目录，脚本可能覆盖同名文件。不要提交密钥或将私钥副本分享给他人。

## 手动复制

**Windows系统:**
```powershell
# 在 ssh-keys 目录下执行
.\copy-ssh-keys.ps1
```

**Linux/Mac系统:**
```bash
# 在 ssh-keys 目录下执行
bash copy-ssh-keys.sh
```

脚本会显示源目录中的文件列表，确认后只复制上述名称的文件。
