# 追星桌宠 · Star chase

**只在试穿网站运行。** 在「追星桌宠」中输入几个字，发送示例问题，再试试立即完成、停止、连续提问、瞬时回复和异常重试。问题只显示在本页，示例回答来自本地。切回首页或聊天区就会释放桌宠。系统减少动画模式保留状态反馈，不跑圈。

**Playground only.** The existing theme wallpaper is a passive image, not a chat event source. This opt-in view demonstrates a composer with a local sample stream. It does not install a hook, read a transcript, contact a model or modify the native plugin. All 19 dynamic presets remain available in the picker and the expandable grid.

![Theme playground and Star chase preview](preview-companion.png)

## Offline preview / 本地预览

From the repository root, use a new output directory:

~~~sh
python3 scripts/build_playground.py --out-dir dist/preview
~~~

Open `dist/preview/index.html` in a browser and choose **Star chase**, or use `#orbit` for the direct view. This is the same staging command Pages runs. The staged catalog is generated from `themes/*.json`; no parallel list of theme values is maintained. The original individual JSON URLs are still published. The first ten selections in a quick burst should not initiate ten full animation downloads.

## Integrating an owned composer / 在自有聊天界面接线

Load the classic scripts `turns.js`, `motion.js`, `paint.js` and `player.js` in order, from `site/companion/`. Keep `poses.webp` beside the player. Do **not** load `demo.js` in the host: its timer is a sample, not a completion signal. Give the canvas a dedicated row above the input (e.g. width 100%, height clamp(140px, 24vw, 240px), pointer-events none).

~~~js
const pet = GeminiCompanion.attach(canvas, {
  light: false,
  still: false, // the OS reduced-motion preference always takes priority
  onState: phase => { status.textContent = phase; }
});

// Pass only a boolean after IME composition, not the draft.
function onDraftChanged(hasText) { pet.input(hasText); }

// Call after acceptance. Use a fresh opaque string per logical request.
// The host owns its stream and cancellation. Text stays in the host.
async function displayReply(id, stream, signal) {
  if (!pet.start(id, signal)) return;
  try {
    for await (const part of stream) {
      if (signal.aborted) break;
      appendToHost(part);
      if (part) pet.chunk(id);
    }
    if (signal.aborted) pet.cancel(id);
    else pet.finish(id);
  } catch (error) {
    if (signal.aborted) pet.cancel(id);
    else pet.fail(id);
    throw error;
  }
}

// On theme change: pet.setTheme({ light, still });
// On view exit: pet.destroy();
~~~

- `idle → typing → waiting → answering → done`. Edits expire after a quiet interval. The first chunk changes state once; subsequent chunks cannot restart the lap. A reply inside 180 ms does not launch a run.
- `stopped` and `error` return without a victory jump. An optional AbortSignal interrupts only its own turn. Register a replacement before cancelling the previous ID. Only the last outstanding turn can land the companion. The last 64 settled IDs are guarded against late replays.
- The track and feet share an arc-length coordinate. The head stays unmirrored. The star moves separately, while the character steers toward the desk during the return. Offscreen and hidden views suspend the drawing clock. Quiet mode draws a static pose on state changes.
- No final client integration has been inferred from per-model-call hooks. A real integration needs both a rendering surface and the end of the entire user turn, not just the first HTTP response or one tool result.

## Sources / 素材来源

[Gemini-Chan Universe by thorzhu](https://github.com/thorzhu/antigravity-gemini-chan-universe) · [visual assets, CC BY-NC 4.0](../ASSETS-LICENSE.md). The 8-cell pose sheet repacks the existing `assets/chibi-frames/chibi-*.png` artwork. The fallback posters (`site/companion/<stem>.webp`) are the first full frames of each dynamic `assets/*-home.webp`. No outside character art or generation service is required. To rebuild these checked-in web-only assets, use `bash scripts/build_companion_art.sh` with FFmpeg (libwebp) and webpmux. Neither is required to run the demo.

## Checks / 复验

~~~sh
node --test tests/companion.test.cjs
python3 scripts/validate_plugin.py
# Optional: local Playwright with Chromium; CHROMIUM_PATH can point to a browser.
node tests/playground.cjs dist/preview
node tests/compare.cjs /path/to/previous-pages dist/preview 7
~~~

For the comparison, stage the previous revision with its own Pages recipe: copy `site/index.html`, `themes/*.json` and the top-level `assets/*.svg` and `assets/*.webp` into the corresponding site paths. The harness alternates fresh contexts after warmup and serves both directories from disk, without a server. It measures the time when controls exist and when images fire load, not end-to-end network latency. Requested bytes count uncompressed file bodies including cancelled requests. The ten successive theme choices are 60 ms apart. Main-thread task time is not total CPU, and JS heap excludes image, canvas and GPU memory.

The upstream comparator has no interactive player. Report its new view separately: two seconds of idle before the first blink, five seconds of chase, and event-to-next-canvas-draw latency. These are drawing calls, not a guarantee of display refresh rate.
