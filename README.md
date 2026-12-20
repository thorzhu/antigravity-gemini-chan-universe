# Gemini-Chan Universe (Gemini娘 · 全套星穹宇宙)

An open-source Google Antigravity UI theme plugin with 5 switchable presets, 3 seamless `1280x720` Animated WebP Home wallpapers, 2 full-effect SVG Home wallpapers, and 5 dual-layer `chat` plus `chatColumn` reading overlays. All UI and Prism syntax colors pass WCAG AA (`>= 4.5:1`) contrast checks.

面向 Google Antigravity 的开源自定义主题插件。一个插件内提供 5 套可自由切换的预设，包含 3 套视频级 `1280x720` Animated WebP 实景动态首页壁纸、2 套纯声明式 SVG 特效首页壁纸，以及全套 `chat` 与 `chatColumn` 双层护眼阅读轨道。全部 UI 与 Prism 语法高亮色值均通过 WCAG AA（`>= 4.5:1`）对比度校验。

## Live previews

Animated WebP wallpapers play directly on GitHub.

| Preset 4 Overclock Rhythm Pod | Preset 3A Day Terrace (Light) | Preset 3B Night Observatory |
| --- | --- | --- |
| ![Overclock Animated WebP](assets/04-overclock-home.webp) | ![Day Terrace Animated WebP](assets/03a-day-terrace-home.webp) | ![Night Observatory Animated WebP](assets/03b-night-observatory-home.webp) |

All 5 Home wallpapers and all 5 dual-layer Chat plus `chatColumn` views appear below.

![Home contact sheet](docs/preview-home.png)

![Chat plus chatColumn contact sheet](docs/preview-chat.png)

![Animated WebP keyframe samples](docs/preview-webp-frames.png)

## Quick install

Pick one install method below.

### Method 1. Direct git clone (macOS and Linux)

```bash
git clone https://github.com/thorzhu/antigravity-gemini-chan-universe.git \
  ~/.gemini/config/plugins/antigravity-gemini-chan-universe
```

### Method 2. Run the installer script

On macOS or Linux, clone anywhere and run `install.sh`. The script copies only runtime plugin files (`plugin.json`, `themes/`, `assets/`, `README.md`, and `LICENSE`) into `~/.gemini/config/plugins/antigravity-gemini-chan-universe`.

```bash
git clone https://github.com/thorzhu/antigravity-gemini-chan-universe.git
cd antigravity-gemini-chan-universe
bash install.sh
```

On Windows PowerShell, run `install.ps1`.

```powershell
git clone https://github.com/thorzhu/antigravity-gemini-chan-universe.git
cd antigravity-gemini-chan-universe
pwsh -File install.ps1
```

### Activate a preset in Antigravity

1. Open **Customizations / Plugins** and select **Gemini娘 · 全套星穹宇宙 (Gemini-Chan Universe)**.
2. Open the **Themes** section and click **Apply** on any preset card.
3. Open **New chat** to preview the Home wallpaper, then open a conversation to preview `chat` and `chatColumn`.
4. Switch presets or revert to `Default` anytime under **Settings > Appearance > Preset**.
5. Refresh or restart Antigravity if the UI cache has not surfaced the new plugin directory yet.

## Included presets

| Theme ID | Display label | Mode | Home wallpaper | Chat corner opacity | `chatColumn` rail motif |
| --- | --- | --- | --- | --- | --- |
| `01-gemini-hologram-dark` | Gemini娘 · 全息星穹指挥舱 (Dark) | Dark | `assets/01-hologram-home.svg` (173.6 KiB) | 18% circular comms window | Flowing cyan and pink telemetry rail with SMIL bead |
| `02-gemini-twin-theater-dark` | Gemini娘 · 双子剧场微缩生态 (Dark) | Dark | `assets/02-twin-theater-home.svg` (180.3 KiB) | 25% typing chibi | Pixel PCB trace with flowing packet pulses |
| `03a-gemini-day-terrace-light` | Gemini娘 · 彩虹晴空露台 (Light) | Light | `assets/03a-day-terrace-home.webp` (1.22 MiB, 109 frames) | 16% right portrait | Soft prism hairline rail with rising diamond glints |
| `03b-gemini-night-observatory-dark` | Gemini娘 · 星穹观测站 (Dark) | Dark | `assets/03b-night-observatory-home.webp` (0.98 MiB, 56 frames) | 15% right portrait | Astronomical meridian tick rail with twinkling stars |
| `04-gemini-overclock-dark` | Gemini娘 · 超频律动舱 (Dark) | Dark | `assets/04-overclock-home.webp` (2.28 MiB, 112 frames) | 18% mini vinyl plus chibi | Dual-color energy conduit with rhythm ticks |

All 3 Animated WebP wallpapers run at `1280x720`, `16 fps`, quality `76`, and `Loop Count: 0`. All 12 wallpaper SVGs include `@media (prefers-reduced-motion: reduce)` fallbacks and keep the central Chat code reading area unobstructed (`centerNonZeroOver10 = 0` and `midPx = 0` verified in headless Chrome).

## Color tokens and contrast

Dark presets share one eye-friendly palette. Light preset `03a` uses a matched high-contrast daylight palette.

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

All listed ratios are computed against `seeds.background` unless noted.

## Repository layout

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
  install.sh                  # macOS and Linux installer
  install.ps1                 # Windows PowerShell installer
  LICENSE                     # MIT License
```

## Validate locally and read the full guide

Run the zero-dependency validator after editing any theme or asset.

```bash
python3 scripts/validate_plugin.py
```

Read [the complete theme authoring guide](docs/GUIDE.md) for platform limits, SVG 3D and SMIL recipes, undistorted `chatColumn` layout rules, and step-by-step instructions to turn your own video clips into `<= 4 MiB` Animated WebP wallpapers with `scripts/video_to_webp.py`.

## License

MIT License. See [LICENSE](LICENSE).
