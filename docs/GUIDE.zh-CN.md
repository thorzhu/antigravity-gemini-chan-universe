# Antigravity 动态主题完整制作指南

[English](GUIDE.md) | 中文

这份指南介绍 Google Antigravity 如何加载 UI 主题插件、平台硬性边界，以及可复现地制作纯 SVG 动画、`chatColumn` 不变形双轨、自动亮/暗配对与 `<= 4 MiB` Animated WebP 动态壁纸的完整步骤。

## Antigravity 主题的工作原理

Antigravity 从全局插件目录自动发现主题插件：macOS / Linux 为 `~/.gemini/config/plugins/<dir>/`，Windows 为 `%USERPROFILE%\.gemini\config\plugins\<dir>\`。一个主题插件由三部分组成：

1. `plugin.json`：插件清单文件。Antigravity 会忽略未知顶层字段，因此**不要**使用 VS Code 的 `package.json`。
2. `themes/<id>.json`：最多注册 32 套 JSONC 预设（单个文件 `<= 64 KiB`），包含 `id`、`label`、`mode`、`seeds`、`syntax` 和 `wallpapers`。
3. `assets/`：存放图标与壁纸文件，使用相对路径引用且必须位于插件目录内部。

### 平台硬性边界

Antigravity 将壁纸渲染在被动的 `<img>` 元素中，设计效果前请先了解这些限制：

- 壁纸内**不执行任何 JavaScript**，无法响应打字、悬停、思考状态或工具调用事件。
- 主题插件不能任意修改应用 DOM 组件样式、给真实输入框加霓虹边框或播放音频。
- `wallpapers.home` 底部带有固定渐隐遮罩（过渡到 `seeds.background`）：`0%–12%` 为 `100%`，`35%` 为 `60%`，`55%` 为 `25%`，`72%` 为 `7%`，`85%–100%` 为 `0%`。请将人物、频谱与徽章尽量放在画面上半区 `65%` 内。
- SVG 壁纸必须 `<= 512 KiB`，为合法 UTF-8 XML，根节点声明 `<svg xmlns="http://www.w3.org/2000/svg">`，禁止 `<!DOCTYPE>` 子集和任何外部资源链接（通过 `<img src="data:image/svg+xml,...">` 渲染）。
- 位图壁纸（`.webp`、`.png`、`.jpg`、`.jpeg`）必须 `<= 4 MiB`；支持动态 `.webp`，**不支持 `.gif`**。
- 聊天区壁纸位于正文与半透明代码块下方，请保持中央阅读区干净透明，角落立绘不透明度控制在 `15%–25%`。

### 如何选择 SVG 与 Animated WebP

需要锐利几何线条、极小体积（`2–180 KiB`）以及原生 `prefers-reduced-motion: reduce` 控制时用 SVG；需要人物眨眼、咖啡热气、飘发、多层发光与烟花等有机逐帧动画时用 Animated WebP（上限 `4 MiB`）。

| 能力 | 安全模式 SVG | Animated WebP |
| --- | --- | --- |
| 最大体积 | `512 KiB` | `4 MiB` |
| 眨眼/飘发等逐帧动作 | 静态 PNG 难以实现 | 原生逐帧动画 |
| 光晕与高密度粒子 | 受限（避免重滤镜） | 完整光栅表现 |
| 锐利 3D 矢量线与边轨 | 原生矢量 | 光栅化 |
| `prefers-reduced-motion` 控制 | 原生 CSS 媒体查询 | 不受 WebP 内 CSS 控制 |

本仓库全部 20 套纯动态预设首页均已统一为 **`1280×800`（16:10）、`20–30 fps`** Animated WebP（保留 **`12 / 32`** 槽位余量，并已移除全部旧版 `-static` 静态变体）：`01`/`02` 为 `6.0s @ 30 fps` 可灵 4.5 Preview + RIFE 4.6 精修动态镜头；`03a` 为单向无缝 `5.17s @ 24 fps` 晴空露台 DIS 闭环；`04` 已统一升至 `1280×800 @ 24 fps`（`6.0s`）宇宙舞台 Animated WebP；`03b`、`05–16`、`17`（玻璃海景温室花房，同 `label` 双 `mode` 跟随系统亮/暗自动切换）与 `18`（全身正中央绯樱雷庭千灯鸟居）使用 `20–24 fps` 高锐度双向轮廓光 + 连续光流动态壁纸。全部 20 套预设（`01`–`18`）的 `chat` 均复用满屏低透明度 WebP（`0.22–0.30`），`chatColumn` 挂载**原生 60fps 矢量 + `1024×512` `poses.webp`「追星桌宠」**（由 `site/companion/motion.js` 采样生成的 `10.5s` 闭环，`prefers-reduced-motion` 自动静止为坐姿首帧）与飘雪/樱花/绣球花瓣/萤火虫/雷樱火屑/咖啡馆/全息微粒 SVG（`*-column-pet.svg`，`430.9–432.6 KiB`）。

## 纯 SVG 特效的安全写法

Chromium 会在 `<img src="data:image/svg+xml,...">` 中执行声明式 CSS 与 SMIL 动画，遵循以下规则可避免静默失效：

1. 位图素材只在 `<defs>` 内以 `data:image/webp;base64,...` 内嵌一次，复用时用 `<use href="#id"/>`（不要重复内嵌，不要用 `xlink:href`）。
2. 单个 SVG 图形（星星、频谱条、圆盘）加上 `transform-box: fill-box; transform-origin: center;`；全局圆环使用显式用户坐标（如 `transform-origin: 1420px 385px;`）。
3. 避免对 `feGaussianBlur` 做动画以免拉高 GPU 占用；改用多层半透明描边、径向渐变与动画 `<mask>` 扫光。
4. 用 CSS 3D 变换实现倾斜星轨圆环：

```css
@keyframes holo-3d-gyro {
  from { transform: perspective(900px) rotateX(62deg) rotateY(22deg) rotateZ(0deg); }
  to { transform: perspective(900px) rotateX(62deg) rotateY(22deg) rotateZ(360deg); }
}
```

5. 用 `stroke-dashoffset` 搭配 `stroke-dasharray` 制作电路脉冲与星座流光。
6. 把所有 SMIL `<animateMotion>` 包裹在 `<g class="smil-live">` 内，因为 `@media (prefers-reduced-motion: reduce)` 不会自动暂停 SMIL 时间轴：

```css
.smil-static { opacity: 0; }
@media (prefers-reduced-motion: reduce) {
  .smil-live { display: none; }
  .smil-static { opacity: 0.85; }
}
```

7. 凡是作用在纯垂直或纯水平 `<line>` 上的 `<linearGradient>`，务必设置 `gradientUnits="userSpaceOnUse"` 并给出显式坐标；否则默认 `objectBoundingBox` 会因零宽/零高而退化，导致线条不可见。

## 如何制作不变形的 `chatColumn` 双轨

Antigravity 将 `wallpapers.chatColumn` 贴合阅读列两侧（比正文左右各宽 `3rem`），并以 `object-fit: fill` 拉伸渲染 SVG。若根节点使用单一 `viewBox`，宽屏会横向拉扁、窄屏会裁切。

做法是**根节点不写 `viewBox`**，改为内部嵌套两条窄条 `<svg>` 分别锚定左右边缘：

```xml
<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMinYMid meet">
    <!-- 左轨元素放在 x=0..48 内 -->
  </svg>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMaxYMid meet">
    <!-- 右轨元素放在 x=0..48 内 -->
  </svg>
</svg>
```

在 `900×500` 宽窗口下每侧轨道缩至约 `24px`，在 `450×800` 窄窗口下约为 `38.4px`，均停留在最外侧边距内不干扰正文。

此外，全部 20 套动态预设的 `chatColumn` 均使用**输入框上方原生 60fps「追星桌宠」伴侣模式**（见 `scripts/build_column_pets.py`）：根节点同样不写 `viewBox`，通过嵌套 `<svg x="4%" y="0" width="92%" height="100%" viewBox="0 0 780 260" preserveAspectRatio="xMidYMax meet">` 将角色、3D 椭圆星轨、投影、双段 IK 双腿与矢量四角星精确贴合在默认单行输入框上沿，同时在外侧叠加中央低对比度、遵循 `prefers-reduced-motion`（自动静止回坐姿首帧）的飘雪、樱花、绣球花瓣、萤火虫或散景微粒层。

## 将视频转为 `<= 4 MiB` Animated WebP

### 准备干净的源视频

用 AI 视频工具（如 Veo、Runway、Kling）生成素材时，建议指定：固定机位、纯深色（`#0B0E1A`）或浅晴空（`#F7F9FE`）背景、无 UI 控件、无字幕文字，且主体动作保持在画面上半区 `65%` 内。如果源视频自带模拟界面边框，先记下干净区域的像素裁剪坐标。

### 选择循环模式

- `--loop-mode pingpong`：适合眨眼、轻微晃动、云层飘动等可逆往返动作（`03a-day-terrace-home.webp` 现已升级为 `scripts/build_day_terrace_live.py` 生成的 `24 fps` 单向无缝 DIS 闭环）。
- `--loop-mode xfade`：适合热气上升、花瓣飘落、烟花扩散等单向动作（避免热气倒流）。
- **无重影进阶闭环**（避免直接 `xfade` 产生双头/双杯重影）：
  - 位移极小的视频首尾桥接（如 `04-overclock-home.webp`，`1280×800 @ 24 fps`）：先用 `cv2.findTransformECC`（`MOTION_TRANSLATION`）对齐角色头部偏移，再通过 `INTER_CUBIC` 双向 DIS 光流桥接循环接缝（见 `scripts/upgrade_overclock_home.py --video <mp4>`）。
  - 含多表情/微动作的关键帧动画（如 `03b-night-observatory-home.webp`，`7.5s @ 24 fps`，`180` 帧）：把相邻关键帧最大光流位移控制在 `<= 20 px` 内（如统一双手捧杯微距构图），再以 `24 fps` 双向 DIS 光流全程连续插帧，彻底避免大位移切帧的「鬼畜」跳跃感与重影（见 `scripts/build_night_observatory_live.py`）。

### 运行 `scripts/video_to_webp.py`

先安装支持 `libwebp_anim` 的 `ffmpeg`，用 `ffmpeg -encoders | grep libwebp_anim` 确认可用。

```bash
python3 scripts/video_to_webp.py \
  --input source.mp4 \
  --output assets/custom-night-home.webp \
  --bg "#0B0E1A" \
  --canvas 1280x720 \
  --crop 1015:459:265:76 \
  --place 265:0 \
  --feather 155:0:36:120 \
  --start 5.5 \
  --end 9.85 \
  --loop-mode xfade \
  --fade 0.85 \
  --max-mb 3.85
```

脚本仅用 Python 标准库（`struct`、`zlib`）生成余弦羽化灰度遮罩，叠加到目标底色画布上，并按 `1280×720@16fps q=76` 到 `960×540@10fps q=56` 阶梯降档，直到文件体积小于 `--max-mb`。

## 从源码重新生成全套产物

本仓库全部构建脚本均位于 `scripts/`，不含任何个人本机路径（外部工具统一从 `PATH` 查找）：

1. **重建 4 等分 Q 版 sprite sheet**（需 `ffmpeg`）：

```bash
python3 scripts/rebuild_chibi_sheet.py
```

2. **用自备源视频重建 `03a`/`03b`/`04` 经典 Animated WebP 首页**（原始视频未随仓库分发；需支持 `libwebp_anim` 的 `ffmpeg` 与 `webpmux`）：

```bash
python3 scripts/build_video_wallpapers.py \
  --day-night-video path/to/day-night.mp4 \
  --overclock-video path/to/overclock.mp4 \
  --out-dir assets
```

3. **重建全部 20 套输入框上方桌宠 SVG**（`cwebp` / `node`）：

```bash
python3 scripts/build_column_pets.py
```

4. **合成 `03a` 单向晴空露台、`03b` 多姿态动画 / `04` 无重影 `1280×800` 宇宙舞台 / `05–18` 全系列 2.5D Live2D 动态壁纸**（需 `uv` 自动拉取 `pillow`/`numpy`/`scipy`/`opencv-python-headless`）：

```bash
uv run --with pillow --with numpy --with opencv-python-headless \
  python3 scripts/build_day_terrace_live.py --video path/to/day-night.mp4
uv run --with pillow --with numpy --with opencv-python-headless \
  python3 scripts/upgrade_overclock_home.py --video path/to/overclock.mp4
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_night_observatory_live.py
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_v2_scenes_live.py
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_bedroom_scenes_live.py
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_bathroom_scenes_live.py
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_conservatory_live.py
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_crimson_torii_live.py
```

5. **构建确定性纯净运行时 Release ZIP**（不含源 PNG、`docs/`、`scripts/`）：

```bash
python3 scripts/build_release.py --write-sha-file
```

### 跟随系统亮/暗自动切换（同 `label` 双 `mode` 配对）

Antigravity 按 `(label, mode)` 注册预设。只要让两套 JSON（一套 `"mode": "light"`、一套 `"mode": "dark"`）使用完全相同的 `"label"`（如 `17-gemini-conservatory-day.json` 与 `17-gemini-conservatory-night.json` 共享 `"Gemini娘 · 玻璃海景花房"`），用户在 **Settings → Appearance → Color mode** 选择 **System** 时即可随操作系统外观自动切换。

## 校验与排错

### 运行本地校验脚本

```bash
python3 scripts/validate_plugin.py
agy plugin validate --strict .
```

`validate_plugin.py` 会检查 `plugin.json` 字段、主题 JSON 大小（`<= 64 KiB`）、WCAG AA 对比度（`>= 4.5:1`）、壁纸路径安全边界、SVG XML 与 `prefers-reduced-motion`、`.smil-live` 包裹、WebP `<= 4 MiB` 限制以及 `Loop Count: 0`（需 `webpmux`）。

### 查询本机插件实时注册状态（macOS / Linux）

```bash
: "${ANTIGRAVITY_LS_ADDRESS:=localhost:5387}"
curl -sS -X POST "http://${ANTIGRAVITY_LS_ADDRESS}/exa.language_server_pb.LanguageServerService/GetAllPlugins" \
  -H "Content-Type: application/json" \
  -H "x-codeium-csrf-token: ${ANTIGRAVITY_CSRF_TOKEN}" \
  -d '{}' | jq '[.plugins[]? | select(.path | endswith("/antigravity-gemini-chan-universe")) | {name, version, disabled: (.disabled // false), themeCount: (.themes | length)}]'
```

### 常见问题

- **插件列表里没有出现**：确认清单文件名为 `plugin.json`（不是 `package.json`），运行 `python3 scripts/validate_plugin.py` 确认无报错，并在 UI 缓存未刷新时重启 Antigravity。
- **SVG 壁纸变空白或回退**：检查文件是否 `<= 512 KiB`、根节点是否声明 `xmlns="http://www.w3.org/2000/svg"`、是否混入外部 URL 或 `<!DOCTYPE>`。
- **垂直/水平渐变线消失**：为 `<linearGradient>` 加上 `gradientUnits="userSpaceOnUse"` 和显式坐标。
- **`chatColumn` 被拉伸压到正文上**：移除根节点 `viewBox`，改为嵌套 `xMinYMid meet` 和 `xMaxYMid meet` 左右双轨 `<svg>`。
- **首页下半部分变暗**：这是 Antigravity 首页内置的 `72%–100%` 渐隐遮罩，将主体上移到画面上 `65%` 即可。
- **Animated WebP 不显示**：确认文件 `<= 4 MiB` 且文件头为 `RIFF....WEBP`（不要使用 `.gif`）。
