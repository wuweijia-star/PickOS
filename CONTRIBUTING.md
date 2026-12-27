# 贡献指南

感谢你对 PickOS 班级管理系统的关注！如果你想为这个项目做出贡献，请参考以下指南。

## 🐛 报告 Bug

- 请先在 [Issues](https://github.com/wuweijia-star/PickOS/issues) 中搜索是否已经有人提过类似问题。
- 提交 Bug 时，请使用我们提供的 Issue 表单，并尽量提供完整的复现步骤。
- ⚠️ **隐私警告**：请勿在截图中暴露真实的班级学生姓名、成绩等敏感信息，可以用“张三”、“李四”代替。

## 💻 提交代码 (Pull Request)

1. Fork 本仓库并克隆到本地。
2. 安装依赖：`pip install -r requirements.txt`。
3. 创建新的分支：`git checkout -b feature/your-feature-name`。
4. 确保你的代码符合 Python PEP8 规范，且经过本地测试。
5. 提交更改并推送到你的 Fork 仓库，然后向 `main` 分支发起 PR。
6. 请勿把 `user/` 目录、真实学生名单/成绩数据，或打包产物 `dist/`、`Output/` 提交到 PR。

## ✅ 提交前检查

- 不包含真实学生姓名、成绩、班级名单等隐私数据
- 不包含 `user/`、`dist/`、`Output/` 等本地运行或打包目录
- 已在本地运行 `python main.pyw` 验证功能正常
- UI 修改尽量与现有 Fluent Widgets 风格一致

## 🎨 代码风格

- 保持中文注释清晰，尤其是在复杂的积分和成绩计算逻辑处。
- PyQt6 的 UI 设计请尽量与现有的 Fluent Widgets 风格保持一致。

---

## Contributing (English Summary)

Thank you for your interest in PickOS! Contributions are welcome.

### Reporting Bugs

- Search existing [Issues](https://github.com/wuweijia-star/PickOS/issues) before opening a new one.
- Use the provided issue form and include clear reproduction steps.
- **Privacy warning**: do not include real student names, grades, or other sensitive information in screenshots. Use placeholder names such as "Zhang San" or "Li Si".

### Pull Requests

1. Fork this repository and clone it locally.
2. Install dependencies: `pip install -r requirements.txt`.
3. Create a feature branch: `git checkout -b feature/your-feature-name`.
4. Follow Python PEP 8 style and test your changes locally.
5. Push to your fork and open a PR against the `main` branch.
6. Do **not** commit `user/`, real student data, `dist/`, or `Output/`.

### Before Submitting

- No real student names, grades, or roster data
- No `user/`, `dist/`, or `Output/` directories
- Verified locally with `python main.pyw`
- UI changes consistent with the existing Fluent Widgets style
