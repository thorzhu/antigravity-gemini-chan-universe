# Gemini娘 · 全套星穹宇宙 (Gemini-Chan Universe)

中文 | [English](README.en.md)

[![CI](https://github.com/thorzhu/antigravity-gemini-chan-universe/actions/workflows/ci.yml/badge.svg)](https://github.com/thorzhu/antigravity-gemini-chan-universe/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/thorzhu/antigravity-gemini-chan-universe)](https://github.com/thorzhu/antigravity-gemini-chan-universe/releases/latest)
[![Code License: MIT](https://img.shields.io/badge/code-MIT-5561E0.svg)](LICENSE)
[![Assets License: CC BY-NC 4.0](https://img.shields.io/badge/assets-CC%20BY--NC%204.0-FF66A8.svg)](ASSETS-LICENSE.md)

Google Antigravity 的开源自定义动态主题插件：内置 **5 套动态预设 + 3 套静态省电预设（共 8 套）**，含 3 套会动的视频级首页壁纸与 2 套星轨/剧场动画首页，聊天区护眼、高对比度、不挡代码。

> 已测试版本：Antigravity 桌面端 `2.42.0` / `agy` CLI `1.5.30` · 🌐 [在线试穿全部 8 套主题](https://thorzhu.github.io/antigravity-gemini-chan-universe/) · 📖 [中文制作指南](docs/GUIDE.zh-CN.md)

## 效果预览

以下 3 张动态壁纸可在 GitHub 页面直接播放：

| 超频律动舱（深色） | 彩虹晴空露台（浅色） | 星穹观测站（深色） |
| --- | --- | --- |
| ![超频律动舱动态壁纸](assets/04-overclock-home.webp) | ![彩虹晴空露台动态壁纸](assets/03a-day-terrace-home.webp) | ![星穹观测站动态壁纸](assets/03b-night-observatory-home.webp) |

## 安装（小白直接看这里）

**不需要 Git，也不需要 Node.js / `npx`。** 选下面任意一种方式即可。

### 方式一（最推荐）：发一句话让 Antigravity 帮你装

点击下面代码块右上角的**复制**按钮，直接粘贴发给 Antigravity 对话框就行：

```text
请帮我安装 Antigravity 主题插件 https://github.com/thorzhu/antigravity-gemini-chan-universe ：
按仓库 README 的标准安装指令把插件装好（仅安装 plugin.json、themes/、assets/、README.md、LICENSE、ASSETS-LICENSE.md），
安装完成后检查文件完整，并告诉我怎么在插件页面点「应用」。
```

<details>
<summary>🤖 给 AI Agent 看的标准安装指令（自动执行规范）</summary>

When installing `https://github.com/thorzhu/antigravity-gemini-chan-universe` for a user:

1. Run the official one-line installer (no Git or Node.js required):
   - **macOS / Linux:**
     ```bash
     curl -fsSL https://raw.githubusercontent.com/thorzhu/antigravity-gemini-chan-universe/main/install.sh | bash
     ```
   - **Windows (PowerShell):**
     ```powershell
     irm https://raw.githubusercontent.com/thorzhu/antigravity-gemini-chan-universe/main/install.ps1 | iex
     ```
2. If copying files manually instead of running the script, copy **only** `plugin.json`, `themes/`, `assets/`, `README.md`, `LICENSE`, and `ASSETS-LICENSE.md` into `~/.gemini/config/plugins/antigravity-gemini-chan-universe` (Windows: `%USERPROFILE%\.gemini\config\plugins\antigravity-gemini-chan-universe`). Do **not** copy `docs/`, `scripts/`, `marketplace/`, or `.git/` into the plugin directory.
3. Verify `plugin.json`, `themes/` (8 `.json` files), and `assets/` exist in the target directory. If `agy` is available, `agy plugin list` should show `antigravity-gemini-chan-universe`.
4. Reply with the clickable plugin link `[Gemini娘 · 全套星穹宇宙 (Gemini-Chan Universe)](customization://antigravity-gemini-chan-universe)` and tell the user to open **Themes**, click **Apply** on any preset, and refresh or restart Antigravity if the plugin does not appear immediately.

</details>

### 方式二：自己粘贴一行命令安装

**macOS / Linux（打开终端粘贴回车）：**

```bash
curl -fsSL https://raw.githubusercontent.com/thorzhu/antigravity-gemini-chan-universe/main/install.sh | bash
```

**Windows（打开 PowerShell 粘贴回车）：**

```powershell
irm https://raw.githubusercontent.com/thorzhu/antigravity-gemini-chan-universe/main/install.ps1 | iex
```

> 卸载命令（随时可一键删掉）：
> - macOS / Linux：`curl -fsSL https://raw.githubusercontent.com/thorzhu/antigravity-gemini-chan-universe/main/install.sh | bash -s -- --uninstall`
> - Windows PowerShell：`& ([scriptblock]::Create((irm 'https://raw.githubusercontent.com/thorzhu/antigravity-gemini-chan-universe/main/install.ps1'))) -Uninstall`

> 如需锁定某个发布版本（如 `v0.1.0`），可加 `--ref v0.1.0` 或直接到 [Releases 页面](https://github.com/thorzhu/antigravity-gemini-chan-universe/releases/latest)下载纯净运行时 ZIP。

## 装完怎么切换主题（3 步）

1. 打开 Antigravity 左侧 **Customizations / Plugins（插件）**，点进 **Gemini娘 · 全套星穹宇宙 (Gemini-Chan Universe)**。
2. 在 **Themes** 里挑一套喜欢的主题，点击 **Apply（应用）**。
3. 打开 **New chat（新对话）** 看动态首页；随时可以在 **Settings → Appearance → Preset** 切换预设，或切回 `Default`。

> 如果刚装完插件列表里还没看到，刷新或重启一次 Antigravity 即可。

## 8 套主题一览（5 动态 + 3 静态省电）

| 主题名称 | 深/浅色 | 首页效果 | 聊天区效果 |
| --- | --- | --- | --- |
| **全息星穹指挥舱** | 深色 | 星轨雷达环、水平扫描线与全息微闪烁（SVG，跟随减少动画设置） | 右下角动态全息通讯小窗（`1024×960` 透明 Animated WebP）+ 两侧星轨细线 |
| **双子剧场微缩生态** | 深色 | Q 版 Gemini 娘抛星、打字、奔跑、欢呼循环剧场（SVG，跟随减少动画设置） | 右下角 4 动作 Q 版桌宠小剧场（`1024×960` 透明 Animated WebP）+ 电路微光边轨 |
| **彩虹晴空露台** | 浅色 | 晴空露台完整坐姿眨眼饮茶动态壁纸（`1280×800` 16:10 满屏 Animated WebP） | 右下角眨眼饮茶圆窗 + Q 版跳动伴侣（`1024×960` Animated WebP）+ 棱镜边轨 |
| **彩虹晴空露台 · 静态省电** | 浅色 | 晴空露台完整坐姿静态帧（`53 KiB`，省电/防晕动） | 低透明度立绘 + 棱镜细光边轨（SVG 跟随减少动画设置） |
| **星穹观测站** | 深色 | 星穹观测站完整坐姿热气流星动态壁纸（`1280×800` 16:10 满屏 Animated WebP） | 右下角星空圆窗 + 流星 + Q 版伴侣（`1024×960` Animated WebP）+ 星点边轨 |
| **星穹观测站 · 静态省电** | 深色 | 星穹观测站完整坐姿静态帧（`44 KiB`，省电/防晕动） | 低透明度立绘 + 经纬星点边轨（SVG 跟随减少动画设置） |
| **超频律动舱** | 深色 | 蓝紫星云网格、烟花与黑胶唱片动态壁纸（`1280×720` 满屏 Animated WebP） | 右下角动态 Q 版 + 旋转唱片与频谱（`1024×960` Animated WebP）+ 律动能量轨 |
| **超频律动舱 · 静态省电** | 深色 | 超频律动舱静态帧（`35 KiB`，省电/防晕动） | 迷你唱片与 Q 版欢呼 + 律动能量轨（SVG 跟随减少动画设置） |

5 套主视觉首页与聊天区总览：

![5 套首页总览](docs/preview-home.png)

![5 套聊天区总览](docs/preview-chat.png)

## 常见问题

- **为什么不用 `npx` 安装？** `npx` 需要先装 Node.js，很多非开发用户没有这个环境；发一句话给 Antigravity 自动安装或跑一行免依赖脚本，零前置门槛。
- **一键脚本安全吗？** [install.sh](install.sh) 与 [install.ps1](install.ps1) 完全开源，**仅写入** `~/.gemini/config/plugins/antigravity-gemini-chan-universe`（Windows 为 `%USERPROFILE%\.gemini\config\plugins\antigravity-gemini-chan-universe`），不改系统配置、不收集或上报任何数据；覆盖前会先校验压缩包完整性。详见 [SECURITY.md](SECURITY.md)。
- **我开启了系统「减少动画」或用笔记本电池模式怎么办？** `01`、`02` 和所有聊天区 SVG 都原生遵循 `prefers-reduced-motion: reduce`；三套动态 WebP 首页不受 CSS 媒体查询控制，因此单独提供了 **「静态省电」** 预设，在 **Themes** 里一键切换即可。
- **怎么更新到最新版本？** 再执行一遍安装命令（会提示「已从 v旧版本 更新到 v新版本」），或再发一次方式一的提示词给 AI。
- **怎么彻底卸载？** 执行上面的卸载命令（或手动删除插件目录），再在 **Settings → Appearance → Preset** 切回 `Default`。
- **网络下载慢或打不开 `raw.githubusercontent.com` 怎么办？** 打开 [Releases 页面](https://github.com/thorzhu/antigravity-gemini-chan-universe/releases/latest)下载**纯净运行时 ZIP**（约 `5.2 MiB`，不含源图和文档），解压到 `~/.gemini/config/plugins/antigravity-gemini-chan-universe`（Windows 为 `%USERPROFILE%\.gemini\config\plugins\antigravity-gemini-chan-universe`），然后重启 Antigravity。

## 版权与免责声明

- **代码、脚本、主题 JSON 与 SVG 结构/动画代码**：使用 [MIT License](LICENSE)。
- **角色立绘与动态视频素材**（`assets/*.png`、`assets/chibi-frames/*.png`、`assets/*.webp`、SVG 内嵌角色位图及预览图）：使用 [CC BY-NC 4.0](ASSETS-LICENSE.md)（非商业署名共享，署名 `Gemini-Chan Universe by thorzhu`）。
- 角色立绘与动态视频素材由项目作者创作或使用 AI 工具生成。
- 本项目为非官方社区/粉丝主题，与 Google 或 Antigravity 官方无关。“Gemini” 与 “Antigravity” 商标归其各自所有者所有。

## 参与贡献

欢迎提 Issue、PR 或点击本仓库的 **Use this template** 把它当作你自己的角色主题模板：

- [参与贡献指南（CONTRIBUTING.md）](CONTRIBUTING.md)
- [行为准则（CODE_OF_CONDUCT.md）](CODE_OF_CONDUCT.md)
- [安全策略（SECURITY.md）](SECURITY.md)
- [更新日志（CHANGELOG.md）](CHANGELOG.md)

<details>
<summary>🛠️ 开发者与进阶文档（源码复现、本地校验、配色对比度、目录结构、制作指南）</summary>

### 本地克隆、官方 CLI 校验与打包

```bash
git clone https://github.com/thorzhu/antigravity-gemini-chan-universe.git
cd antigravity-gemini-chan-universe
bash install.sh                              # 或 pwsh -File install.ps1
python3 scripts/validate_plugin.py           # 校验 schema、SVG、WebP、WCAG AA 对比度
agy plugin validate --strict .               # Antigravity 官方插件严格校验
python3 scripts/build_release.py             # 生成确定性纯净运行时 ZIP 并输出 SHA-256
```

从源码重新生成产物：

```bash
python3 scripts/rebuild_chibi_sheet.py       # 无损重建 4 等分 Q 版 sprite sheet
python3 scripts/build_theme.py               # 重新生成 SVG、3 张静态 WebP 与 8 套主题 JSON
python3 scripts/build_video_wallpapers.py \
  --day-night-video <day-night.mp4> \
  --overclock-video <overclock.mp4>          # 原始视频未随仓库分发；可用自备视频复现
```

> `marketplace/marketplace.json` 已按官方目录格式准备并用于后续 Marketplace 提交校验；当前 `agy` CLI 尚未提供添加自定义市场命令，请仍使用上方安装方式。

### 技术参数与预设 ID

| Theme ID | Mode | Home wallpaper | Chat corner opacity | `chatColumn` rail motif |
| --- | --- | --- | --- | --- |
| `01-gemini-hologram-dark` | Dark | `assets/01-hologram-home.svg` (173.6 KiB) | `assets/01-hologram-chat.webp` (771.4 KiB, 48 frames, 1024x960) | Telemetry rail + holo snow + 11-frame Q-chibi runner (`01-hologram-column-pet.svg`, 134.3 KiB) |
| `02-gemini-twin-theater-dark` | Dark | `assets/02-twin-theater-home.svg` (180.3 KiB) | `assets/02-twin-theater-chat.webp` (423.1 KiB, 72 frames, Holo Prism `</>` + pixel EQ) | Pixel PCB trace + pixel snow + 11-frame Q-chibi runner (`02-twin-theater-column-pet.svg`, 133.5 KiB) |
| `03a-gemini-day-terrace-light` | Light | `assets/03a-day-terrace-home.webp` (1.55 MiB, 108 frames, 1280x800) | `assets/03a-day-terrace-chat.webp` (675.2 KiB, 66 frames, cameo) | Prism rail + sakura petals + 11-frame Q-chibi runner (`03a-day-terrace-column-pet.svg`, 133.8 KiB) |
| `03a-gemini-day-terrace-light-static` | Light | `assets/03a-day-terrace-home-static.webp` (52.8 KiB, static) | 16% right portrait (SVG) | Soft prism hairline rail with rising diamond glints (`03a-day-terrace-column.svg`) |
| `03b-gemini-night-observatory-dark` | Dark | `assets/03b-night-observatory-home.webp` (1.19 MiB, 56 frames, 1280x800) | `assets/03b-night-observatory-chat.webp` (441.0 KiB, 43 frames, cameo + shooting star) | Meridian rail + winter snow + 11-frame Q-chibi runner (`03b-night-observatory-column-pet.svg`, 134.4 KiB) |
| `03b-gemini-night-observatory-dark-static` | Dark | `assets/03b-night-observatory-home-static.webp` (44.0 KiB, static) | 15% right portrait (SVG) | Astronomical meridian tick rail with twinkling stars (`03b-night-observatory-column.svg`) |
| `04-gemini-overclock-dark` | Dark | `assets/04-overclock-home.webp` (3.09 MiB, 112 frames, 1280x720) | `assets/04-overclock-chat.webp` (783.4 KiB, 56 frames, spinning vinyl + EQ) | Energy conduit + starlight snow + 11-frame Q-chibi runner (`04-overclock-column-pet.svg`, 133.2 KiB) |
| `04-gemini-overclock-dark-static` | Dark | `assets/04-overclock-home-static.webp` (34.6 KiB, static) | 18% mini vinyl plus chibi (SVG) | Dual-color energy conduit with rhythm ticks (`04-overclock-column.svg`) |

Home Animated WebPs (`03a`/`03b` at `1280x800` 16:10 @ `16 fps`, q=`76`; `04` at `1280x720` @ `16 fps`, q=`82`) and Chat Animated WebPs (`1024x960` viewport-safe transparent @ `10–12 fps`, q=`84`, free of duplicate Q-chibis) all run with `Loop Count: 0`. Dynamic `chatColumn` pet SVGs (`*-column-pet.svg`) embed an 11-frame Q-chibi sprite strip (4-frame alternating run stride, blink idle, crouch anticipation, cheer jump, 2-frame typing, star toss) + pure-CSS falling snow/petals anchored above the default single-line composer border, while `-static` themes remain on minimal `*-column.svg` rails. All wallpaper SVGs include `@media (prefers-reduced-motion: reduce)` fallbacks and keep the central Chat code reading area unobstructed (`centerNonZeroOver10 = 0` and `midPx = 0`).

![Animated WebP 关键帧抽查](docs/preview-webp-frames.png)

### 配色色值与 WCAG AA 对比度

All listed ratios are computed against `seeds.background` unless noted.

| Token | Dark presets (`01`, `02`, `03b*`, `04*`) | Light presets (`03a*`) | Role |
| --- | --- | --- | --- |
| `seeds.background` | `#0B0E1A` | `#F7F9FE` | Main pane background |
| `seeds.sidebar` | `#121629` | `#EEF2FB` | Sidebar and code surface |
| `seeds.card` | `#1A203A` | `#FFFFFF` | Cards and composer |
| `seeds.border` / `cardBorder` | `#252E4D` | `#D5DDF0` | Hairlines and borders |
| `seeds.foreground` | `#E8ECF8` (16.29:1) | `#1B223D` (14.85:1) | Primary body text |
| `seeds.primary` / `primaryForeground` | `#5561E0` / `#FFFFFF` (5.03:1) | `#4353D6` / `#FFFFFF` (6.09:1) | Primary buttons |
| `seeds.link` | `#8294FF` (6.99:1) | `#2855C7` (6.20:1) | Links |
| `seeds.codeForeground` | `#7DD3FC` (11.53:1) | `#006B8F` (5.70:1) | Inline code |
| `syntax.comment` | `#7B88A8` (5.06:1 on sidebar) | `#5C688A` (4.93:1 on sidebar) | Code comments |
| `syntax.keyword` | `#FF66A8` | `#C2186A` | Keywords |
| `syntax.string` / `attrValue` | `#F2C96B` | `#8F5300` | Strings |
| `syntax.function` / `builtin` | `#7CA2FF` | `#2855C7` | Functions and builtins |
| `syntax.className` | `#C49BFF` | `#7338C2` | Classes and types |
| `syntax.variable` / `property` / `attrName` | `#7DD3FC` | `#006B8F` | Variables and attributes |
| `syntax.number` / `constant` | `#FF9470` | `#B84414` | Numbers and constants |
| `syntax.regex` / `inserted` / `seeds.success` | `#5CE1B8` (11.83:1) | `#0A704E` (5.79:1) | Regex and success |
| `syntax.tag` / `deleted` / `seeds.error` | `#FF6B8B` (7.08:1) | `#C92646` (5.18:1) | Tags and errors |

### 仓库目录结构

```text
antigravity-gemini-chan-universe/
  plugin.json                 # Antigravity plugin manifest (v0.1.0)
  themes/                     # 8 theme preset JSON files (5 animated + 3 static)
  assets/
    logo.svg                  # Plugin icon
    *.svg                     # 17 animated Home, Chat, and chatColumn SVGs (incl. 5 composer-top pet SVGs)
    *-home.webp               # 3 looping Animated WebP Home wallpapers
    *-chat.webp               # 5 looping 1024x960 viewport-safe transparent Chat Animated WebPs
    *-home-static.webp        # 3 frame-1 still WebPs for static power-saving presets
    *.png                     # Source transparent portrait and sprite sheet PNGs
    chibi-frames/             # Individual transparent Q-chibi action & run-stride PNG frames
  scripts/
    build_theme.py            # Reproducible SVG, static WebP, and 8-theme generator
    build_column_pets.py      # 5 composer-top 11-frame Q-chibi + ambient snow/petal chatColumn SVGs
    extract_chibi_frames.py   # Clean chroma-key extractor for 2x2 chibi sprite sheets
    build_chat_webps.py       # 5 viewport-safe transparent Chat Animated WebPs
    build_video_wallpapers.py # Reproducible 3-video Animated WebP pipeline
    rebuild_chibi_sheet.py    # Lossless 4-equal-cell chibi sprite sheet builder
    video_to_webp.py          # General MP4 -> looping <=4 MiB WebP converter
    validate_plugin.py        # Portable schema, SVG, WebP, and WCAG AA validator
    build_release.py          # Deterministic runtime-only release ZIP packager
    init_template.py          # Scaffold CLI after clicking 'Use this template'
  site/
    index.html                # GitHub Pages interactive 8-preset live playground
  marketplace/
    marketplace.json          # Catalog metadata prepared for Marketplace submission
  docs/
    GUIDE.md                  # Complete authoring guide (English)
    GUIDE.zh-CN.md            # Complete authoring guide (Chinese)
    preview-home.png          # 5-preset Home preview sheet
    preview-chat.png          # 5-preset Chat plus chatColumn preview sheet
    preview-webp-frames.png   # Keyframe audit sheet for the 3 Animated WebP assets
    social-preview.png        # 1280x640 GitHub Social Preview image
  .github/
    dependabot.yml            # Weekly GitHub Actions dependency updates
    workflows/ci.yml          # Linux, macOS, and Windows (pwsh + 5.1) CI
    workflows/release.yml     # Tag-driven GitHub Release publisher
    workflows/pages.yml       # GitHub Pages deployment for site/
    ISSUE_TEMPLATE/           # Bug and theme request forms
    PULL_REQUEST_TEMPLATE.md  # PR checklist
  install.sh                  # macOS / Linux installer (--ref, --uninstall, version report)
  install.ps1                 # Windows PowerShell pure-ASCII installer (-Ref, -Uninstall)
  LICENSE                     # MIT License (code, scripts, theme JSON, SVG structure)
  ASSETS-LICENSE.md           # CC BY-NC 4.0 (character art and video-derived assets)
  CHANGELOG.md                # Release history
  CONTRIBUTING.md             # Contributor guide and hard platform rules
  SECURITY.md                 # Security policy and installer scope
  CODE_OF_CONDUCT.md          # Contributor Covenant 2.1
  README.md / README.en.md    # Chinese and English READMEs
```

### 完整制作指南与模板二创

- 中文制作指南：[docs/GUIDE.zh-CN.md](docs/GUIDE.zh-CN.md) · English Guide：[docs/GUIDE.md](docs/GUIDE.md)
- 点击本仓库右上角 **Use this template** 创建自己的角色主题仓库后，可运行一键重命名脚手架：

```bash
python3 scripts/init_template.py \
  --name my-char-theme \
  --display-name "My Character Theme" \
  --author your-github-username
```

</details>

## License

Code: [MIT](LICENSE). Artwork & video-derived assets: [CC BY-NC 4.0](ASSETS-LICENSE.md).
