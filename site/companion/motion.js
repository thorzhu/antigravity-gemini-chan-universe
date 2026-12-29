// Pose math in stage units. Keeping it independent of the canvas also makes
// foot contacts, loop closure and interrupted returns testable without a DOM.
(function (root) {
  "use strict";
  const tau = 2 * Math.PI;
  const radius = 628, depth = 88, strides = 10, contact = .27;
  const step = tau * radius / strides;
  const fract = value => value - Math.floor(value);
  const clamp = value => Math.max(0, Math.min(1, value));
  const mix = (a, b, k) => a + (b - a) * k;
  function ease(value) {
    const k = clamp(value);
    return k * k * (3 - 2 * k);
  }

  function runner(lap, steering = 0) {
    const track = tau * fract(lap);
    const angle = track + steering;
    const cos = Math.cos(angle), sin = Math.sin(angle);
    const cycle = fract(lap * strides);
    const size = .90 + .1 * Math.cos(track);
    const x = radius * Math.sin(track), y = depth * (Math.cos(track) - 1);
    const height = 123 - 8 * Math.cos(2 * tau * (cycle - contact / 2));

    function leg(side) {
      const phase = fract(cycle + (side < 0 ? .5 : 0));
      const swing = clamp((phase - contact) / (1 - contact));
      const air = Math.sin(Math.PI * swing);
      // Stance travels backwards by exactly the body's arc length. During
      // recovery the cubic has matching take-off and touchdown velocities.
      const reach = step * (contact / 2 - phase + ease(swing)) - 20 * air * air;
      const lift = air * air * (52 + 28 * Math.cos(Math.PI * swing));
      const bend = Math.sqrt(Math.max(0, 62 ** 2 -
        (reach ** 2 + (height - lift - 31) ** 2) / 4));
      const delta = height - lift - 31;
      const d = Math.hypot(reach, delta) || 1;
      function project(forward, up) {
        const a = angle + forward / radius;
        return [(radius + side * 15) * Math.sin(a) - radius * sin,
          depth * (Math.cos(a) - cos) - up * size];
      }
      return {
        hip: project(0, height),
        knee: project(reach / 2 + delta * bend / d, height - delta / 2 + reach * bend / d),
        ankle: project(reach, lift + 31),
        sole: project(reach, lift),
        roll: .56 + air * (.62 + .82 * Math.cos(Math.PI * swing)),
        planted: phase < contact
      };
    }

    const left = leg(1), right = leg(-1);
    const length = Math.hypot(cos, .46 * sin);
    return {
      x, y, size, cos, sin, cycle, height,
      near: cos >= 0 ? left : right, far: cos >= 0 ? right : left,
      // The spark is on a separate path, not parented to the bobbing head.
      starX: x + (296 + 18 * Math.sin(3 * angle)) * cos / length,
      starY: y - 322 * size - .46 * sin * (sin < 0 ? 381 : 244) / length
        + 17 * Math.sin(angle * 4)
    };
  }

  function createMotion() {
    let phase = "idle", elapsed = 0, since = 0, energy = 0, lap = 0;
    let blink = 0, nextBlink = 3600, celebrate = false;
    let steering = 0, goal = 0;

    function park() {
      elapsed = since = energy = lap = blink = steering = goal = 0;
      celebrate = false;
      nextBlink = 3600;
    }

    function active() { return phase === "answering" || phase === "waiting"; }
    function change(next) {
      const wasBusy = active();
      celebrate = next === "done" && energy > .7;
      phase = next;
      elapsed = 0;
      // First token, retries and overlapping calls do not reset the stride.
      if (!wasBusy && active()) since = energy > 0 ? 180 : 0;
      // The chord back to the desk is half the remaining turn. Steer
      // independently of the root so she doesn't run backwards to land.
      if (wasBusy && !active()) goal = energy > .55 ? Math.PI * (1 - lap) : 0;
      if (active()) goal = 0;
      if (phase === "idle") nextBlink = 3600;
      blink = 0;
    }

    function advance(ms) {
      elapsed += ms;
      if (active()) since += ms;
      const moving = active() && since >= 180;
      if (moving || energy > 0) {
        const dt = Math.min(64, ms, moving && !energy ? since - 180 : ms);
        const turn = dt * .016;
        steering += Math.max(-turn, Math.min(turn, goal - steering));
        energy = clamp(energy + dt / (moving ? 460 : -570));
        if (energy === 0) steering = goal = 0;
        lap = energy === 0 ? 0 : fract(lap + dt / 5000 * (.52 + .48 * ease(energy)));
      }
      if (phase === "idle" && elapsed >= nextBlink) {
        blink = elapsed - nextBlink < 155 ? 1 : 0;
        if (!blink) nextBlink = elapsed + 4100;
      }
    }

    function sample(quiet) {
      const weight = quiet ? 0 : energy;
      return { phase, elapsed: quiet ? 0 : elapsed, weight, lap, blink: quiet ? 0 : blink,
        busy: active(), celebrate: !quiet && celebrate, radius: ease((weight - .34) / .66), pose: runner(lap, steering) };
    }

    // Delay to the next visual deadline. Zero means run at display cadence.
    function sleepFor() {
      if (active() && !energy && since < 180) return 180 - since;
      if (active() || energy) return 0;
      if (phase === "idle") return Math.max(1, nextBlink + (blink ? 155 : 0) - elapsed);
      if (phase === "typing") return 33;
      // Static completion, stop and error poses wake on the next real
      // transition, not on every display tick of the feedback interval.
      return Infinity;
    }
    return { change, advance, sample, sleepFor, park };
  }

  if (typeof module !== "undefined" && module.exports) module.exports = { runner, createMotion };
  else root.GeminiMotion = { runner, createMotion };
})(globalThis);
