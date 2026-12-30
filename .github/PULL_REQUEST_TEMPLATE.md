## 变更说明

<!-- 简要说明本次 PR 改了什么、为什么改；如涉及视觉变更，请附上预览截图。 -->

## 提交前检查清单

- [ ] `python3 scripts/validate_plugin.py` 通过
- [ ] `agy plugin validate --strict .` 通过
- [ ] 动画 SVG 均包含 `@media (prefers-reduced-motion: reduce)` 降级（SMIL `<animateMotion>` 已包裹 `.smil-live`）
- [ ] `chat` / `chatColumn` 中央阅读区无遮挡，未引入 `feGaussianBlur`
- [ ] 单个 SVG `<= 512 KiB`，单个 WebP/PNG `<= 4 MiB`，主题 JSON `<= 64 KiB`
- [ ] 已同步更新 `CHANGELOG.md`（如有用户可见变化）
- [ ] 新增视觉素材符合 [ASSETS-LICENSE.md](https://github.com/thorzhu/antigravity-gemini-chan-universe/blob/main/ASSETS-LICENSE.md)（CC BY-NC 4.0）且无私人路径/邮箱泄露
