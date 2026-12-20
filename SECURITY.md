# Security Policy / 安全策略

## 安装脚本会做什么

- `install.sh` 与 `install.ps1` **仅写入**用户目录中的插件文件夹：
  - macOS / Linux：`~/.gemini/config/plugins/antigravity-gemini-chan-universe`
  - Windows：`%USERPROFILE%\.gemini\config\plugins\antigravity-gemini-chan-universe`
- 不会修改系统环境变量、Shell 配置文件、注册表或其他插件。
- 不会收集、上报任何遥测或用户信息。
- 远程模式仅从 `https://github.com/thorzhu/antigravity-gemini-chan-universe/archive/<ref>.tar.gz`（或 `.zip`）下载压缩包，并在覆盖现有安装前校验 `plugin.json`、`assets/`、`themes/` 是否完整。

## 主题运行时安全边界

- Antigravity 将主题壁纸渲染在被动 `<img>` 元素中，**壁纸内不会执行任何 JavaScript**。
- 本插件不包含 MCP server、hooks、rules 或后台常驻进程。

## 如何报告安全问题

如果你发现安装脚本、构建脚本或发布包中的安全问题，请**不要**公开在 Issue 中贴出利用细节。请使用 GitHub 的 **Private Vulnerability Reporting**（仓库页面 **Security → Report a vulnerability**）私下提交。

如果该入口尚未启用，请先开一个不含敏感细节的普通 Issue 请求维护者开启私密报告通道。

---

## English summary

- `install.sh` and `install.ps1` only write to `~/.gemini/config/plugins/antigravity-gemini-chan-universe` (Windows: `%USERPROFILE%\.gemini\config\plugins\antigravity-gemini-chan-universe`), collect no telemetry, and validate archive structure before overwriting.
- Wallpapers are rendered as passive `<img>` elements with no JavaScript execution. This plugin bundles no MCP servers, hooks, or rules.
- Report vulnerabilities privately via GitHub **Security → Report a vulnerability** (Private Vulnerability Reporting). Do not post exploit details in public Issues.
