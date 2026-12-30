# 参与贡献指南 (Contributing)

感谢你关注 **Gemini娘 · 全套星穹宇宙 (Gemini-Chan Universe)**！无论是修 Bug、优化对比度、提交新预设，还是基于本仓库模板制作你自己的角色主题，都欢迎参与。

*Contributions are welcome! Follow the rules and local validation commands below before opening a pull request.*

## 新增或修改主题预设

1. **通过生成脚本维护**（推荐）：编辑 `scripts/build_theme.py` 中的 `themes_spec` 与配色/SVG 生成函数，然后运行：
   ```bash
   python3 scripts/build_theme.py
   ```
   > 注：不同版本的 `cwebp` 编码器可能产生细微的 base64 字节差异；若重新运行后仅 base64 载荷变动且视觉一致，请保留原有已提交 SVG，仅提交你确实修改的文件。
2. **仅修改单个预设**：也可以直接编辑 `themes/<id>.json`。
3. **基于视频或关键帧生成动态壁纸**：使用 `scripts/video_to_webp.py` 将自定义 MP4 裁剪并转换为 `<= 4 MiB` 的无缝循环 Animated WebP（详见 [中文制作指南](docs/GUIDE.zh-CN.md) 或 [English Guide](docs/GUIDE.md)）；复现 `03a`/`03b`/`04` 经典动态壁纸使用 `scripts/build_video_wallpapers.py --day-night-video <path> --overclock-video <path>`（原始视频未随仓库分发），复现 `05`–`16` 场景动态壁纸使用 `scripts/build_v2_scenes_live.py`、`scripts/build_bedroom_scenes_live.py` 与 `scripts/build_bathroom_scenes_live.py`。
   > 提示：Antigravity 单插件上限为 `32` 套预设（当前 `20` 套纯动态，尚余 `12` 个槽位；同一 `label` 可成对注册 `light`/`dark` 跟随系统自动切换）。
4. **重建 Q 版 sprite sheet**：`python3 scripts/rebuild_chibi_sheet.py`（从 `assets/chibi-frames/*.png` 无损拼接并校验 3 条接缝 `max_alpha == 0`）。
5. **用本仓库模板开新角色主题**：点击 **Use this template** 后，运行脚手架批量替换插件 ID、作者与仓库地址：
   ```bash
   python3 scripts/init_template.py --name my-theme --display-name "My Theme" --author your-handle
   ```

## 必须遵守的硬性规则

- **聊天中央阅读区保持干净**：`chat` 与 `chatColumn` 壁纸不得遮挡中间正文与代码块，角落立绘建议保持 `15%–25%` 不透明度。
- **支持减少动画**：所有动画 SVG 必须包含 `@media (prefers-reduced-motion: reduce)` 降级；若使用 SMIL `<animateMotion>`，需包裹在 `.smil-live` 中并在 reduced-motion 下隐藏。
- **禁止 `feGaussianBlur`**：仅动画 `transform`、`opacity`、`stroke-dashoffset`。
- **无外部资源 / 无 `<!DOCTYPE>`**：SVG 内位图请以 `data:image/webp;base64,...` 内嵌并使用 `href`（不要用 `xlink:href`）。
- **体积上限**：单个 SVG `<= 512 KiB`，单个 WebP/PNG `<= 4 MiB`，单个主题 JSON `<= 64 KiB`。
- **可读对比度**：所有 UI 与 `syntax.comment` 需通过 WCAG AA（`>= 4.5:1`）。
- **二进制历史控制**：请勿频繁原地覆盖大体积源 PNG/WebP，新增资源尽量压缩至合理大小，且确保你有权分发该素材并兼容 [ASSETS-LICENSE.md](ASSETS-LICENSE.md)（CC BY-NC 4.0）或明确声明协议。
- **隐私检查**：不要在代码、文档或截图中提交本机绝对路径、用户名、邮箱或私人对话。

## 提交前本地校验

```bash
python3 scripts/validate_plugin.py
python3 -m py_compile scripts/*.py
bash -n install.sh
agy plugin validate --strict .
python3 scripts/build_release.py
```

`build_release.py` 会在 `dist/` 生成确定性的纯净运行时 ZIP（不包含源 PNG、`docs/`、`scripts/`），并输出 SHA-256。

## 提交与 PR 流程

1. Fork 本仓库并从 `main` 拉出新分支。
2. 如变更面向用户可见（新增预设、修复动画、变更脚本行为），请同步更新 `CHANGELOG.md`（需要发版时同步更新 `plugin.json` 的 `version`）。
3. 提交 PR 并按模板勾选检查项；GitHub Actions 会自动在 Linux、macOS 与 Windows（PowerShell 5.1 & 7）上运行校验与安装测试。
