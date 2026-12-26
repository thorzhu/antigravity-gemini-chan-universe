# Gemini-Chan Universe (Gemini娘 · 全套星穹宇宙)

[中文](README.md) | English

[![CI](https://github.com/thorzhu/antigravity-gemini-chan-universe/actions/workflows/ci.yml/badge.svg)](https://github.com/thorzhu/antigravity-gemini-chan-universe/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/thorzhu/antigravity-gemini-chan-universe)](https://github.com/thorzhu/antigravity-gemini-chan-universe/releases/latest)
[![Code License: MIT](https://img.shields.io/badge/code-MIT-5561E0.svg)](LICENSE)
[![Assets License: CC BY-NC 4.0](https://img.shields.io/badge/assets-CC%20BY--NC%204.0-FF66A8.svg)](ASSETS-LICENSE.md)

An open-source animated UI theme plugin for Google Antigravity with **9 animated presets plus 7 static power-saving variants (16 presets total)**, featuring 7 full-bleed ghost-free looping Animated WebP Home wallpapers (**`05`/`06`/`07`/`08` upgraded to 8.0s KyoAni spring-cushioned 3-act 2.5D Live2D + independent rigid child limbs + root-pivoted kemonomimi cat ears/ahoge + iris gaze/blush micro-acting + interactive props/parallax**, `03b` continuous 11.0s optical flow), 2 full-effect SVG Home wallpapers, **11-frame composer-top Q-chibi pets** in Chat, and unobstructed, WCAG AA high-contrast code views.

> Tested with: Antigravity desktop app `2.42.0` / `agy` CLI `1.5.30` · 🌐 [Try all 16 presets live](https://thorzhu.github.io/antigravity-gemini-chan-universe/) · 📖 [Authoring Guide (EN)](docs/GUIDE.md) / [中文](docs/GUIDE.zh-CN.md)

## Live previews

All 7 ghost-free looping Animated WebP wallpapers play directly on GitHub:

| Overclock Rhythm Pod (Dark) | Day Terrace (Light) | Night Observatory (Dark) |
| --- | --- | --- |
| ![Overclock Animated WebP](assets/04-overclock-home.webp) | ![Day Terrace Animated WebP](assets/03a-day-terrace-home.webp) | ![Night Observatory Animated WebP](assets/03b-night-observatory-home.webp) |

| Rainy Cafe Overhead (Warm Dark) | Sunset Coastal Train (Dusk Dark) | Sakura Marumado Study (Warm Light) |
| --- | --- | --- |
| ![Rainy Cafe Animated WebP](assets/05-rainy-cafe-home.webp) | ![Sunset Train Animated WebP](assets/06-sunset-train-home.webp) | ![Sakura Study Animated WebP](assets/07-sakura-study-home.webp) |

| Cyber Rain Rooftop (Cyber Dark) |
| --- |
| ![Cyber Rain Animated WebP](assets/08-cyber-rain-home.webp) |

## Install

**No Git and no Node.js / `npx` required.** Pick either option below.

### Option 1 (Recommended): Ask Antigravity to install it

Copy the prompt below and paste it directly into an Antigravity chat:

```text
Please install the Antigravity theme plugin from https://github.com/thorzhu/antigravity-gemini-chan-universe :
follow the repository README's standard install instructions (install only plugin.json, themes/, assets/, README.md, LICENSE, and ASSETS-LICENSE.md),
verify the installed files, and tell me how to apply a preset on the plugin page.
```

<details>
<summary>Standard instructions for AI agents</summary>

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
2. If copying files manually, copy **only** `plugin.json`, `themes/`, `assets/`, `README.md`, `LICENSE`, and `ASSETS-LICENSE.md` into `~/.gemini/config/plugins/antigravity-gemini-chan-universe` (Windows: `%USERPROFILE%\.gemini\config\plugins\antigravity-gemini-chan-universe`). Do **not** copy `docs/`, `scripts/`, `marketplace/`, or `.git/`.
3. Verify `plugin.json`, `themes/` (16 `.json` files), and `assets/` exist. If `agy` is available, `agy plugin list` should show `antigravity-gemini-chan-universe`.
4. Reply with `[Gemini娘 · 全套星穹宇宙 (Gemini-Chan Universe)](customization://antigravity-gemini-chan-universe)` and tell the user to open **Themes**, click **Apply**, and refresh or restart Antigravity if needed.

</details>

### Option 2: One-line installer

**macOS / Linux:**

```bash
curl -fsSL https://raw.githubusercontent.com/thorzhu/antigravity-gemini-chan-universe/main/install.sh | bash
```

**Windows (PowerShell):**

```powershell
irm https://raw.githubusercontent.com/thorzhu/antigravity-gemini-chan-universe/main/install.ps1 | iex
```

> Uninstall anytime:
> - macOS / Linux: `curl -fsSL https://raw.githubusercontent.com/thorzhu/antigravity-gemini-chan-universe/main/install.sh | bash -s -- --uninstall`
> - Windows PowerShell: `& ([scriptblock]::Create((irm 'https://raw.githubusercontent.com/thorzhu/antigravity-gemini-chan-universe/main/install.ps1'))) -Uninstall`

> To pin a release tag (for example `v0.3.3`), pass `--ref v0.3.3` or download the runtime-only ZIP from [Releases](https://github.com/thorzhu/antigravity-gemini-chan-universe/releases/latest).

## Activate a preset (3 steps)

1. Open **Customizations / Plugins** in Antigravity and select **Gemini娘 · 全套星穹宇宙 (Gemini-Chan Universe)**.
2. Open **Themes** and click **Apply** on any preset.
3. Open **New chat** to preview the Home wallpaper. Switch presets or revert to `Default` anytime under **Settings → Appearance → Preset**.

> Refresh or restart Antigravity if the plugin does not appear immediately.

## Included presets (16 total: 9 animated + 7 static)

| Preset ID | Mode | Home wallpaper | Chat & composer-top companion | Reduced motion / battery |
| --- | --- | --- | --- | --- |
| `01-gemini-hologram-dark` | Dark | Holographic radar rings & scanlines (SVG) | Clean corner + 11-frame composer-top Q-chibi runner & holo snow | Native `prefers-reduced-motion` |
| `02-gemini-twin-theater-dark` | Dark | 4-frame chibi sprite theater (SVG) | Clean corner + 11-frame composer-top Q-chibi runner & pixel snow | Native `prefers-reduced-motion` |
| `03a-gemini-day-terrace-light` | Light | `1280×800` 16:10 daylight terrace Animated WebP (`1.55 MiB`, 108f @ 16 fps, ping-pong) | Full-bleed WebP (`opacity: 0.3`) + 11-frame composer-top Q-chibi runner & sakura petals | Use `-static` variant below |
| `03a-gemini-day-terrace-light-static` | Light | Frame-1 still WebP (`52.8 KiB`) | Static corner SVG (`16%`) + prism rail (no composer pet) | Static Home + reduced-motion Chat |
| `03b-gemini-night-observatory-dark` | Dark | **`1280×800` 16:10 11.0s 16 fps continuous DIS loop** (`3.40 MiB`, 176f, `max MAE=1.04`): soft blink, stargaze + Meteor #1 + ear twitch, warm coffee sip nod, blissful `^_^` blush + toe-tap + Meteor #2, live mug-tracking steam | Full-bleed WebP (`opacity: 0.3`) + 11-frame composer-top Q-chibi runner & winter snow | Use `-static` variant below |
| `03b-gemini-night-observatory-dark-static` | Dark | Frame-1 still WebP (`48.4 KiB`) | Static corner SVG (`15%`) + meridian rail (no composer pet) | Static Home + reduced-motion Chat |
| `04-gemini-overclock-dark` | Dark | `1280×720` cosmic stage Animated WebP (`2.97 MiB`, 105f @ 16 fps): nebula, vortex, fireworks, vinyl, ECC+DIS ghost-free loop bridge | Full-bleed WebP (`opacity: 0.22`) + 11-frame composer-top Q-chibi runner & starlight snow | Use `-static` variant below |
| `04-gemini-overclock-dark-static` | Dark | Frame-1 still WebP (`36.7 KiB`) | Static corner SVG (`18%`) + energy conduit rail (no composer pet) | Static Home + reduced-motion Chat |
| `05-gemini-rainy-cafe-dark` | Warm Dark | **`1280×800` 30° overhead café · `8.0s` kawaii 3-act + steam-heart** (`3.64 MiB`, 128f @ 16 fps, `seam=0.71, p95=27.6 px`): relaxed blink + **3D book flip** + `piku` ear twitch → 3D head turn & reach to latte + headlight sweep → **`^_^` rosy blush + cheek-nuzzle + `petan` ears + steam-heart** | Full-bleed WebP (`opacity: 0.28`) + 11-frame Q-chibi runner & warm café bokeh | Use `-static` variant below |
| `05-gemini-rainy-cafe-dark-static` | Warm Dark | Frame-1 still WebP (`68.9 KiB`) | Static WebP (`opacity: 0.18`) + amber rain rail | Static Home + reduced-motion Chat |
| `06-gemini-sunset-train-dark` | Dusk Dark | **`1280×800` 1-pt corridor train · `8.0s` planted stance + `♪ ♫` groove** (`3.75 MiB`, 128f @ 16 fps, `p95=52.1 px`): **wave shimmer, clouds & passing utility poles**, 8 swaying straps, **planted floor stance** + silky breeze → **`^_^` rosy blush + `kashige` tilt + floating `♪ ♫`** | Full-bleed WebP (`opacity: 0.24`) + 11-frame Q-chibi runner & starlight sparkles | Use `-static` variant below |
| `06-gemini-sunset-train-dark-static` | Dusk Dark | Frame-1 still WebP (`80.4 KiB`) | Static WebP (`opacity: 0.16`) + dusk rail | Static Home + reduced-motion Chat |
| `07-gemini-sakura-study-light` | Warm Light | **`1280×800` circular `marumado` · `8.0s` halo-free catch + leg rhythm** (`3.24 MiB`, 128f @ 16 fps, `seam=0.87, p95=25.3 px`): **attentive leg pause** while catching hero petal → **6-petal burst + `^_^` rosy blush + `petan` ears + joyful bouncing leg kicks** (moving wall shadows) | Full-bleed WebP (`opacity: 0.26`) + 11-frame Q-chibi runner & sakura petals | Use `-static` variant below |
| `07-gemini-sakura-study-light-static` | Warm Light | Frame-1 still WebP (`54.9 KiB`) | Static WebP (`opacity: 0.16`) + shoji sakura rail | Static Home + reduced-motion Chat |
| `08-gemini-cyber-rain-dark` | Cyber Dark | **`1024×640` 20° low-angle cyber rooftop · `8.0s` silky storm + constellation** (`3.10 MiB`, 112f @ 14 fps, `1280-eq p95=33.4 px`): **clean-elbow sweeping forearm** drawing Gemini constellation + rotating astrolabe HUD + star-wonder gaze & sparkle + silky coat wave → **`^_^` rosy blush + `kashige` smile** | Full-bleed WebP (`opacity: 0.26`) + 11-frame Q-chibi runner & holo particles | Use `-static` variant below |
| `08-gemini-cyber-rain-dark-static` | Cyber Dark | Frame-1 still WebP (`77.6 KiB`) | Static WebP (`opacity: 0.16`) + cyan/magenta rail | Static Home + reduced-motion Chat |

![9-preset animated Home overview](docs/preview-home.png)

![9-preset animated Chat plus chatColumn overview](docs/preview-chat.png)

## FAQ

- **Why no `npx` installer?** `npx` requires Node.js. A one-sentence Antigravity prompt or a zero-dependency script works out of the box for everyone.
- **Are the scripts safe?** Both [install.sh](install.sh) and [install.ps1](install.ps1) are open source, write **only** to `~/.gemini/config/plugins/antigravity-gemini-chan-universe` (Windows: `%USERPROFILE%\.gemini\config\plugins\antigravity-gemini-chan-universe`), collect no telemetry, and verify archive contents before overwriting. See [SECURITY.md](SECURITY.md).
- **How do I update or uninstall?** Re-run the installer to update (it prints old and new versions). Use `--uninstall` / `-Uninstall` or delete the plugin folder to uninstall, then switch back to `Default`.
- **Download failed or slow?** Grab the runtime-only ZIP (~`23.80 MiB`, 56 files, no source PNGs or docs) from [Releases](https://github.com/thorzhu/antigravity-gemini-chan-universe/releases/latest), extract it to the plugin folder above, and restart Antigravity.

## License & Disclaimer

- **Code, scripts, theme JSONs, and SVG structure/animation code:** [MIT License](LICENSE).
- **Character artwork and video-derived visual assets** (`assets/*.png`, `assets/chibi-frames/*.png`, `assets/*.webp`, raster art embedded inside SVGs, and preview images): [CC BY-NC 4.0](ASSETS-LICENSE.md) (attribution: `Gemini-Chan Universe by thorzhu`, non-commercial use only).
- Character illustrations and animated video assets were created by the project author or generated with AI tools.
- Unofficial community/fan theme, not affiliated with or endorsed by Google. "Gemini" and "Antigravity" are trademarks of their respective owners.

## Contributing

Contributions are welcome, and you can click **Use this template** to build your own character theme:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [SECURITY.md](SECURITY.md)
- [CHANGELOG.md](CHANGELOG.md)

<details>
<summary>Developer docs (local validation, reproducible builds, color table, layout)</summary>

```bash
git clone https://github.com/thorzhu/antigravity-gemini-chan-universe.git
cd antigravity-gemini-chan-universe
bash install.sh                              # or pwsh -File install.ps1
python3 scripts/validate_plugin.py           # Schema, SVG, WebP, and WCAG AA validator
agy plugin validate --strict .               # Official Antigravity strict validator
python3 scripts/build_release.py             # Deterministic runtime-only ZIP + SHA-256
```

Regenerate artifacts from source:

```bash
python3 scripts/extract_chibi_frames.py      # Clean chroma-key extractor for 2x2 chibi sheets
python3 scripts/rebuild_chibi_sheet.py       # Lossless 4-equal-cell chibi sprite sheet
python3 scripts/build_theme.py               # SVGs, 7 static WebPs, and 16 theme JSONs
python3 scripts/build_column_pets.py         # 9 composer-top 11-frame Q-chibi + ambient particle SVGs
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_v2_scenes_live.py    # 8.0s 3-act 2.5D Live2D + rigid limbs + DIS WebPs (05-08)
python3 scripts/build_video_wallpapers.py \
  --day-night-video <day-night.mp4> \
  --overclock-video <overclock.mp4>          # Source videos are not distributed in git
uv run --with pillow --with numpy --with opencv-python-headless \
  python3 scripts/upgrade_overclock_home.py --video <overclock.mp4>
                                             # Cosmic stage + ECC/DIS ghost-free loop bridge for 04
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_night_observatory_live.py
                                             # 11.0s 16fps continuous DIS Night Observatory loop
```

> `marketplace/marketplace.json` is prepared for future Marketplace submission validation. The `agy` CLI does not currently expose a command to add a custom marketplace directly, so use the install options above.

Read [docs/GUIDE.md](docs/GUIDE.md) ([中文版](docs/GUIDE.zh-CN.md)) for platform boundaries, SVG 3D/SMIL recipes, undistorted `chatColumn` layout, static power-saving presets, and video conversion steps.

After clicking **Use this template** to build your own character theme, scaffold plugin IDs and repo links in one command:

```bash
python3 scripts/init_template.py \
  --name my-char-theme \
  --display-name "My Character Theme" \
  --author your-github-username
```

</details>
