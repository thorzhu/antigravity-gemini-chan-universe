# Gemini娘 · 全套星穹宇宙 (Gemini-Chan Universe)

中文 | [English](README.en.md)

[![CI](https://github.com/thorzhu/antigravity-gemini-chan-universe/actions/workflows/ci.yml/badge.svg)](https://github.com/thorzhu/antigravity-gemini-chan-universe/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/thorzhu/antigravity-gemini-chan-universe)](https://github.com/thorzhu/antigravity-gemini-chan-universe/releases/latest)
[![Code License: MIT](https://img.shields.io/badge/code-MIT-5561E0.svg)](LICENSE)
[![Assets License: CC BY-NC 4.0](https://img.shields.io/badge/assets-CC%20BY--NC%204.0-FF66A8.svg)](ASSETS-LICENSE.md)

Google Antigravity 的开源自定义动态主题插件：内置 **9 套动态预设 + 7 套静态省电预设（共 16 套）**——含 7 套满屏无重影闭环动态壁纸（其中 **`05` / `06` / `07` / `08` 升级为 `8.0s` 三幕剧 KyoAni 弹性缓动 2.5D Live2D + 独立刚体子肢体 + 颅骨根部旋转猫耳/呆毛 + 眼眸微动/腮红 + 交互道具/视差动画**，`03b` 为 `11.0s` 连续光流动画，涵盖 30° 俯视咖啡馆、一点透视海滨电车、居中圆形丸窓樱花、20° 低角仰拍赛博霓虹雨夜天台与星穹观测站）与 2 套纯 SVG 星轨/剧场动画首页，动态预设聊天区均搭载 **11 帧输入框上方 Q 版桌宠伴侣**，护眼高对比度、不挡代码。

> 已测试版本：Antigravity 桌面端 `2.42.0` / `agy` CLI `1.5.30` · 🌐 [在线试穿全部 16 套主题](https://thorzhu.github.io/antigravity-gemini-chan-universe/) · 📖 [中文制作指南](docs/GUIDE.zh-CN.md)

## 效果预览

以下 7 张无重影闭环动态壁纸可在 GitHub 页面直接播放：

| 超频律动舱（深色） | 彩虹晴空露台（浅色） | 星穹观测站（深色） |
| --- | --- | --- |
| ![超频律动舱动态壁纸](assets/04-overclock-home.webp) | ![彩虹晴空露台动态壁纸](assets/03a-day-terrace-home.webp) | ![星穹观测站动态壁纸](assets/03b-night-observatory-home.webp) |

| 暮色雨窗咖啡馆（暖深色） | 落日海滨电车（暮紫深色） | 樱吹雪和风书斋（暖浅色） |
| --- | --- | --- |
| ![暮色雨窗咖啡馆动态壁纸](assets/05-rainy-cafe-home.webp) | ![落日海滨电车动态壁纸](assets/06-sunset-train-home.webp) | ![樱吹雪和风书斋动态壁纸](assets/07-sakura-study-home.webp) |

| 赛博霓虹雨夜天台（赛博深色） |
| --- |
| ![赛博霓虹雨夜天台动态壁纸](assets/08-cyber-rain-home.webp) |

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
3. Verify `plugin.json`, `themes/` (16 `.json` files), and `assets/` exist in the target directory. If `agy` is available, `agy plugin list` should show `antigravity-gemini-chan-universe`.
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

> 如需锁定某个发布版本（如 `v0.3.3`），可加 `--ref v0.3.3` 或直接到 [Releases 页面](https://github.com/thorzhu/antigravity-gemini-chan-universe/releases/latest)下载纯净运行时 ZIP。

## 装完怎么切换主题（3 步）

1. 打开 Antigravity 左侧 **Customizations / Plugins（插件）**，点进 **Gemini娘 · 全套星穹宇宙 (Gemini-Chan Universe)**。
2. 在 **Themes** 里挑一套喜欢的主题，点击 **Apply（应用）**。
3. 打开 **New chat（新对话）** 看动态首页；随时可以在 **Settings → Appearance → Preset** 切换预设，或切回 `Default`。

> 如果刚装完插件列表里还没看到，刷新或重启一次 Antigravity 即可。

## 16 套主题一览（9 动态 + 7 静态省电）

| 主题名称 | 深/浅色 | 首页效果 | 聊天区效果 |
| --- | --- | --- | --- |
| **全息星穹指挥舱** | 深色 | 星轨雷达环、水平扫描线与全息微闪烁（SVG，跟随减少动画设置） | 干净无角标背景 + 输入框上方 **11 帧 Q 版奔跑桌宠与全息飘雪**（无侧边轨） |
| **双子剧场微缩生态** | 深色 | Q 版 Gemini 娘抛星、打字、奔跑、欢呼循环剧场（SVG，跟随减少动画设置） | 干净无角标背景 + 输入框上方 **11 帧 Q 版奔跑桌宠与像素雪花**（无侧边轨） |
| **彩虹晴空露台** | 浅色 | 晴空露台完整坐姿眨眼饮茶动态壁纸（`1280×800` 16:10 满屏 Animated WebP，108 帧往返闭环） | 全屏低透明度动态背景（`0.3`）+ 输入框上方 **11 帧 Q 版桌宠与樱花花瓣**（无侧边轨） |
| **彩虹晴空露台 · 静态省电** | 浅色 | 晴空露台完整坐姿静态帧（`52.8 KiB`，省电/防晕动） | 低透明度立绘（`16%`）+ 棱镜细光边轨（SVG 跟随减少动画设置） |
| **星穹观测站** | 深色 | **11.0s 16 fps 全程连续光流丝滑壁纸**（`1280×800` 16:10，176 帧，5 张微距关键帧间距 `<= 17.3 px`）：柔和眨眼 → 转头观星 + 流星 #1 + 抖猫耳 → 端杯轻啜 → 闭眼腮红 `^_^` 微笑 + 脚尖双击打节拍 + 流星 #2 + 随杯沿飘动的实时热气（帧间 `med MAE=0.25, max=1.04`） | 全屏低透明度动态背景（`0.3`）+ 输入框上方 **11 帧 Q 版桌宠与冬日飘雪**（无侧边轨） |
| **星穹观测站 · 静态省电** | 深色 | 星穹观测站完整坐姿静态帧（`48.4 KiB`，省电/防晕动） | 低透明度立绘（`15%`）+ 经纬星点边轨（SVG 跟随减少动画设置） |
| **超频律动舱** | 深色 | 全幅宇宙星云网格 + 蓝紫星轨漩涡 + 烟花欢呼 + 黑胶唱片动态壁纸（`1280×720`，105 帧 @ 16 fps，人脸对齐 + 双向光流无重影闭环） | 全屏低透明度动态背景（`0.22`）+ 输入框上方 **11 帧 Q 版桌宠与星光飘雪**（无侧边轨） |
| **超频律动舱 · 静态省电** | 深色 | 超频律动舱静态帧（`36.7 KiB`，省电/防晕动） | 迷你唱片与 Q 版欢呼（`18%`）+ 律动能量轨（SVG 跟随减少动画设置） |
| **暮色雨窗咖啡馆** | 暖深色 | **30° 斜俯视左三分构图 · `8.0s` 软萌三幕剧 + 蒸汽爱心**（`1280×800`，128f @ 16 fps，`3.64 MiB`）：自然眨眼/书脊 3D 翻页/`ぴくぴく`抖耳 → 3D 转头伸手向拿铁 + 车灯扫光 + 黑猫呼吸 → **`^_^` 腮红 + 歪头贴掌 + `ぺたん`垂耳 + 飘浮蒸汽爱心**（`seam=0.71, p95=27.6 px`） | 全屏低透明度暖棕动态背景（`0.28`）+ 输入框上方 **11 帧 Q 版桌宠与咖啡馆暖金散景**（无侧边轨） |
| **暮色雨窗咖啡馆 · 静态省电** | 暖深色 | 咖啡馆静态帧（`68.9 KiB`，省电/防晕动） | 低透明度静态背景（`0.18`）+ 琥珀雨丝细轨（SVG 跟随减少动画设置） |
| **落日海滨电车** | 暮紫深色 | **低机位一点透视纵深回眸 · `8.0s` 稳固站姿 + 耳机 `♪♫`**（`1280×800`，128f @ 16 fps，`3.75 MiB`）：**巡航波光/晚霞云层/飞掠电线杆光影** + 8 个吊环摆动 + **地面稳固站姿微晃** + 柔顺海风发丝/裙摆 + **`^_^` 腮红歪头律动 + 飘浮音符 `♪♫`**（`p95=52.1 px`） | 全屏低透明度暮紫动态背景（`0.24`）+ 输入框上方 **11 帧 Q 版桌宠与星光微粒**（无侧边轨） |
| **落日海滨电车 · 静态省电** | 暮紫深色 | 海滨电车静态帧（`80.4 KiB`，省电/防晕动） | 低透明度静态背景（`0.16`）+ 晚霞暮紫细轨（SVG 跟随减少动画设置） |
| **樱吹雪和风书斋** | 暖浅色 | **居中圆形 `丸窓` 对称留白 · `8.0s` 去白边接花 + 灵动踢腿**（`1280×800`，128f @ 16 fps，`3.24 MiB`）：**专注接花时小腿微停** + 独立右臂轻托主角樱花瓣并化作 6 瓣旋风 → **`^_^` 腮红 + `ぺたん`垂耳 + 欢快双腿交替晃踢**（含实时墙影，`seam=0.87, p95=25.3 px`） | 全屏低透明度暖米纸动态背景（`0.26`）+ 输入框上方 **11 帧 Q 版桌宠与樱花花瓣**（无侧边轨） |
| **樱吹雪和风书斋 · 静态省电** | 暖浅色 | 和风书斋静态帧（`54.9 KiB`，省电/防晕动） | 低透明度静态背景（`0.16`）+ 障子樱瓣细轨（SVG 跟随减少动画设置） |
| **赛博霓虹雨夜天台** | 赛博深色 | **20° 低角仰拍左侧全息透明伞 · `8.0s` 柔顺风暴 + 划星轨**（`1024×640`，112f @ 14 fps，`3.10 MiB`）：**顺滑袖口独立右臂指尖绘出青粉双子座星轨与旋转星盘 HUD** + 仰望闪烁瞳光 + 柔顺发丝风衣波纹 + **`^_^` 腮红歪头微笑**（等效 `p95=33.4 px`） | 全屏低透明度青黑动态背景（`0.26`）+ 输入框上方 **11 帧 Q 版桌宠与全息微粒**（无侧边轨） |
| **赛博霓虹雨夜天台 · 静态省电** | 赛博深色 | 赛博雨夜天台静态帧（`77.6 KiB`，省电/防晕动） | 低透明度静态背景（`0.16`）+ 青粉霓虹细轨（SVG 跟随减少动画设置） |

9 套动态主视觉首页与聊天区总览：

![9 套动态首页总览](docs/preview-home.png)

![9 套动态聊天区总览](docs/preview-chat.png)

## 常见问题

- **为什么不用 `npx` 安装？** `npx` 需要先装 Node.js，很多非开发用户没有这个环境；发一句话给 Antigravity 自动安装或跑一行免依赖脚本，零前置门槛。
- **一键脚本安全吗？** [install.sh](install.sh) 与 [install.ps1](install.ps1) 完全开源，**仅写入** `~/.gemini/config/plugins/antigravity-gemini-chan-universe`（Windows 为 `%USERPROFILE%\.gemini\config\plugins\antigravity-gemini-chan-universe`），不改系统配置、不收集或上报任何数据；覆盖前会先校验压缩包完整性。详见 [SECURITY.md](SECURITY.md)。
- **我开启了系统「减少动画」或用笔记本电池模式怎么办？** `01`、`02` 和所有聊天区 SVG 都原生遵循 `prefers-reduced-motion: reduce`；三套动态 WebP 首页不受 CSS 媒体查询控制，因此单独提供了 **「静态省电」** 预设，在 **Themes** 里一键切换即可。
- **怎么更新到最新版本？** 再执行一遍安装命令（会提示「已从 v旧版本 更新到 v新版本」），或再发一次方式一的提示词给 AI。
- **怎么彻底卸载？** 执行上面的卸载命令（或手动删除插件目录），再在 **Settings → Appearance → Preset** 切回 `Default`。
- **网络下载慢或打不开 `raw.githubusercontent.com` 怎么办？** 打开 [Releases 页面](https://github.com/thorzhu/antigravity-gemini-chan-universe/releases/latest)下载**纯净运行时 ZIP**（当前打包约 `23.80 MiB` / 56 个文件，不含源图与文档），解压到 `~/.gemini/config/plugins/antigravity-gemini-chan-universe`（Windows 为 `%USERPROFILE%\.gemini\config\plugins\antigravity-gemini-chan-universe`），然后重启 Antigravity。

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
python3 scripts/extract_chibi_frames.py      # 从 2×2 Q 版图集扣出透明单帧
python3 scripts/rebuild_chibi_sheet.py       # 无损重建 4 等分 Q 版 sprite sheet
python3 scripts/build_theme.py               # 重新生成 SVG、7 张静态 WebP 与 16 套主题 JSON
python3 scripts/build_column_pets.py         # 生成 9 套输入框上方 11 帧 Q 版桌宠与飘雪/樱花/咖啡馆/全息 SVG
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_v2_scenes_live.py    # 由 assets/05..08-*-base.jpg 合成 4 套 8.0s 三幕剧 2.5D Live2D+刚体肢体动态壁纸
python3 scripts/build_video_wallpapers.py \
  --day-night-video <day-night.mp4> \
  --overclock-video <overclock.mp4>          # 原始视频未随仓库分发；可用自备视频复现 03a/03b/04
uv run --with pillow --with numpy --with opencv-python-headless \
  python3 scripts/upgrade_overclock_home.py --video <overclock.mp4>
                                             # 将 04 合成至宇宙星云舞台并用 ECC+DIS 消除循环重影
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_night_observatory_live.py
                                             # 由 assets/night-keyframes/ 合成 03b 11.0s 16fps 全程连续光流壁纸
```

> `marketplace/marketplace.json` 已按官方目录格式准备并用于后续 Marketplace 提交校验；当前 `agy` CLI 尚未提供添加自定义市场命令，请仍使用上方安装方式。

### 技术参数与预设 ID

| Theme ID | Mode | Home wallpaper | Chat corner opacity | `chatColumn` rail motif |
| --- | --- | --- | --- | --- |
| `01-gemini-hologram-dark` | Dark | `assets/01-hologram-home.svg` (173.6 KiB) | None (clean corner) | Holo snow + 11-frame Q-chibi runner (`01-hologram-column-pet.svg`, 131.3 KiB, no side rails) |
| `02-gemini-twin-theater-dark` | Dark | `assets/02-twin-theater-home.svg` (180.3 KiB) | None (clean corner) | Pixel snow + 11-frame Q-chibi runner (`02-twin-theater-column-pet.svg`, 131.5 KiB, no side rails) |
| `03a-gemini-day-terrace-light` | Light | `assets/03a-day-terrace-home.webp` (1.55 MiB, 108 frames @ 16 fps, 1280x800) | Full-bleed `03a-day-terrace-home.webp` (`opacity: 0.3`) | Sakura petals + 11-frame Q-chibi runner (`03a-day-terrace-column-pet.svg`, 131.7 KiB, no side rails) |
| `03a-gemini-day-terrace-light-static` | Light | `assets/03a-day-terrace-home-static.webp` (52.8 KiB, static) | 16% right portrait (SVG) | Soft prism hairline rail with rising diamond glints (`03a-day-terrace-column.svg`) |
| `03b-gemini-night-observatory-dark` | Dark | `assets/03b-night-observatory-home.webp` (3.40 MiB, 176 frames @ 16 fps, 1280x800) | Full-bleed `03b-night-observatory-home.webp` (`opacity: 0.3`) | Winter snow + 11-frame Q-chibi runner (`03b-night-observatory-column-pet.svg`, 131.9 KiB, no side rails) |
| `03b-gemini-night-observatory-dark-static` | Dark | `assets/03b-night-observatory-home-static.webp` (48.4 KiB, static) | 15% right portrait (SVG) | Astronomical meridian tick rail with twinkling stars (`03b-night-observatory-column.svg`) |
| `04-gemini-overclock-dark` | Dark | `assets/04-overclock-home.webp` (2.97 MiB, 105 frames @ 16 fps, 1280x720) | Full-bleed `04-overclock-home.webp` (`opacity: 0.22`) | Starlight snow + 11-frame Q-chibi runner (`04-overclock-column-pet.svg`, 131.3 KiB, no side rails) |
| `04-gemini-overclock-dark-static` | Dark | `assets/04-overclock-home-static.webp` (36.7 KiB, static) | 18% mini vinyl plus chibi (SVG) | Dual-color energy conduit with rhythm ticks (`04-overclock-column.svg`) |
| `05-gemini-rainy-cafe-dark` | Warm Dark | `assets/05-rainy-cafe-home.webp` (3.64 MiB, 128f @ 16 fps, 1280x800) | Full-bleed `05-rainy-cafe-home.webp` (`opacity: 0.28`) | Warm amber bokeh + 11-frame Q-chibi runner (`05-rainy-cafe-column-pet.svg`, 131.5 KiB) |
| `05-gemini-rainy-cafe-dark-static` | Warm Dark | `assets/05-rainy-cafe-home-static.webp` (68.9 KiB, static) | `05-rainy-cafe-home-static.webp` (`opacity: 0.18`) | Amber rain-streak rail (`05-rainy-cafe-column.svg`, 1.9 KiB) |
| `06-gemini-sunset-train-dark` | Dusk Dark | `assets/06-sunset-train-home.webp` (3.75 MiB, 128f @ 16 fps, 1280x800) | Full-bleed `06-sunset-train-home.webp` (`opacity: 0.24`) | Starlight sparkles + 11-frame Q-chibi runner (`06-sunset-train-column-pet.svg`, 131.3 KiB) |
| `06-gemini-sunset-train-dark-static` | Dusk Dark | `assets/06-sunset-train-home-static.webp` (80.4 KiB, static) | `06-sunset-train-home-static.webp` (`opacity: 0.16`) | Coral-violet dusk rail (`06-sunset-train-column.svg`, 2.2 KiB) |
| `07-gemini-sakura-study-light` | Warm Light | `assets/07-sakura-study-home.webp` (3.24 MiB, 128f @ 16 fps, 1280x800) | Full-bleed `07-sakura-study-home.webp` (`opacity: 0.26`) | Sakura petals + 11-frame Q-chibi runner (`07-sakura-study-column-pet.svg`, 131.7 KiB) |
| `07-gemini-sakura-study-light-static` | Warm Light | `assets/07-sakura-study-home-static.webp` (54.9 KiB, static) | `07-sakura-study-home-static.webp` (`opacity: 0.16`) | Shoji sakura petal rail (`07-sakura-study-column.svg`, 2.2 KiB) |
| `08-gemini-cyber-rain-dark` | Cyber Dark | `assets/08-cyber-rain-home.webp` (3.10 MiB, 112f @ 14 fps, 1024x640) | Full-bleed `08-cyber-rain-home.webp` (`opacity: 0.26`) | Holo cyan/pink particles + 11-frame Q-chibi runner (`08-cyber-rain-column-pet.svg`, 131.3 KiB) |
| `08-gemini-cyber-rain-dark-static` | Cyber Dark | `assets/08-cyber-rain-home-static.webp` (77.6 KiB, static) | `08-cyber-rain-home-static.webp` (`opacity: 0.16`) | Cyan/magenta neon rain rail (`08-cyber-rain-column.svg`, 2.3 KiB) |

Home Animated WebPs (`03a` `1280×800` @ `16 fps`, 108f ping-pong; `03b` `1280×800` @ `16 fps`, 176f q=`78` 5-pose continuous bidirectional DIS optical flow with `max MAE=1.04`; `04` `1280×720` @ `16 fps`, 105f q=`82` cosmic stage with ECC+DIS loop bridge) all run with `Loop Count: 0` and zero double-head/double-mug ghosting. Presets `03a`, `03b`, and `04` reuse those same full-bleed WebPs in `wallpapers.chat` with tuned low opacity (`0.3` / `0.3` / `0.22`) so the entire seated scene appears edge-to-edge without the Home fade mask while keeping code readable (`01`/`02` keep clean corners). Dynamic `chatColumn` pet SVGs (`*-column-pet.svg`) embed an 11-frame Q-chibi sprite strip (4-frame alternating run stride, blink idle, crouch anticipation, cheer jump, 2-frame typing, star toss) + pure-CSS falling snow/petals anchored above the default single-line composer border with no side rails; `-static` themes remain on minimal `*-column.svg` rails with subtle static corner SVGs. All wallpaper SVGs include `@media (prefers-reduced-motion: reduce)` fallbacks and keep the central Chat code reading area unobstructed.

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
  plugin.json                 # Antigravity plugin manifest (v0.3.3)
  themes/                     # 16 theme preset JSON files (9 animated + 7 static)
  assets/
    logo.svg                  # Plugin icon
    *.svg                     # 17 animated Home, Chat, and chatColumn SVGs (incl. 5 composer-top pet SVGs)
    *-home.webp               # 3 looping Animated WebP Home wallpapers
    *-home-static.webp        # 3 frame-1 still WebPs for static power-saving presets
    *.png                     # Source transparent portrait and sprite sheet PNGs
    03a-day-terrace-base.jpg  # Clean UI-free 16:10 Day Terrace base plate
    03b-night-observatory-base.jpg # Clean UI-free 16:10 Night Observatory base plate
    chibi-frames/             # Individual transparent Q-chibi action & run-stride PNG frames
    night-keyframes/          # 5 ultra-tight aligned 540x536 Night Observatory pose WebPs (<=17.3 px flow)
    v2-keyframes/             # 8 ECC affine-aligned ROI pose WebPs for 05-08 (<=14.6 px flow)
  scripts/
    build_theme.py            # Reproducible SVG, static WebP, and 16-theme generator
    build_column_pets.py      # 9 composer-top 11-frame Q-chibi + ambient particle chatColumn SVGs
    build_v2_scenes_live.py   # 8.0s 3-act 2.5D Live2D + rigid limbs + DIS WebP generator (05-08)
    extract_chibi_frames.py   # Clean chroma-key extractor for 2x2 chibi sprite sheets
    build_chat_webps.py       # Optional generator for removed corner Chat WebPs
    build_video_wallpapers.py # Reproducible 3-video Animated WebP pipeline
    build_night_observatory_live.py # 11.0s 16fps Night Observatory continuous DIS optical-flow compositor
    upgrade_overclock_home.py # Full-bleed cosmic stage + ECC/DIS loop bridge for 04 WebP
    rebuild_chibi_sheet.py    # Lossless 4-equal-cell chibi sprite sheet builder
    video_to_webp.py          # General MP4 -> looping <=4 MiB WebP converter
    validate_plugin.py        # Portable schema, SVG, WebP, and WCAG AA validator
    build_release.py          # Deterministic runtime-only release ZIP packager
    init_template.py          # Scaffold CLI after clicking 'Use this template'
  site/
    index.html                # GitHub Pages interactive 16-preset live playground
  marketplace/
    marketplace.json          # Catalog metadata prepared for Marketplace submission
  docs/
    GUIDE.md                  # Complete authoring guide (English)
    GUIDE.zh-CN.md            # Complete authoring guide (Chinese)
    preview-home.png          # 9-preset animated Home preview sheet (3x3)
    preview-chat.png          # 9-preset animated Chat plus chatColumn preview sheet (3x3)
    preview-webp-frames.png   # Keyframe audit sheet for the 7 Animated WebP assets (7x4)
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
