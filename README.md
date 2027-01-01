<a id="top"></a>

<div align="center">
  <img src="assets/logo.png" width="140" alt="PickOS Logo" style="border-radius: 24px;" />
  <h1>PickOS 班级管理系统</h1>
</div>

<p align="center">
  <b>简体中文</b> | <a href="#english">English</a>
</p>

<!-- 第一层：核心 CTA -->
<p align="center">
  <a href="https://github.com/wuweijia-star/PickOS/releases/latest">
    <img src="https://img.shields.io/github/v/release/wuweijia-star/PickOS?label=%E4%B8%8B%E8%BD%BD%E6%9C%80%E6%96%B0%E7%89%88&style=for-the-badge&color=2ea44f&logo=windows&logoColor=white" alt="下载最新版" />
  </a>
  &nbsp;
  <a href="https://wuweijia-star.github.io/PickOS/">
    <img src="https://img.shields.io/badge/%E5%9C%A8%E7%BA%BF%E4%BD%93%E9%AA%8C-GitHub%20Pages-0066ff?style=for-the-badge&logo=githubpages&logoColor=white" alt="在线体验" />
  </a>
</p>

<!-- 第二层：项目元数据 -->
<p align="center">
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-6b7280?style=flat-square" alt="Platform" />
  <img src="https://img.shields.io/badge/License-GPLv3-6b7280?style=flat-square&logo=gnu&logoColor=white" alt="License" />
  <img src="https://img.shields.io/badge/%E7%A6%BB%E7%BA%BF%E8%BF%90%E8%A1%8C-%E6%95%B0%E6%8D%AE%E4%BF%9D%E5%AD%98%E5%9C%A8%E6%9C%AC%E6%9C%BA-0f766e?style=flat-square&logo=shield&logoColor=white" alt="Offline" />
</p>

<!-- SVG 横幅 -->
<p align="center">
  <img src="assets/readme-header.svg" width="100%" alt="PickOS Header" />
</p>

<div align="center">
  <img src="assets/demo.gif" width="86%" alt="PickOS 演示动图" />
</div>

> **PickOS 完全离线运行**，所有数据均保存在本机 `user/` 目录中，不上传任何服务器。

---

## ✨ 功能简介

- 📝 **积分录入**：支持单条 / 连续批量录入，提供事由管理、折扣与赋分
- 📊 **排行榜**：实时排名、搜索高亮、单科王
- 🎯 **成绩总览**：本次与上次成绩对比、进步 / 退步榜、考试加分规则
- 📅 **首页看板**：便签、日历、倒计时、设备监控、签到
- 🏆 **等级与成就**：20 级经验体系 + 40+ 成就系统
- 🔐 **密码保护 / 智能解锁**：支持 U 盘 / 设备自动解锁
- 🧭 **首次启动引导**：Hello 动画、用户协议 / 隐私政策确认、快捷方式 / 名单 / 科目 / 密码一键配置
- 🎨 **主题切换**：深色 / 浅色 / 自定义
- 💾 **数据管理**：导出 Excel、自动备份、存储空间分析
- 🔄 **在线更新**：内置一键检查更新，支持多镜像加速下载
- 🧩 **多模块源码结构**：已从单文件拆分为 `app / core / ui / system`，便于维护

### 🖥️ 界面展示

<div align="center">
  <img src="assets/dashboard-light.png" width="49%" alt="首页看板 - 浅色模式" />
  <img src="assets/dashboard-dark.png" width="49%" alt="首页看板 - 深色模式" />
</div>
<div align="center">
  <sub>沉浸式首页看板：集成便签、高考倒计时、硬件监控与积分统计（支持浅色 / 深色无缝切换）</sub>
</div>
<br/>

<div align="center">
  <img src="assets/about-light.png" width="49%" alt="系统信息 - 浅色模式" />
  <img src="assets/about-dark.png" width="49%" alt="系统信息 - 深色模式" />
</div>
<div align="center">
  <sub>完善的版本信息、设备运行时间监控与开源许可展示</sub>
</div>
<br/>

<div align="center">
  <img src="assets/password-lock.gif" width="96%" alt="密码保护 - 安全验证" />
</div>
<div align="center">
  <sub>隐私安全防护：支持密码验证，结合智能解锁，全方位保护学生数据</sub>
</div>

---

## 🖥️ 运行环境

- **Python 3.12+**（源码运行）
- **操作系统**：Windows 10 / 11（主要支持）/ macOS / Linux
- **打包工具**：PyInstaller（`build.bat` 使用 `--onedir` 生成免安装文件夹版）

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/PyQt6-6.5+-41CD52?style=flat-square&logo=qt&logoColor=black" alt="PyQt6" />
  <img src="https://img.shields.io/badge/UI-PyQt--Fluent--Widgets-0066ff?style=flat-square" alt="Fluent Widgets" />
  <img src="https://img.shields.io/badge/Data-pandas%20%2F%20openpyxl-150458?style=flat-square&logo=pandas&logoColor=white" alt="Data" />
</p>

---

## 🚀 快速开始

### 方式一：下载发布包（推荐普通用户）

前往 [Releases](https://github.com/wuweijia-star/PickOS/releases) 页面，下载最新发布压缩包：

```text
PickOS_win64.zip
```

> 实际文件名以 Releases 页面显示为准。解压后双击 `PickOS.exe` 即可运行。

使用说明：

1. 将发布压缩包完整解压到一个**可写目录**（不要放在 `C:\Program Files` 等只读目录）。
2. 双击 `PickOS.exe` 启动，首次运行会在程序目录自动创建 `user/` 数据目录。
3. 升级时用新版本文件夹覆盖旧程序即可，**不要删除 `user/` 数据文件夹**。
4. 新版本发布后，可在软件内点击「关于 / 设置 → 检查更新」下载更新。
5. 程序会自动保留 `user/data`、`user/exports`、`user/backups` 等用户数据。

### 方式二：直接运行源码（推荐开发者）

```bash
git clone https://github.com/wuweijia-star/PickOS.git
cd PickOS
pip install -r requirements.txt
python PickOS.py
```

> 也可以直接双击 `build.bat`，使用 PyInstaller `onedir` 模式打包，输出到 `dist\PickOS\`。

---

## 📁 项目结构

```text
PickOS/
├── PickOS.py                 # 程序入口
├── build.bat                 # Windows 本地打包脚本（PyInstaller onedir）
├── requirements.txt          # 依赖清单
├── README.md
├── README_拆分说明.md        # 源码拆分说明
├── LICENSE                   # GPLv3 协议
├── EULA.md                   # 用户协议（仓库展示用，运行时读取 system/）
├── PRIVACY.md                # 隐私政策（仓库展示用，运行时读取 system/）
├── CONTRIBUTING.md           # 贡献指南
├── SECURITY.md               # 安全策略
├── assets/                   # README 演示图片 / 动图等资源
├── docs/                     # GitHub Pages 落地页
├── system/                   # 外部系统资源：协议、使用说明、图标等（随程序分发）
├── app/                      # 基础设施层（不含业务）
│   ├── __init__.py
│   ├── config.py             # 配置读写
│   ├── constants.py          # 全局常量、路径、系统元信息、可选依赖探测
│   ├── docs.py               # system 文档 / 图标读取与占位符渲染
│   ├── main.py               # 程序启动主体
│   ├── paths.py              # 程序根目录与 system 资源目录定位
│   ├── single_instance.py    # 单实例运行管理
│   ├── theme.py              # 主题色与 QSS 换色
│   └── updater.py            # 自动更新：查询、下载、校验、回滚
├── core/                     # 纯业务逻辑层（不依赖界面）
│   ├── __init__.py
│   ├── achievements.py       # 成就系统
│   ├── backup.py             # 数据备份管理
│   ├── custom_lists.py       # 自定义名单读写
│   ├── experience.py         # 经验、签到、每日上限
│   ├── export.py             # 模板导出 / 兜底导出 / 成绩总览导出
│   ├── import_assign.py      # 成绩批量导入与赋分
│   ├── level.py              # 等级称号与经验表
│   ├── scores.py             # 积分记录与总分计算
│   ├── security.py           # 密码哈希、智能解锁设备识别
│   ├── storage.py            # 存储分析规则
│   └── students.py           # 学生名单读取
├── ui/                       # 界面层
│   ├── __init__.py
│   ├── animation.py          # 动画工具
│   ├── boot_splash.py        # 开机动画
│   ├── main_window.py        # 主窗口装配、导航、托盘、快捷键
│   ├── notifications.py      # Toast、升级弹窗、成就弹窗
│   ├── onboarding.py         # 首次启动引导
│   ├── styles.py             # 全局 QSS 样式
│   ├── pages/                # 各功能页面（首页、录入、排行、成绩、名单、导出、设置、关于）
│   ├── dialogs/              # 各对话框
│   └── widgets/              # 自定义控件与特效
└── user/                     # 首次启动后自动生成（已加入 .gitignore）
    ├── data/                 # 名单、积分、配置、成绩
    ├── exports/              # 导出的 Excel 表格
    └── backups/              # 自动备份的数据
```

> 打包后还会在程序目录生成 `dist\PickOS\` 与更新回滚用的 `PickOS_Backup\`，均已加入 `.gitignore`。

---

## 📄 数据存储

所有数据均存储在**程序所在目录**的 `user/` 文件夹内，不上传任何服务器，**完全离线**。

| 文件 | 说明 |
|------|------|
| `user/data/config.json` | 系统配置、等级经验、主题设置 |
| `user/data/班级名单.xlsx` | 学生名单 |
| `user/data/班级积分记录.csv` | 积分原始记录 |
| `user/data/custom_lists.json` | 自定义名单数据 |
| `user/data/current_scores.csv` | 本次考试成绩 |
| `user/data/previous_scores.csv` | 上次考试成绩 |
| `user/data/notes.json` | 首页便签（如启用） |

`system/` 目录用于存放程序运行所需的用户协议、隐私政策、使用说明与图标等外部资源，修改文案或更换图标无需重新打包。

---

## ❓ 常见问题 (FAQ)

**1. 换电脑了，怎么把数据迁移过去？**  
直接把你旧电脑上整个 `user` 文件夹（包含所有名单、成绩、积分与配置）复制到新电脑的 PickOS 目录下即可。

**2. 为什么 Windows 会弹出“已保护你的电脑”拦截提示？**  
由于本软件由个人开源开发，尚未购买商业数字签名证书，Windows Defender SmartScreen 可能会将新发布的文件识别为“未知发布者”。

**解决办法**：在弹窗中点击 **“更多信息”**，然后点击 **“仍要运行”** 即可。未来版本正在尝试接入开源签名，感谢理解。

**3. 为什么杀毒软件（如 360、火绒）会误报？**  
本软件通过开源代码和 PyQt6 + PyInstaller 打包，无任何恶意行为。由于打包工具和缺乏商业签名的特性，部分严格的杀毒软件可能会误报。如遇此情况，请在杀毒软件中将本软件添加为信任。

<div align="center">
  <img src="assets/smartscreen-1.png" width="48%" alt="第一步：点击更多信息" />
  <img src="assets/smartscreen-2.png" width="48%" alt="第二步：点击仍要运行" />
</div>

**4. 软件需要联网吗？会泄露学生隐私吗？**  
完全离线运行。除了你主动点击“检查更新”时会访问 GitHub 接口外，软件没有任何网络请求，所有数据仅保存在本地电脑中。

**5. 发现安全漏洞怎么办？**  
请勿直接公开提交 Issue，优先通过仓库 **Security → Report a vulnerability** 私下报告，或参考 [SECURITY.md](SECURITY.md) 中的联系方式。

---

## ⚖️ 开源协议

本项目采用 **GNU General Public License v3.0** 开源。

### 声明

- 作者以**个人学习与自用**为目的开发和维护本项目，**不进行任何商业活动**。
- 依据 GPLv3，**任何第三方均可在遵守协议的前提下自由使用本项目，包括商业用途**，但修改后的代码必须以 GPLv3 开源。
- 本项目依赖 [PyQt6](https://pypi.org/project/PyQt6/)（GPLv3）与 [PyQt-Fluent-Widgets](https://github.com/zhiyiYo/PyQt-Fluent-Widgets)（GPLv3），因此必须遵循 GPLv3 分发。

完整协议见 [LICENSE](LICENSE)。

---

## 📜 用户协议与隐私政策

- 用户协议：[查看 EULA.md](https://github.com/wuweijia-star/PickOS/blob/main/EULA.md)
- 隐私政策：[查看 PRIVACY.md](https://github.com/wuweijia-star/PickOS/blob/main/PRIVACY.md)
- 贡献指南：[查看 CONTRIBUTING.md](CONTRIBUTING.md)
- 安全策略：[查看 SECURITY.md](SECURITY.md)

> 程序运行时实际读取的是 `system/` 目录下的对应文档（`EULA.md` / `PRIVACY.md` / `USER_GUIDE.md` 等）。

---

## 🙏 致谢

- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) —— Qt for Python
- [PyQt-Fluent-Widgets](https://github.com/zhiyiYo/PyQt-Fluent-Widgets) —— Windows 11 风格组件库
- [pandas](https://pandas.pydata.org/) / [openpyxl](https://openpyxl.readthedocs.io/) —— 数据处理
- [PyInstaller](https://pyinstaller.org/) —— Python 应用打包工具
- [SignPath Foundation](https://signpath.org/) —— 免费提供 Windows 应用数字签名（计划中）

---

## 🐛 反馈与贡献

- 提交 Issue：[GitHub Issues](https://github.com/wuweijia-star/PickOS/issues)
- 贡献指南：[CONTRIBUTING.md](CONTRIBUTING.md)
- 安全策略：[SECURITY.md](SECURITY.md)
- 提交 PR：欢迎，但请遵循 GPLv3
- 提交前建议先搜索是否已有相似 Issue

---

## 📮 联系方式

- 作者：wuweijia-star
- 邮箱：2892065430@qq.com
- 版权：Copyright © 2026 wuweijia-star · GPLv3
- 仓库：[https://github.com/wuweijia-star/PickOS](https://github.com/wuweijia-star/PickOS)
- 落地页：[https://wuweijia-star.github.io/PickOS/](https://wuweijia-star.github.io/PickOS/)

---

<a id="english"></a>

<div align="center">
  <img src="assets/logo.png" width="140" alt="PickOS Logo" style="border-radius: 24px;" />
  <h1>PickOS Class Management System</h1>
</div>

<p align="center">
  <a href="#top">简体中文</a> | <b>English</b>
</p>

<!-- Tier 1: Primary CTAs -->
<p align="center">
  <a href="https://github.com/wuweijia-star/PickOS/releases/latest">
    <img src="https://img.shields.io/github/v/release/wuweijia-star/PickOS?label=Download%20Latest&style=for-the-badge&color=2ea44f&logo=windows&logoColor=white" alt="Download Latest" />
  </a>
  &nbsp;
  <a href="https://wuweijia-star.github.io/PickOS/">
    <img src="https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-0066ff?style=for-the-badge&logo=githubpages&logoColor=white" alt="Live Demo" />
  </a>
</p>

<!-- Tier 2: Project metadata -->
<p align="center">
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-6b7280?style=flat-square" alt="Platform" />
  <img src="https://img.shields.io/badge/License-GPLv3-6b7280?style=flat-square&logo=gnu&logoColor=white" alt="License" />
  <img src="https://img.shields.io/badge/Offline-100%25%20Local-0f766e?style=flat-square&logo=shield&logoColor=white" alt="Offline" />
</p>

<!-- SVG 横幅 -->
<p align="center">
  <img src="assets/readme-header-en.svg" width="100%" alt="PickOS Header" />
</p>

<div align="center">
  <img src="assets/demo.gif" width="86%" alt="PickOS Demo GIF" />
</div>

> **PickOS runs fully offline.** All data is stored in the local `user/` directory and is never uploaded to any server.

---

## ✨ Features

- 📝 **Points Entry**: Single / continuous batch entry with reason management, discounts, and scoring
- 📊 **Leaderboard**: Real-time ranking, search highlighting, subject champions
- 🎯 **Grade Overview**: Current vs. previous comparison, progress / regression lists, exam bonus rules
- 📅 **Dashboard**: Sticky notes, calendar, countdown, device monitoring, check-in
- 🏆 **Levels & Achievements**: 20-level XP system + 40+ achievements
- 🔐 **Password Protection / Smart Unlock**: Auto-unlock with authorized USB / device
- 🧭 **First-Run Guide**: Hello animation, EULA / privacy policy confirmation, one-click setup for shortcuts / roster / subjects / password
- 🎨 **Theme Switching**: Dark / Light / Custom
- 💾 **Data Management**: Export to Excel, auto backup, storage usage analysis
- 🔄 **Online Updates**: Built-in one-click update check with multi-mirror accelerated downloads
- 🧩 **Modular Source Layout**: Split into `app / core / ui / system` for easier maintenance

### 🖥️ Screenshots

<div align="center">
  <img src="assets/dashboard-light.png" width="49%" alt="Dashboard - Light Mode" />
  <img src="assets/dashboard-dark.png" width="49%" alt="Dashboard - Dark Mode" />
</div>
<div align="center">
  <sub>Immersive Dashboard: Sticky notes, Gaokao countdown, hardware monitoring, and points statistics (Seamless light/dark theme switching)</sub>
</div>
<br/>

<div align="center">
  <img src="assets/about-light.png" width="49%" alt="About Page - Light Mode" />
  <img src="assets/about-dark.png" width="49%" alt="About Page - Dark Mode" />
</div>
<div align="center">
  <sub>Comprehensive version info, device uptime monitoring, and open-source license display</sub>
</div>
<br/>

<div align="center">
  <img src="assets/password-lock.gif" width="80%" alt="Password Protection - Security Verification" />
</div>
<div align="center">
  <sub>Privacy & Security: Supports password verification and smart unlock to fully protect student data.</sub>
</div>

---

## 🖥️ Requirements

- **Python 3.12+** (running from source)
- **OS**: Windows 10 / 11 (primary support) / macOS / Linux
- **Build Tool**: PyInstaller (`build.bat` uses `--onedir` portable folder output)

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/PyQt6-6.5+-41CD52?style=flat-square&logo=qt&logoColor=black" alt="PyQt6" />
  <img src="https://img.shields.io/badge/UI-PyQt--Fluent--Widgets-0066ff?style=flat-square" alt="Fluent Widgets" />
  <img src="https://img.shields.io/badge/Data-pandas%20%2F%20openpyxl-150458?style=flat-square&logo=pandas&logoColor=white" alt="Data" />
</p>

---

## 🚀 Getting Started

### Option 1: Download the Release Package (recommended for regular users)

Go to the [Releases](https://github.com/wuweijia-star/PickOS/releases) page and download the latest package:

```text
PickOS_win64.zip
```

> The actual filename may differ; refer to the Releases page. Extract it and double-click `PickOS.exe`.

Notes:

1. Extract the release package to a **writable directory** (do not place it under `C:\Program Files` or other read-only locations).
2. Double-click `PickOS.exe`; on first launch a `user/` data folder is created next to the program.
3. When upgrading, overwrite the old program files with the new folder, but **do not delete the `user/` data folder**.
4. When a new version is released, open the app and click "About / Settings → Check for Updates".
5. User data under `user/data`, `user/exports`, and `user/backups` is preserved.

### Option 2: Run from Source (recommended for developers)

```bash
git clone https://github.com/wuweijia-star/PickOS.git
cd PickOS
pip install -r requirements.txt
python PickOS.py
```

> You can also double-click `build.bat` to build a portable folder with PyInstaller `onedir` into `dist\PickOS\`.

---

## 📁 Project Structure

```text
PickOS/
├── PickOS.py                 # Program entry
├── build.bat                 # Windows local build script (PyInstaller onedir)
├── requirements.txt          # Dependency list
├── README.md
├── README_拆分说明.md        # Source split notes
├── LICENSE                   # GPLv3 license
├── EULA.md                   # User agreement (for repository display; runtime reads system/)
├── PRIVACY.md                # Privacy policy (for repository display; runtime reads system/)
├── CONTRIBUTING.md           # Contributing guidelines
├── SECURITY.md               # Security policy
├── assets/                   # README screenshots / GIFs
├── docs/                     # GitHub Pages landing page
├── system/                   # External system resources: agreements, guide, icons (distributed with app)
├── app/                      # Infrastructure layer
│   ├── __init__.py
│   ├── config.py             # Config read/write
│   ├── constants.py          # Global constants, paths, system metadata, optional deps
│   ├── docs.py               # system docs / icon loading and placeholder rendering
│   ├── main.py               # Application startup body
│   ├── paths.py              # Program root & system resource path resolution
│   ├── single_instance.py    # Single-instance management
│   ├── theme.py              # Theme colors & QSS replacement
│   └── updater.py            # Auto-update: check, download, verify, rollback
├── core/                     # Pure business logic layer (UI-independent)
│   ├── __init__.py
│   ├── achievements.py       # Achievements
│   ├── backup.py             # Backup manager
│   ├── custom_lists.py       # Custom list read/write
│   ├── experience.py         # XP, check-in, daily limits
│   ├── export.py             # Template / fallback / score overview export
│   ├── import_assign.py      # Batch score import & assignment
│   ├── level.py              # Level titles & XP table
│   ├── scores.py             # Score records & total calculation
│   ├── security.py           # Password hash, smart unlock devices
│   ├── storage.py            # Storage analysis rules
│   └── students.py           # Student roster loading
├── ui/                       # UI layer
│   ├── __init__.py
│   ├── animation.py          # Animation helpers
│   ├── boot_splash.py        # Boot animation
│   ├── main_window.py        # Main window, navigation, tray, shortcuts
│   ├── notifications.py      # Toast, level-up & achievement popups
│   ├── onboarding.py         # First-run guide
│   ├── styles.py             # Global QSS styles
│   ├── pages/                # Pages (home, input, ranking, scores, lists, export, settings, about)
│   ├── dialogs/              # Dialogs
│   └── widgets/              # Custom widgets & effects
└── user/                     # Auto-generated on first launch (ignored by .gitignore)
    ├── data/                 # Roster, points, config, scores
    ├── exports/              # Exported Excel files
    └── backups/              # Auto backups
```

> After packaging, `dist\PickOS\` and the update rollback folder `PickOS_Backup\` may be generated; both are in `.gitignore`.

---

## 📄 Data Storage

All data is stored in the `user/` folder inside the **program directory**, and is never uploaded to any server — **fully offline**.

| File | Description |
|------|-------------|
| `user/data/config.json` | System config, level XP, theme settings |
| `user/data/班级名单.xlsx` | Student roster |
| `user/data/班级积分记录.csv` | Raw points records |
| `user/data/custom_lists.json` | Custom lists |
| `user/data/current_scores.csv` | Current exam scores |
| `user/data/previous_scores.csv` | Previous exam scores |
| `user/data/notes.json` | Dashboard sticky notes (if enabled) |

The `system/` directory stores external resources such as the user agreement, privacy policy, user guide, and icon. You can change the text or icon without rebuilding the app.

---

## ❓ FAQ

**1. How do I migrate my data to a new computer?**  
Simply copy the entire `user` folder (containing rosters, grades, and points) from the old computer to the PickOS directory on the new computer.

**2. Why does Windows show a "Windows protected your PC" warning?**  
Because this is an open-source project, we have not purchased a commercial code-signing certificate. Windows Defender SmartScreen may flag the new executable as an "unknown publisher".

**Solution**: Click **"More info"** in the warning dialog and then click **"Run anyway"**.

**3. Why do antivirus programs (like 360, Huorong) falsely flag the software?**  
The software is packaged using open-source code, PyQt6, and PyInstaller with zero malicious behavior. Due to the packaging nature and lack of commercial signatures, strict antivirus engines may falsely flag it. Please add the software to your antivirus whitelist/trust list.

<div align="center">
  <img src="assets/smartscreen-1.png" width="48%" alt="Step 1: Click More info" />
  <img src="assets/smartscreen-2.png" width="48%" alt="Step 2: Click Run anyway" />
</div>

**4. Does the software need the internet? Will it leak student privacy?**  
It runs 100% offline. Except when you manually click "Check for Updates" (which accesses the GitHub API), there are no network requests. All data stays strictly on your local computer.

**5. How should I report a security vulnerability?**  
Please do not open a public issue. Report it privately via **Security → Report a vulnerability** on GitHub, or follow the instructions in [SECURITY.md](SECURITY.md).

---

## ⚖️ License

This project is open-sourced under the **GNU General Public License v3.0**.

### Statement

- The author develops and maintains this project for **personal learning and self-use**, and **does not engage in any commercial activity**.
- Under GPLv3, **any third party may freely use this project, including for commercial purposes**, provided they comply with the license; modified code must be open-sourced under GPLv3.
- This project depends on [PyQt6](https://pypi.org/project/PyQt6/) (GPLv3) and [PyQt-Fluent-Widgets](https://github.com/zhiyiYo/PyQt-Fluent-Widgets) (GPLv3), and therefore must be distributed under GPLv3.

See [LICENSE](LICENSE) for the full license.

---

## 📜 User Agreement & Privacy Policy

- User Agreement: [View EULA.md](https://github.com/wuweijia-star/PickOS/blob/main/EULA.md)
- Privacy Policy: [View PRIVACY.md](https://github.com/wuweijia-star/PickOS/blob/main/PRIVACY.md)
- Contributing Guidelines: [View CONTRIBUTING.md](CONTRIBUTING.md)
- Security Policy: [View SECURITY.md](SECURITY.md)

> At runtime, the app reads the corresponding documents from the `system/` directory (`EULA.md` / `PRIVACY.md` / `USER_GUIDE.md`, etc.).

---

## 🙏 Acknowledgements

- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) — Qt for Python
- [PyQt-Fluent-Widgets](https://github.com/zhiyiYo/PyQt-Fluent-Widgets) — Windows 11 style widget library
- [pandas](https://pandas.pydata.org/) / [openpyxl](https://openpyxl.readthedocs.io/) — Data processing
- [PyInstaller](https://pyinstaller.org/) — Python application packaging
- [SignPath Foundation](https://signpath.org/) — Free code signing for Windows apps (planned)

---

## 🐛 Feedback & Contributing

- Submit an Issue: [GitHub Issues](https://github.com/wuweijia-star/PickOS/issues)
- Contributing Guidelines: [CONTRIBUTING.md](CONTRIBUTING.md)
- Security Policy: [SECURITY.md](SECURITY.md)
- Submit a PR: Welcome, but please comply with GPLv3
- Please search for existing similar issues before submitting

---

## 📮 Contact

- Author: wuweijia-star
- Email: 2892065430@qq.com
- Copyright: Copyright © 2026 wuweijia-star · GPLv3
- Repository: [https://github.com/wuweijia-star/PickOS](https://github.com/wuweijia-star/PickOS)
- Landing Page: [https://wuweijia-star.github.io/PickOS/](https://wuweijia-star.github.io/PickOS/)