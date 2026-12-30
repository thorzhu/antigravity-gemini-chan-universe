# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.12.0] - 2026-12-30

### Added
- **Theme #18: 「绯樱雷庭 · 千灯海上鸟居」 (`18-gemini-crimson-torii-dark`)** — Full-body dead-center flagship preset (`20` pure dynamic presets total, `41` runtime assets, `65` total installed files, `12 / 32` slots free):
  - `assets/18-crimson-torii-home.webp` (`1280×800`, `120f @ 20 fps`, `6.00s`, `3.80 MiB`, `Loop Count: 0`, `q=64`), built from `assets/18-crimson-torii-base.jpg` + `assets/v6-keyframes/{torii_blink,torii_smile}.webp` via `scripts/build_crimson_torii_live.py` with two-stage donor-excluded inpainting behind the vermilion torii beams, weightless full-body levitation, storm-wind billowing sleeves/hair/skirt, twin violet-gold celestial lightning arcs with dual-tone rim lighting, 22 rising amber sky lanterns, 26 swirling crimson sakura petals, breathing golden halos across 10 orbiting ofuda talismans, and storm-lit ocean wave glints.
  - Extended `scripts/build_column_pets.py` with the `crimson_storm` particle kind (crimson sakura petals, golden embers, violet-gold 4-pt sparks) and generated `assets/18-crimson-torii-column-pet.svg` (`431.2 KiB <= 512 KiB`), keeping all 19 existing `01`–`17` `*-column-pet.svg` byte-identical.
  - Added WCAG AA `>= 4.5:1` crimson-indigo shrine palette `themes/18-gemini-crimson-torii-dark.json` (`chat` opacity `0.25`) and frame-1 poster `site/companion/18-crimson-torii.webp`.

### Changed
- Synced `site/index.html` (`20` presets, `v0.12.0`), `tests/playground.cjs`, `tests/compare.cjs`, `.github/workflows/ci.yml` (`theme_count: 20`, `asset_count: 41`), `install.sh`, pure-ASCII `install.ps1`, issue templates, `CONTRIBUTING.md`, `docs/COMPANION.md`, `docs/GUIDE.md`, `docs/GUIDE.zh-CN.md`, `README.md`, `README.en.md`, `marketplace/marketplace.json`, and all 4 refreshed `docs/preview-*.png` / `docs/social-preview.png` assets (20/20 full 4×5 grid).

## [0.11.0] - 2026-12-30

### Added
- **Auto Light/Dark Coastal Glass Conservatory Pair (`17-gemini-conservatory-day` / `17-gemini-conservatory-night`)** — Merged the standalone `antigravity-gemini-chan-conservatory` companion directly into the main plugin under a shared `label` (`"Gemini娘 · 玻璃海景花房"`) with opposite `"light"` and `"dark"` modes, so Antigravity switches automatically between sunlit turquoise ocean glasshouse (Day) and midnight Milky Way / crescent moon / fairy lights / fireflies glasshouse (Night) when **Settings → Appearance → Color mode** is set to **System**:
  - `assets/17-conservatory-day-home.webp` (`1280×800`, `144f @ 24 fps`, `3.45 MiB`, `Loop Count: 0`) and `assets/17-conservatory-night-home.webp` (`1280×800`, `144f @ 24 fps`, `3.82 MiB`, `Loop Count: 0`), plus reproducible source script `scripts/build_conservatory_live.py`, `assets/17-conservatory-{day,night}-base.jpg`, and `assets/v5-keyframes/*.webp`.
  - Extended `scripts/build_column_pets.py` with `hydrangea` (pastel petals) and `firefly` (emerald-gold rising glow motes) particle kinds and generated `assets/17-conservatory-day-column-pet.svg` (`432.6 KiB`) and `assets/17-conservatory-night-column-pet.svg` (`431.8 KiB`), while keeping all 17 existing `01`–`16` `*-column-pet.svg` byte-identical.
  - Updated `scripts/validate_plugin.py` to allow shared `label` across opposite `light` + `dark` modes while still rejecting duplicate `(label, mode)` pairs.

### Removed
- **Removed all 15 static power-saving presets (`*-static.json`) and 33 static-only runtime assets** (`15` `*-home-static.webp`, `15` `*-column.svg`, and `3` `03a`/`03b`/`04-chat.svg`), streamlining the plugin to **19 pure dynamic presets** (`39` runtime assets, `62` total installed files, freeing `13 / 32` plugin preset slots for future additions).

### Changed
- Extracted frame-1 posters for all 19 dynamic WebPs into `site/companion/*.webp` (`scripts/build_companion_art.sh`), updated `site/index.html` for 19 presets with `auto` Day/Night badges and direct poster fallback (no `-static` twin lookup), updated `tests/playground.cjs` and `tests/compare.cjs` to `19` presets, refreshed all 4 `docs/preview-*.png` / `docs/social-preview.png` assets, and synced CI (`.github/workflows/ci.yml`), installers (`install.sh` / pure-ASCII `install.ps1`), issue templates, `marketplace/marketplace.json`, and documentation.

## [0.10.0] - 2026-12-29

### Added
- **Native 60fps Star Chase `chatColumn` Companion Across All 17 Dynamic Themes (`01`–`16`)** — Ported PR #6's `site/companion/motion.js` + `paint.js` + `poses.webp` directly into all 17 native Antigravity `assets/*-column-pet.svg` composer companions (`430.9–431.5 KiB`, `<= 512 KiB`, smaller than the previous `476.3–476.8 KiB` typing pet while upgrading raster sharpness **2.67×** from `96×96` to the crisp `1024×512` 8-cell `poses.webp` atlas):
  - **Seamless `10.5s` choreography** sampled directly from `site/companion/motion.js` at `30 Hz` and RDP-simplified into compositor-only CSS `@keyframes` (`transform`, `opacity`, `animation-timing-function`): idle at laptop → `155ms` closed-eyelid blink (`cp-eyelids`) → typing nod + mini-spark → star toss (`pose 7`, `cp-throw`) → full 3D perspective oval chase with articulated 2-segment seamless IK legs (circular ink+fill joints, sock bands, gold clasps, unmirrored heterochromia `cp-head`, evenodd `cp-shoulders`, `cp-sleeve`, `cp-hand`, `cp-front` pivots, `steps(1,end)` `cos==0` flip cuts) → steered return → victory cheer jump (`pose 6`) → beaming smile (`pose 1`) → calm rest.
  - Infinite-resolution SVG vectors for the 3D orbit ring, contact shadow, radial halo, 4-point Gemini star, and 2 trailing mini-stars (light/dark palettes matching `paint.js`), preserving each theme's ambient particle layer and `@media (prefers-reduced-motion: reduce)` resting pose fallback.
  - Visually verified 1:1 in headless Chrome (`<img src="data:image/svg+xml;base64,...">` vs Canvas `paint.js`, `(0,0) px` registration, Dark `MAE 0.28–0.49` / Light `MAE 0.26–0.47`, `blink t=0.73s` `cp-eyelids` confirmed clean, `reduced-motion` uncropped). All 17 `*-home.webp` and 15 `*-home-static.webp` files remain completely untouched.
  - Refreshed `docs/preview-chat.png` (`1900×1522`, 4×5 grid showcasing staggered Star Chase poses across all 17 dynamic Chat cards), and synced `plugin.json`, `marketplace/marketplace.json`, `site/index.html`, `README.md`, `README.en.md`, `docs/GUIDE.md`, and `docs/GUIDE.zh-CN.md`.

### Changed
- **Playground (PR #6 by @TenshinZ)**: stage the theme catalog with the page, show a compact picker, and load only visible wallpapers. Rapid switches use static posters; reduced motion never requests animated WebPs.
- **Web Star chase / 追星桌宠 (PR #6 by @TenshinZ)**: opt-in, local-only interactive composer demo with interruptible movement, typing, streaming, stop, retry and quiet states.

## [0.9.0] - 2026-12-27

### Changed
- **Unified `1280×800`, `20–24 fps` Cinema Upgrade Across All 15 Remaining Dynamic Themes (`03a`, `03b`, `04`, `05`–`16`)** — Brought the remaining 15 themes up to a unified `1280×800` (16:10), `20–24 fps` cinema bar (`Loop Count: 0`, all `<= 3.86 MiB`) with razor-sharp `cv2.INTER_CUBIC` rendering, luminance lineart clarity, static-locked compact-support lighting, directional silhouette rim-lighting, and scene-specific micro-details, while keeping `01-hologram-home.webp`, `02-twin-theater-home.webp`, `assets/chibi-frames/pet*.webp`, and all 17 `assets/*-column-pet.svg` byte-identical (21/21 SHA-256 verified):
  - **Shared Engine (`scripts/build_v2_scenes_live.py`, `scripts/build_bedroom_scenes_live.py`, `scripts/build_bathroom_scenes_live.py`)**: switched `STORY_SEC = 8.0 / LOOP_SEC = 6.0` with `20–24 fps` encoding ladder (`-compression_level 5`), bbox-restricted `cv2.INTER_CUBIC` warping (`apply_warp`, `warp_and_composite`, `morph_roi`, `apply_face_micro_acting`, `render_rigid_sublayer`), `sharpen_luma_fg` luminance lineart sharpening, compact-support `add_radial_glow` (`1.65×` radius, `2.4` falloff), and directional `build_rim_light_mask` / `apply_rim_light`.
  - **`03a` Forward-Only Seamless Loop (new `scripts/build_day_terrace_live.py`)**: replaced `16 fps` ping-pong loop with forward-only `24 fps` DIS bridge (`124f`, `5.17s`, `3.73 MiB`, static `85.4 KiB`), border exposure matching, drifting clouds, rainbow-tinted Tyndall rays, prism bokeh motes, and warm sunlit rim kiss.
  - **`03b` Night Observatory (`scripts/build_night_observatory_live.py`)**: upgraded `16 fps` → `24 fps` (`180f`, `7.50s`, `3.50 MiB`, static `43.0 KiB`), removed full-canvas brightness flicker, added `INTER_CUBIC` warping + `sharpen_luma_fg`, `build_constellation_edges` star-thread pulses, meteor-synced left-character cyan/gold rim kisses, and amber mug-steam bounce.
  - **`04` Overclock Rhythm Pod (`scripts/upgrade_overclock_home.py`)**: unified `1280×720` → **`1280×800`** at native `24 fps` (`144f`, `6.00s`, `3.42 MiB`, static `26.3 KiB`), `INTER_CUBIC` ECC+DIS loop bridge, static deep-indigo nebula (removed global flicker), `2×` supersampled horizon grid, dual orbital ellipses + comet beads, vinyl soundwave ripples, and beat-synced EQ bloom.
  - **`05`–`16` Scene Micro-Details & Bitrate Balance**: `05` (`144f @ 24 fps`, `3.79 MiB`), `06` (`120f @ 20 fps`, `3.64 MiB`, center aisle `floor_beam`, `36` ocean glints, `14` motes), `07` (`144f @ 24 fps`, `3.60 MiB`), `08` (`120f @ 20 fps`, `3.74 MiB`, `16` rain streaks, `5` ripples, `8` motes, static umbrella circuitry), `09` (`144f @ 24 fps`, `3.81 MiB`, sunbeam sparkles & `"z z"` glow), `10` (`144f @ 24 fps`, `3.45 MiB`, rose-champagne bokeh halos), `11` (`144f @ 24 fps`, `3.83 MiB`, mirror-glass diagonal sheen sweep), `12` (`144f @ 24 fps`, `3.75 MiB`, left-only canopy sway, dual screen/neon rims, city bokeh glints), `13` (`144f @ 24 fps`, `3.57 MiB`, caustic glints), `14` (`120f @ 20 fps`, `3.81 MiB`, dual moon/lantern rims, caustic arcs, firefly trails), `15` (`144f @ 24 fps`, `3.86 MiB`, glass bokeh beads, dual pool/neon rims, champagne fizz bubbles), `16` (`144f @ 24 fps`, `3.84 MiB`, dual heart/shower rims, droplet specular highlights).
  - Refreshed `docs/preview-webp-frames.png` (`1140×3091`), `docs/preview-home.png` (`1900×1522`), and `docs/preview-chat.png` (`1900×1522`), and synced `plugin.json`, `marketplace/marketplace.json`, `site/index.html`, `README.md`, `README.en.md`, `docs/GUIDE.md`, and `docs/GUIDE.zh-CN.md`.

### Fixed
- **`07-sakura-study-home.webp` closed-eye iris sliver leak**: visual QA caught a faint yellow lower-iris sliver beneath `make_geometric_half_eye` during `blink f10`/`f11`; updated `make_geometric_half_eye` to return `roi_closed.copy()` for `close_frac >= 0.92` and blend the full ROI smoothly to `roi_closed` over `0.68..0.92`, then rebuilt and re-verified `07`.

## [0.8.1] - 2026-12-27

### Fixed
- **Added full-bleed low-opacity `chat` wallpapers to `01` & `02`** — `01-gemini-hologram-dark` and `02-gemini-twin-theater-dark` historically omitted `wallpapers.chat` from their pre-`v0.8.0` SVG era; added `"chat"` referencing `assets/01-hologram-home.webp` and `assets/02-twin-theater-home.webp` at `opacity: 0.24` (0 extra bytes, 68 runtime assets unchanged), synced `scripts/build_theme.py`, refreshed `docs/preview-chat.png`, and aligned docs/guides across all 17 dynamic presets (`01`–`16`).

## [0.8.0] - 2026-12-27

### Changed
- **Three-Scene Kling 4.5 Preview + RIFE 4.6 Character Animation Upgrade (`01`, `02`, & all 17 composer pets)** — Merged the refined upstream three-scene patch onto `v0.7.5` while keeping all 30 existing `03a`/`03b`/`04`/`05`–`16` WebPs byte-identical:
  - Replaced `01-hologram-home.svg` and `02-twin-theater-home.svg` with full-bleed `1280×800`, `6.0s @ 30 fps` (`180` frames, `Loop Count: 0`) Animated WebPs (`01`: `3.92 MiB`, `02`: `3.54 MiB`), built from locked Gemini-Chan character takes via Kling 4.5 Preview and RIFE 4.6 interpolation.
  - Rebuilt all 17 `assets/*-column-pet.svg` composer companions (`476.3–476.8 KiB`, `<= 512 KiB`) from the new transparent `96×96`, `5.0s @ 30 fps` (`150` frames) sitting typing WebP (`assets/chibi-frames/pet.webp`) with matching `pet-still.webp` fallback for `@media (prefers-reduced-motion: reduce)`, lowered central code-column particle contrast (`0.42` opacity / `0.68×` scale), and responsive narrow-pane positioning (`<=420px` / `<=320px`).
  - Note: `01`/`02` Home WebPs do not auto-freeze under CSS `prefers-reduced-motion` (15 paired `-static` presets remain available under the `32/32` theme cap); all 17 composer pets freeze cleanly to their static first frame.
  - Synced `site/index.html` (`01`/`02` `kind: "webp"`), refreshed `docs/preview-webp-frames.png` (`17×4`, `1140×3043`), `docs/preview-home.png`, `docs/preview-chat.png`, `ASSETS-LICENSE.md`, `plugin.json`, `marketplace/marketplace.json`, `README.md`, `README.en.md`, `docs/GUIDE.md`, and `docs/GUIDE.zh-CN.md`.
  - Credits: original art `Gemini-Chan Universe by thorzhu` (`CC BY-NC 4.0`); motion assistance via Kling 4.5 Preview & RIFE 4.6.

## [0.7.5] - 2026-12-27

### Fixed
- **Two-Stage Pure-BG Inpainting, Real-Art Live2D Eyelid Squash & Direct Open-to-Open DIS Transitions (`03b`, `05`–`16`)** — Eliminated remaining frozen silhouette ghost outlines, Telea foreground-color smears, blurry Gaussian half-eyelids, fake `^ ^` mid-transition flashes, solid-anatomy hair wobble, and `face_oval` exposure drift (leaving `01-*`, `02-*`, `03a-day-terrace-home*.webp`, and `04-overclock-home*.webp` byte-identical):
  1. **Two-stage donor-excluded `extract_fg_bg`**: excludes an `11px` pure-background moat around `fg_alpha > 0.01` during Telea inpainting so foreground hair/skin/clothing never pollute donor pixels, then composites back strictly inside a `3px` dilated rest footprint (`far_bg_maxdiff == 0.00` across all 10 non-`extra_fn` scenes); fixed `10`, `13`, and `15` hair/bubble polygon overlaps and removed `07` `inpaint_sakura_wall`'s flat white `m_up` block so original pink sakura blossoms remain intact.
  2. **Direct fine-scale DIS open-to-open transitions & target-matched closed intermediates**: replaced forced `closed_poses` (`^ ^` `blink_kf`) detours on open-to-open pairs (`base <-> kf1` on `05`–`16`, all transitions on `12`/`14`/`15`/`16`) with direct full-range (`sharpness = 1.0`) DIS optical flow; routed open-to-closed transitions (`10` `> <`, `13` `:D`, etc.) directly to target-matched closed intermediates with zero fake `^ ^` flash; removed `14`'s synthetic `closed_poses` override.
  3. **Real-art Live2D vertical eyelid mesh squash (`make_geometric_half_eye`)**: replaced blurry Gaussian skin/lash bars with Lash-excluded real-art eyelid canvases + `INTER_CUBIC` vertical iris/lash compression (`scale -> 0.08`) settling smoothly into real AI closed art over `0.74–0.96`.
  4. **Border-ring color alignment & anatomy-safe pacing**: added per-channel `align_roi_border` gain/bias alignment across the `face_oval` feather ring, widened Act II → Act III kinematic bridges to `0.78–1.05s` (gentle `±1.3°` torso / `±2.1–2.3°` head caps), and trimmed `hair_l/r`, `robe_w`, and `coat_l/r` masks to free-hanging outer tips (`2.8–5.5 px`, excluding bare shoulders/torso/bra).
- Rebuilt all 13 Live2D WebPs at full **`1280×800 @ 16 fps`**, `Loop Count: 0`, all **`<= 3.68 MiB`**: `03b` (`3.50 MiB`, `q=78`, `176f`), `05` (`3.45 MiB`, `q=76`), `06` (`3.47 MiB`, `q=62`), `07` (`3.09 MiB`, `q=76`), `08` (`3.53 MiB`, `q=62`), `09` (`2.83 MiB`, `q=76`), `10` (`2.56 MiB`, `q=76`), `11` (`3.38 MiB`, `q=76`), `12` (`3.68 MiB`, `q=72`), `13` (`3.01 MiB`, `q=76`), `14` (`3.29 MiB`, `q=62`), `15` (`3.64 MiB`, `q=76`), `16` (`3.40 MiB`, `q=76`). Refreshed `docs/preview-webp-frames.png` (`1140×2689`, `15×4`).

## [0.7.4] - 2026-12-27

### Fixed
- **Live2D Texture Conservation, Zero-Guillotine Limb Rigging, Head-Tilt Eyelids & Supersampled FX (`03b`, `05`–`16`)** — Root-caused and eliminated every texture amputation, detached sublayer hair/sleeve/thigh cut, tilted-head horizontal eyelid bar, and 1-bit aliased procedural sticker across all 13 Live2D WebPs (leaving `03a-day-terrace-home*.webp` and `04-overclock-home*.webp` untouched):
  1. **Texture-conserving `extract_fg_bg`**: replaced `13px`-dilated `char_poly` Telea moat with deep automatic `GC_FGD` core (`erode_px >= 22`) + `alpha > 0.35` tight `3px`-dilated inpainting zeroed by `force_bg_polys` *after* dilation, eliminating `far_bg > 4px` background erasure (`0` px on `08`–`16`; preserving `16`'s original hand-painted glass condensation heart, `13`'s giant iridescent soap bubble, `08`'s outer dark starry coat sleeve & umbrella circuitry, `07`'s full-width white socks, `12`'s wooden headboard slats, and `06`'s train strap).
  2. **Zero-guillotine articulated limb warps (`body_alpha == fg_alpha` on all 12 scenes `05`–`16`)**: removed hard-cut sublayer holes (`15 arm_toast`, `16 arm_l`, `08 arm_r`, `07 arm_r/leg_l/leg_r`, `09 leg_back/leg_front` + synthetic `bridge_quad`) and replaced them with hair-excluding smooth plateau warps (`15` wineglass lift below pink fish hairpins with zero dark window block or white sleeve notch, `16` index fingertip tap preserving left hair, `08` pointing forearm synced to umbrella torso pivot, `07` knee-below dangle with zero `y=602` thigh step, `09` crossed-calf curl keeping pink frilly shorts ruffle razor-sharp).
  3. **Head-tilt-aligned 3-layer eyelids & snappy transitions**: leveled tilted eye crops by `theta_deg = atan2(cy1-cy0, cx1-cx0)` inside `make_geometric_half_eye` so eyelids close parallel to tilted heads (`15`, `08`, `05`, `10`, `09`, `13`, `16`); fixed `13`'s clipped right upper lash box (`y0: 198 -> 174`); replaced `14`'s upward `^ ^` `blink_kf` clash with exact downward closing `y_close_line` lids (zero iris sliver); tightened `trans` open/close ramps (`0.24/0.52/0.24`).
  4. **`2×`/`4×` Lanczos supersampled diegetic FX**: removed `15`'s floating `O` fizz rings & giant jagged star (replaced with subtle `4×` AA rim glint + radial glow), `05`'s flat floating beige book-page polygon, and `16`'s fake `draw_tinted_heart`; upgraded raindrops, ocean glints, `♪♫` notes, depth-softened sakura petals (attenuated over face), cyan HUD/constellation bloom, `"z z"` sleep wisps, `"//"` blush lines, iridescent soap bubbles, onsen ripples, and `03b` stars/meteors to supersampled AA overlays.
- Rebuilt all 13 Live2D WebPs at full **`1280×800 @ 16 fps`**, `Loop Count: 0`, all `<= 3.82 MiB` (upgrading `08` from `1152×720` to full **`1280×800`**): `03b` (`3.50 MiB`, `q=78`, `176f`), `05` (`3.63 MiB`, `q=76`), `06` (`3.61 MiB`, `q=62`), `07` (`3.21 MiB`, `q=76`), **`08` (`3.74 MiB`, `q=56`, `1280×800`)**, `09` (`3.09 MiB`, `q=76`), `10` (`2.66 MiB`, `q=76`), `11` (`3.67 MiB`, `q=76`), `12` (`3.82 MiB`, `q=72`), `13` (`3.18 MiB`, `q=76`), `14` (`3.53 MiB`, `q=62`), `15` (`3.47 MiB`, `q=72`), `16` (`3.78 MiB`, `q=76`).
- Verified mathematically (`rest_seam == 0`, `raw_bleed == 0`, `far_bg > 4px == 0` on `08`–`16`), via 1:1 native preflight crops, and via independent decoded-WebP forensic audit (`13/13 PASS`, verdict `GO`).

## [0.7.3] - 2026-12-27

### Changed
- **GitHub Repository, Pages & Docs Audit** — Cleaned up outdated `v0.1.0`–`v0.7.0` numbers, typos, redundant tables, orphaned files, and installer bloat while keeping all 15 Animated WebPs, 15 static WebPs, and 32 `themes/*.json` byte-identical:
  - Removed 4 unreferenced SVG leftovers (`assets/{01-hologram,02-twin-theater}-{chat,column}.svg`) and obsolete `scripts/build_chat_webps.py`, pruned dead builder functions/`night_bust` from `scripts/build_theme.py` and unused `base_svg` keys from `scripts/build_column_pets.py`, and added a 0-orphan runtime asset assertion in `scripts/validate_plugin.py` (68 runtime assets).
  - Slimmed `install.sh` and pure-ASCII `install.ps1` to copy only top-level runtime `assets/*.svg` and `assets/*.webp` (104 files total, reducing installed plugin size from ~`71 MiB` to ~`54 MiB`), and updated installer prompts to reflect all 32 presets (17 animated + 15 static).
  - Switched `.github/workflows/ci.yml` macOS runner from `macos-latest` to `macos-15-intel` to eliminate arm64 runner queue timeouts and added runtime `asset_count == 68` checks; staged `docs/social-preview.png` into `_site/` in `.github/workflows/pages.yml`.
  - Regenerated `docs/social-preview.png` (`1280×640`) for `32/32` presets and removed patch-level text from `docs/preview-home.png` summary tile.
  - Updated `site/index.html` (`v0.7.3`, fixed meta description `"all 8" -> "all 32"`, added OpenGraph/Twitter tags, updated AI install prompt), fixed broken link in `.github/PULL_REQUEST_TEMPLATE.md`, expanded `.github/ISSUE_TEMPLATE/bug_report.yml` to all 32 presets, added `32/32` cap note to `.github/ISSUE_TEMPLATE/theme_request.yml`, and added both templates to `scripts/init_template.py`.
  - Polished `README.md` (fixed `扣出 -> 抠出`, `三套 -> 15 套`, removed stale duplicate 32-row English table & internal debug metrics, refreshed directory tree and WCAG AA table), `README.en.md` (added reduced-motion FAQ), `docs/GUIDE.zh-CN.md`, `docs/GUIDE.md`, `CONTRIBUTING.md`, `SECURITY.md`, `plugin.json` (`0.7.3`), and `marketplace/marketplace.json` (`0.7.3`).

## [0.7.2] - 2026-12-27

### Fixed
- **Zero-Ghost, Zero-Tear Full-Collection Animation Audit (`03b` & `05`–`16`)** — Root-caused and eliminated every ear/twin-bun afterimage, cranium/washcloth shear tear, double-eyelash morph ghost, and misaligned eye box across all 13 Live2D WebPs (leaving verified-clean `03a-day-terrace-home.webp` and `04-overclock-home.webp` untouched):
  1. **Ghost-proof `extract_fg_bg` inpainting**: unioned GrabCut `alpha` with full `char_polys` (minus `7px`-eroded `force_bg_polys`), dilated `>= 13px`, and ran `INPAINT_TELEA(radius=11)` + interior smoothing (`sigma >= 5.5`), erasing 100% of cat-ear tips and outer twin buns from `bg_clean` (`bg_lap_p99_inside_fg = 2.0–3.0` on 11/12 scenes).
  2. **Wide padded `make_cranium_mask` & `make_kemonomimi_cone_mask`**: padded cranium boxes `+24px` into empty air with `blur >= 12px` and `>= 34px` `C¹` cosine neck ramps + optional sublayer exclusions (`05`/`09` cheek hand, `06` strap hand, `11`/`13`/`15`/`16` forearm/glass); replaced raw `blur=5px` ellipses with root-projected outward-padded cone masks (`0.0` at/behind skull roots, never slicing `14`'s white washcloth or `06`'s headphone band); lowered `hair_l/r` `y_root` below twin buns; clamped ear angles (`<= 4.2°` global, `±1.8°` on `14`, `±2.2°` on `06`).
  3. **Aperture-gated 3-layer Live2D eyelid deformer & blink-masked transitions**: replaced 2D DIS half-eyes with connected-component aperture-gated eyelid curtains (stationary front bangs on top, smooth bangs-free skin + descending upper lash in middle, crisp unmelted iris behind); replaced all open-eye `morph_roi` cross-dissolves with analytical `blink` bells and 3-phase closed-eye `trans` morphs (`close A -> fine-scale max_px=20.0 closed-eye morph -> open B`, eliminating double eyelashes on `03b f99/f169` and `05`–`16`).
  4. **Expanded silhouettes & corrected eye/face boxes**: expanded `char_poly`/`force_fg` for ears & twin buns on `05, 06, 08, 09, 10, 11, 13, 14, 15, 16`; fixed `13` (`eyes`/`face_oval`/`FACE_RIGS`), `15` (right eye `y +33px`, `face_oval`, `FACE_RIGS`, pool-ledge `legs_w >= 626`), `06` (`force_bg[0]`, `ahoge`, `hand_pin`), `07` (`limbs_cut y=602`, elbow seam), `08` (`force_bg[4]` & cuff cut), `09`/`11` (downward closed `blink_kf`), `10` (gentle plushie lift), `12` (`head_w` above headphones, `q=68`), `14` (full ears + washcloth + entire right braided twin bun locked inside `head_w`), and `16` (bathrobe sleeve cut matched to pivot `(224, 558)`).
- Rebuilt all 13 Live2D WebPs (`Loop Count: 0`): `03b` (`3.41 MiB`, `q=78`, `176f`, `seam=0.96`), `05` (`3.68 MiB`, `q=76`, `seam=0.56`), `06` (`3.57 MiB`, `q=62`, `seam=1.71`), `07` (`3.31 MiB`, `q=76`, `seam=0.78`), **`08` upgraded to `1152×720 @ 16 fps` (`3.82 MiB`, `q=62`, `128f`, `seam=1.56`)**, `09` (`3.05 MiB`, `q=76`, `seam=0.42`), `10` (`2.70 MiB`, `q=76`, `seam=0.54`), `11` (`3.70 MiB`, `q=76`, `seam=0.69`), **`12` upgraded to `q=68` (`3.80 MiB`, `seam=0.63`)**, `13` (`3.29 MiB`, `q=76`, `seam=0.57`), `14` (`3.60 MiB`, `q=62`, `seam=0.94`), `15` (`3.62 MiB`, `q=72`, `seam=0.65`), and **`16` upgraded to `q=76` (`3.84 MiB`, `seam=0.70`)**.
- Verified decoded actual shipped WebP frames (`final_shipped_{14_03b,05_10,11_16}.png`), refreshed `docs/preview-{home,chat,webp-frames}.png`, `site/index.html` (`v0.7.2`), `plugin.json` (`0.7.2`), `marketplace/marketplace.json` (`0.7.2`), `README.md`, and `README.en.md`.

## [0.7.1] - 2026-12-27

### Changed
- **Full Remake of `12 · 霓虹纱帐夜猫窝` (`12-gemini-gamer-canopy-dark`)** — Replaced the desaturated single-handed-console base illustration and static chalk-streak sky with a brand-new `1280×800` neon canopy key visual, 3 sub-`0.4 px` aligned facial keyframes, and upgraded animation rig:
  - **New Base Illustration (`assets/12-gamer-canopy-base.jpg`)**: canonical Gemini-Chan lying forward over a dark-indigo & berry bolster pillow with **both hands symmetrically gripping** a glowing pink-to-cyan translucent handheld console (5 clean fingers per hand, zero floating hardware), cat-paw RGB headphones, lavender off-shoulder cardigan & dark thigh-high stockings, full-width tri-color fairy-light sheer gauze canopy arches + far-right tie-back drape, electric magenta/cyan gamepad + crescent-star neon wall sign, glowing pixel-star windowsill lamp + pastel iced drink, and a crisp meteor-free starry cyberpunk city skyline (`city_mean_diff = 0.00`).
  - **3 New ORB+RANSAC+ECC Aligned Keyframes (`assets/v3-keyframes/12_*.webp`, `220×198`, ROI `(390, 610, 290, 488)`)**:
    - `12_gamer_focus.webp` (`kf1`, downward-right console glare, determined brows, cute puffed-cheek pout): `inliers=511`, `cc_loc=0.99605`, `roi_outer_p95=0.31 px`.
    - `12_impish_blep.webp` (`kf2`, sparkling wide-eyed upward gaze, rosy victory blush, cheeky pink `blep` tongue grin): `inliers=370`, `cc_loc=0.99617`, `roi_outer_p95=0.36 px`.
    - `12_canopy_smile.webp` (`blink_kf`, BOTH eyes symmetrically closed into smooth curved lashes, calm matching smile): `inliers=375`, `cc_loc=0.99585`, `roi_outer_p95=0.35 px`.
  - **Upgraded Rig & Choreography (`scripts/build_bedroom_scenes_live.py`)**: native-hue `_detect_neon_bulbs` (detects 38 pink/cyan/gold canopy bulbs), symmetric `base -> half -> closed -> half -> base` blink timeline, carved wooden headboard V-gap & bedpost finial exclusions, bolster-safe `torso_w` (`y<=656`), rigid flat-core 2-handed `console_w` plateau (`±1.8°`, `4×` mash recoil & victory lift), hip-pivoted curled legs sway (`±3.3°`), double `ぴくぴく` ear twitch (`1.25s, 2.35s`) → perked ears & `3×` ahoge wag, neon sign breathing halo + hair rim tint, windowsill lamp glow, 6 rising pixel stars, and 2 animated diagonal shooting stars across rooftop-hugging `sky_mask`.
  - **Rebuilt Assets**: `assets/12-gamer-canopy-home.webp` (`3.44 MiB`, `1280×800 @ 16 fps`, `q=62`, `128f`, `loop=0`, `med=0.60 / p95=2.61 / max=3.87`, `loop_seam=0.64`, `static=73.9 KiB`, `full_flow_p95=16.24 px`, `max=37.30 px`, `city_mean_diff=0.00`). All other WebPs (`03a`, `03b`, `04`–`11`, `13`–`16`) remain byte-identical.
  - Refreshed `docs/preview-{home,chat,webp-frames}.png`, `site/index.html` (`v0.7.1`), `plugin.json` (`0.7.1`), `marketplace/marketplace.json` (`0.7.1`), `README.md`, and `README.en.md`.

## [0.7.0] - 2026-12-27

### Fixed
- **Extreme Transition & Seam Polish Across `02`, `03b`, `05`–`16`, and All 17 Composer-Top Pets** — Eliminated all 6 pixel-proven deformation, ghosting, and awkward transition root causes while preserving `03a-day-terrace-home.webp` and `04-overclock-home.webp` untouched:
  1. **Detached/ghosted rigid sublayers & missing props**: expanded `15` (`penthouse-neon-spa`) toast arm & cut mask up to `y=180` (`cut=1.0`, zero double wineglass, fizz/starburst locked to rotated rim `(518, 244)`); expanded `16` (`steamy-mirror`) fingertip & cut mask up to `y=298` (`cut=1.0`, heart glass kept BG, zero split V-finger); kept `body_alpha = fg_alpha` with articulated flat-core forearm warps on `10`, `11`, and `13` (zero thigh/hair/soap-bubble holes); removed the mispositioned `force_bg` hole on `09`'s front calf and added a `C⁰`-continuous 32-sample RGB cross-section bridge across `y=166..266` with cozy skirt-hem pivots `(740, 326)` / `(848, 326)`.
  2. **Ghost double-exposed half-eyelids**: replaced linear `48% open + 52% closed` alpha blending across `03b` and `05`–`16` with eye-local fine-scale DIS optical-flow half-blink (`finest_scale=0, patch=8, stride=1, iters=48`, `82%` warped open + `18%` warped closed), eliminating translucent pupils over dark closed lashes, vertical hair-streak stretching, and synthetic skin artifacts.
  3. **Puppet-reset `kf1 -> base -> kf2` flash & compressed `STORY_SEC=10.0` timing**: aligned `STORY_SEC = LOOP_SEC = 8.0` (1:1 wall-clock, `1f = 0.0625s` @ `16 fps`, giving `16` a proper 5-frame ending blink), added `dual_act_envs` (`env1 + env2 == 1.0` across bridges), and switched `05`–`16` timelines to direct `kf1 -> kf1_half/closed -> kf2` transitions.
  4. **Rubber cranium shear, clipped eyes & soft-prop bending**: added `make_cranium_mask` (flat `1.0` plateau enclosing ears, ahoge, twin buns, fish hairpins, `06` headphones, and `14` folded white washcloth, cosine-feathered solely across the neck band), `hierarchical_body_head_disp` (exact `SO(2)` torso→cranium composition clamped `|torso| <= 1.8°`, `|head| <= 3.5°`, palm-cheek pivots on `05` & `09`), `child_joint_offset` parent-joint tracking on `07`/`08`/`09`/`15`/`16`, flat-core plateau masks for `10` plushie & `12` handheld console, `build_inner_face_alpha` guaranteeing `roi_alpha == 1.0` across 100% of both eye ovals while locking outer hair/accessories, and `compute_masked_face_flow` (`max_px=5.5, sigma=3.0`).
  5. **Ghosting `05_window_gaze` keyframe**: regenerated `assets/v2-keyframes/05_window_gaze.webp` as a pure facial-expression-only edit on `assets/05-rainy-cafe-base.jpg` (ORB+RANSAC+ECC `cc=0.99587`, `outer_mae=5.53`, `roi_p95` dropped `12.97 -> 0.78 px`, `outer_p95=0.66 px`).
  6. **SVG animation polish**: offset duplicate keyframe timestamps `+0.02%` instead of dropping stops and added gravity `cubic-bezier` easing to Phase 3 cheer jumps in `scripts/build_column_pets.py` (all 17 pets `132.0–132.6 KiB`); replaced `02-twin-theater-home.svg` Twin A's `92%–96%` `opacity: 0` vanish-teleport with a visible arc hop (`91%->98%`, apex `(92px, -32px)`, `opacity: 1` throughout).
- Rebuilt `03b` (`3.40 MiB`, `q=78`, `176f`, `seam=0.96`, root-pivoted ears + 3-stage resting blink) and `05`–`16` (`05: 3.69 MiB`, `06: 3.69 MiB`, `07: 3.34 MiB`, `08: 3.13 MiB @ 1024×640/14fps`, `09: 3.00 MiB / seam=0.39`, `10: 2.69 MiB`, `11: 3.68 MiB`, `12: 3.22 MiB`, `13: 3.31 MiB`, `14: 3.53 MiB`, `15: 3.80 MiB`, `16: 3.46 MiB`).
- Visually verified every seam, half-blink, closed blink, and joint across frame-by-frame diagnostic sheets (`micro_transitions_v070_{a,b}.png`) and refreshed `docs/preview-{home,chat,webp-frames}.png`, `plugin.json` (`0.7.0`), `marketplace/marketplace.json` (`0.7.0`), `README.md`, and `README.en.md`.

## [0.6.0] - 2026-12-27

### Changed
- **Full Expression & Motion Differentiation Remake for Bedroom (`09`–`12`) & Bathroom (`13`–`16`)** — Replaced all repeated right-eye winks, `^_^` closed-eye grins, shared `TIMELINE` cadence, and generic floating hearts with **16 brand-new ECC-aligned facial expression keyframes (`cc = 0.99397–0.99901`)**, dedicated independent `blink_kf` (reusing existing `*_smile.webp` strictly for eye-blinks), per-scene `SCENE_TIMELINES` + `POSE_OPENNESS` (`scene_eyes_open_weight` gating iris sparkle/gaze off on closed/half-lidded poses), auto-computed bidirectional DIS optical-flow pairs, and bespoke motion & prop choreography (`1280×800 @ 16 fps`, `128f`, `Loop Count: 0`, all `<= 3.69 MiB`):
  - `09-morning-bed-home.webp` (`3.15 MiB`, `q=76`, `seam=0.49`, static `71.8 KiB`): sleepy heavy-lidded `"o"` yawn + stretch lift & slow `1×` calf curl → peaceful downward-lash `u_u` doze + floppy ears + floating pastel **`"z Z"`** letters.
  - `10-velvet-boudoir-home.webp` (`2.86 MiB`, `q=76`, `seam=0.41`, static `62.3 KiB`): startled double ear perk + shy averted `八字眉` fluster + rapid `3×` lace-ribbon fidget → bashful **`> <`** squeeze + crimson blush + plushie cuddle lift + **`//`** blush-steam lines.
  - `11-vanity-mirror-home.webp` (`3.37 MiB`, `q=76`, `seam=0.48`, static `80.1 KiB`): languid half-lidded alluring smirk + smooth hair-sweeping forearm arc → serene sweeping-lash close + calm poised ears + drifting champagne perfume-mist sparkles.
  - `12-gamer-canopy-home.webp` (`3.44 MiB`, `q=76`, `seam=0.44`, static `65.8 KiB`): focused down-right console pout + rapid `4×` button-mash bounce & cyan/magenta screen flash → snappy head-tilt wide-eyed **impish `blep`** tongue grin + bouncy ahoge + pixel-star burst & shooting star.
  - `13-rose-bubble-bath-home.webp` (`3.30 MiB`, `q=76`, `seam=0.42`, static `97.3 KiB`): wide-eyed up-right **`"o"` bubble-blow** + eager arm lift & 6-bubble rainbow stream → radiant open-mouth **`:D` joyful laugh** + prism sparkles.
  - `14-moonlit-onsen-home.webp` (`3.69 MiB`, `q=62`, `seam=0.77`, static `71.2 KiB`): heavy-lidded melted **`"aah"` steamy bliss** + deep slow breathing → luminous **moon-gazing wonder** + 7 golden-emerald fireflies drifting across the bamboo grove.
  - `15-penthouse-neon-spa-home.webp` (`3.69 MiB`, `q=72`, `seam=0.67`, static `80.1 KiB`): asymmetric-brow **cocky smirk** + crisp upright ears → wide-eyed dazzling **`yaeba` fang toast** + high cheers lift & champagne fizz + cyan/magenta starburst flare at glass rim.
  - `16-steamy-mirror-home.webp` (`3.49 MiB`, `q=72`, `seam=0.60`, static `62.5 KiB`): **`"caught!"` startled `"o"` gasp** micro-jump & upright ears → intimate glistening **tender gaze** tapping the painted glass heart with coral condensation glow pulse.
- Removed obsolete unused old `kf1` files (`assets/v3-keyframes/{09_morning_wink,10_velvet_tease,11_vanity_glance,12_canopy_wink}.webp` and `assets/v4-keyframes/{13_bubble_wink,14_onsen_blush,15_penthouse_smirk,16_steamy_wink}.webp`).
- Refreshed `docs/preview-home.png`, `docs/preview-chat.png`, `docs/preview-webp-frames.png`, `plugin.json` (`0.6.0`), `marketplace/marketplace.json` (`0.6.0`), `README.md`, and `README.en.md`.

## [0.5.0] - 2026-12-27

### Added
- **Bathroom Series (`13`–`16`, 8 new presets: `24 → 32/32` Exact Full-Capacity Edition!)** — 4 radically varied bold styles (1 Pearl-Rose Light + 3 Dark), all rendered at full **`1280×800`, `128f @ 16 fps`, `8.0s`** KyoAni 3-act 2.5D Live2D + independent rigid child limbs + root-pivoted kemonomimi + `FACE_RIGS` micro-acting WebPs (`Loop Count: 0`, all `<= 3.77 MiB`) plus `-static` power-saving variants, `*-column.svg` rails, and 11-frame Q-chibi `*-column-pet.svg` composer pets:
  - `assets/13-rose-bubble-bath-home.webp` (`3.19 MiB`, `1280×800 @ 16 fps`, `q=76`, `seam=0.45`, `med=0.41 / max=1.53`, static `97.3 KiB`, `flow p95=23.0 / max=28.3 px`): Parisian marble rose-petal clawfoot tub with raised bubble-catching forearm, drifting iridescent soap bubbles, warm flickering candles, prism sunbeams, wink `kf1`, `^_^` rosy blush `kf2` & rose heart `♡`.
  - `assets/14-moonlit-onsen-home.webp` (`3.66 MiB`, `1280×800 @ 16 fps`, `q=62`, `seam=0.83`, `med=0.80 / max=2.28`, static `71.1 KiB`, `flow p95=30.7 / max=39.6 px`): secluded moonlit Japanese open-air hinoki onsen with continuous pouring bamboo spout stream & expanding emerald ripples, drifting luminous steam, flickering stone lantern, bobbing milk tray, folded washcloth riding head, flushed gaze `kf1`, `^_^` blush `kf2` & steam-heart `♡`.
  - `assets/15-penthouse-neon-spa-home.webp` (`3.72 MiB`, `1280×800 @ 16 fps`, `q=72`, `seam=0.73`, `med=0.55 / max=1.46`, static `80.2 KiB`, `flow p95=19.5 / max=24.4 px`): 60th-floor cyberpunk neon infinity spa with raised mocktail-toast forearm, dangling calves radiating cyan pool ripples, slanted glass rain over byte-locked night skyline, cheeky wink `kf1`, `^_^` laugh `kf2` & glowing neon heart `♡`.
  - `assets/16-steamy-mirror-home.webp` (`3.77 MiB`, `1280×800 @ 16 fps`, `q=72`, `seam=0.80`, `med=0.70 / max=2.64`, static `62.3 KiB`, `flow p95=24.5 / max=38.7 px`): dual-tone warm-coral × cool-sapphire steamy glass partition after-bath POV with fingertip heart-tap forearm, pulsing coral heartbeat halo on traced `♡` heart, trickling glass condensation droplets, right shower steam mist, playful wink `kf1` & `^_^` blush `kf2`.
- Added `assets/13..16-*-base.jpg`, `assets/v4-keyframes/*.webp` (8 ECC affine-aligned ROI pose WebPs, `cc = 0.99546–0.99896`), and reproducible generator `scripts/build_bathroom_scenes_live.py`.

### Changed
- Reached Antigravity's maximum **32 / 32 presets per plugin** (`17` animated + `15` static).
- Updated `scripts/build_theme.py` (32 presets, 4 new WCAG AA palettes, 4 new column rails, 4 new static WebP pairs), `scripts/build_column_pets.py` (17 composer-top pet SVGs), `.github/workflows/ci.yml` (`theme_count == 32`), `site/index.html` (32 presets), `docs/preview-home.png` (`4×5`), `docs/preview-chat.png` (`4×5`), `docs/preview-webp-frames.png` (`15×4`), `plugin.json` (`0.5.0`), `marketplace/marketplace.json` (`0.5.0`), `README.md`, `README.en.md`, `docs/GUIDE.zh-CN.md`, and `docs/GUIDE.md`.

## [0.4.0] - 2026-12-27

### Added
- **Bedroom Series (`09`–`12`, 8 new presets: `16 → 24/32`)** — 4 distinct camera angles & outfits (1 Warm Light + 3 Dark), all rendered as `1280×800`, `128f @ 16 fps` (`q=76`), `8.0s` KyoAni 3-act 2.5D Live2D + independent rigid child-limb + root-pivoted kemonomimi + `FACE_RIGS` micro-acting WebPs (`Loop Count: 0`, all `< 3.5 MiB`) plus `-static` power-saving variants, `*-column.svg` rails, and 11-frame Q-chibi `*-column-pet.svg` composer pets:
  - `assets/09-morning-bed-home.webp` (`3.16 MiB`, `1280×800 @ 16 fps`, `q=76`, `seam=0.64`, `med=0.50 / max=1.88`, static `71.5 KiB`, `flow p95=16.0 / max=36.0 px`): 35° overhead peach-cream bed with raised white-stockinged calves kicking playfully (cast duvet shadows), winking `kf1`, `^_^` rosy cheek-nuzzle `kf2`, `petan` ears, teacup steam & floating rose heart `♡`.
  - `assets/10-velvet-boudoir-home.webp` (`2.94 MiB`, `1280×800 @ 16 fps`, `q=76`, `seam=0.44`, `med=0.40 / max=1.56`, static `61.4 KiB`, `flow p95=24.6 / max=28.0 px`): moonlit plum-rose boudoir with lace-ribbon fidget forearm, cat-plushie cuddle squeeze, teasing cat-smile `kf1`, `^_^` blush `kashige` `kf2`, auto-detected amber fairy-light breathing & crescent moon glow.
  - `assets/11-vanity-mirror-home.webp` (`3.38 MiB`, `1280×800 @ 16 fps`, `q=76`, `seam=0.54`, `med=0.45 / max=1.95`, static `78.9 KiB`, `flow p95=26.4 / max=33.1 px`): champagne-dusk vanity table (face-free mirror) with raised hair-tuck forearm synced to silky hair/chiffon robe wave, shy sidelong glance `kf1`, `^_^` blush `kf2`, chasing brass vanity bulb shimmer & perfume glints.
  - `assets/12-gamer-canopy-home.webp` (`3.49 MiB`, `1280×800 @ 16 fps`, `q=76`, `seam=0.47`, `med=0.42 / max=1.41`, static `65.8 KiB`, `flow p95=22.9 / max=27.5 px`): wide-angle starry canopy bay-window alcove with handheld console glow bounce, rising pixel-stars & hearts `♡`, cheeky wink `kf1`, `^_^` triumphant smile `kf2`, canopy fairy-light shimmer & shooting star.
- Added `assets/09..12-*-base.jpg`, `assets/v3-keyframes/*.webp` (8 ECC affine-aligned ROI pose WebPs, `cc = 0.99297–0.99884`), and reproducible generator `scripts/build_bedroom_scenes_live.py` reusing shared helpers from `scripts/build_v2_scenes_live.py`.

### Changed
- Updated `scripts/build_theme.py` (24 presets, 4 new WCAG AA palettes, 4 new column rails, 4 new static WebP pairs), `scripts/build_column_pets.py` (13 composer-top pet SVGs), `.github/workflows/ci.yml` (`theme_count == 24`), `site/index.html` (24 presets), `docs/preview-home.png`, `docs/preview-chat.png`, `docs/preview-webp-frames.png`, `plugin.json` (`0.4.0`), `marketplace/marketplace.json` (`0.4.0`), `README.md`, `README.en.md`, `docs/GUIDE.zh-CN.md`, and `docs/GUIDE.md`.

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
