# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- `assets/night-keyframes/` (6 aligned `540×536` pose keyframes + closed-eye blink patch) and `scripts/build_night_observatory_live.py` for the 10.0s 7-pose Night Observatory animated pipeline.
- `--video <mp4>` seamless ECC+DIS loop-bridging mode in `scripts/upgrade_overclock_home.py`.

### Changed
- Upgraded `assets/03b-night-observatory-home.webp` to a `10.0s` (`120f @ 12fps`, `3.04 MiB`, `Loop Count: 0`) ghost-free 7-pose multi-action animation (head turn toward stars + Meteor #1 + cat-ear twitch, smooth turn back forward, lifting & sipping warm coffee with gentle nod, serene closed/half-open eye continuity, cozy `^_^` lap hug with cushioned bounce & left-shoe double toe-tap + Meteor #2, live mug-tracking volumetric steam with static old steam removed from `turn_stars`, hair/plant/curtain breeze); static fallback refreshed to `54.0 KiB`.
- Fixed `assets/04-overclock-home.webp` loop-seam double-head ghosting & EQ/vinyl jump using ECC face-translation alignment plus an 8-frame bidirectional DIS optical-flow bridge (`f142 -> f45`, `105f @ 16fps`, `2.97 MiB`, `Loop Count: 0`); static fallback refreshed to `36.7 KiB`.
- Refreshed `docs/preview-home.png`, `docs/preview-chat.png`, `docs/preview-webp-frames.png`, `plugin.json`, `README.md`, `README.en.md`, `docs/GUIDE.zh-CN.md`, and `docs/GUIDE.md` to match the latest 8-preset architecture, full-bleed WebPs, and composer-top Q-chibi pets.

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
