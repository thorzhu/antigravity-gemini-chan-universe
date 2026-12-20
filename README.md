# Gemini娘 · 全套星穹宇宙 (Gemini-Chan Universe)

Google Antigravity 的开源自定义动态主题插件：自带 **5 套可自由切换的配色与动态壁纸**（含 3 套会动的视频级首页壁纸 + 2 套星轨/剧场动画首页），聊天区护眼、高对比度、不挡代码。

*A 5-preset animated UI theme plugin for Google Antigravity with looping dynamic Home wallpapers and clean, high-contrast Chat overlays.*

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
按仓库 README 的标准安装指令把插件装好（仅安装 plugin.json、themes/、assets/、README.md、LICENSE），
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
2. If you copy files manually instead of running the script, copy **only** `plugin.json`, `themes/`, `assets/`, `README.md`, and `LICENSE` into `~/.gemini/config/plugins/antigravity-gemini-chan-universe` (Windows: `%USERPROFILE%\.gemini\config\plugins\antigravity-gemini-chan-universe`). Do **not** copy `docs/`, `scripts/`, or `.git/` into the plugin directory.
3. Verify `plugin.json`, `themes/` (5 `.json` files), and `assets/` exist in the target directory. If `agy` is available, `agy plugin list` should show `antigravity-gemini-chan-universe`.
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

## 装完怎么切换主题（3 步）

1. 打开 Antigravity 左侧 **Customizations / Plugins（插件）**，点进 **Gemini娘 · 全套星穹宇宙 (Gemini-Chan Universe)**。
2. 在 **Themes** 里挑一套喜欢的主题，点击 **Apply（应用）**。
3. 打开 **New chat（新对话）** 看动态首页；随时可以在 **Settings → Appearance → Preset** 切换预设，或切回 `Default`。

> 如果刚装完插件列表里还没看到，刷新或重启一次 Antigravity 即可。

## 5 套主题一览

| 主题名称 | 深/浅色 | 首页动态效果 | 聊天区效果 |
| --- | --- | --- | --- |
| **全息星穹指挥舱** | 深色 | 星轨雷达环、水平扫描线与全息微闪烁 | 右下角半透明圆形通讯小窗 + 两侧星轨细线 |
| **双子剧场微缩生态** | 深色 | Q 版 Gemini 娘抛星、打字、奔跑、欢呼循环剧场 | 右下角安静打字小人 + 电路微光边轨 |
| **彩虹晴空露台** | 浅色 | 晴空露台眨眼饮茶动态壁纸 | 右下角低透明度立绘 + 棱镜细光边轨 |
| **星穹观测站** | 深色 | 咖啡热气与夜空流星动态壁纸 | 右下角低透明度立绘 + 经纬星点边轨 |
| **超频律动舱** | 深色 | 蓝紫旋涡、烟花与黑胶唱片动态壁纸 | 右下角迷你唱片与 Q 版欢呼 + 律动能量轨 |

5 套首页与聊天区总览：

![5 套首页总览](docs/preview-home.png)

![5 套聊天区总览](docs/preview-chat.png)

## 常见问题

- **为什么不用 `npx` 安装？** `npx` 需要先装 Node.js，很多非开发用户没有这个环境；发一句话给 Antigravity 自动安装或跑一行免依赖脚本，零前置门槛。
- **怎么更新到最新版本？** 再执行一遍上面的安装命令，或再发一次方式一的提示词给 AI，会自动覆盖更新。
- **怎么彻底卸载？** 执行上面的卸载命令（或手动删除 `~/.gemini/config/plugins/antigravity-gemini-chan-universe`），再在 **Settings → Appearance → Preset** 切回 `Default`。
- **网络下载失败怎么办？** 点本页右上角绿色 **Code → Download ZIP** 下载并解压，只把里面的 `plugin.json`、`themes/`、`assets/`、`README.md`、`LICENSE` 五项放进 `~/.gemini/config/plugins/antigravity-gemini-chan-universe`（Windows 路径为 `%USERPROFILE%\.gemini\config\plugins\antigravity-gemini-chan-universe`），然后重启 Antigravity。

<details>
<summary>🛠️ 开发者与进阶文档（本地安装、配色对比度、目录结构、制作指南）</summary>

### 本地克隆与官方 CLI 校验

```bash
git clone https://github.com/thorzhu/antigravity-gemini-chan-universe.git
cd antigravity-gemini-chan-universe
bash install.sh                              # 或 pwsh -File install.ps1
python3 scripts/validate_plugin.py           # 校验 schema、SVG、WebP、WCAG AA 对比度
agy plugin validate --strict .               # Antigravity 官方插件严格校验
```

也可以直接用官方 CLI 安装本地目录：

```bash
agy plugin install .
```

### 技术参数与预设 ID

| Theme ID | Mode | Home wallpaper | Chat corner opacity | `chatColumn` rail motif |
| --- | --- | --- | --- | --- |
| `01-gemini-hologram-dark` | Dark | `assets/01-hologram-home.svg` (173.6 KiB) | 18% circular comms window | Flowing cyan and pink telemetry rail with SMIL bead |
| `02-gemini-twin-theater-dark` | Dark | `assets/02-twin-theater-home.svg` (180.3 KiB) | 25% typing chibi | Pixel PCB trace with flowing packet pulses |
| `03a-gemini-day-terrace-light` | Light | `assets/03a-day-terrace-home.webp` (1.22 MiB, 109 frames) | 16% right portrait | Soft prism hairline rail with rising diamond glints |
| `03b-gemini-night-observatory-dark` | Dark | `assets/03b-night-observatory-home.webp` (0.98 MiB, 56 frames) | 15% right portrait | Astronomical meridian tick rail with twinkling stars |
| `04-gemini-overclock-dark` | Dark | `assets/04-overclock-home.webp` (2.28 MiB, 112 frames) | 18% mini vinyl plus chibi | Dual-color energy conduit with rhythm ticks |

All 3 Animated WebP wallpapers run at `1280x720`, `16 fps`, quality `76`, and `Loop Count: 0`. All 12 wallpaper SVGs include `@media (prefers-reduced-motion: reduce)` fallbacks and keep the central Chat code reading area unobstructed (`centerNonZeroOver10 = 0` and `midPx = 0`).

![Animated WebP 关键帧抽查](docs/preview-webp-frames.png)

### 配色色值与 WCAG AA 对比度

All listed ratios are computed against `seeds.background` unless noted.

| Token | Dark presets (`01`, `02`, `03b`, `04`) | Light preset (`03a`) | Role |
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
  themes/                     # 5 theme preset JSON files
  assets/
    logo.svg                  # Plugin icon
    *.svg                     # 12 animated Home, Chat, and chatColumn SVGs
    *.webp                    # 3 looping 1280x720 Animated WebP Home wallpapers
    *.png                     # Original transparent portrait and sprite sheet PNGs
    chibi-frames/             # Individual 356x756 transparent action frames
  scripts/
    validate_plugin.py        # Portable schema, SVG, WebP, and WCAG AA validator
    video_to_webp.py          # CLI converter from MP4 clips to looping <=4 MiB WebP
  docs/
    GUIDE.md                  # Complete Antigravity theme authoring and video pipeline guide
    preview-home.png          # 5-preset Home preview sheet
    preview-chat.png          # 5-preset Chat plus chatColumn preview sheet
    preview-webp-frames.png   # Keyframe audit sheet for the 3 Animated WebP assets
  install.sh                  # macOS / Linux local & remote one-line installer (--uninstall supported)
  install.ps1                 # Windows PowerShell local & remote one-line installer (-Uninstall supported)
  LICENSE                     # MIT License
```

### 完整制作指南

查看 [docs/GUIDE.md](docs/GUIDE.md) 了解 Antigravity 主题限制、SVG 3D 与 SMIL 动画写法、`chatColumn` 不变形双轨布局，以及用 `scripts/video_to_webp.py` 把 MP4 转成 `<= 4 MiB` Animated WebP 动态壁纸的完整步骤。

</details>

## License

MIT License. See [LICENSE](LICENSE).
