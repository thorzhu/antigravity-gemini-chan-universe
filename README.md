# Gemini娘 · 全套星穹宇宙 (Gemini-Chan Universe)

中文 | [English](README.en.md)

[![CI](https://github.com/thorzhu/antigravity-gemini-chan-universe/actions/workflows/ci.yml/badge.svg)](https://github.com/thorzhu/antigravity-gemini-chan-universe/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/thorzhu/antigravity-gemini-chan-universe)](https://github.com/thorzhu/antigravity-gemini-chan-universe/releases/latest)
[![Code License: MIT](https://img.shields.io/badge/code-MIT-5561E0.svg)](LICENSE)
[![Assets License: CC BY-NC 4.0](https://img.shields.io/badge/assets-CC%20BY--NC%204.0-FF66A8.svg)](ASSETS-LICENSE.md)

Google Antigravity 的开源自定义动态主题插件（**`32 / 32` 满额典藏版 · `v0.9.0`**）：内置 **17 套统一 `1280×800`、`20–30 fps` 的全量 Animated WebP 动态预设 + 15 套静态省电预设（共 32 套）**——含 `01`/`02` `30 fps` 精修镜头、`03a` 单向无缝 `24 fps` 晴空露台、`04` 统一 `1280×800 @ 24 fps` 宇宙舞台以及 `03b`/`05–16` 高锐度轮廓光无重影闭环 2.5D Live2D / 连续光流动态壁纸；全部 17 套动态预设聊天区均搭载 **150 帧 `30 fps` 透明坐姿打字桌宠伴侣**（支持系统减少动画自动切静态首帧），全量通过 WCAG AA 高对比度护眼校验、不挡代码。

> 已测试版本：Antigravity 桌面端 `2.42.0` / `agy` CLI `1.5.30` · 🌐 [在线试穿全部 32 套主题](https://thorzhu.github.io/antigravity-gemini-chan-universe/) · 📖 [中文制作指南](docs/GUIDE.zh-CN.md)

**网页试穿 · [追星桌宠](https://thorzhu.github.io/antigravity-gemini-chan-universe/#orbit)**：输入文字、模拟提问，试试中途停止或连续提问。页面只播放本地示例，不向模型发送内容。它不会为客户端安装监听器。见[离线预览、事件接口与测试](docs/COMPANION.md)。

## 效果预览

以下 17 张无重影闭环动态壁纸可在 GitHub 页面直接播放：

| 全息星穹指挥舱（深色 · 30fps） | 双子剧场微缩生态（深色 · 30fps） | 超频律动舱（深色） |
| --- | --- | --- |
| ![全息星穹指挥舱动态壁纸](assets/01-hologram-home.webp) | ![双子剧场微缩生态动态壁纸](assets/02-twin-theater-home.webp) | ![超频律动舱动态壁纸](assets/04-overclock-home.webp) |

| 彩虹晴空露台（浅色） | 星穹观测站（深色） | 暮色雨窗咖啡馆（暖深色） |
| --- | --- | --- |
| ![彩虹晴空露台动态壁纸](assets/03a-day-terrace-home.webp) | ![星穹观测站动态壁纸](assets/03b-night-observatory-home.webp) | ![暮色雨窗咖啡馆动态壁纸](assets/05-rainy-cafe-home.webp) |

| 落日海滨电车（暮紫深色） | 樱吹雪和风书斋（暖浅色） | 赛博霓虹雨夜天台（赛博深色） |
| --- | --- | --- |
| ![落日海滨电车动态壁纸](assets/06-sunset-train-home.webp) | ![樱吹雪和风书斋动态壁纸](assets/07-sakura-study-home.webp) | ![赛博霓虹雨夜天台动态壁纸](assets/08-cyber-rain-home.webp) |

| 蜜桃晨光赖床（暖浅色） | 微醺丝绒床畔（暗紫深色） | 香槟暮夜梳妆镜（琥珀深色） |
| --- | --- | --- |
| ![蜜桃晨光赖床动态壁纸](assets/09-morning-bed-home.webp) | ![微醺丝绒床畔动态壁纸](assets/10-velvet-boudoir-home.webp) | ![香槟暮夜梳妆镜动态壁纸](assets/11-vanity-mirror-home.webp) |

| 霓虹纱帐夜猫窝（星纱深色） | 欧式玫瑰泡泡浴（珍珠浅色） | 秘境月夜露天温泉（翡翠深色） |
| --- | --- | --- |
| ![霓虹纱帐夜猫窝动态壁纸](assets/12-gamer-canopy-home.webp) | ![欧式玫瑰泡泡浴动态壁纸](assets/13-rose-bubble-bath-home.webp) | ![秘境月夜露天温泉动态壁纸](assets/14-moonlit-onsen-home.webp) |

| 高空赛博霓虹浴池（紫青深色） | 蒸汽雾镜浴后画心（双色深色） |  |
| --- | --- | --- |
| ![高空赛博霓虹浴池动态壁纸](assets/15-penthouse-neon-spa-home.webp) | ![蒸汽雾镜浴后画心动态壁纸](assets/16-steamy-mirror-home.webp) |  |

## 安装（小白直接看这里）

**不需要 Git，也不需要 Node.js / `npx`。** 选下面任意一种方式即可。

### 方式一（最推荐）：发一句话让 Antigravity 帮你装

点击下面代码块右上角的**复制**按钮，直接粘贴发给 Antigravity 对话框就行：

```text
请帮我安装 Antigravity 主题插件 https://github.com/thorzhu/antigravity-gemini-chan-universe ：
按仓库 README 的标准安装指令把插件装好（仅安装 plugin.json、themes/、assets/*.svg 与 *.webp、README.md、LICENSE、ASSETS-LICENSE.md），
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
2. If copying files manually instead of running the script, copy **only** `plugin.json`, `themes/` (32 `.json` files), top-level runtime `assets/*.svg` and `assets/*.webp` (68 files; skip `*.png`, `*-base.jpg`, `chibi-frames/`, and `*-keyframes/`), `README.md`, `LICENSE`, and `ASSETS-LICENSE.md` (104 files total) into `~/.gemini/config/plugins/antigravity-gemini-chan-universe` (Windows: `%USERPROFILE%\.gemini\config\plugins\antigravity-gemini-chan-universe`). Do **not** copy `docs/`, `scripts/`, `marketplace/`, or `.git/` into the plugin directory.
3. Verify `plugin.json`, `themes/` (32 `.json` files), and `assets/` (68 `.svg`/`.webp` files) exist in the target directory. If `agy` is available, `agy plugin list` should show `antigravity-gemini-chan-universe`.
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

> 如需锁定某个发布版本（如 `v0.9.0`），可加 `--ref v0.9.0`（Windows 加 `-Ref v0.9.0`）或直接到 [Releases 页面](https://github.com/thorzhu/antigravity-gemini-chan-universe/releases/latest)下载纯净运行时 ZIP。

## 装完怎么切换主题（3 步）

1. 打开 Antigravity 左侧 **Customizations / Plugins（插件）**，点进 **Gemini娘 · 全套星穹宇宙 (Gemini-Chan Universe)**。
2. 在 **Themes** 里挑一套喜欢的主题，点击 **Apply（应用）**。
3. 打开 **New chat（新对话）** 看动态首页；随时可以在 **Settings → Appearance → Preset** 切换预设，或切回 `Default`。

> 如果刚装完插件列表里还没看到，刷新或重启一次 Antigravity 即可。

## 32/32 套主题一览（17 动态 + 15 静态省电）

| 主题名称 | 深/浅色 | 首页效果 | 聊天区效果 |
| --- | --- | --- | --- |
| **全息星穹指挥舱** | 深色 | `6.0s` 全身托星动态壁纸（`1280×800`，180f @ 30 fps，`3.92 MiB`）：可灵 4.5 + RIFE 4.6 精修，发丝/宽袖/飘带随动作自然回落（首页不随系统减少动画自动停止） | 低透明度全屏动态背景（`0.24`）+ 输入框上方 150 帧 `30 fps` 透明坐姿打字桌宠（减少动画切静态首帧）与全息飘雪 |
| **双子剧场微缩生态** | 深色 | `6.0s` 双人抛星接力动态壁纸（`1280×800`，180f @ 30 fps，`3.54 MiB`）：站姿抛星、坐姿接弹与起跳接星（首页不随系统减少动画自动停止） | 低透明度全屏动态背景（`0.24`）+ 输入框上方 150 帧 `30 fps` 透明坐姿打字桌宠（减少动画切静态首帧）与像素雪花 |
| **彩虹晴空露台** | 浅色 | 晴空露台单向无缝循环眨眼饮茶动态壁纸（`1280×800`，124f @ 24 fps，`5.17s`，`3.73 MiB`）：流云、彩虹丁达尔光束、棱镜散景与暖阳轮廓光 | 低透明度全屏动态背景（`0.3`）+ 150 帧 `30 fps` 坐姿桌宠与樱花花瓣 |
| **彩虹晴空露台 · 静态省电** | 浅色 | 晴空露台静态帧（`85.4 KiB`，省电/防晕动） | 低透明度角落立绘（`16%`）+ 棱镜细光边轨（SVG 跟随减少动画设置） |
| **星穹观测站** | 深色 | `7.5s` 连续光流丝滑壁纸（`1280×800`，180f @ 24 fps，`3.50 MiB`）：星座连线脉动、流星触发青金轮廓光、琥珀杯口反光、眨眼端杯 `^_^` 腮红微笑 + 脚尖打节拍 + 实时热气 | 低透明度全屏动态背景（`0.3`）+ 150 帧 `30 fps` 坐姿桌宠与冬日飘雪 |
| **星穹观测站 · 静态省电** | 深色 | 星穹观测站静态帧（`43.0 KiB`，省电/防晕动） | 低透明度角落立绘（`15%`）+ 经纬星点边轨（SVG 跟随减少动画设置） |
| **超频律动舱** | 深色 | 统一 `1280×800` 宇宙星云舞台（`6.0s`，144f @ 24 fps，`3.42 MiB`）：静态深靛星云 + 双倍超采地平线网格 + 双轨道星彗 + 唱片声波涟漪 + 节拍频谱光晕与烟花欢呼 | 低透明度全屏动态背景（`0.22`）+ 150 帧 `30 fps` 坐姿桌宠与星光飘雪 |
| **超频律动舱 · 静态省电** | 深色 | 超频律动舱静态帧（`26.3 KiB`，省电/防晕动） | 迷你唱片与 Q 版欢呼（`18%`）+ 律动能量轨（SVG 跟随减少动画设置） |
| **暮色雨窗咖啡馆** | 暖深色 | 30° 斜俯视左三分构图 · `6.0s` 三幕剧（`1280×800`，144f @ 24 fps，`3.79 MiB`）：双向轮廓光、自然眨眼与抖耳 → 望向雨窗 + 车灯扫光 + 黑猫呼吸 → `^_^` 腮红歪头贴掌 + 飘浮蒸汽爱心 | 低透明度暖棕动态背景（`0.28`）+ 150 帧 `30 fps` 坐姿桌宠与咖啡馆暖金散景 |
| **暮色雨窗咖啡馆 · 静态省电** | 暖深色 | 咖啡馆静态帧（`65.2 KiB`，省电/防晕动） | 低透明度静态背景（`0.18`）+ 琥珀雨丝细轨（SVG 跟随减少动画设置） |
| **落日海滨电车** | 暮紫深色 | 低机位一点透视纵深回眸 · `6.0s`（`1280×800`，120f @ 20 fps，`3.64 MiB`）：过道光束、36 枚海面碎光与微尘、吊环摆动与轮廓光 → `^_^` 腮红歪头律动 + 飘浮音符 `♪♫` | 低透明度暮紫动态背景（`0.24`）+ 150 帧 `30 fps` 坐姿桌宠与星光微粒 |
| **落日海滨电车 · 静态省电** | 暮紫深色 | 海滨电车静态帧（`89.5 KiB`，省电/防晕动） | 低透明度静态背景（`0.16`）+ 晚霞暮紫细轨（SVG 跟随减少动画设置） |
| **樱吹雪和风书斋** | 暖浅色 | 居中圆形 `丸窓` 对称留白 · `6.0s`（`1280×800`，144f @ 24 fps，`3.60 MiB`）：高锐度线条与柔光轮廓、无残影闭合眨眼、专注接花瓣旋风 → `^_^` 腮红垂耳 + 膝下轻晃 | 低透明度暖米纸动态背景（`0.26`）+ 150 帧 `30 fps` 坐姿桌宠与樱花花瓣 |
| **樱吹雪和风书斋 · 静态省电** | 暖浅色 | 和风书斋静态帧（`50.7 KiB`，省电/防晕动） | 低透明度静态背景（`0.16`）+ 障子樱瓣细轨（SVG 跟随减少动画设置） |
| **赛博霓虹雨夜天台** | 赛博深色 | 20° 低角仰拍左侧全息透明伞 · `6.0s`（`1280×800`，120f @ 20 fps，`3.74 MiB`）：利落雨丝与涟漪、指尖青粉双子座星轨与旋转星盘 HUD、轮廓光 → `^_^` 腮红歪头微笑 | 低透明度青黑动态背景（`0.26`）+ 150 帧 `30 fps` 坐姿桌宠与全息微粒 |
| **赛博霓虹雨夜天台 · 静态省电** | 赛博深色 | 赛博雨夜天台静态帧（`114.0 KiB`，省电/防晕动） | 低透明度静态背景（`0.16`）+ 青粉霓虹细轨（SVG 跟随减少动画设置） |
| **蜜桃晨光赖床** | 暖浅色 | 35° 斜俯拍云朵床 · `6.0s`（`1280×800`，144f @ 24 fps，`3.81 MiB`）：阳光光柱碎星、困倦 `"o"` 哈欠伸懒腰 + `u_u` 安睡 `"z z"` 柔光与暖阳轮廓光 | 低透明度暖浅动态背景（`0.24`）+ 150 帧 `30 fps` 坐姿桌宠与樱花暖尘 |
| **蜜桃晨光赖床 · 静态省电** | 暖浅色 | 蜜桃晨光静态帧（`77.1 KiB`，省电/防晕动） | 低透明度静态背景（`0.16`）+ 桃粉晨光细轨（SVG 跟随减少动画设置） |
| **微醺丝绒床畔** | 暗紫深色 | 微仰仙女灯床沿景深 · `6.0s`（`1280×800`，144f @ 24 fps，`3.45 MiB`）：玫瑰香槟散景光晕、八字眉害羞回避搓缎带 + `> <` 抱猫冒气 `//` 与轮廓光 | 低透明度暗紫动态背景（`0.26`）+ 150 帧 `30 fps` 坐姿桌宠与星光微粒 |
| **微醺丝绒床畔 · 静态省电** | 暗紫深色 | 微醺丝绒静态帧（`67.2 KiB`，省电/防晕动） | 低透明度静态背景（`0.16`）+ 粉紫仙女灯细轨（SVG 跟随减少动画设置） |
| **香槟暮夜梳妆镜** | 琥珀深色 | 暖灯圆镜双焦构图 · `6.0s`（`1280×800`，144f @ 24 fps，`3.83 MiB`）：镜面斜向扫光、半垂眼帘抿笑抚发 + 长睫闭目香水星雾与暖金轮廓光 | 低透明度暖棕动态背景（`0.25`）+ 150 帧 `30 fps` 坐姿桌宠与暖金散景 |
| **香槟暮夜梳妆镜 · 静态省电** | 琥珀深色 | 香槟梳妆静态帧（`73.9 KiB`，省电/防晕动） | 低透明度静态背景（`0.16`）+ 琥珀流光细轨（SVG 跟随减少动画设置） |
| **霓虹纱帐夜猫窝** | 星纱深色 | 霓虹纱帐飘窗窝 · `6.0s`（`1280×800`，144f @ 24 fps，`3.75 MiB`）：掌机与霓虹双色轮廓光、城市散景微光、双流星与吐舌 `blep` 像素星爆 | 低透明度深靛动态背景（`0.27`）+ 150 帧 `30 fps` 坐姿桌宠与全息微粒 |
| **霓虹纱帐夜猫窝 · 静态省电** | 星纱深色 | 夜猫窝静态帧（`84.3 KiB`，省电/防晕动） | 低透明度静态背景（`0.16`）+ 星蓝莓粉细轨（SVG 跟随减少动画设置） |
| **欧式玫瑰泡泡浴** | 珍珠浅色 | 35° 俯拍爪足浴缸 · `6.0s`（`1280×800`，144f @ 24 fps，`3.57 MiB`）：水面焦散碎光与柔光轮廓、抬头 `"o"` 吹出虹彩泡流 → `:D` 开怀大笑 | 低透明度珍珠浅背景（`0.24`）+ 150 帧 `30 fps` 坐姿桌宠与樱花瓣 |
| **欧式玫瑰泡泡浴 · 静态省电** | 珍珠浅色 | 玫瑰泡泡浴静态帧（`93.2 KiB`，省电/防晕动） | 低透明度静态背景（`0.16`）+ 粉青气泡细轨（SVG 跟随减少动画设置） |
| **秘境月夜露天温泉** | 翡翠深色 | 日式秘境露天风吕 · `6.0s`（`1280×800`，120f @ 20 fps，`3.81 MiB`）：月光与石灯双色轮廓光、水面焦散弧与萤火尾迹、微醺叹息 → 望月惊叹 | 低透明度墨绿背景（`0.26`）+ 150 帧 `30 fps` 坐姿桌宠与翡翠微雪 |
| **秘境月夜露天温泉 · 静态省电** | 翡翠深色 | 月夜温泉静态帧（`82.0 KiB`，省电/防晕动） | 低透明度静态背景（`0.16`）+ 翡翠金月细轨（SVG 跟随减少动画设置） |
| **高空赛博霓虹浴池** | 紫青深色 | 60 层落地窗雨夜天际 · `6.0s`（`1280×800`，144f @ 24 fps，`3.86 MiB`）：泳池与霓虹双色轮廓光、窗玻璃散景珠与香槟气泡、小虎牙干杯 | 低透明度深靛背景（`0.26`）+ 150 帧 `30 fps` 坐姿桌宠与全息微粒 |
| **高空赛博霓虹浴池 · 静态省电** | 紫青深色 | 霓虹浴池静态帧（`79.3 KiB`，省电/防晕动） | 低透明度静态背景（`0.16`）+ 紫青霓虹细轨（SVG 跟随减少动画设置） |
| **蒸汽雾镜浴后画心** | 双色深色 | 暖珊瑚×冰蓝双色逆光 · `6.0s`（`1280×800`，144f @ 24 fps，`3.84 MiB`）：画心与淋浴双色轮廓光、水珠高光点、受惊 `"o"` 耸耳 → 温柔凝视 | 低透明度双色暗调背景（`0.26`）+ 150 帧 `30 fps` 坐姿桌宠与星光微粒 |
| **蒸汽雾镜浴后画心 · 静态省电** | 双色深色 | 蒸汽雾镜静态帧（`63.6 KiB`，省电/防晕动） | 低透明度静态背景（`0.16`）+ 珊瑚冰蓝细轨（SVG 跟随减少动画设置） |

17 套动态主视觉首页与聊天区总览：

![17 套动态首页总览](docs/preview-home.png)

![17 套动态聊天区总览](docs/preview-chat.png)

## 常见问题

- **为什么不用 `npx` 安装？** `npx` 需要先装 Node.js，很多非开发用户没有这个环境；发一句话给 Antigravity 自动安装或跑一行免依赖脚本，零前置门槛。
- **一键脚本安全吗？** [install.sh](install.sh) 与 [install.ps1](install.ps1) 完全开源，**仅写入** `~/.gemini/config/plugins/antigravity-gemini-chan-universe`（Windows 为 `%USERPROFILE%\.gemini\config\plugins\antigravity-gemini-chan-universe`），且仅复制运行时必需的 104 个文件（跳过源图、脚本与文档），不改系统配置、不收集或上报任何数据；覆盖前会先校验压缩包完整性。详见 [SECURITY.md](SECURITY.md)。
- **我开启了系统「减少动画」或用笔记本电池模式怎么办？** 全部 17 套聊天区输入桌宠及边轨 SVG 都原生遵循 `prefers-reduced-motion: reduce`（桌宠自动切换为 `pet-still.webp` 静态首帧）；17 套 Animated WebP 首页不受 CSS 媒体查询控制（受单插件 `32` 套上限限制，`01`/`02` 暂无 `-static` 变体），其余 15 套场景均配有成对的 **「静态省电」预设**，在 **Themes** 里一键切换即可。
- **怎么更新到最新版本？** 再执行一遍安装命令（会提示「已从 v旧版本 更新到 v新版本」），或再发一次方式一的提示词给 AI。
- **怎么彻底卸载？** 执行上面的卸载命令（或手动删除插件目录），再在 **Settings → Appearance → Preset** 切回 `Default`。
- **网络下载慢或打不开 `raw.githubusercontent.com` 怎么办？** 打开 [Releases 页面](https://github.com/thorzhu/antigravity-gemini-chan-universe/releases/latest)下载**纯净运行时 ZIP**（约 `72 MiB` / 104 个文件，不含源图与文档），解压到 `~/.gemini/config/plugins/antigravity-gemini-chan-universe`（Windows 为 `%USERPROFILE%\.gemini\config\plugins\antigravity-gemini-chan-universe`），然后重启 Antigravity。

## 版权与免责声明

- **代码、脚本、主题 JSON 与 SVG 结构/动画代码**：使用 [MIT License](LICENSE)。
- **角色立绘与动态视频素材**（`assets/*.png`、`assets/chibi-frames/*.png`、`assets/chibi-frames/*.webp`、`assets/*.webp`、SVG 内嵌角色位图及预览图）：使用 [CC BY-NC 4.0](ASSETS-LICENSE.md)（非商业署名共享，署名 `Gemini-Chan Universe by thorzhu`）。
- 角色立绘与动态视频素材由项目作者创作或使用 AI 工具生成；`01`/`02` 首页与坐姿输入桌宠由可灵 4.5 Preview 辅助角色动作、本地 [RIFE 4.6](https://github.com/nihui/rife-ncnn-vulkan/releases/tag/20221029) 补间合成。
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
python3 scripts/validate_plugin.py           # 校验 schema、零孤儿资源、SVG、WebP、WCAG AA 对比度
agy plugin validate --strict .               # Antigravity 官方插件严格校验
python3 scripts/build_release.py             # 生成确定性纯净运行时 ZIP 并输出 SHA-256
```

从源码重新生成产物：

```bash
python3 scripts/extract_chibi_frames.py      # 从 2×2 Q 版图集抠出透明单帧
python3 scripts/rebuild_chibi_sheet.py       # 无损重建 4 等分 Q 版 sprite sheet
python3 scripts/build_theme.py               # 重新生成 SVG、15 张静态 WebP 与 32 套主题 JSON
python3 scripts/build_column_pets.py         # 生成 17 套输入框上方 150 帧 30fps 坐姿桌宠与环境粒子 SVG
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_v2_scenes_live.py    # 由 assets/05..08-*-base.jpg 合成 6.0s 20–24fps 2.5D Live2D 动态壁纸
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_bedroom_scenes_live.py # 由 assets/09..12-*-base.jpg 合成卧室系列 24fps 动态壁纸
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_bathroom_scenes_live.py # 由 assets/13..16-*-base.jpg 合成浴室系列 20–24fps 动态壁纸
uv run --with pillow --with numpy --with opencv-python-headless \
  python3 scripts/build_day_terrace_live.py --video <day-night.mp4>
                                             # 将 03a 晴空露台合成为单向无缝 24fps 循环壁纸
python3 scripts/build_video_wallpapers.py \
  --day-night-video <day-night.mp4> \
  --overclock-video <overclock.mp4>          # 原始视频未随仓库分发；可用自备视频复现基础片段
uv run --with pillow --with numpy --with opencv-python-headless \
  python3 scripts/upgrade_overclock_home.py --video <overclock.mp4>
                                             # 将 04 合成至 1280×800 宇宙星云舞台并用 24fps ECC+DIS 消除循环重影
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_night_observatory_live.py
                                             # 由 assets/night-keyframes/ 合成 03b 7.5s 24fps 全程连续光流壁纸
```

> `marketplace/marketplace.json` 已按官方目录格式准备并用于后续 Marketplace 提交校验；当前 `agy` CLI 尚未提供添加自定义市场命令，请仍使用上方安装方式。

### 资源规格汇总

| 资源类别 | 数量 | 分辨率 / 帧率 / 时长 | 体积范围 | 说明 |
| --- | --- | --- | --- | --- |
| Animated WebP 首页/聊天壁纸 | 17 | 全部统一 `1280×800`、`Loop Count: 0`：`01`/`02` 180f @ 30 fps；`03a` 124f @ 24 fps；`03b` 180f @ 24 fps；`04`/`05`/`07`/`09–13`/`15`/`16` 144f @ 24 fps；`06`/`08`/`14` 120f @ 20 fps | `3.42–3.92 MiB` | 聊天区低透明度（`0.22–0.30`）复用，中央代码区无遮挡 |
| 静态省电帧 WebP (`*-home-static.webp`) | 15 | 与对应动态壁纸首帧一致 | `26.3–114.0 KiB` | 通过 `webpmux -get frame 1` 提取，供防晕动/省电场景使用 |
| 输入框上方 150 帧坐姿桌宠 SVG (`*-column-pet.svg`) | 17 | `xMidYMax meet` 自适应、`30 fps` | `476.3–476.8 KiB` | 全部动态预设共用，含环境粒子并遵循减少动画 |
| 静态双轨边轨 SVG (`*-column.svg`) | 15 | 左右窄条无根 `viewBox` | `1.9–2.6 KiB` | 仅供 `-static` 预设使用，任意窗口宽度不变形 |
| 静态角落立绘 SVG (`03a`/`03b`/`04-chat.svg`) | 3 | 矢量自适应 | `26.6–72.1 KiB` | 仅供经典 `-static` 预设使用 |

全部壁纸 SVG 均包含 `@media (prefers-reduced-motion: reduce)` 降级与 `.smil-live` 包裹保护，所有动态与静态预设的中央代码阅读区均保持干净高对比度。

![Animated WebP 关键帧抽查](docs/preview-webp-frames.png)

### 基准配色色值与 WCAG AA 对比度

下方列出旗舰深色/浅色基准色值（`01`/`02`/`03b*`/`04*` 与 `03a*`）；`05*`–`16*` 每套主题均配备与场景气氛匹配的独立配色，并全部由 `scripts/validate_plugin.py` 强制校验 WCAG AA（`>= 4.5:1`）。括号内对比度均相对于 `seeds.background` 计算（注释相对于 `seeds.sidebar`）。

| 令牌 | 旗舰深色基准 (`01`, `02`, `03b*`, `04*`) | 旗舰浅色基准 (`03a*`) | 用途 |
| --- | --- | --- | --- |
| `seeds.background` | `#0B0E1A` | `#F7F9FE` | 主背景底色 |
| `seeds.sidebar` | `#121629` | `#EEF2FB` | 侧边栏与代码块底色 |
| `seeds.card` | `#1A203A` | `#FFFFFF` | 卡片与输入框 |
| `seeds.border` / `cardBorder` | `#252E4D` | `#D5DDF0` | 细线与边框 |
| `seeds.foreground` | `#E8ECF8` (16.29:1) | `#1B223D` (14.85:1) | 主正文文字 |
| `seeds.primary` / `primaryForeground` | `#5561E0` / `#FFFFFF` (5.03:1) | `#4353D6` / `#FFFFFF` (6.09:1) | 主按钮与按钮文字 |
| `seeds.link` | `#8294FF` (6.99:1) | `#2855C7` (6.20:1) | 链接 |
| `seeds.codeForeground` | `#7DD3FC` (11.53:1) | `#006B8F` (5.70:1) | 行内代码 |
| `syntax.comment` | `#7B88A8` (5.06:1) | `#5C688A` (4.93:1) | 代码注释 |
| `syntax.keyword` | `#FF66A8` | `#C2186A` | 关键字 |
| `syntax.string` / `attrValue` | `#F2C96B` | `#8F5300` | 字符串 |
| `syntax.function` / `builtin` | `#7CA2FF` | `#2855C7` | 函数与内置符号 |
| `syntax.className` | `#C49BFF` | `#7338C2` | 类与类型 |
| `syntax.variable` / `property` / `attrName` | `#7DD3FC` | `#006B8F` | 变量与属性 |
| `syntax.number` / `constant` | `#FF9470` | `#B84414` | 数字与常量 |
| `syntax.regex` / `inserted` / `seeds.success` | `#5CE1B8` (11.83:1) | `#0A704E` (5.79:1) | 正则与成功态 |
| `syntax.tag` / `deleted` / `seeds.error` | `#FF6B8B` (7.08:1) | `#C92646` (5.18:1) | 标签与报错态 |

### 仓库目录结构

```text
antigravity-gemini-chan-universe/
  plugin.json                 # Antigravity 插件清单 (v0.9.0)
  themes/                     # 32/32 套预设 JSON（17 动态 + 15 静态）
  assets/
    logo.svg                  # 插件图标
    *.svg                     # 35 个聊天区边轨 / 角落 / 150 帧坐姿桌宠 SVG（含 logo.svg 共 36 个）
    *-home.webp               # 17 张闭环 Animated WebP 首页/聊天壁纸
    *-home-static.webp        # 15 张首帧静态省电 WebP
    *.png                     # 3 张透明源立绘与 Q 版图集（仅源码保留，不随安装复制）
    03a..16-*-base.jpg        # 14 张场景 16:10 基础底图（仅源码保留）
    chibi-frames/             # 12 张透明 Q 版动作单帧 PNG + pet.webp / pet-still.webp
    night-keyframes/          # 5 张星穹观测站对齐关键帧 WebP
    v2-keyframes/             # 8 张 05–08 场景对齐关键帧 WebP
    v3-keyframes/             # 12 张 09–12 卧室系列对齐关键帧 WebP
    v4-keyframes/             # 12 张 13–16 浴室系列对齐关键帧 WebP
  scripts/
    build_theme.py            # SVG、15 张静态 WebP 与 32 套主题 JSON 生成脚本
    build_column_pets.py      # 17 套输入框上方 150 帧 30fps 坐姿桌宠与环境粒子 SVG 生成脚本
    build_v2_scenes_live.py   # 05–08 场景 2.5D Live2D 动态壁纸合成脚本
    build_bedroom_scenes_live.py  # 09–12 卧室系列动态壁纸合成脚本
    build_bathroom_scenes_live.py # 13–16 浴室系列动态壁纸合成脚本
    build_day_terrace_live.py # 03a 单向无缝 24fps 晴空露台合成脚本
    build_night_observatory_live.py # 03b 7.5s 24fps 连续光流合成脚本
    build_video_wallpapers.py # 视频转 Animated WebP 流水线（基础片段）
    upgrade_overclock_home.py # 04 1280×800 宇宙舞台合成与 24fps ECC+DIS 循环桥接脚本
    extract_chibi_frames.py   # 2×2 Q 版图集抠图提取脚本
    rebuild_chibi_sheet.py    # 4 等分 Q 版 sprite sheet 无损重建脚本
    video_to_webp.py          # 通用 MP4 -> <=4 MiB 循环 WebP 转换器
    validate_plugin.py        # Schema、零孤儿资源、SVG、WebP 与 WCAG AA 校验器
    build_release.py          # 确定性纯净运行时 ZIP 打包器（104 个文件）
    init_template.py          # Use this template 一键脚手架重命名 CLI
  site/
    index.html                # GitHub Pages 在线 32 预设试穿页
  marketplace/
    marketplace.json          # 面向 Marketplace 的目录元数据（含 SHA-256 锁定）
  docs/
    GUIDE.md                  # 英文完整制作指南
    GUIDE.zh-CN.md            # 中文完整制作指南
    preview-home.png          # 17 套动态首页总览（4×5）
    preview-chat.png          # 17 套动态聊天区总览（4×5）
    preview-webp-frames.png   # 17 张 Animated WebP 关键帧抽查（17×4）
    social-preview.png        # 1280×640 GitHub / OpenGraph 社交预览图
  .github/
    dependabot.yml            # GitHub Actions 依赖周更
    workflows/ci.yml          # Linux、macOS (macos-15-intel)、Windows (pwsh + 5.1) CI
    workflows/release.yml     # 标签触发的 GitHub Release 自动发布
    workflows/pages.yml       # GitHub Pages 自动部署（含 social-preview.png）
    ISSUE_TEMPLATE/           # 覆盖全部 32 预设的 Bug 与新主题建议表单
    PULL_REQUEST_TEMPLATE.md  # PR 检查清单
  install.sh                  # macOS / Linux 一键安装/升级/卸载脚本
  install.ps1                 # Windows PowerShell 纯 ASCII 安装/升级/卸载脚本
  LICENSE                     # MIT License（代码与配置）
  ASSETS-LICENSE.md           # CC BY-NC 4.0（角色立绘与视频素材）
  CHANGELOG.md                # 版本更新记录
  CONTRIBUTING.md             # 贡献指南与平台硬性规则
  SECURITY.md                 # 安全策略与安装边界
  CODE_OF_CONDUCT.md          # 行为准则
  README.md / README.en.md    # 中英文自述文档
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
