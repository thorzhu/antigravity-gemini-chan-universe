// node --test tests/companion.test.cjs. No display, model or dependencies.
const test = require("node:test");
const assert = require("node:assert/strict");
const { create } = require("../site/companion/turns.js");
const { runner, createMotion } = require("../site/companion/motion.js");

function fixture() {
  const events = [], queue = new Map();
  let now = 0;
  const clock = {
    setTimeout(f, ms) { queue.set(f, now + ms); return f; },
    clearTimeout(f) { queue.delete(f); }
  };
  const advance = ms => {
    now += ms;
    for (const [f, until] of queue) if (now >= until) { queue.delete(f); f(); }
  };
  const t = create(phase => events.push(phase), clock);
  return { t, advance, events, queue };
}

test("typing extends just one quiet deadline and cannot fake a request", () => {
  const { t, advance, events, queue } = fixture();
  t.input(true);
  advance(1000);
  t.input(true);
  advance(600);
  assert.equal(queue.size, 1);
  assert.equal(t.status().phase, "typing");
  advance(600);
  assert.deepEqual(events, ["typing", "idle"]);
  t.input(true);
  t.input(false);
  assert.equal(queue.size, 0);
  for (const id of ["", "   ", null, 0]) assert.equal(t.start(id), false);
});

test("first chunk advances once; stale and duplicate events do not resurrect a turn", () => {
  const { t, events, advance } = fixture();
  assert(t.start("a"));
  assert(!t.start("a"));
  advance(90000);
  assert.equal(t.status().phase, "waiting");
  assert(t.chunk("a"));
  for (let i = 0; i < 1000; i++) assert(!t.chunk("a"));
  assert(t.finish("a"));
  assert(!t.start("a"));
  assert(!t.chunk("a"));
  assert(!t.cancel("a"));
  advance(950);
  assert.deepEqual(events, ["waiting", "answering", "done", "idle"]);
});

test("interleaved turns, stop, retry, error, recovery and teardown", () => {
  const { t, events, queue, advance } = fixture();
  t.start("old");
  t.chunk("old");
  t.start("new");
  t.input(true);
  assert.deepEqual(t.status(), {phase: "answering", active: 2});
  t.cancel("old");
  t.finish("old");
  assert.deepEqual(t.status(), {phase: "waiting", active: 1});
  t.cancel("new");
  t.start("retry");
  advance(2500);
  assert.equal(t.status().phase, "waiting");
  t.fail("retry");
  advance(500);
  t.input(true);
  t.start("fresh");
  assert(!t.fail("retry"));
  t.finish("fresh");
  t.destroy();
  advance(5000);
  assert(!t.start("late"));
  assert.equal(queue.size, 0);
  assert.deepEqual(events, ["waiting", "answering", "waiting", "stopped", "waiting", "error", "typing", "waiting", "done"]);
});

function step(m, count) {
  for (let i = 0; i < count; i++) m.advance(1000 / 60);
}

test("sub-180ms and interrupted replies do not make a victory jump", () => {
  for (const [end, frames] of [["done", 9], ["stopped", 60], ["error", 120]]) {
    const m = createMotion();
    m.change("waiting");
    step(m, frames);
    if (frames === 9) assert.equal(m.sample(false).weight, 0);
    m.change(end);
    assert(!m.sample(false).celebrate);
    step(m, 36);
    assert.equal(m.sample(false).weight, 0);
  }
});

test("no snap when the first token arrives or a new question interrupts landing", () => {
  const m = createMotion();
  m.change("waiting");
  step(m, 73);
  const flight = m.sample(false);
  assert.equal(flight.radius, 1);
  m.change("answering");
  assert.equal(m.sample(false).lap, flight.lap);
  m.change("done");
  step(m, 13);
  const returning = m.sample(false);
  assert(returning.celebrate && returning.weight > 0 && returning.weight < 1);
  m.change("waiting");
  assert.equal(m.sample(false).radius, returning.radius);
  assert(!m.sample(false).celebrate);
  step(m, 2);
  assert(m.sample(false).weight > returning.weight);
  assert.equal(m.sample(true).radius, 0);
  m.park();
  m.change("idle");
  assert.equal(m.sample(false).weight, 0);
  assert(m.sleepFor() > 3000);
});

test("two feet: 20 planted intervals, no sliding through bends, continuous loop", () => {
  const contact = [null, null], count = [0, 0];
  for (let j = 0; j < 6000; j++) {
    const p = runner(j / 6000);
    const feet = p.cos >= 0 ? [p.near,p.far] : [p.far,p.near];
    feet.forEach((f,i) => {
      assert([...f.hip, ...f.knee, ...f.ankle, ...f.sole].every(Number.isFinite));
      if (!f.planted) { contact[i] = null; return; }
      const here = [p.x + f.sole[0], p.y + f.sole[1]];
      if (!contact[i]) { contact[i] = here; count[i]++; }
      assert(Math.hypot(here[0]-contact[i][0], here[1]-contact[i][1]) < 1e-7);
    });
    const dx = p.starX - p.x - 31*p.cos;
    const dy = p.starY - p.y + (p.height+189)*p.size;
    assert(dx*p.cos - dy*p.sin > 150);
    assert(Math.hypot(dx,dy) > 205);
  }
  assert.deepEqual(count,[10,10]);
  assert.deepEqual(runner(0), runner(1));
});

test("an AbortSignal only terminates its own live request", () => {
  const { t, events } = fixture();
  const a = new AbortController(), b = new AbortController();
  a.abort();
  assert(!t.start("early", a.signal));
  assert(t.start("keep"));
  assert(t.start("interrupt", b.signal));
  t.chunk("interrupt");
  b.abort();
  assert(!t.finish("interrupt"));
  assert.deepEqual(t.status(), { phase: "waiting", active: 1 });
  t.finish("keep");
  assert.deepEqual(events, ["waiting", "answering", "waiting", "done"]);
});

test("every chase frame can stop and settle; hidden clocks cannot replay a missed lap", () => {
  const m = createMotion();
  for (let frame = 0; frame < 300; frame++) {
    m.change("waiting");
    step(m, 45 + frame);
    m.change("answering");
    m.change(["done","stopped","error"][frame % 3]);
    step(m, 35);
    const parked = m.sample(false);
    assert.equal(parked.weight, 0);
    assert.equal(parked.radius, 0);
    assert.equal(m.sleepFor(), Infinity);
  }
  m.change("waiting");
  step(m, 80);
  m.park();
  m.change("done");
  assert(!m.sample(false).celebrate);
  assert.equal(m.sample(false).radius, 0);
});

test("landing turns into the home stretch, not away from the laptop", () => {
  let checked = 0;
  for (let frame = 0; frame < 300; frame++) {
    const m = createMotion();
    m.change("answering");
    step(m, 48 + frame);
    m.change("done");
    let last;
    for (let i = 0; i < 35; i++) {
      step(m, 1);
      const { weight, radius, pose } = m.sample(false);
      const x = radius * pose.x;
      // Ignore the small pivot and the final jump. Otherwise the visible
      // supporting stride must face the direction of fast lateral travel.
      if (weight > .62 && Math.abs(x-last) > 12 && Math.abs(pose.cos) > .2) {
        assert((x-last) * pose.cos > 0);
        checked++;
      }
      last = x;
    }
  }
  assert(checked > 2000);
});
