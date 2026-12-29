// Public adapter for hosts that own a composer. It deliberately has no model,
// network or text API. State continues while the visual clock is suspended.
(function (root) {
  "use strict";
  const sheet = new URL("poses.webp", document.currentScript.src).href;

  function attach(canvas, { onState = () => {}, onMissing = () => {}, light = false, still = false } = {}) {
    const ctx = canvas.getContext("2d");
    const image = new Image();
    const motion = root.GeminiMotion.createMotion();
    const reduce = matchMedia("(prefers-reduced-motion: reduce)");
    let width, height, scale;
    let ready = false, visible = false, destroyed = false;
    let raf = 0, timer = 0, last = null, slot = -1;
    const quiet = () => still || reduce.matches;
    const canDraw = () => ready && visible && width && height && !document.hidden && !destroyed;

    function stop() {
      cancelAnimationFrame(raf);
      clearTimeout(timer);
      raf = timer = 0;
    }

    function draw(now) {
      raf = 0;
      if (!canDraw()) return;
      const next = Math.floor(now * .06);
      if (next === slot) { raf = requestAnimationFrame(draw); return; }
      slot = next;
      motion.advance(last === null ? 0 : Math.max(0, now - last));
      last = now;
      const reduced = quiet();
      root.GeminiPaint.paint(ctx, image, motion.sample(reduced), width, height, light);
      if (reduced) return;
      const delay = motion.sleepFor();
      if (!delay) raf = requestAnimationFrame(draw);
      else if (Number.isFinite(delay)) timer = setTimeout(wake, delay);
    }

    function wake() {
      clearTimeout(timer);
      timer = 0;
      if (canDraw() && !raf) raf = requestAnimationFrame(draw);
    }

    function resume() {
      stop();
      last = null;
      slot = -1;
      if (quiet() || document.hidden || !visible) motion.park();
      wake();
    }

    function resize() {
      if (destroyed) return;
      const rect = canvas.getBoundingClientRect();
      scale = Math.min(devicePixelRatio, 2);
      width = rect.width;
      height = rect.height;
      canvas.width = Math.round(width * scale);
      canvas.height = Math.round(height * scale);
      ctx.setTransform(scale, 0, 0, scale, 0, 0);
      ctx.imageSmoothingQuality = "high";
      resume();
    }

    const turns = root.GeminiTurns.create(phase => {
      // Charge elapsed time to the old phase, never the action that woke it.
      const now = performance.now();
      if (last !== null && canDraw()) motion.advance(Math.max(0, now - last));
      motion.change(phase);
      last = canDraw() ? now : null;
      slot = -1; // Input and stop signals can paint at the next refresh.
      onState(phase);
      wake();
    });
    const bounds = new ResizeObserver(resize);
    const view = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      resume();
    });
    document.addEventListener("visibilitychange", resume);
    reduce.addEventListener("change", resume);
    resize();
    bounds.observe(canvas);
    view.observe(canvas);
    image.onload = () => { ready = true; resume(); };
    image.onerror = onMissing;
    image.src = sheet;
    return {
      ...turns,
      setTheme(options) {
        light = !!options.light;
        still = !!options.still;
        resume();
      },
      destroy() {
        destroyed = true;
        turns.destroy();
        stop();
        bounds.disconnect();
        view.disconnect();
        image.onload = image.onerror = null;
        document.removeEventListener("visibilitychange", resume);
        reduce.removeEventListener("change", resume);
        // Release the backing store on navigation, not just the frame loop.
        canvas.width = canvas.height = 0;
      }
    };
  }

  root.GeminiCompanion = { attach };
})(window);
