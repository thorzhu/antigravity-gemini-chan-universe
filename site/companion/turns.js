// One logical turn may span many tool calls / stream chunks. Only the host
// knows when the turn is over. This module never sees prompts or responses.
(function (root) {
  "use strict";

  function create(publish, clock = globalThis) {
    const pending = new Map();
    const closed = new Set(); // bounded replay guard, not a transcript
    let phase = "idle", timer, destroyed = false;

    function show(next, hold = 0) {
      clock.clearTimeout(timer);
      if (hold) timer = clock.setTimeout(() => show("idle"), hold);
      if (phase === next) return;
      phase = next;
      publish(phase);
    }

    function busy() {
      for (const turn of pending.values()) if (turn.streaming) return "answering";
      return "waiting";
    }

    function settle(id, result) {
      if (destroyed || !pending.has(id)) return false;
      pending.get(id).detach?.();
      pending.delete(id);
      closed.add(id);
      if (closed.size > 64) closed.delete(closed.values().next().value);
      if (pending.size) show(busy());
      else show(result, result === "error" ? 2200 : 940);
      return true;
    }

    return {
      status: () => ({ phase, active: pending.size }),
      input(hasText) {
        if (destroyed || pending.size) return;
        if (hasText) show("typing", 1150);
        else if (phase === "typing") show("idle");
      },
      start(id, signal) {
        if (destroyed || typeof id !== "string" || !id.trim() || pending.has(id) || closed.has(id)) return false;
        if (signal?.aborted) return false;
        const turn = { streaming: false };
        if (signal) {
          const stop = () => settle(id, "stopped");
          signal.addEventListener("abort", stop, { once: true });
          turn.detach = () => signal.removeEventListener("abort", stop);
        }
        pending.set(id, turn);
        show(busy());
        return true;
      },
      chunk(id) {
        // Only the first real content changes the state. Never restart a lap.
        const turn = pending.get(id);
        if (destroyed || !turn || turn.streaming) return false;
        turn.streaming = true;
        show("answering");
        return true;
      },
      finish: id => settle(id, "done"),
      cancel: id => settle(id, "stopped"),
      fail: id => settle(id, "error"),
      destroy() {
        destroyed = true;
        clock.clearTimeout(timer);
        for (const turn of pending.values()) turn.detach?.();
        pending.clear();
        closed.clear();
      }
    };
  }

  if (typeof module !== "undefined" && module.exports) module.exports = { create };
  else root.GeminiTurns = { create };
})(globalThis);
