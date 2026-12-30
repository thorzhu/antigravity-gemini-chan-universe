# Complete guide to building Antigravity animated themes

English | [中文](GUIDE.zh-CN.md)

This guide explains how Antigravity loads UI theme plugins, documents the platform limits, and gives repeatable steps to build SVG animations, dual-layer `chatColumn` rails, and `<= 4 MiB` Animated WebP wallpapers.

## How Antigravity themes work

Antigravity discovers global plugins from `~/.gemini/config/plugins/<dir>/` on macOS and Linux, or `%USERPROFILE%\.gemini\config\plugins\<dir>\` on Windows. Each theme plugin uses three parts.

1. `plugin.json` declares plugin metadata. Antigravity ignores unknown top-level keys, so do not use VS Code `package.json` manifests.
2. `themes/<id>.json` registers up to 32 JSONC presets (maximum `64 KiB` per file). Each preset defines `id`, `label`, `mode`, `seeds`, `syntax`, and `wallpapers`.
3. `assets/` stores icons and wallpapers referenced by relative paths contained inside the plugin directory.

### Hard platform boundaries

Antigravity renders wallpapers inside passive `<img>` elements. Keep these limits in mind before designing effects.

- No JavaScript runs inside wallpapers. You cannot react to typing, mouse hover, thinking state, or tool execution events inside a global theme wallpaper.
- Theme plugins cannot restyle arbitrary app DOM widgets, add neon borders to the real composer input, or play audio.
- `wallpapers.home` applies a fixed vertical fade mask into `seeds.background`: `100%` at `0%` to `12%`, `60%` at `35%`, `25%` at `55%`, `7%` at `72%`, and `0%` at `85%` to `100%`. Place characters, waveforms, and badges in the upper `65%` of the frame.
- SVG wallpapers must be `<= 512 KiB`, valid UTF-8 XML with root `<svg xmlns="http://www.w3.org/2000/svg">`, no `<!DOCTYPE>` subset, and no external subresources. They render via `<img src="data:image/svg+xml,...">`.
- Raster wallpapers (`.webp`, `.png`, `.jpg`, `.jpeg`) must be `<= 4 MiB`. Animated `.webp` is supported. `.gif` is not supported.
- Chat wallpapers sit behind assistant prose and translucent code blocks (`bg-muted` around 4% tint). Keep the central reading area clear and drop corner characters to `15%` to `25%` opacity.

### Choosing SVG versus Animated WebP

Use SVG when you need razor-sharp geometry, small file sizes (`2 KiB` to `180 KiB`), and `prefers-reduced-motion: reduce` stylesheet control. Use Animated WebP when you want organic 2D character motion (eye blinking, rising steam, blowing hair), multi-layered glow bloom, fireworks, or liquid waveforms up to `4 MiB`.

| Capability | Secure-mode SVG | Animated WebP |
| --- | --- | --- |
| Max size | `512 KiB` | `4 MiB` |
| Character blinking and hair motion | Not practical with static PNGs | Native frame-by-frame motion |
| Glow bloom and particle density | Limited (avoid heavy filters) | Full raster fidelity |
| Crisp 3D vector lines and rails | Native | Rasterized |
| `prefers-reduced-motion` control | Native CSS media query | Not controlled by CSS inside WebP |

This repository uses unified **`1280×800` (16:10), `20–30 fps`** Animated WebPs across all 20 pure dynamic presets (`12 / 32` plugin slots free; legacy `-static` presets were removed in `v0.11.0`): `01` and `02` run `6.0s @ 30 fps` Kling 4.5 Preview + RIFE 4.6 loops on `home`; `03a` runs a forward-only seamless `5.17s @ 24 fps` DIS loop; `04` runs a `6.0s @ 24 fps` cosmic-stage loop (`1280×800`); `03b` and `05–16` run `20–24 fps` razor-sharp, rim-lit continuous bidirectional DIS optical-flow animations; `17` (Coastal Glass Conservatory) pairs a sunlit Light WebP with a starry Dark WebP under one shared `label` for automatic OS Light/Dark switching; and `18` (Crimson Torii Storm) delivers a full-body dead-center finale at `120f @ 20 fps`. In Chat, all 20 presets (`01`–`18`) reuse those full-bleed WebPs at low opacity (`0.22–0.30`) while mounting a **native 60fps vector + `1024×512` `poses.webp` Star Chase companion** (`10.5s` loop sampled from `site/companion/motion.js`, falling back to resting pose `0` under `prefers-reduced-motion`) with seasonal snow/petals/hydrangea/fireflies/crimson-storm/bokeh/holo particles in `chatColumn` (`*-column-pet.svg`, `430.9–432.6 KiB`).

## How to build pure SVG effects safely

Chromium executes declarative CSS and SMIL inside `<img src="data:image/svg+xml,...">`. Follow these rules to avoid silent rendering bugs.

1. Embed any raster sprite once inside `<defs>` as `data:image/webp;base64,...` and reuse it with `<use href="#id"/>`. Do not duplicate base64 payloads or use `xlink:href`.
2. Add `transform-box: fill-box;` alongside `transform-origin: center;` on individual SVG shapes (stars, bars, discs). Use explicit user-unit coordinates (`transform-origin: 1420px 385px;`) for full-scene rings.
3. Avoid `feGaussianBlur` animation to keep GPU overhead low. Use translucent layered strokes, radial gradients, and animated `<mask>` sheen bands instead.
4. Use CSS 3D transforms inside `@keyframes` for tilted orbital rings:

```css
@keyframes holo-3d-gyro {
	from { transform: perspective(900px) rotateX(62deg) rotateY(22deg) rotateZ(0deg); }
	to { transform: perspective(900px) rotateX(62deg) rotateY(22deg) rotateZ(360deg); }
}
```

5. Use `stroke-dashoffset` with `stroke-dasharray` to animate energy pulses along circuit traces and constellation lines.
6. Wrap every SMIL `<animateMotion>` group in `<g class="smil-live">` because `@media (prefers-reduced-motion: reduce)` does not pause SMIL timelines automatically:

```css
.smil-static { opacity: 0; }
@media (prefers-reduced-motion: reduce) {
	.smil-live { display: none; }
	.smil-static { opacity: 0.85; }
}
```

7. Set `gradientUnits="userSpaceOnUse"` on any `<linearGradient>` applied to a purely vertical or horizontal `<line>`. A zero-width or zero-height line collapses the default `objectBoundingBox` gradient and renders invisible in Chromium.

## How to build undistorted `chatColumn` rails

Antigravity anchors `wallpapers.chatColumn` to the reading column bounds (`3rem` wider than the text on each side) at any window width and renders SVGs with `object-fit: fill`. A single root `viewBox` stretches horizontally on wide panes and clips on tall panes.

Use a root `<svg>` with no `viewBox`, and place two narrow nested `<svg>` strips pinned to opposite edges:

```xml
<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
	<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMinYMid meet">
		<!-- Left rail geometry inside x=0..48 -->
	</svg>
	<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMaxYMid meet">
		<!-- Right rail geometry inside x=0..48 -->
	</svg>
</svg>
```

At `900x500` (wide), each rail scales to `24px` wide on the extreme outer edges. At `450x800` (narrow portrait), each rail scales to `38.4px` wide. Neither case touches the text inside the `48px` outer margin.

All 20 dynamic presets use the **native 60fps Star Chase companion layout** (`scripts/build_column_pets.py`): a root `<svg>` with no `viewBox` wraps `<svg x="4%" y="0" width="92%" height="100%" viewBox="0 0 780 260" preserveAspectRatio="xMidYMax meet">` so the character, orbit ring, shadow, articulated IK legs, and 4-point star sit flush above the single-line composer top border, paired with an ambient snow/petal/hydrangea/firefly/bokeh layer (dimmed over the center code column) and resting pose `0` fallback governed by `prefers-reduced-motion`.

## How to convert a video clip into an Animated WebP wallpaper

### Prepare clean source video

When generating loops with AI video tools (such as Veo, Runway, or Kling), ask for a locked-off camera, solid dark (`#0B0E1A`) or bright pastel (`#F7F9FE`) background, zero UI widgets, zero text captions, and motion kept inside the upper `65%` of the frame.

If your source video already contains mock UI chrome, record the pixel coordinates of the clean character and VFX region before trimming.

### Pick the loop mode

- Use `--loop-mode pingpong` for reversible cyclic motion such as eye blinking, gentle head sway, or drifting clouds (or replace ping-pong with a forward-only DIS bridge as `scripts/build_day_terrace_live.py` does for `03a-day-terrace-home.webp` at `24 fps`).
- Use `--loop-mode xfade` for directional motion such as rising mug steam, falling petals, or expanding fireworks (so steam never flows backward).
- **Ghost-free advanced loops** (avoid raw `xfade` double-head / double-mug artifacts):
  - For subtle character drift at the loop seam (`04-overclock-home.webp`, `1280×800 @ 24 fps`), align the face with `cv2.findTransformECC` (`MOTION_TRANSLATION`) and blend across an `INTER_CUBIC` bidirectional DIS optical-flow bridge (`scripts/upgrade_overclock_home.py --video <mp4>`).
  - For multi-expression character animations (`03b-night-observatory-home.webp`, `7.5s @ 24 fps`, `180` frames), keep adjacent keyframe displacements `<= 20 px` around a shared silhouette (e.g., two-handed mug-holding poses) and run continuous bidirectional DIS optical flow at `24 fps` for silky real-video motion with zero slideshow snaps or ghosting (`scripts/build_night_observatory_live.py`).

### Run `scripts/video_to_webp.py`

Install `ffmpeg` compiled with `libwebp_anim` first. On macOS with Homebrew, install `ffmpeg` and verify `ffmpeg -encoders | grep libwebp_anim` prints `libwebp_anim`.

Example command for a dark night window clip cropped to the right `1015x459` region with smooth left, top, and bottom cosine feathering:

```bash
python3 scripts/video_to_webp.py \
  --input source.mp4 \
  --output assets/custom-night-home.webp \
  --bg "#0B0E1A" \
  --canvas 1280x720 \
  --crop 1015:459:265:76 \
  --place 265:0 \
  --feather 155:0:36:120 \
  --start 5.5 \
  --end 9.85 \
  --loop-mode xfade \
  --fade 0.85 \
  --max-mb 3.85
```

The script generates a grayscale cosine alpha mask with Python stdlib (`struct` and `zlib`), composites the feathered clip onto the target hex canvas, and tries encoding from `1280x720@16fps q=76` down to `960x540@10fps q=56` until the output fits below `--max-mb`.

## Regenerate everything from source

All build scripts used to generate this plugin live in `scripts/` with no hardcoded personal paths (required tools are resolved from `PATH`).

1. **Rebuild the 4-equal-cell chibi sprite sheet** (`assets/chibi-frames/*.png` -> `assets/gemini-chibi-sheet.png`, requires `ffmpeg`):

```bash
python3 scripts/rebuild_chibi_sheet.py
```

2. **Rebuild the `03a`/`03b`/`04` Animated WebP Home wallpapers** from your own source clips (the original videos are not distributed in this repository; requires `ffmpeg` with `libwebp_anim` and `webpmux`):

```bash
python3 scripts/build_video_wallpapers.py \
  --day-night-video path/to/day-night.mp4 \
  --overclock-video path/to/overclock.mp4 \
  --out-dir assets
```

3. **Rebuild all 20 composer-top Star Chase companion SVGs** (requires `node`):

```bash
python3 scripts/build_column_pets.py
```

4. **Rebuild `03a` forward-only terrace WebP, `03b` multi-pose WebP, `04` ghost-free cosmic-stage WebP, and `05–18` 2.5D Live2D WebPs** (via `uv` with `pillow`, `numpy`, `scipy`, `opencv-python-headless`):

```bash
uv run --with pillow --with numpy --with opencv-python-headless \
  python3 scripts/build_day_terrace_live.py --video path/to/day-night.mp4
uv run --with pillow --with numpy --with opencv-python-headless \
  python3 scripts/upgrade_overclock_home.py --video path/to/overclock.mp4
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_night_observatory_live.py
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_v2_scenes_live.py
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_bedroom_scenes_live.py
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_bathroom_scenes_live.py
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_conservatory_live.py
uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
  python3 scripts/build_crimson_torii_live.py
```

5. **Build the deterministic runtime-only release ZIP** (excludes source PNGs, `docs/`, and `scripts/`):

```bash
python3 scripts/build_release.py --write-sha-file
```

### Pairing Light and Dark presets for System auto-switching

Antigravity registers presets by `(label, mode)`. Giving one `"light"` JSON and one `"dark"` JSON the exact same `"label"` (as `17-gemini-conservatory-day.json` and `17-gemini-conservatory-night.json` do with `"Gemini娘 · 玻璃海景花房"`) makes Antigravity switch between them automatically whenever **Settings → Appearance → Color mode** is set to **System**.

## How to validate and troubleshoot

### Run the local validator

Run `scripts/validate_plugin.py` from the repository root after any edit:

```bash
python3 scripts/validate_plugin.py
```

The script checks `plugin.json` keys, theme JSON limits (`<= 64 KiB`), WCAG AA contrast ratios (`>= 4.5:1`), wallpaper path containment, SVG XML and `prefers-reduced-motion` compliance, `.smil-live` guards for `<animateMotion>`, WebP `<= 4 MiB` limits, and `Loop Count: 0` when `webpmux` is installed.

### Check live plugin registration on macOS or Linux

Query the running Antigravity Language Server to confirm discovery without dumping full skill text:

```bash
: "${ANTIGRAVITY_LS_ADDRESS:=localhost:5387}"
curl -sS -X POST "http://${ANTIGRAVITY_LS_ADDRESS}/exa.language_server_pb.LanguageServerService/GetAllPlugins" \
  -H "Content-Type: application/json" \
  -H "x-codeium-csrf-token: ${ANTIGRAVITY_CSRF_TOKEN}" \
  -d '{}' | jq '[.plugins[]? | select(.path | endswith("/antigravity-gemini-chan-universe")) | {name, version, disabled: (.disabled // false), themeCount: (.themes | length)}]'
```

### Common issues

- Theme does not appear in the plugin list. Confirm the manifest is named `plugin.json` (not `package.json`), verify `themes/*.json` passes `python3 scripts/validate_plugin.py`, and restart Antigravity if the UI cache is stale.
- An SVG wallpaper turns blank or reverts. Check that file size is `<= 512 KiB`, root element declares `xmlns="http://www.w3.org/2000/svg"`, and no external image URL or `<!DOCTYPE>` exists.
- A vertical or horizontal gradient line disappears. Add `gradientUnits="userSpaceOnUse"` with explicit coordinates to the `<linearGradient>`.
- A `chatColumn` SVG stretches across text. Remove the root `viewBox` and nest separate `xMinYMid meet` and `xMaxYMid meet` strip SVGs.
- Wallpapers look dimmed near the bottom on the Home screen. That fade is built into Antigravity's Home view (`72%` to `100%`). Raise the main subject into the upper `65%` of the image.
- An Animated WebP does not load. Verify size is `<= 4 MiB` and the file header starts with `RIFF....WEBP` (rename or convert `.gif` files, because `.gif` is rejected).
