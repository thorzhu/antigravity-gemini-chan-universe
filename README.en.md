# Gemini-Chan Universe (Gemini娘 · 全套星穹宇宙)

[中文](README.md) | English

[![CI](https://github.com/thorzhu/antigravity-gemini-chan-universe/actions/workflows/ci.yml/badge.svg)](https://github.com/thorzhu/antigravity-gemini-chan-universe/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/thorzhu/antigravity-gemini-chan-universe)](https://github.com/thorzhu/antigravity-gemini-chan-universe/releases/latest)
[![Code License: MIT](https://img.shields.io/badge/code-MIT-5561E0.svg)](LICENSE)
[![Assets License: CC BY-NC 4.0](https://img.shields.io/badge/assets-CC%20BY--NC%204.0-FF66A8.svg)](ASSETS-LICENSE.md)

An open-source animated UI theme plugin for Google Antigravity (**20 Pure Dynamic Presets · v0.12.0**, `12 / 32` slots free): **20 full-bleed unified `1280×800`, `20–30 fps` Animated WebP presets**, including `30 fps` takes for `01`/`02`, a forward-only seamless `24 fps` loop for `03a`, a unified `1280×800 @ 24 fps` cosmic stage for `04`, razor-sharp rim-lit ghost-free looping 2.5D Live2D / continuous optical-flow Home wallpapers (`03b`/`05–16`), a **System Light/Dark auto-switching Coastal Glass Conservatory pair (`17`)**, and the **full-body dead-center Crimson Torii Storm flagship (`18`)**, plus **native 60fps vector + `1024×512` atlas Star Chase composer pets** in Chat (with `prefers-reduced-motion` static rest fallback), and unobstructed WCAG AA high-contrast code views.

> Tested with: Antigravity desktop app `2.42.0` / `agy` CLI `1.5.30` · 🌐 [Try all 20 presets live](https://thorzhu.github.io/antigravity-gemini-chan-universe/) · 📖 [Authoring Guide (EN)](docs/GUIDE.md) / [中文](docs/GUIDE.zh-CN.md)

**Playground · [Star chase](https://thorzhu.github.io/antigravity-gemini-chan-universe/#orbit)**: type, try a sample turn, stop it or ask again. This is a local web demo; no prompt is sent to a model and no client hook is installed. See [offline preview, event API and tests](docs/COMPANION.md).

## Live previews

All 20 ghost-free looping Animated WebP wallpapers play directly on GitHub:

| Hologram Command Pod (Dark · 30fps) | Twin Theater Micro-World (Dark · 30fps) | Overclock Rhythm Pod (Dark) |
| --- | --- | --- |
| ![Hologram Animated WebP](assets/01-hologram-home.webp) | ![Twin Theater Animated WebP](assets/02-twin-theater-home.webp) | ![Overclock Animated WebP](assets/04-overclock-home.webp) |

| Day Terrace (Light) | Night Observatory (Dark) | Rainy Cafe Overhead (Warm Dark) |
| --- | --- | --- |
| ![Day Terrace Animated WebP](assets/03a-day-terrace-home.webp) | ![Night Observatory Animated WebP](assets/03b-night-observatory-home.webp) | ![Rainy Cafe Animated WebP](assets/05-rainy-cafe-home.webp) |

| Sunset Coastal Train (Dusk Dark) | Sakura Marumado Study (Warm Light) | Cyber Rain Rooftop (Cyber Dark) |
| --- | --- | --- |
| ![Sunset Train Animated WebP](assets/06-sunset-train-home.webp) | ![Sakura Study Animated WebP](assets/07-sakura-study-home.webp) | ![Cyber Rain Animated WebP](assets/08-cyber-rain-home.webp) |

| Morning Sunlight Bed (Warm Light) | Velvet Rose Boudoir (Rose-Plum Dark) | Champagne Vanity Mirror (Amber Dark) |
| --- | --- | --- |
| ![Morning Bed Animated WebP](assets/09-morning-bed-home.webp) | ![Velvet Boudoir Animated WebP](assets/10-velvet-boudoir-home.webp) | ![Vanity Mirror Animated WebP](assets/11-vanity-mirror-home.webp) |

| Starry Canopy Daybed (Canopy Dark) | Rose Bubble Bath (Pearl Light) | Moonlit Hinoki Onsen (Emerald Dark) |
| --- | --- | --- |
| ![Gamer Canopy Animated WebP](assets/12-gamer-canopy-home.webp) | ![Rose Bubble Bath Animated WebP](assets/13-rose-bubble-bath-home.webp) | ![Moonlit Onsen Animated WebP](assets/14-moonlit-onsen-home.webp) |

| Penthouse Neon Spa (Neon Dark) | Steamy Glass Heart-Trace (Dual-Tone Dark) | Coastal Conservatory · Day (Auto Light) |
| --- | --- | --- |
| ![Penthouse Neon Spa Animated WebP](assets/15-penthouse-neon-spa-home.webp) | ![Steamy Mirror Animated WebP](assets/16-steamy-mirror-home.webp) | ![Coastal Conservatory Day Animated WebP](assets/17-conservatory-day-home.webp) |

| Coastal Conservatory · Night (Auto Dark) | Crimson Torii Storm (Dark · Full-Body Center) |  |
| --- | --- | --- |
| ![Coastal Conservatory Night Animated WebP](assets/17-conservatory-night-home.webp) | ![Crimson Torii Storm Animated WebP](assets/18-crimson-torii-home.webp) |  |

## Install

**No Git and no Node.js / `npx` required.** Pick either option below.

### Option 1 (Recommended): Ask Antigravity to install it

Copy the prompt below and paste it directly into an Antigravity chat:

```text
Please install the Antigravity theme plugin from https://github.com/thorzhu/antigravity-gemini-chan-universe :
follow the repository README's standard install instructions (install only plugin.json, themes/, assets/*.svg and *.webp, README.md, LICENSE, and ASSETS-LICENSE.md),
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
2. If copying files manually, copy **only** `plugin.json`, `themes/` (20 `.json` files), top-level runtime `assets/*.svg` and `assets/*.webp` (41 files; skip `*.png`, `*-base.jpg`, `chibi-frames/`, and `*-keyframes/`), `README.md`, `LICENSE`, and `ASSETS-LICENSE.md` (65 files total) into `~/.gemini/config/plugins/antigravity-gemini-chan-universe` (Windows: `%USERPROFILE%\.gemini\config\plugins\antigravity-gemini-chan-universe`). Do **not** copy `docs/`, `scripts/`, `marketplace/`, or `.git/`.
3. Verify `plugin.json`, `themes/` (20 `.json` files), and `assets/` (41 `.svg`/`.webp` files) exist. If `agy` is available, `agy plugin list` should show `antigravity-gemini-chan-universe`.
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

> To pin a release tag (for example `v0.12.0`), pass `--ref v0.12.0` (Windows: `-Ref v0.12.0`) or download the runtime-only ZIP from [Releases](https://github.com/thorzhu/antigravity-gemini-chan-universe/releases/latest).

## Activate a preset (3 steps)

1. Open **Customizations / Plugins** in Antigravity and select **Gemini娘 · 全套星穹宇宙 (Gemini-Chan Universe)**.
2. Open **Themes** and click **Apply** on any preset. To follow OS Light/Dark automatically, apply **Gemini娘 · 玻璃海景花房** and set **Settings → Appearance → Color mode** to **System**.
3. Open **New chat** to preview the Home wallpaper. Switch presets or revert to `Default` anytime under **Settings → Appearance → Preset**.

> Refresh or restart Antigravity if the plugin does not appear immediately.

## Included presets (20 pure dynamic presets · 12/32 slots free)

| Preset ID | Mode | Home wallpaper | Chat & composer-top companion |
| --- | --- | --- | --- |
| `01-gemini-hologram-dark` | Dark | `1280×800` `6.0s` full-body star-cradling Animated WebP (`3.92 MiB`, 180f @ 30 fps, Kling 4.5 + RIFE 4.6) | Full-bleed WebP (`opacity: 0.24`) + native 60fps Star Chase pet & holo snow |
| `02-gemini-twin-theater-dark` | Dark | `1280×800` `6.0s` twin star-toss relay Animated WebP (`3.54 MiB`, 180f @ 30 fps, Kling 4.5 + RIFE 4.6) | Full-bleed WebP (`opacity: 0.24`) + native 60fps Star Chase pet & pixel snow |
| `03a-gemini-day-terrace-light` | Light | `1280×800` daylight terrace Animated WebP (`3.73 MiB`, 124f @ 24 fps, `5.17s`, forward-only seamless loop): clouds, rainbow Tyndall rays, prism bokeh & sunlit rim | Full-bleed WebP (`opacity: 0.3`) + native 60fps Star Chase pet & sakura petals |
| `03b-gemini-night-observatory-dark` | Dark | `1280×800` `7.5s` continuous optical-flow loop (`3.50 MiB`, 180f @ 24 fps): constellation pulses, meteor cyan/gold rims, amber mug bounce, gentle blink, coffee sip, `^_^` blush & live steam | Full-bleed WebP (`opacity: 0.3`) + native 60fps Star Chase pet & winter snow |
| `04-gemini-overclock-dark` | Dark | `1280×800` cosmic stage Animated WebP (`3.42 MiB`, 144f @ 24 fps, `6.0s`): static nebula, 2× SS horizon grid, dual orbital comets, vinyl ripples, EQ bloom & fireworks | Full-bleed WebP (`opacity: 0.22`) + native 60fps Star Chase pet & starlight snow |
| `05-gemini-rainy-cafe-dark` | Warm Dark | `1280×800` 30° overhead café · `6.0s` (`3.79 MiB`, 144f @ 24 fps): rim lights, blink & ear twitch → window gaze & headlight sweep → `^_^` blush cheek-nuzzle & steam-heart | Full-bleed WebP (`opacity: 0.28`) + native 60fps Star Chase pet & warm café bokeh |
| `06-gemini-sunset-train-dark` | Dusk Dark | `1280×800` 1-pt corridor train · `6.0s` (`3.64 MiB`, 120f @ 20 fps): center `floor_beam`, 36 ocean glints, 14 motes, swaying straps & rim lights → `^_^` tilt + `♪ ♫` | Full-bleed WebP (`opacity: 0.24`) + native 60fps Star Chase pet & starlight sparkles |
| `07-gemini-sakura-study-light` | Warm Light | `1280×800` circular `marumado` · `6.0s` (`3.60 MiB`, 144f @ 24 fps): crisp zero-sliver closed lids, rim light & 6-petal swirl → `^_^` blush & gentle knee-below sway | Full-bleed WebP (`opacity: 0.26`) + native 60fps Star Chase pet & sakura petals |
| `08-gemini-cyber-rain-dark` | Cyber Dark | `1280×800` 20° low-angle cyber rooftop · `6.0s` (`3.74 MiB`, 120f @ 20 fps): crisp rain streaks, ripples, Gemini constellation HUD & rim light → `^_^` smile | Full-bleed WebP (`opacity: 0.26`) + native 60fps Star Chase pet & holo particles |
| `09-gemini-morning-bed-light` | Warm Light | `1280×800` 35° overhead bed · `6.0s` (`3.81 MiB`, 144f @ 24 fps): sunbeam sparkles, sleepy `"o"` yawn & stretch → `u_u` doze + `"z z"` glow & sunlit rim | Full-bleed WebP (`opacity: 0.24`) + native 60fps Star Chase pet & sakura petals |
| `10-gemini-velvet-boudoir-dark` | Rose-Plum Dark | `1280×800` fairy-light boudoir · `6.0s` (`3.45 MiB`, 144f @ 24 fps): rose-champagne bokeh halos, shy fluster & ribbon fidget → `> <` blush plushie squeeze & `//` | Full-bleed WebP (`opacity: 0.26`) + native 60fps Star Chase pet & starlight sparkles |
| `11-gemini-vanity-mirror-dark` | Amber Dark | `1280×800` champagne vanity · `6.0s` (`3.83 MiB`, 144f @ 24 fps): mirror-glass diagonal sheen sweep, half-lidded smirk → serene close + perfume sparkles & gold rim | Full-bleed WebP (`opacity: 0.25`) + native 60fps Star Chase pet & warm bokeh |
| `12-gemini-gamer-canopy-dark` | Canopy Dark | `1280×800` neon canopy bed · `6.0s` (`3.75 MiB`, 144f @ 24 fps): dual screen/neon rims, city bokeh glints, 2-handed console mash & meteors → impish `blep` | Full-bleed WebP (`opacity: 0.27`) + native 60fps Star Chase pet & holo particles |
| `13-gemini-rose-bubble-bath-light` | Pearl Light | `1280×800` Parisian clawfoot bath · `6.0s` (`3.57 MiB`, 144f @ 24 fps): caustic glints, rim light & `"o"` bubble stream → radiant `:D` laugh | Full-bleed WebP (`opacity: 0.24`) + native 60fps Star Chase pet & sakura petals |
| `14-gemini-moonlit-onsen-dark` | Emerald Dark | `1280×800` moonlit hinoki onsen · `6.0s` (`3.81 MiB`, 120f @ 20 fps): dual moon/lantern rims, caustic arcs & firefly trails → moon-gazing wonder | Full-bleed WebP (`opacity: 0.26`) + native 60fps Star Chase pet & mist snow |
| `15-gemini-penthouse-neon-spa-dark` | Neon Dark | `1280×800` 60th-fl neon spa · `6.0s` (`3.86 MiB`, 144f @ 24 fps): dual pool/neon rims, glass bokeh beads & champagne fizz → `yaeba` fang toast | Full-bleed WebP (`opacity: 0.26`) + native 60fps Star Chase pet & holo particles |
| `16-gemini-steamy-mirror-dark` | Dual-Tone Dark | `1280×800` steamy glass POV · `6.0s` (`3.84 MiB`, 144f @ 24 fps): dual heart/shower rims & droplet speculars → `"o"` startle → tender gaze | Full-bleed WebP (`opacity: 0.26`) + native 60fps Star Chase pet & starlight sparkles |
| `17-gemini-conservatory-day` | Auto Light | `1280×800` sunlit ocean conservatory · `6.0s` (`3.45 MiB`, 144f @ 24 fps): shared `label` auto-pairs with Night; Tyndall rays, hydrangea petals, sea glints & steam | Full-bleed WebP (`opacity: 0.26`) + native 60fps Star Chase pet & hydrangea petals |
| `17-gemini-conservatory-night` | Auto Dark | `1280×800` midnight Milky Way conservatory · `6.0s` (`3.82 MiB`, 144f @ 24 fps): shared `label` auto-pairs with Day; 27 fairy bulbs, shooting star, emerald-gold fireflies & steam | Full-bleed WebP (`opacity: 0.26`) + native 60fps Star Chase pet & fireflies |
| `18-gemini-crimson-torii-dark` | Crimson Dark | `1280×800` full-body centered sea torii · `6.0s` (`3.80 MiB`, 120f @ 20 fps): levitation, billowing sleeves, twin violet-gold lightning & dual rims, 22 lanterns, 10 golden ofuda halos, `︶ ︶` blink & `^ ^` smile | Full-bleed WebP (`opacity: 0.25`) + native 60fps Star Chase pet & crimson storm sparks |

![20-preset animated Home overview](docs/preview-home.png)

![20-preset animated Chat plus chatColumn overview](docs/preview-chat.png)

## FAQ

- **Why no `npx` installer?** `npx` requires Node.js. A one-sentence Antigravity prompt or a zero-dependency script works out of the box for everyone.
- **Are the scripts safe?** Both [install.sh](install.sh) and [install.ps1](install.ps1) are open source, write **only** to `~/.gemini/config/plugins/antigravity-gemini-chan-universe` (Windows: `%USERPROFILE%\.gemini\config\plugins\antigravity-gemini-chan-universe`), copy only the 65 runtime files (skipping source images, scripts, and docs), collect no telemetry, and verify archive contents before overwriting. See [SECURITY.md](SECURITY.md).
- **How does auto Light/Dark switching work?** `17-gemini-conservatory-day` (`light`) and `17-gemini-conservatory-night` (`dark`) share the exact same `label` (`Gemini娘 · 玻璃海景花房`). When **Settings → Appearance → Color mode** is set to **System**, Antigravity switches automatically between sunlit Day and starry Night.
- **What about reduced motion?** All 20 composer-top Star Chase SVG pets honor `prefers-reduced-motion: reduce` natively (freezing cleanly on resting pose `0` with orbit/star/particles hidden). Animated WebP frames are not paused by CSS media queries (`12 / 32` slots remain free).
- **How do I update or uninstall?** Re-run the installer to update (it prints old and new versions). Use `--uninstall` / `-Uninstall` or delete the plugin folder to uninstall, then switch back to `Default`.
- **Download failed or slow?** Grab the runtime-only ZIP (~`82 MiB`, 65 files, no source PNGs or docs) from [Releases](https://github.com/thorzhu/antigravity-gemini-chan-universe/releases/latest), extract it to the plugin folder above, and restart Antigravity.

## License & Disclaimer

- **Code, scripts, theme JSONs, and SVG structure/animation code:** [MIT License](LICENSE).
- **Character artwork and video-derived visual assets** (`assets/*.png`, `assets/chibi-frames/*.png`, `assets/chibi-frames/*.webp`, `assets/*.webp`, raster art embedded inside SVGs, and preview images): [CC BY-NC 4.0](ASSETS-LICENSE.md) (attribution: `Gemini-Chan Universe by thorzhu`, non-commercial use only).
- Character illustrations and animated video assets were created by the project author or generated with AI tools; `01`/`02` Home takes and the sitting typing pet used Kling 4.5 Preview with local [RIFE 4.6](https://github.com/nihui/rife-ncnn-vulkan/releases/tag/20221029) interpolation.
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
python3 scripts/validate_plugin.py           # Schema, 0-orphan check, SVG, WebP, and WCAG AA validator
agy plugin validate --strict .               # Official Antigravity strict validator
python3 scripts/build_release.py             # Deterministic runtime-only ZIP + SHA-256
```

Regenerate artifacts from source:

```bash
python3 scripts/extract_chibi_frames.py      # Clean chroma-key extractor for 2x2 chibi sheets
python3 scripts/rebuild_chibi_sheet.py       # Lossless 4-equal-cell chibi sprite sheet
python3 scripts/build_column_pets.py         # 20 native 60fps Star Chase companion SVGs
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_conservatory_live.py # Coastal Glass Conservatory Day/Night 24fps WebPs
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_crimson_torii_live.py # Crimson Torii Storm 20fps WebP
python3 scripts/build_column_pets.py         # 17 native 60fps vector+atlas Star Chase + particle SVGs
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_v2_scenes_live.py    # 6.0s 20–24fps 3-act 2.5D Live2D + rim-lit DIS WebPs (05-08)
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_bedroom_scenes_live.py # 6.0s 24fps 3-act KyoAni Live2D WebPs (09-12)
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_bathroom_scenes_live.py # 6.0s 20–24fps 3-act KyoAni Live2D WebPs (13-16)
uv run --with pillow --with numpy --with opencv-python-headless \
  python3 scripts/build_day_terrace_live.py --video <day-night.mp4>
                                             # Forward-only 24fps seamless loop for 03a
python3 scripts/build_video_wallpapers.py \
  --day-night-video <day-night.mp4> \
  --overclock-video <overclock.mp4>          # Source videos are not distributed in git
uv run --with pillow --with numpy --with opencv-python-headless \
  python3 scripts/upgrade_overclock_home.py --video <overclock.mp4>
                                             # 1280×800 cosmic stage + 24fps ECC/DIS ghost-free loop bridge for 04
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_night_observatory_live.py
                                             # 7.5s 24fps continuous DIS Night Observatory loop
```

> `marketplace/marketplace.json` is prepared for future Marketplace submission validation. The `agy` CLI does not currently expose a command to add a custom marketplace directly, so use the install options above.

Read [docs/GUIDE.md](docs/GUIDE.md) ([中文版](docs/GUIDE.zh-CN.md)) for platform boundaries, SVG 3D/SMIL recipes, undistorted `chatColumn` layout, auto Light/Dark pairing, and video conversion steps.

After clicking **Use this template** to build your own character theme, scaffold plugin IDs and repo links in one command:

```bash
python3 scripts/init_template.py \
  --name my-char-theme \
  --display-name "My Character Theme" \
  --author your-github-username
```

</details>
