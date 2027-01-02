# 安全策略

## 支持的版本

我们仅对最新发布版本（及上一个版本）提供安全支持，请尽量保持更新。

| 版本 | 支持情况 |
|------|----------|
| v7.x.x | ✅ |
| < v7.0 | ❌ |

> 注：请确保上表中的版本号与仓库最新 Releases 保持一致。

## 数据安全与隐私

PickOS **完全离线运行**，所有数据（名单、成绩、积分）均存储于本地 `user/` 目录，不会上传至任何第三方服务器。因此，请妥善保管你的本地电脑环境及 `user` 文件夹。

## 报告漏洞

如果你发现了与在线更新机制、U 盘解锁逻辑或潜在的恶意代码执行相关的安全漏洞，**请勿直接公开提交 Issue**。

优先通过 GitHub 仓库的 **Security → Report a vulnerability** 私下提交，仅仓库维护者可见；如果不方便使用 GitHub，也可发送邮件至 [2892065430@qq.com](mailto:2892065430@qq.com)，并在邮件标题中标注 `[SECURITY]`。作者会在确认后尽快修复，并在致谢中提及你的贡献。

---

## Security Policy (English Summary)

### Supported Versions

Security support is provided for the latest release and the previous major/minor release. Please keep PickOS updated.

| Version | Supported |
|---------|-----------|
| v7.x.x  | ✅        |
| < v7.0  | ❌        |

### Data & Privacy

PickOS runs fully offline. All data (rosters, grades, points) is stored locally in the `user/` directory and is never uploaded to any third-party server. Please keep your local machine and `user` folder secure.

### Reporting a Vulnerability

Please do **not** open a public issue for security-sensitive reports.

Report vulnerabilities privately via **Security → Report a vulnerability** on GitHub. If GitHub's private reporting is unavailable, email [2892065430@qq.com](mailto:2892065430@qq.com) with `[SECURITY]` in the subject line. We will review and respond as soon as possible, and credit your contribution after the issue is resolved.
