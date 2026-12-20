# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
