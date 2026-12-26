# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.3.3] - 2026-12-26

### Changed
- Upgraded `scripts/build_v2_scenes_live.py` with **KyoAni spring-cushioned easing & expressive holds (`Ma / 間`), root-pivoted kemonomimi physics, and soulful facial micro-acting** across themes `05`–`08` (smoother frame-to-frame motion, smaller files, and `06` back at `16 fps`):
  - Replaced mechanical `2×` sinusoidal oscillation with `spring_pose` (7% spring-cushion settle → calm hold), asymmetric `organic_breath`, progressive travelling-wave `silky_wave` hair/cloth physics, and unhurried anime blink cadence.
  - Added exact `FACE_RIGS` (`1:1` verified): subtle `eyes_open`-gated iris gaze follow, `うるうる` catchlight twinkle + glint dots, gentle eyebrow lift, warm rosy coral-pink cheek blush (`頬染め`), root-pivoted asymmetric `ぴくぴく` cat-ear twitches, happy `ぺたん` outward ear droop on `^_^` smiles, and bouncy `アホ毛` spring wag.
  - `assets/05-rainy-cafe-home.webp` (`1280×800`, `128f @ 16 fps`, `q=76`, `3.64 MiB`, static `68.9 KiB`, `seam=0.71`, `flow p95=27.6 / max=36.9 px`): cozy cheek-nuzzle `かしげ` hold into palm + delicate rising translucent **steam-heart** above latte cup + rosy blush & `ぺたん` ears.
  - `assets/06-sunset-train-home.webp` (`1280×800`, `128f @ 16 fps`, `q=62`, `3.75 MiB`, static `80.4 KiB`, `seam=1.90`, `flow p95=52.1 / max=72.5 px`): fixed mid-air pendulum into **planted floor stance `(755, 795)`** + adorable `かしげ` headphone tilt groove + floating warm-gold/pink **`♪ ♫`** notes drifting from her headphones.
  - `assets/07-sakura-study-home.webp` (`1280×800`, `128f @ 16 fps`, `q=76`, `3.24 MiB`, static `54.9 KiB`, `seam=0.87`, `flow p95=25.3 / max=44.8 px`): halo-free catching hand alpha cleanup + natural **attentive dangling-leg pause** while catching the petal → **joyful bouncy kicks** on `^_^` breeze release.
  - `assets/08-cyber-rain-home.webp` (`1024×640`, `112f @ 14 fps`, `q=64`, `3.10 MiB`, static `77.6 KiB`, `seam=1.97`, `1280-eq flow p95=33.4 / max=46.9 px`): cleaner forearm cuff joint (`-9.6°` graceful arc) + silky `1×` storm cloth wave + upward star-wonder gaze & sparkle + `かしげ` rosy smile.
- Added `--face-audit-only` (`1:1` native zoom facial/kemonomimi/prop audit sheet).
- Refreshed static frame-1 WebPs, `docs/preview-home.png`, `docs/preview-chat.png`, `docs/preview-webp-frames.png`, `plugin.json` (`0.3.3`), `marketplace/marketplace.json` (`0.3.3`), `site/index.html`, `README.md`, `README.en.md`, `docs/GUIDE.zh-CN.md`, and `docs/GUIDE.md`.

## [0.3.2] - 2026-12-26

### Changed
- Upgraded `scripts/build_v2_scenes_live.py` from subtle whole-image warps (`v0.3.1`: `flow p95 = 3.0–6.2 px`) to a **foreground-separated 8.0s multi-layer 3-act 2.5D Live2D + independent rigid child-limb (`cv2.warpAffine`) + AI keyframe DIS optical-flow + interactive prop/parallax engine** (6.7×–13.8× larger real character motion across `05`–`08`, `Loop Count: 0`, all `< 4.0 MiB`):
  - `assets/05-rainy-cafe-home.webp` (`1280×800`, `128f @ 16 fps`, `q=76`, `3.85 MiB`, static `69.0 KiB`, `flow p95=41.5 / max=52.6 px`): Act I double blink + spine-aligned **3D curved book page flip**; Act II new ECC-aligned `05_window_gaze.webp` (`550×565`, real 3D head turn + chin lift + hand reach to latte) + passing street car-headlight sweep + waking black cat ear perks & breath + taller curling steam; Act III joyful `^_^` smile & cafe sway.
  - `assets/06-sunset-train-home.webp` (`1280×800`, `112f @ 14 fps`, `q=68`, `3.84 MiB`, static `87.2 KiB`, `flow p95=62.2 / max=87.3 px`): **cruising coastal ocean wave shimmer, drifting sunset clouds, and passing utility poles** casting moving shadow/light sweeps across the aisle & uniform, 8 swaying unoccupied leather straps, track-joint suspension bounce, full-body railcar pendulum sway anchored at gripped strap, billowing hair/tie/skirt, and Act III `^_^` 2 Hz headphone groove.
  - `assets/07-sakura-study-home.webp` (`1280×800`, `128f @ 16 fps`, `q=76`, `3.46 MiB`, static `54.6 KiB`, `flow p95=26.2 / max=40.2 px`): **independent rigid scissoring lower legs** with moving cast shadows over reconstructed cream wood wall, windowsill & tatami trim; **independent rigid catching right arm** performing a 3-stage hero sakura petal catch, cradle & swirling 6-petal breeze release; swaying outdoor sakura branches, 48+ layered petals & Act III cheerful `^_^` spring smile.
  - `assets/08-cyber-rain-home.webp` (`1024×640`, `112f @ 14 fps`, `q=64`, `3.59 MiB`, static `77.6 KiB`, `flow p95=39.2 / max=51.1 px` normalized to 1280-eq): **independent rigid sweeping right forearm** drawing a glowing cyan-to-magenta **Gemini constellation ribbon & rotating holographic astrolabe HUD ring** from her fingertip; rocking translucent umbrella with canopy raindrop ripples, billowing hair & starry techwear coat hems, hero-corridor rain & byte-locked static right skyscrapers.
- Added `--seg-audit-only` and `--pose-audit-only` diagnostics plus per-`fps` PNG frame caching in `scripts/build_v2_scenes_live.py`.
- Refreshed static frame-1 WebPs, `docs/preview-home.png`, `docs/preview-chat.png`, `docs/preview-webp-frames.png` (showing `base`, Act I, Act II peak, and Act III `^_^` frames for `05`–`08`), `plugin.json` (`0.3.2`), `marketplace/marketplace.json` (`0.3.2`), `site/index.html`, `README.md`, `README.en.md`, `docs/GUIDE.zh-CN.md`, and `docs/GUIDE.md`.

## [0.3.1] - 2026-12-26

### Added
- `assets/v2-keyframes/` (8 ECC affine-aligned ROI WebP pose keyframes, `cc >= 0.9954`, `flow_max <= 14.6 px`) powering continuous character acting across themes `05`–`08`.

### Changed
- Upgraded `scripts/build_v2_scenes_live.py` and all 4 Breakthrough v2 Animated WebPs (`05`–`08`) to **`10.0s / 160f @ 16 fps` continuous bidirectional DIS optical-flow character + choreographed scene animations** (real AI-painted closed-eye blink ovals, zero procedural fake eyelids, `Loop Count: 0`):
  - `assets/05-rainy-cafe-home.webp` (`2.80 MiB`, `q=80`, `med=0.10 / max=0.89 / seam=0.11`, static `85.1 KiB`): gaze left toward rainy window + cat ear twitch → cozy `^_^` smile + sleeping cat breath, sliding raindrops, rising cocoa steam, tungsten lamp/Edison glow.
  - `assets/06-sunset-train-home.webp` (`3.41 MiB`, `q=76`, `med=0.20 / max=0.74 / seam=0.19`, static `100.0 KiB`): open-lipped sunset smile → blissful `^_^` music head-sway, cruising coastal ocean parallax glints, passing floor sunbeams, swaying unoccupied leather straps.
  - `assets/07-sakura-study-home.webp` (`2.18 MiB`, `q=80`, `med=0.15 / max=0.50 / seam=0.14`, static `66.2 KiB`): gaze left onto cupped palm + hero sakura petal catch choreography → serene `^_^` spring smile, layered behind/front drifting petals, morning Tyndall sunbeams.
  - `assets/08-cyber-rain-home.webp` (`3.24 MiB`, `q=72`, `med=0.27 / max=0.96 / seam=0.28`, static `119.4 KiB`): gaze right + fingertip star tap with expanding cyan holographic pulse ring & 8 bursting sparkles → peaceful `^_^` neon-rain smile, umbrella canopy ripples, slanted neon rain, orbital sky-rings glow.
- Refreshed static frame-1 WebPs, `docs/preview-home.png`, `docs/preview-chat.png`, `docs/preview-webp-frames.png`, `plugin.json` (`0.3.1`), `marketplace/marketplace.json` (`0.3.1`), `site/index.html`, `README.md`, `README.en.md`, `docs/GUIDE.zh-CN.md`, and `docs/GUIDE.md`.

## [0.3.0] - 2026-12-26

### Added
- Breakthrough-composition theme pairs `05` (`暮色雨窗咖啡馆`, Warm Dark), `06` (`落日海滨电车`, Dusk Dark), `07` (`樱吹雪和风书斋`, Warm Light), and `08` (`赛博霓虹雨夜天台`, Cyber Dark) — 8 new presets bringing the plugin from 8 to **16 presets (9 animated + 7 static)**.
- Clean `1280×800` base plates (`assets/05-rainy-cafe-base.jpg`, `assets/06-sunset-train-base.jpg`, `assets/07-sakura-study-base.jpg`, `assets/08-cyber-rain-base.jpg`), reproducible periodic-harmonic generator `scripts/build_v2_scenes_live.py`, 4 new static column rails (`assets/05..08-*-column.svg`), and 4 new composer-top Q-chibi pet SVGs (`assets/05..08-*-column-pet.svg`, incl. new `"cafe"` bokeh particle style).
- `assets/night-keyframes/` (5 ultra-tight aligned `540×536` pose WebPs, max inter-pose flow `<= 17.3 px`) and `scripts/build_night_observatory_live.py` for the slow, silky `11.0s` (`176f @ 16 fps`) Night Observatory continuous DIS optical-flow pipeline.
- `--video <mp4>` seamless ECC+DIS loop-bridging mode in `scripts/upgrade_overclock_home.py`.

### Changed
- Rendered `assets/05-rainy-cafe-home.webp` (`2.42 MiB`, `128f @ 16 fps`, `q=82`, `med=0.11 / max=0.16 / seam=0.14`, static `92.0 KiB`), `assets/06-sunset-train-home.webp` (`3.37 MiB`, `128f @ 16 fps`, `q=82`, `med=0.19 / max=0.26 / seam=0.21`, static `125.2 KiB`), `assets/07-sakura-study-home.webp` (`2.11 MiB`, `128f @ 16 fps`, `q=82`, `med=0.17 / max=0.20 / seam=0.17`, static `72.2 KiB`), and `assets/08-cyber-rain-home.webp` (`3.28 MiB`, `128f @ 16 fps`, `q=78`, `med=0.28 / max=0.36 / seam=0.32`, static `138.2 KiB`, dramatic 20° low-angle upward shot with non-mirrored heterochromia/hairpins) — all `Loop Count: 0` with zero procedural eyelid artifacts.
- Rebuilt `assets/03b-night-observatory-home.webp` into a silky `11.0s` (`176f @ 16 fps`, `q=78`, `3.40 MiB`, `Loop Count: 0`, `frame_MAE med=0.25 / p95=0.53 / max=1.04 / seam=0.96`) 100% continuous DIS optical-flow loop anchored on the cozy two-handed warm-mug silhouette — eliminating fast stepped cuts and slideshow snaps; static fallback refreshed to `48.4 KiB`.
- Fixed `assets/04-overclock-home.webp` loop-seam double-head ghosting & EQ/vinyl jump using ECC face-translation alignment plus an 8-frame bidirectional DIS optical-flow bridge (`f142 -> f45`, `105f @ 16fps`, `2.97 MiB`, `Loop Count: 0`); static fallback refreshed to `36.7 KiB`.
- Updated `scripts/build_theme.py` (preserve `*-column-pet.svg`, support optional `chat` surface in validator, register 16 presets), `site/index.html` (16 presets, 4×4 grid), `.github/workflows/ci.yml` (`theme_count == 16`), `plugin.json` (`0.3.0`), `marketplace/marketplace.json` (`0.3.0`), 3×3 `docs/preview-home.png` & `docs/preview-chat.png`, 7×4 `docs/preview-webp-frames.png`, `README.md`, `README.en.md`, `docs/GUIDE.zh-CN.md`, and `docs/GUIDE.md`.

## [0.2.0] - 2026-12-22

### Added
- 11-frame composer-top Q-chibi interactive `chatColumn` pet SVGs (`assets/*-column-pet.svg`) plus 8 additional transparent chibi action frames under `assets/chibi-frames/`.
- New reproducible asset pipelines: `scripts/build_column_pets.py`, `scripts/build_chat_webps.py`, `scripts/extract_chibi_frames.py`, and `scripts/upgrade_overclock_home.py`.
- Interactive GitHub Pages live theme playground (`site/index.html` and `.github/workflows/pages.yml`) with ZH/EN toggle, live WCAG AA contrast badges, and 1-click install snippets.
- Chinese authoring guide (`docs/GUIDE.zh-CN.md`), template scaffold CLI (`scripts/init_template.py`), and `.github/dependabot.yml`.

### Changed
- Upgraded `03a`, `03b`, and `04` Home Animated WebPs to full-bleed `16:10` framing and refreshed their frame-1 static power-saving WebPs.
- Removed corner cameos and side rails from `01` and `02` Chat views, and reused the full-bleed WebPs at `0.3` (`03a`/`03b`) and `0.22` (`04`) opacity for clean Chat backgrounds.
- Updated `site/index.html` to handle optional `wallpapers.chat` and per-surface `opacity` (falling back to `chatColumn` when `chat` is omitted).
- Upgraded GitHub Actions workflows to `actions/checkout@v7`, `actions/setup-python@v7`, `actions/configure-pages@v6`, `actions/upload-pages-artifact@v5`, and `actions/deploy-pages@v5`.

## [0.1.0] - 2026-12-20

### Added
- 5 animated theme presets covering Dark and Light modes with WCAG AA (`>= 4.5:1`) UI and Prism syntax colors:
  - `01-gemini-hologram-dark` (SVG Home, circular comms Chat overlay, telemetry `chatColumn`)
  - `02-gemini-twin-theater-dark` (4-frame chibi sprite theater SVG Home, typing chibi Chat, PCB `chatColumn`)
  - `03a-gemini-day-terrace-light` (Animated WebP Home, corner portrait Chat, prism `chatColumn`)
  - `03b-gemini-night-observatory-dark` (Animated WebP Home, corner portrait Chat, meridian `chatColumn`)
  - `04-gemini-overclock-dark` (Animated WebP Home, mini vinyl plus chibi Chat, energy conduit `chatColumn`)
- 3 static power-saving presets extracted from frame 1 (`13–20 KiB` still WebP) for reduced-motion preference and laptop battery life:
  - `03a-gemini-day-terrace-light-static`
  - `03b-gemini-night-observatory-dark-static`
  - `04-gemini-overclock-dark-static`
- Beginner-friendly Chinese `README.md` with AI agent one-sentence install prompt, paired `README.en.md`, and complete authoring guide in `docs/GUIDE.md`.
- Zero-dependency remote/local installers (`install.sh` for macOS/Linux and pure-ASCII `install.ps1` for Windows) with `--uninstall` / `-Uninstall`, retry logic, and old-to-new version reporting.
- Reproducible build and packaging scripts: `scripts/build_theme.py`, `scripts/build_video_wallpapers.py`, `scripts/rebuild_chibi_sheet.py`, `scripts/video_to_webp.py`, `scripts/validate_plugin.py`, and deterministic `scripts/build_release.py`.
- GitHub Actions CI (`ubuntu-latest`, `macos-latest`, `windows-latest` with PowerShell 5.1 & 7) and automated tag-driven GitHub Release workflow.
- Dual-license documentation (`LICENSE` MIT for code, `ASSETS-LICENSE.md` CC BY-NC 4.0 for artwork), `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, Issue/PR templates, `.gitattributes`, `docs/social-preview.png`, and `marketplace/marketplace.json` catalog prep.
