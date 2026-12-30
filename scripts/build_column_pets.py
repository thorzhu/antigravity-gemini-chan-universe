#!/usr/bin/env python3
"""Build all 17 native chatColumn Star Chase companion SVGs from site/companion/motion.js + poses.webp."""

import base64
import json
import math
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
COMPANION_DIR = ROOT / "site" / "companion"
MOTION_JS = COMPANION_DIR / "motion.js"
POSES_WEBP = COMPANION_DIR / "poses.webp"

MAX_SVG_BYTES = 512 * 1024
ALLOWED_KEYFRAME_PROPS = {"transform", "opacity", "stroke-dashoffset", "animation-timing-function"}

LOOP_MS = 10500.0
LOOP_SEC = LOOP_MS / 1000.0
SAMPLE_HZ = 30

# Exact clip paths from site/companion/paint.js (512-unit source cell coordinates).
HAND_D = "M326 269L361 270L368 240L416 245V403L356 409L343 348L309 307Z"
SLEEVE_D = "M229 242L262 272L161 315L119 318L124 292L148 287L148 270L175 266L207 254Z"
CLIP_PATHS = {
    "cp-throw": "M0 0H358V232L430 248V512H0Z",
    "cp-eyelids": "M196 212Q215 193 247 216L246 241Q220 247 200 239ZM269 207Q300 193 324 208L319 237Q295 243 273 236Z",
    "cp-head": "M80 0H432V216L344 195L323 215Q257 275 178 214L150 182L80 210Z",
    "cp-coat": "M49 192L174 158H355L370 229H417V408H347L331 349L316 381L283 386Q268 366 229 377L177 371L129 407L116 429H47Z",
    "cp-boot": "M273 454Q283 439 306 435L357 457V510H284L276 466Z",
    "cp-front": "M50 0H448V357L352 373L314 390L280 394L235 398L184 388L140 368L50 358Z",
    "cp-sleeve": SLEEVE_D,
    "cp-hand": HAND_D,
}
SHOULDERS_D = f"M0 0H512V512H0Z{SLEEVE_D}{HAND_D}"

THEME_CONFIGS = [
    {
        "id": "01-hologram",
        "out_svg": "01-hologram-column-pet.svg",
        "light": False,
        "particle_kind": "holo",
        "particle_colors": ["#7DD3FC", "#FF66A8", "#5CE1B8", "#8294FF"],
        "particle_opacity": 0.42,
    },
    {
        "id": "02-twin-theater",
        "out_svg": "02-twin-theater-column-pet.svg",
        "light": False,
        "particle_kind": "pixel",
        "particle_colors": ["#7DD3FC", "#FF66A8", "#F2C96B", "#C49BFF"],
        "particle_opacity": 0.44,
    },
    {
        "id": "03a-day-terrace",
        "out_svg": "03a-day-terrace-column-pet.svg",
        "light": True,
        "particle_kind": "sakura",
        "particle_colors": ["#F472B6", "#FB7185", "#38BDF8", "#F59E0B"],
        "particle_opacity": 0.44,
    },
    {
        "id": "03b-night-observatory",
        "out_svg": "03b-night-observatory-column-pet.svg",
        "light": False,
        "particle_kind": "snow",
        "particle_colors": ["#FFFFFF", "#DCEEFF", "#7DD3FC", "#C49BFF"],
        "particle_opacity": 0.46,
    },
    {
        "id": "04-overclock",
        "out_svg": "04-overclock-column-pet.svg",
        "light": False,
        "particle_kind": "starlight",
        "particle_colors": ["#7DD3FC", "#FF66A8", "#F2C96B", "#FFFFFF"],
        "particle_opacity": 0.44,
    },
    {
        "id": "05-rainy-cafe",
        "out_svg": "05-rainy-cafe-column-pet.svg",
        "light": False,
        "particle_kind": "cafe",
        "particle_colors": ["#F7CA88", "#F2A872", "#FF8FA3", "#F4EDE6"],
        "particle_opacity": 0.42,
    },
    {
        "id": "06-sunset-train",
        "out_svg": "06-sunset-train-column-pet.svg",
        "light": False,
        "particle_kind": "starlight",
        "particle_colors": ["#FFD07B", "#FF9D7E", "#FF82A9", "#D3A4FF"],
        "particle_opacity": 0.44,
    },
    {
        "id": "07-sakura-study",
        "out_svg": "07-sakura-study-column-pet.svg",
        "light": True,
        "particle_kind": "sakura",
        "particle_colors": ["#F472B6", "#FB7185", "#FDA4AF", "#F59E0B"],
        "particle_opacity": 0.44,
    },
    {
        "id": "08-cyber-rain",
        "out_svg": "08-cyber-rain-column-pet.svg",
        "light": False,
        "particle_kind": "holo",
        "particle_colors": ["#5CE4FF", "#72F2E0", "#FF6EB4", "#C89BFF"],
        "particle_opacity": 0.44,
    },
    {
        "id": "09-morning-bed",
        "out_svg": "09-morning-bed-column-pet.svg",
        "light": True,
        "particle_kind": "sakura",
        "particle_colors": ["#F472B6", "#FB7185", "#FCD34D", "#FDA4AF"],
        "particle_opacity": 0.42,
    },
    {
        "id": "10-velvet-boudoir",
        "out_svg": "10-velvet-boudoir-column-pet.svg",
        "light": False,
        "particle_kind": "starlight",
        "particle_colors": ["#FFD485", "#FF82B6", "#DFA8FF", "#FFA3C7"],
        "particle_opacity": 0.44,
    },
    {
        "id": "11-vanity-mirror",
        "out_svg": "11-vanity-mirror-column-pet.svg",
        "light": False,
        "particle_kind": "cafe",
        "particle_colors": ["#F7D192", "#FFB891", "#FF91A9", "#F7EFEA"],
        "particle_opacity": 0.42,
    },
    {
        "id": "12-gamer-canopy",
        "out_svg": "12-gamer-canopy-column-pet.svg",
        "light": False,
        "particle_kind": "holo",
        "particle_colors": ["#82D6FF", "#FF7AB8", "#D1A3FF", "#FFD680"],
        "particle_opacity": 0.44,
    },
    {
        "id": "13-rose-bubble-bath",
        "out_svg": "13-rose-bubble-bath-column-pet.svg",
        "light": True,
        "particle_kind": "sakura",
        "particle_colors": ["#F472B6", "#FB7185", "#7DD3FC", "#FDA4AF"],
        "particle_opacity": 0.42,
    },
    {
        "id": "14-moonlit-onsen",
        "out_svg": "14-moonlit-onsen-column-pet.svg",
        "light": False,
        "particle_kind": "snow",
        "particle_colors": ["#E6FFF8", "#7BE8C8", "#F5D28A", "#FFFFFF"],
        "particle_opacity": 0.44,
    },
    {
        "id": "15-penthouse-neon-spa",
        "out_svg": "15-penthouse-neon-spa-column-pet.svg",
        "light": False,
        "particle_kind": "holo",
        "particle_colors": ["#68E5FF", "#FF72C2", "#D19EFF", "#7FF2E8"],
        "particle_opacity": 0.44,
    },
    {
        "id": "16-steamy-mirror",
        "out_svg": "16-steamy-mirror-column-pet.svg",
        "light": False,
        "particle_kind": "starlight",
        "particle_colors": ["#FF9E8A", "#FF7FA8", "#8CE2FF", "#FFD485"],
        "particle_opacity": 0.44,
    },
    {
        "id": "17-conservatory-day",
        "out_svg": "17-conservatory-day-column-pet.svg",
        "light": True,
        "particle_kind": "hydrangea",
        "particle_colors": ["#7EC8E3", "#F4A7C3", "#9BE0D5", "#F6D27C"],
        "particle_opacity": 0.48,
        "orbit_col": "#16789C",
        "orbit_op": "0.30",
        "shadow_col": "#133D58",
        "shadow_op": "0.18",
        "halo_col": "#3CC6E8",
        "halo_op": "0.42",
        "halo_fade_col": "#438eff",
    },
    {
        "id": "17-conservatory-night",
        "out_svg": "17-conservatory-night-column-pet.svg",
        "light": False,
        "particle_kind": "firefly",
        "particle_colors": ["#66F0B8", "#FFD97D", "#7DD3FC", "#D0A9FF"],
        "particle_opacity": 0.56,
        "orbit_col": "#89D8FF",
        "orbit_op": "0.28",
        "shadow_col": "#020816",
        "shadow_op": "0.42",
        "halo_col": "#66F0B8",
        "halo_op": "0.48",
        "halo_fade_col": "#438eff",
    },
    {
        "id": "18-crimson-torii",
        "out_svg": "18-crimson-torii-column-pet.svg",
        "light": False,
        "particle_kind": "crimson_storm",
        "particle_colors": ["#FF5C8A", "#FFD166", "#D6A8FF", "#FF8FB1"],
        "particle_opacity": 0.52,
        "orbit_col": "#FF9EB5",
        "orbit_op": "0.30",
        "shadow_col": "#120618",
        "shadow_op": "0.42",
        "halo_col": "#FFBA66",
        "halo_op": "0.48",
        "halo_fade_col": "#a855f7",
    },
]

PARTICLE_SPECS = [
    (56, 40, 12.5, -2.1, 1.00, "a"),
    (112, 180, 15.0, -7.4, 0.85, "b"),
    (168, 90, 11.2, -5.0, 1.10, "c"),
    (228, 260, 16.4, -11.8, 0.78, "a"),
    (286, 20, 13.4, -3.6, 0.95, "b"),
    (344, 150, 10.6, -8.2, 1.05, "c"),
    (402, 70, 14.8, -1.5, 0.82, "a"),
    (460, 220, 12.0, -9.7, 1.12, "b"),
    (518, 110, 15.8, -4.3, 0.90, "c"),
    (576, 30, 11.6, -6.9, 1.00, "a"),
    (634, 195, 14.2, -12.4, 0.86, "b"),
    (692, 85, 10.8, -2.8, 1.08, "c"),
    (748, 240, 16.0, -10.1, 0.80, "a"),
    (804, 55, 12.8, -5.5, 0.96, "b"),
    (852, 165, 13.8, -7.9, 0.92, "c"),
    (138, 310, 14.5, -13.2, 0.75, "b"),
    (488, 285, 11.8, -3.2, 0.88, "a"),
    (720, 300, 15.4, -8.8, 0.84, "c"),
]


def fmt_num(v: float, nd: int = 1) -> str:
    if abs(v) < 10 ** (-(nd + 1)):
        return "0"
    s = f"{v:.{nd}f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def fmt_pct(p: float) -> str:
    s = f"{max(0.0, min(100.0, p)):.2f}".rstrip("0").rstrip(".")
    return (s or "0") + "%"


def sample_motion_js(hz: int) -> list[dict]:
    """Sample site/companion/motion.js deterministically at `hz` across one 10.5s seamless loop."""
    node = shutil.which("node")
    if not node:
        raise RuntimeError("node is required on PATH to sample site/companion/motion.js")

    js = r"""
const { createMotion } = require(process.argv[1]);
const hz = Number(process.argv[2]);
const loopMs = 10500;
const n = Math.round(loopMs * hz / 1000);
const dt = loopMs / n;
const m = createMotion();
const out = [];
let tDone = null;

m.change("idle");
for (let i = 0; i <= n; i++) {
  const t = i * dt;
  const prev = (i - 1) * dt;
  if (i > 0) {
    if (prev < 1400 && t >= 1400) m.change("typing");
    if (prev < 3000 && t >= 3000) m.change("waiting");
    if (prev < 3700 && t >= 3700) m.change("answering");
    const pre = m.sample(false);
    if (tDone === null && pre.busy && pre.lap >= 0.89 && t > 6000) {
      m.change("done");
      tDone = t;
    }
    if (tDone !== null && prev < tDone + 940 && t >= tDone + 940) {
      m.change("idle");
    }
  }
  const s = m.sample(false);
  // Crisp single idle blink matching paint.js's 155ms closed-eyelid duration.
  const blink = (s.phase === "idle" && t >= 650 && t < 805) ? 1 : 0;
  out.push({
    t: Math.round(t * 100) / 100,
    phase: s.phase,
    elapsed: s.elapsed,
    weight: s.weight,
    radius: s.radius,
    lap: s.lap,
    busy: s.busy,
    celebrate: s.celebrate,
    blink,
    pose: s.pose,
  });
  if (i < n) m.advance(dt);
}
console.log(JSON.stringify(out));
"""
    proc = subprocess.run(
        [node, "-e", js, str(MOTION_JS), str(hz)],
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    )
    samples = json.loads(proc.stdout)
    assert samples[0]["weight"] == 0 and samples[-1]["weight"] == 0
    assert samples[0]["phase"] == "idle" and samples[-1]["phase"] == "idle"
    assert samples[0]["blink"] == 0 and samples[-1]["blink"] == 0
    return samples


def unwrap_deg(seq: list[float]) -> list[float]:
    """Keep angles continuous (no +-180 deg wrap-around spins)."""
    if not seq:
        return seq
    out = [seq[0]]
    for a in seq[1:]:
        d = a - out[-1]
        while d > 180.0:
            d -= 360.0
        while d < -180.0:
            d += 360.0
        out.append(out[-1] + d)
    return out


def rdp_indices(vals: list[tuple[float, ...]], pcts: list[float], tols: tuple[float, ...],
                forced: set[int]) -> list[int]:
    """Iterative RDP simplification keeping endpoints and forced indices (visibility/flip cuts)."""
    n = len(vals)
    if n <= 2:
        return list(range(n))
    keep = {0, n - 1} | forced
    must = sorted(keep)
    stack = [(must[i], must[i + 1]) for i in range(len(must) - 1) if must[i + 1] - must[i] > 1]
    while stack:
        a, b = stack.pop()
        pa, pb = pcts[a], pcts[b]
        span = pb - pa
        if span <= 1e-9:
            continue
        va, vb = vals[a], vals[b]
        best_i = -1
        best_ratio = 1.0
        for i in range(a + 1, b):
            u = (pcts[i] - pa) / span
            vi = vals[i]
            for j, tol in enumerate(tols):
                interp = va[j] + (vb[j] - va[j]) * u
                ratio = abs(vi[j] - interp) / tol
                if ratio > best_ratio:
                    best_ratio = ratio
                    best_i = i
        if best_i != -1:
            keep.add(best_i)
            if best_i - a > 1:
                stack.append((a, best_i))
            if b - best_i > 1:
                stack.append((best_i, b))
    return sorted(keep)


def format_kf_block(name: str, stops: list[tuple[float, str, bool]]) -> str:
    """Format @keyframes with compact syntax; step_after=True sets animation-timing-function:steps(1,end)."""
    if not stops:
        return ""
    merged: list[tuple[float, str, bool]] = []
    for p, prop_css, is_step in stops:
        p = max(0.0, min(100.0, round(p, 2)))
        if merged and p <= merged[-1][0]:
            if merged[-1][0] >= 100.0:
                merged[-1] = (100.0, prop_css, is_step)
                continue
            p = min(100.0, round(merged[-1][0] + 0.01, 2))
        merged.append((p, prop_css, is_step))
    if merged[0][0] > 0.0:
        merged.insert(0, (0.0, merged[0][1], merged[0][2]))
    if merged[-1][0] < 100.0:
        merged.append((100.0, merged[-1][1], merged[-1][2]))

    # Drop redundant interior holds with identical CSS and same step flag.
    compact: list[tuple[float, str, bool]] = [merged[0]]
    for i in range(1, len(merged) - 1):
        p, css, st = merged[i]
        if css == compact[-1][1] and css == merged[i + 1][1] and not st and not compact[-1][2]:
            continue
        compact.append((p, css, st))
    compact.append(merged[-1])

    # Group consecutive stops sharing identical CSS? Keep per-stop simple & valid for validate_plugin.py regex.
    parts = []
    for p, css, is_step in compact:
        step = ";animation-timing-function:steps(1,end)" if is_step else ""
        parts.append(f"{fmt_pct(p)}{{{css}{step}}}")
    return f"@keyframes {name}{{{''.join(parts)}}}"


def build_opacity_kf(name: str, pcts: list[float], vis: list[bool]) -> str:
    """Build crisp 0/1 opacity keyframes with steps(1,end) transitions."""
    stops: list[tuple[float, str, bool]] = [(0.0, f"opacity:{1 if vis[0] else 0}", True)]
    for i in range(1, len(vis)):
        if vis[i] != vis[i - 1]:
            stops.append((pcts[i], f"opacity:{1 if vis[i] else 0}", True))
    stops.append((100.0, f"opacity:{1 if vis[-1] else 0}", True))
    return format_kf_block(name, stops)


def build_numeric_kf(
    name: str,
    pcts: list[float],
    vals: list[tuple[float, ...]],
    tols: tuple[float, ...],
    fmt_fn,
    active_mask: list[bool] | None = None,
    cut_indices: set[int] | None = None,
) -> str:
    """Build RDP-simplified numeric transform keyframes with optional step cuts at cos==0 flips."""
    n = len(pcts)
    cuts = set(cut_indices or ())
    forced: set[int] = set()
    if active_mask is not None:
        # Only emit keyframes while visible (plus 1 boundary frame outside so snaps never interpolate into view).
        for i in range(n):
            if active_mask[i]:
                if i == 0 or not active_mask[i - 1]:
                    forced.add(i)
                if i == n - 1 or not active_mask[i + 1]:
                    forced.add(i)
    for c in cuts:
        if 0 < c < n:
            forced.add(c - 1)
            forced.add(c)
    if active_mask is not None:
        # Build forced runs only across active intervals; outside active intervals hold nearest value.
        filtered_forced = {i for i in forced if active_mask[i] or i in cuts or (i + 1 in cuts)}
        # Include first and last active indices; skip inactive interior frames during RDP.
        active_idxs = [i for i in range(n) if active_mask[i]]
        if not active_idxs:
            return format_kf_block(name, [(0.0, fmt_fn(vals[0]), False), (100.0, fmt_fn(vals[0]), False)])
        keep_set = {0, n - 1, active_idxs[0], active_idxs[-1]} | filtered_forced
        # Run RDP over each contiguous active run.
        runs = []
        s_idx = active_idxs[0]
        prev = active_idxs[0]
        for idx in active_idxs[1:]:
            if idx == prev + 1:
                prev = idx
            else:
                runs.append((s_idx, prev))
                s_idx = prev = idx
        runs.append((s_idx, prev))
        for r0, r1 in runs:
            sub_vals = vals[r0 : r1 + 1]
            sub_pcts = pcts[r0 : r1 + 1]
            sub_forced = {c - r0 for c in cuts if r0 <= c <= r1} | {c - 1 - r0 for c in cuts if r0 <= c - 1 <= r1}
            for k in rdp_indices(sub_vals, sub_pcts, tols, sub_forced):
                keep_set.add(r0 + k)
        idxs = sorted(keep_set)
    else:
        idxs = rdp_indices(vals, pcts, tols, forced)

    stops: list[tuple[float, str, bool]] = []
    for k, i in enumerate(idxs):
        # Immediately before a cut index, hold with steps(1,end) so the flip happens cleanly at index c.
        is_step = (i + 1) in cuts or (
            active_mask is not None and not active_mask[i] and k + 1 < len(idxs) and active_mask[idxs[k + 1]]
        )
        stops.append((pcts[i], fmt_fn(vals[i]), is_step))
    return format_kf_block(name, stops)


def leg_bone_data(samples: list[dict], which: str) -> dict:
    """Compute exact projected bone transforms (hip, thigh, knee, shin, ankle, boot) with unwrapped angles."""
    hips, knees, ankles, th_angs, th_lens, sh_angs, sh_lens, bt_angs, sizes, sides = (
        [], [], [], [], [], [], [], [], [], []
    )
    for s in samples:
        p = s["pose"]
        f = p[which]
        side = 1.0 if p["cos"] >= 0 else -1.0
        size = p["size"]
        hx, hy = f["hip"]
        kx, ky = f["knee"]
        ax, ay = f["ankle"]
        d_th = math.hypot(kx - hx, ky - hy)
        d_sh = math.hypot(ax - kx, ay - ky)
        hips.append((hx, hy))
        knees.append((kx, ky))
        ankles.append((ax, ay))
        th_angs.append(math.degrees(math.atan2(ky - hy, kx - hx)))
        sh_angs.append(math.degrees(math.atan2(ay - ky, ax - kx)))
        th_lens.append(d_th / 62.0)
        sh_lens.append(d_sh / 62.0)
        bt_angs.append(math.degrees(f["roll"]))
        sizes.append(size)
        sides.append(side)

    # Unwrap angles ONLY within same-side runs (cuts at cos==0 handle flips via steps(1,end)).
    cuts = {i for i in range(1, len(samples)) if (samples[i]["pose"]["cos"] >= 0) != (samples[i - 1]["pose"]["cos"] >= 0)}
    for arr in (th_angs, sh_angs, bt_angs):
        start = 0
        for end in sorted(cuts) + [len(arr)]:
            arr[start:end] = unwrap_deg(arr[start:end])
            start = end

    return {
        "hip": [(hips[i][0], hips[i][1], sizes[i]) for i in range(len(samples))],
        "knee": [(knees[i][0], knees[i][1], sizes[i]) for i in range(len(samples))],
        "ankle": [(ankles[i][0], ankles[i][1], sizes[i]) for i in range(len(samples))],
        "thigh": [(hips[i][0], hips[i][1], th_angs[i], th_lens[i], sizes[i]) for i in range(len(samples))],
        "shin": [(knees[i][0], knees[i][1], sh_angs[i], sh_lens[i], sizes[i]) for i in range(len(samples))],
        "boot": [(ankles[i][0], ankles[i][1], sizes[i] * sides[i], sizes[i], bt_angs[i]) for i in range(len(samples))],
        "cuts": cuts,
    }


def build_shared_animation(hz: int = SAMPLE_HZ) -> tuple[str, list[dict]]:
    """Generate compact, high-fidelity CSS @keyframes matching site/companion/motion.js + paint.js."""
    samples = sample_motion_js(hz)
    n = len(samples)
    pcts = [s["t"] * 100.0 / LOOP_MS for s in samples]

    # Exact branch visibility flags matching paint.js lines 196-214.
    vis_sit, vis_smile, vis_blink, vis_spark = [], [], [], []
    vis_cheer, vis_throw, vis_crouch, vis_run = [], [], [], []
    vis_pivot2, vis_pivot3, vis_side, vis_head2, vis_head3 = [], [], [], [], []
    vis_orbit, vis_star, vis_trails = [], [], []

    root_vals, shadow_vals, orbit_vals = [], [], []
    sit_vals, smile_vals, spark_vals, cheer_vals, throw_vals, crouch_vals = [], [], [], [], [], []
    torso_vals, side_vals, arm_sl_vals, arm_hd_vals, head_vals = [], [], [], [], []
    star_vals, halo_vals, t1_vals, t2_vals = [], [], [], []

    cos_cuts = {i for i in range(1, n) if (samples[i]["pose"]["cos"] >= 0) != (samples[i - 1]["pose"]["cos"] >= 0)}

    for s in samples:
        w = s["weight"]
        rad = s["radius"]
        p = s["pose"]
        busy = s["busy"]
        cel = s["celebrate"]
        el = s["elapsed"]
        ph = s["phase"]
        side = 1.0 if p["cos"] >= 0 else -1.0
        throwing = busy and s["lap"] < 0.09 and w < 0.54
        smile = cel and el < 820.0
        typing = ph == "typing"

        is_sit_branch = w < 0.24
        is_cheer = (not is_sit_branch) and cel and w < 0.62
        is_throw = (not is_sit_branch) and (not is_cheer) and throwing and w < 0.50
        is_crouch = (not is_sit_branch) and (not is_cheer) and (not is_throw) and w < 0.43
        is_run = (not is_sit_branch) and (not is_cheer) and (not is_throw) and (not is_crouch)

        pivot = abs(p["cos"]) < 0.19
        h_smile = abs(p["cos"]) < 0.31 and p["sin"] < 0

        vis_sit.append(is_sit_branch and not smile)
        vis_smile.append(is_sit_branch and smile)
        vis_blink.append(is_sit_branch and (not smile) and s["blink"] == 1)
        vis_spark.append(is_sit_branch and (not smile) and typing)
        vis_cheer.append(is_cheer)
        vis_throw.append(is_throw)
        vis_crouch.append(is_crouch)
        vis_run.append(is_run)
        vis_pivot2.append(is_run and pivot and p["sin"] >= 0)
        vis_pivot3.append(is_run and pivot and p["sin"] < 0)
        vis_side.append(is_run and not pivot)
        vis_head2.append(is_run and (not pivot) and (not h_smile))
        vis_head3.append(is_run and (not pivot) and h_smile)

        vis_orbit.append(rad > 0.001)
        star_vis = (w > 0 and (busy or cel)) or (busy and w == 0)
        vis_star.append(star_vis)
        vis_trails.append(w > 0 and (busy or cel) and rad > 0.005)

        rx = p["x"] * rad
        ry = p["y"] * rad
        root_vals.append((rx, ry))
        shadow_vals.append(((150.0 - 70.0 * w) / 150.0,))
        orbit_vals.append((-88.0 * rad, max(0.001, rad)))

        # sit() / smile() transforms.
        stretch = math.sin(el / 81.0)
        nod = stretch * 0.028 if typing else 0.0
        sc_sit = 1.36
        sit_vals.append((sc_sit * (1.0 + w * 0.12), sc_sit * (1.0 + nod - w * 0.38), math.degrees(nod * 0.46)))
        sc_sm = 1.04
        smile_vals.append((sc_sm * (1.0 + w * 0.12), sc_sm * (1.0 + nod - w * 0.38), math.degrees(nod * 0.46)))
        spark_vals.append((159.0 - stretch * 15.0, 207.0 - 16.0 * stretch, 9.0 + 4.0 * stretch))

        # cheer / throw / crouch transforms (matching paint.js lines 199-213).
        jump = math.sin(math.pi * max(0.0, min(1.0, (w - 0.24) / 0.38)))
        cheer_vals.append((-67.0 * jump,))
        throw_vals.append((1.0 + 0.11 * math.sin((w - 0.24) * 10.0),))
        crouch_vals.append((0.94 + 0.06 * math.sin((w - 0.24) * 16.5),))

        # run() torso / arms / head.
        stride = math.sin(p["cycle"] * 2.0 * math.pi)
        torso_vals.append((-p["height"] * p["size"], p["size"], math.degrees((0.04 * stride + 0.035) * p["cos"])))
        side_vals.append((side * (0.84 + 0.16 * abs(p["cos"])),))
        arm_sl_vals.append((math.degrees(0.18 * stride),))
        arm_hd_vals.append((math.degrees(-0.18 * stride),))
        head_vals.append((
            31.0 * p["cos"],
            (-p["height"] - 189.0 + 3.0 * stride) * p["size"],
            math.degrees(p["cos"] * (0.035 + 0.036 * math.sin(p["cycle"] * 4.0 * math.pi - 0.6))),
            1.04 * p["size"],
        ))

        # Star & halo (matching paint.js lines 176-194).
        if w == 0 and busy:
            sx, sy, sr, halo_r = -120.0, -116.0, 28.0, 0.5
        else:
            k = min(1.0, w / 0.54)
            sx = -120.0 + (p["starX"] - p["x"] + 120.0) * k + (58.0 * math.sin(math.pi * k) if throwing else 0.0)
            target = -116.0 + (p["starY"] - p["y"] + 116.0) * k - (4.0 if throwing else 225.0) * math.sin(math.pi * k)
            sy = min(39.0 - p["y"] * rad, target)
            sr = 19.0 + 40.0 * k
            stage_y = sy + p["y"] * rad
            halo_r = max(0.5, min(sr * 1.8, 711.0 + stage_y, 109.0 - stage_y, 899.0 - abs(sx + p["x"] * rad)))
        star_vals.append((sx, sy, sr))
        halo_vals.append((sx, sy, halo_r))
        t1_vals.append((sx - p["cos"] * 76.0, sy + p["sin"] * 71.0 + 16.0, max(0.5, rad * 15.0)))
        t2_vals.append((sx - p["cos"] * 105.0, sy + p["sin"] * 99.0 - 8.0, max(0.5, rad * 8.0)))

    far = leg_bone_data(samples, "far")
    near = leg_bone_data(samples, "near")
    run_active = [vis_run[i] for i in range(n)]
    side_active = [vis_side[i] for i in range(n)]

    kfs = [
        # Root & stage overlays
        build_numeric_kf("kr", pcts, root_vals, (0.4, 0.4),
                         lambda v: f"transform:translate({fmt_num(v[0])}px,{fmt_num(v[1])}px)",
                         active_mask=[s["radius"] > 0.001 for s in samples]),
        build_numeric_kf("ksh", pcts, shadow_vals, (0.01,),
                         lambda v: f"transform:scale({fmt_num(v[0], 3)},1)",
                         active_mask=[s["weight"] > 0 for s in samples]),
        build_opacity_kf("kov", pcts, vis_orbit),
        build_numeric_kf("ko", pcts, orbit_vals, (0.5, 0.008),
                         lambda v: f"transform:translate(0,{fmt_num(v[0])}px) scale({fmt_num(v[1], 3)})",
                         active_mask=vis_orbit),
        # Star & halo & trails
        build_opacity_kf("ksv", pcts, vis_star),
        build_numeric_kf("ks", pcts, star_vals, (0.5, 0.5, 0.5),
                         lambda v: f"transform:translate({fmt_num(v[0])}px,{fmt_num(v[1])}px) scale({fmt_num(v[2], 2)})",
                         active_mask=vis_star),
        build_numeric_kf("khv", pcts, halo_vals, (0.6, 0.6, 0.8),
                         lambda v: f"transform:translate({fmt_num(v[0])}px,{fmt_num(v[1])}px) scale({fmt_num(v[2], 1)})",
                         active_mask=[vis_star[i] and samples[i]["weight"] > 0 for i in range(n)]),
        build_opacity_kf("khl", pcts, [vis_star[i] and samples[i]["weight"] > 0 for i in range(n)]),
        build_opacity_kf("ktv", pcts, vis_trails),
        build_numeric_kf("kt1", pcts, t1_vals, (0.6, 0.6, 0.4),
                         lambda v: f"transform:translate({fmt_num(v[0])}px,{fmt_num(v[1])}px) scale({fmt_num(v[2], 2)})",
                         active_mask=vis_trails),
        build_numeric_kf("kt2", pcts, t2_vals, (0.6, 0.6, 0.4),
                         lambda v: f"transform:translate({fmt_num(v[0])}px,{fmt_num(v[1])}px) scale({fmt_num(v[2], 2)})",
                         active_mask=vis_trails),
        # Seated poses
        build_opacity_kf("ks0v", pcts, vis_sit),
        build_numeric_kf("ks0", pcts, sit_vals, (0.005, 0.005, 0.15),
                         lambda v: f"transform:scale({fmt_num(v[0], 3)},{fmt_num(v[1], 3)}) rotate({fmt_num(v[2], 2)}deg)",
                         active_mask=[vis_sit[i] and (samples[i]["phase"] == "typing" or samples[i]["weight"] > 0) for i in range(n)]),
        build_opacity_kf("kbl", pcts, vis_blink),
        build_opacity_kf("kspv", pcts, vis_spark),
        build_numeric_kf("ksp", pcts, spark_vals, (0.5, 0.5, 0.3),
                         lambda v: f"transform:translate({fmt_num(v[0])}px,{fmt_num(v[1])}px) scale({fmt_num(v[2], 2)})",
                         active_mask=vis_spark),
        build_opacity_kf("ks1v", pcts, vis_smile),
        build_numeric_kf("ks1", pcts, smile_vals, (0.005, 0.005, 0.15),
                         lambda v: f"transform:scale({fmt_num(v[0], 3)},{fmt_num(v[1], 3)}) rotate({fmt_num(v[2], 2)}deg)",
                         active_mask=vis_smile),
        # Transitional poses
        build_opacity_kf("kchv", pcts, vis_cheer),
        build_numeric_kf("kch", pcts, cheer_vals, (0.5,),
                         lambda v: f"transform:translate(0,{fmt_num(v[0])}px) scale(1.09) translate(-257px,-450px)",
                         active_mask=vis_cheer),
        build_opacity_kf("kthv", pcts, vis_throw),
        build_numeric_kf("kth", pcts, throw_vals, (0.006,),
                         lambda v: f"transform:scale(1.1,{fmt_num(v[0], 3)}) translate(-241px,-455px)",
                         active_mask=vis_throw),
        build_opacity_kf("kcrv", pcts, vis_crouch),
        build_numeric_kf("kcr", pcts, crouch_vals, (0.006,),
                         lambda v: f"transform:scale(1,{fmt_num(v[0], 3)}) translate(-249px,-487px)",
                         active_mask=vis_crouch),
        # Run container, torso, arms, pivot, head
        build_opacity_kf("krnv", pcts, vis_run),
        build_numeric_kf("krt", pcts, torso_vals, (0.5, 0.008, 0.25),
                         lambda v: f"transform:translate(0,{fmt_num(v[0])}px) scale({fmt_num(v[1], 3)}) rotate({fmt_num(v[2], 2)}deg)",
                         active_mask=run_active),
        build_opacity_kf("kp2", pcts, vis_pivot2),
        build_opacity_kf("kp3", pcts, vis_pivot3),
        build_opacity_kf("ksdv", pcts, vis_side),
        build_numeric_kf("ksd", pcts, side_vals, (0.01,),
                         lambda v: f"transform:scale({fmt_num(v[0], 3)},1) translate(-258px,-354px)",
                         active_mask=side_active, cut_indices=cos_cuts),
        build_numeric_kf("kas", pcts, arm_sl_vals, (0.4,),
                         lambda v: f"transform:translate(230px,258px) rotate({fmt_num(v[0], 2)}deg) scale(1.04) translate(-230px,-258px)",
                         active_mask=side_active),
        build_numeric_kf("kah", pcts, arm_hd_vals, (0.4,),
                         lambda v: f"transform:translate(319px,286px) rotate({fmt_num(v[0], 2)}deg) scale(1.04) translate(-319px,-286px)",
                         active_mask=side_active),
        build_numeric_kf("khd", pcts, head_vals, (0.5, 0.5, 0.25, 0.008),
                         lambda v: f"transform:translate({fmt_num(v[0])}px,{fmt_num(v[1])}px) rotate({fmt_num(v[2], 2)}deg) scale({fmt_num(v[3], 3)})",
                         active_mask=side_active),
        build_opacity_kf("kh2", pcts, vis_head2),
        build_opacity_kf("kh3", pcts, vis_head3),
    ]

    # Articulated 2-segment legs (far + near), sharing transforms between ink and fill passes!
    for prefix, data in (("f", far), ("n", near)):
        cuts = data["cuts"]
        kfs.extend([
            build_numeric_kf(f"k{prefix}h", pcts, data["hip"], (0.6, 0.6, 0.01),
                             lambda v: f"transform:translate({fmt_num(v[0])}px,{fmt_num(v[1])}px) scale({fmt_num(v[2], 3)})",
                             active_mask=run_active, cut_indices=cuts),
            build_numeric_kf(f"k{prefix}k", pcts, data["knee"], (0.6, 0.6, 0.01),
                             lambda v: f"transform:translate({fmt_num(v[0])}px,{fmt_num(v[1])}px) scale({fmt_num(v[2], 3)})",
                             active_mask=run_active, cut_indices=cuts),
            build_numeric_kf(f"k{prefix}a", pcts, data["ankle"], (0.6, 0.6, 0.01),
                             lambda v: f"transform:translate({fmt_num(v[0])}px,{fmt_num(v[1])}px) scale({fmt_num(v[2], 3)})",
                             active_mask=run_active, cut_indices=cuts),
            build_numeric_kf(f"k{prefix}t", pcts, data["thigh"], (0.6, 0.6, 0.5, 0.015, 0.01),
                             lambda v: f"transform:translate({fmt_num(v[0])}px,{fmt_num(v[1])}px) rotate({fmt_num(v[2], 1)}deg) scale({fmt_num(v[3], 3)},{fmt_num(v[4], 3)})",
                             active_mask=run_active, cut_indices=cuts),
            build_numeric_kf(f"k{prefix}s", pcts, data["shin"], (0.6, 0.6, 0.5, 0.015, 0.01),
                             lambda v: f"transform:translate({fmt_num(v[0])}px,{fmt_num(v[1])}px) rotate({fmt_num(v[2], 1)}deg) scale({fmt_num(v[3], 3)},{fmt_num(v[4], 3)})",
                             active_mask=run_active, cut_indices=cuts),
            build_numeric_kf(f"k{prefix}b", pcts, data["boot"], (0.6, 0.6, 0.015, 0.015, 0.6),
                             lambda v: f"transform:translate({fmt_num(v[0])}px,{fmt_num(v[1])}px) scale({fmt_num(v[2], 3)},{fmt_num(v[3], 3)}) rotate({fmt_num(v[4], 1)}deg) translate(-296px,-455px)",
                             active_mask=run_active, cut_indices=cuts),
        ])

    dur = f"{LOOP_SEC:g}s"
    rules = "\n".join([
        "@keyframes ad{0%{transform:translate(0,-60px);opacity:0}16%{opacity:.72}47%{transform:translate(14px,527px);opacity:.88}76%{transform:translate(-12px,933px);opacity:.68}100%{transform:translate(8px,1320px);opacity:0}}",
        *kfs,
        ".amb-p{animation:ad 12s linear infinite}",
        ".sr{transform:translate(390px,163px) scale(.235)}",
        f".rr{{animation:kr {dur} linear infinite}}",
        f".sh{{animation:ksh {dur} linear infinite}}",
        f".ov{{animation:kov {dur} linear infinite}}",
        f".ob{{animation:ko {dur} linear infinite}}",
        f".sv{{animation:ksv {dur} linear infinite}}",
        f".st{{animation:ks {dur} linear infinite}}",
        f".hv{{animation:khl {dur} linear infinite}}",
        f".hl{{animation:khv {dur} linear infinite}}",
        f".tv{{animation:ktv {dur} linear infinite}}",
        f".t1{{animation:kt1 {dur} linear infinite}}",
        f".t2{{animation:kt2 {dur} linear infinite}}",
        f".s0v{{animation:ks0v {dur} linear infinite}}",
        f".s0{{animation:ks0 {dur} linear infinite;transform:scale(1.36)}}",
        f".bl{{animation:kbl {dur} linear infinite;opacity:0}}",
        f".spv{{animation:kspv {dur} linear infinite;opacity:0}}",
        f".sp{{animation:ksp {dur} linear infinite}}",
        f".s1v{{animation:ks1v {dur} linear infinite;opacity:0}}",
        f".s1{{animation:ks1 {dur} linear infinite}}",
        f".chv{{animation:kchv {dur} linear infinite;opacity:0}}",
        f".ch{{animation:kch {dur} linear infinite}}",
        f".thv{{animation:kthv {dur} linear infinite;opacity:0}}",
        f".th{{animation:kth {dur} linear infinite}}",
        f".crv{{animation:kcrv {dur} linear infinite;opacity:0}}",
        f".cr{{animation:kcr {dur} linear infinite}}",
        f".rnv{{animation:krnv {dur} linear infinite;opacity:0}}",
        f".rt{{animation:krt {dur} linear infinite}}",
        f".p2{{animation:kp2 {dur} linear infinite;opacity:0}}",
        f".p3{{animation:kp3 {dur} linear infinite;opacity:0}}",
        f".sdv{{animation:ksdv {dur} linear infinite}}",
        f".sd{{animation:ksd {dur} linear infinite}}",
        f".as{{animation:kas {dur} linear infinite}}",
        f".ah{{animation:kah {dur} linear infinite}}",
        f".hd{{animation:khd {dur} linear infinite}}",
        f".h2{{animation:kh2 {dur} linear infinite}}",
        f".h3{{animation:kh3 {dur} linear infinite;opacity:0}}",
        f".fh{{animation:kfh {dur} linear infinite}}.fk{{animation:kfk {dur} linear infinite}}.fa{{animation:kfa {dur} linear infinite}}.ft{{animation:kft {dur} linear infinite}}.fs{{animation:kfs {dur} linear infinite}}.fb{{animation:kfb {dur} linear infinite}}",
        f".nh{{animation:knh {dur} linear infinite}}.nk{{animation:knk {dur} linear infinite}}.na{{animation:kna {dur} linear infinite}}.nt{{animation:knt {dur} linear infinite}}.ns{{animation:kns {dur} linear infinite}}.nb{{animation:knb {dur} linear infinite}}",
        "@media (max-width:420px){.sr{transform:translate(390px,152px) scale(.215)}}",
        "@media (max-width:320px){.sr{transform:translate(390px,144px) scale(.195)}}",
        "@media (prefers-reduced-motion: reduce){"
        "*{animation:none!important}"
        ".amb-layer,.ov,.sv,.hv,.tv,.bl,.spv,.s1v,.chv,.thv,.crv,.rnv{display:none}"
        ".rr{transform:none}.sh{transform:none}"
        ".s0v{opacity:1}.s0{transform:scale(1.36)}"
        "}",
    ])
    return rules, samples


def render_particles(cfg: dict) -> str:
    kind = cfg["particle_kind"]
    colors = cfg["particle_colors"]
    elems = []
    for idx, (x, sy, dur, delay, sc, _var) in enumerate(PARTICLE_SPECS):
        if 225 < x < 675:
            sc *= 0.68
        col = colors[idx % len(colors)]
        style = f"animation-duration:{dur}s;animation-delay:{delay}s;"
        y0 = sy - 260
        cls = "amb-p"
        if kind == "sakura":
            rot = (idx * 37) % 180
            shape = f'<ellipse rx="{5.0 * sc:.1f}" ry="{2.7 * sc:.1f}" transform="rotate({rot})" fill="{col}"/>'
            if idx % 4 == 2:
                s = 5.2 * sc
                shape = f'<path d="M0 -{s:.1f}Q0 0 {s:.1f} 0Q0 0 0 {s:.1f}Q0 0 -{s:.1f} 0Q0 0 0 -{s:.1f}Z" fill="{col}"/>'
        elif kind == "hydrangea":
            rot = (idx * 37) % 180
            if idx % 4 == 3:
                shape = f'<circle r="{2.8 * sc:.1f}" fill="{col}" fill-opacity="0.72"/>'
            else:
                shape = (
                    f'<g transform="rotate({rot})">'
                    f'<ellipse rx="{5.2 * sc:.1f}" ry="{3.0 * sc:.1f}" fill="{col}"/>'
                    f'<ellipse rx="{2.0 * sc:.1f}" ry="{1.1 * sc:.1f}" transform="translate(0,-0.4)" fill="#FFFFFF" fill-opacity="0.45"/>'
                    f'</g>'
                )
        elif kind == "firefly":
            fdur = round(7.5 + (idx % 5) * 1.4, 1)
            fdel = round(-(idx * 1.13) % fdur, 2)
            style = f"animation-duration:{fdur}s;animation-delay:{fdel}s;"
            if idx % 4 == 0:
                s = 5.2 * sc
                shape = f'<path d="M0 -{s:.1f}Q0 0 {s:.1f} 0Q0 0 0 {s:.1f}Q0 0 -{s:.1f} 0Q0 0 0 -{s:.1f}Z" fill="{col}"/>'
            else:
                shape = (
                    f'<circle r="{5.0 * sc:.1f}" fill="{col}" fill-opacity="0.22"/>'
                    f'<circle r="{2.2 * sc:.1f}" fill="{col}"/>'
                )
            y0 = 420 + (idx * 37) % 480
            cls = "amb-f"
        elif kind == "crimson_storm":
            rot = (idx * 41) % 180
            if idx % 3 == 0:
                shape = f'<ellipse rx="{5.4 * sc:.1f}" ry="{2.8 * sc:.1f}" transform="rotate({rot})" fill="{col}"/>'
            elif idx % 3 == 1:
                shape = f'<circle r="{2.9 * sc:.1f}" fill="{col}" fill-opacity="0.78"/>'
            else:
                s = 5.4 * sc
                shape = f'<path d="M0 -{s:.1f}Q0 0 {s:.1f} 0Q0 0 0 {s:.1f}Q0 0 -{s:.1f} 0Q0 0 0 -{s:.1f}Z" fill="{col}"/>'
        elif kind == "pixel":
            sz = f"{5.0 * sc:.1f}"
            half = f"{-2.5 * sc:.1f}"
            shape = f'<rect x="{half}" y="{half}" width="{sz}" height="{sz}" fill="{col}"/>'
            if idx % 3 == 1:
                s = 4.6 * sc
                shape = f'<path d="M0 -{s:.1f}Q0 0 {s:.1f} 0Q0 0 0 {s:.1f}Q0 0 -{s:.1f} 0Q0 0 0 -{s:.1f}Z" fill="{col}"/>'
        elif kind == "cafe":
            if idx % 3 == 0:
                s = 4.8 * sc
                shape = f'<path d="M0 -{s:.1f}Q0 0 {s:.1f} 0Q0 0 0 {s:.1f}Q0 0 -{s:.1f} 0Q0 0 0 -{s:.1f}Z" fill="{col}"/>'
            else:
                shape = f'<circle r="{3.4 * sc:.1f}" fill="{col}" fill-opacity="0.72"/>'
        elif kind in ("holo", "starlight"):
            if idx % 3 == 0:
                s = 5.4 * sc
                shape = f'<path d="M0 -{s:.1f}Q0 0 {s:.1f} 0Q0 0 0 {s:.1f}Q0 0 -{s:.1f} 0Q0 0 0 -{s:.1f}Z" fill="{col}"/>'
            else:
                shape = f'<circle r="{2.6 * sc:.1f}" fill="{col}"/>'
        else:
            if idx % 4 == 0:
                s, d = 5.2 * sc, 3.7 * sc
                shape = (
                    f'<g stroke="{col}" stroke-width="1.2" stroke-linecap="round">'
                    f'<line x1="-{s:.1f}" y1="0" x2="{s:.1f}" y2="0"/>'
                    f'<line x1="-{d:.1f}" y1="-{d:.1f}" x2="{d:.1f}" y2="{d:.1f}"/>'
                    f'<line x1="-{d:.1f}" y1="{d:.1f}" x2="{d:.1f}" y2="-{d:.1f}"/></g>'
                )
            else:
                shape = f'<circle r="{2.8 * sc:.1f}" fill="{col}"/>'
        op = ' opacity="0.42"' if 225 < x < 675 else ""
        elems.append(f'<g transform="translate({x} {y0})"{op}><g class="{cls}" style="{style}">{shape}</g></g>')
    return (
        f'<svg class="amb-layer" x="0" y="0" width="100%" height="100%" '
        f'viewBox="0 0 900 1000" preserveAspectRatio="xMidYMid slice">'
        f'<g opacity="{cfg["particle_opacity"]}">{"".join(elems)}</g></svg>'
    )


def leg_svg(prefix: str, is_far: bool) -> str:
    """Two-pass ink + fill articulated leg with circular joints (zero knee outline seam)."""
    skin = "#b396b5" if is_far else "#ffe0d7"
    c_knee = "#cec8e6" if is_far else "#fff8f1"
    c_ank = "#958eb9" if is_far else "#ccbde2"
    th_g = "fthg" if is_far else "nthg"
    sh_g = "fshg" if is_far else "nshg"
    return (
        f'<g fill="#211e47">'
        f'<circle class="{prefix}h" r="19"/>'
        f'<rect class="{prefix}t" y="-19" width="62" height="38"/>'
        f'<circle class="{prefix}k" r="19"/>'
        f'<rect class="{prefix}s" y="-19" width="62" height="38"/>'
        f'<circle class="{prefix}a" r="19"/>'
        f'</g>'
        f'<circle class="{prefix}h" r="16" fill="{skin}"/>'
        f'<g class="{prefix}t">'
        f'<rect y="-16" width="62" height="32" fill="url(#{th_g})"/>'
        f'<rect y="-16" width="17.4" height="32" fill="{skin}"/>'
        f'<rect x="21.3" y="-16" width="7" height="32" fill="#211e47"/>'
        f'<rect x="26.9" y="-15" width="1.8" height="9" fill="#fdce8b"/>'
        f'</g>'
        f'<circle class="{prefix}k" r="16" fill="{c_knee}"/>'
        f'<rect class="{prefix}s" y="-16" width="62" height="32" fill="url(#{sh_g})"/>'
        f'<circle class="{prefix}a" r="16" fill="{c_ank}"/>'
        f'<g class="{prefix}b"><g clip-path="url(#cp-boot)"><use href="#poses" y="-512"/></g></g>'
    )


def verify_svg_rules(path: Path) -> None:
    raw = path.read_bytes()
    assert len(raw) <= MAX_SVG_BYTES, f"{path.name} exceeds 512 KiB ({len(raw)} bytes)"
    text = raw.decode("utf-8")
    assert "<!DOCTYPE" not in text.upper(), f"{path.name} has DOCTYPE"
    assert "fegaussianblur" not in text.lower(), f"{path.name} contains feGaussianBlur"
    assert "xlink:" not in text, f"{path.name} contains xlink:"
    root = ET.fromstring(raw)
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    css = "\n".join(el.text or "" for el in root.iter("{http://www.w3.org/2000/svg}style"))
    assert "@media (prefers-reduced-motion: reduce)" in css
    for m in re.finditer(r"@keyframes\s+([A-Za-z0-9_-]+)\s*\{", css):
        idx = m.end()
        depth = 1
        start = idx
        while idx < len(css) and depth > 0:
            if css[idx] == "{":
                depth += 1
            elif css[idx] == "}":
                depth -= 1
            idx += 1
        body = css[start : idx - 1]
        for step_body in re.findall(r"\{([^{}]+)\}", body):
            for decl in step_body.split(";"):
                decl = decl.strip()
                if not decl:
                    continue
                prop = decl.split(":", 1)[0].strip().lower()
                assert prop in ALLOWED_KEYFRAME_PROPS, f"{path.name} disallowed prop {prop}"


def build_svg(cfg: dict, poses_b64: str, css: str) -> bytes:
    light = cfg["light"]
    default_orbit_col, default_orbit_op = ("#6c60ae", "0.31") if light else ("#acbaff", "0.27")
    default_shadow_col, default_shadow_op = ("#443973", "0.19") if light else ("#00031c", "0.39")
    default_halo_col, default_halo_op = ("#7973fc", "0.46") if light else ("#78cbff", "0.54")
    orbit_col = cfg.get("orbit_col", default_orbit_col)
    orbit_op = cfg.get("orbit_op", default_orbit_op)
    shadow_col = cfg.get("shadow_col", default_shadow_col)
    shadow_op = cfg.get("shadow_op", default_shadow_op)
    halo_col = cfg.get("halo_col", default_halo_col)
    halo_op = cfg.get("halo_op", default_halo_op)
    halo_fade_col = cfg.get("halo_fade_col", "#8382ff")
    extra_css = (
        "\n@keyframes ff{0%{transform:translate(0,40px);opacity:0}20%{opacity:.95}"
        "42%{transform:translate(18px,-120px);opacity:.28}68%{transform:translate(-16px,-290px);opacity:.96}"
        "100%{transform:translate(10px,-480px);opacity:0}}\n"
        ".amb-f{animation:ff 9s ease-in-out infinite}"
        if cfg["particle_kind"] == "firefly"
        else ""
    )

    clips = "".join(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>' for cid, d in CLIP_PATHS.items())
    clips += f'<clipPath id="cp-shoulders"><path clip-rule="evenodd" d="{SHOULDERS_D}"/></clipPath>'
    clips += '<clipPath id="cp-cell"><rect width="512" height="512"/></clipPath>'

    star_d = "M0 -1C.12 -.3 .3 -.12 1 0C.3 .12 .12 .3 0 1C-.12 .3 -.3 .12 -1 0C-.3 -.12 -.12 -.3 0 -1Z"

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">'
        "<defs>"
        f"<style>{css}{extra_css}</style>"
        f"{clips}"
        '<linearGradient id="sg" x1="-1" y1="-1" x2="1" y2="1" gradientUnits="userSpaceOnUse">'
        '<stop offset="0" stop-color="#92f9ff"/><stop offset="0.333" stop-color="#438eff"/>'
        '<stop offset="0.667" stop-color="#9961fa"/><stop offset="1" stop-color="#ffb1d7"/>'
        "</linearGradient>"
        f'<radialGradient id="hg"><stop offset="0" stop-color="{halo_col}" stop-opacity="{halo_op}"/>'
        f'<stop offset="1" stop-color="{halo_fade_col}" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="fthg" x1="0" y1="0" x2="62" y2="0" gradientUnits="userSpaceOnUse">'
        '<stop offset="0" stop-color="#827aac"/><stop offset="1" stop-color="#cec8e6"/></linearGradient>'
        '<linearGradient id="fshg" x1="0" y1="0" x2="62" y2="0" gradientUnits="userSpaceOnUse">'
        '<stop offset="0" stop-color="#cec8e6"/><stop offset="1" stop-color="#958eb9"/></linearGradient>'
        '<linearGradient id="nthg" x1="0" y1="0" x2="62" y2="0" gradientUnits="userSpaceOnUse">'
        '<stop offset="0" stop-color="#d1c7ec"/><stop offset="1" stop-color="#fff8f1"/></linearGradient>'
        '<linearGradient id="nshg" x1="0" y1="0" x2="62" y2="0" gradientUnits="userSpaceOnUse">'
        '<stop offset="0" stop-color="#fff8f1"/><stop offset="1" stop-color="#ccbde2"/></linearGradient>'
        f'<path id="star" d="{star_d}" fill="url(#sg)" stroke="#f4fbff" stroke-width="0.065"/>'
        f'<image id="poses" width="2048" height="1024" preserveAspectRatio="none" href="data:image/webp;base64,{poses_b64}"/>'
        "</defs>"
        f"{render_particles(cfg)}"
        '<svg x="4%" y="0" width="92%" height="100%" viewBox="0 0 780 260" preserveAspectRatio="xMidYMax meet">'
        '<g class="sr">'
        f'<g class="ov"><ellipse class="ob" rx="628" ry="88" fill="none" stroke="{orbit_col}" stroke-opacity="{orbit_op}" stroke-width="2.5"/></g>'
        '<g class="rr">'
        f'<ellipse class="sh" rx="150" ry="14" fill="{shadow_col}" fill-opacity="{shadow_op}"/>'
        # Star halo + main 4-point Gemini star + 2 trailing mini-stars.
        '<g class="hv"><circle class="hl" r="1" fill="url(#hg)"/></g>'
        '<g class="sv"><use class="st" href="#star"/></g>'
        '<g class="tv"><use class="t1" href="#star"/><use class="t2" href="#star"/></g>'
        # Pose 0: Seated idle + blink eyelids + typing spark.
        '<g class="s0v"><g class="s0"><g transform="translate(-256 -384)">'
        '<g clip-path="url(#cp-cell)"><use href="#poses"/></g>'
        '<g class="bl"><g transform="translate(249 182) scale(.78 .82) translate(-256 -223)">'
        '<g clip-path="url(#cp-eyelids)"><use href="#poses" x="-512"/></g></g></g>'
        '<g class="spv"><use class="sp" href="#star"/></g>'
        "</g></g></g>"
        # Pose 1: Victory beaming smile.
        '<g class="s1v"><g class="s1"><g transform="translate(-269 -489)" clip-path="url(#cp-cell)">'
        '<use href="#poses" x="-512"/></g></g></g>'
        # Pose 6: Victory cheer jump.
        '<g class="chv"><g class="ch" clip-path="url(#cp-cell)"><use href="#poses" x="-1024" y="-512"/></g></g>'
        # Pose 7: Star toss.
        '<g class="thv"><g class="th" clip-path="url(#cp-throw)"><use href="#poses" x="-1536" y="-512"/></g></g>'
        # Pose 5: Takeoff crouch.
        '<g class="crv"><g class="cr" clip-path="url(#cp-cell)"><use href="#poses" x="-512" y="-512"/></g></g>'
        # Run rig: articulated far + near IK legs, torso (pivot vs coat + sleeves), unmirrored head.
        '<g class="rnv">'
        f"{leg_svg('f', True)}{leg_svg('n', False)}"
        '<g class="rt">'
        '<g class="p2"><g transform="translate(-249 -362)" clip-path="url(#cp-front)"><use href="#poses" x="-1024"/></g></g>'
        '<g class="p3"><g transform="translate(-249 -362)" clip-path="url(#cp-front)"><use href="#poses" x="-1536"/></g></g>'
        '<g class="sdv"><g class="sd">'
        '<g clip-path="url(#cp-shoulders)"><g clip-path="url(#cp-coat)"><use href="#poses" y="-512"/></g></g>'
        '<g class="as"><g clip-path="url(#cp-sleeve)"><use href="#poses" y="-512"/></g></g>'
        '<g class="ah"><g clip-path="url(#cp-hand)"><use href="#poses" y="-512"/></g></g>'
        "</g></g></g>"
        '<g class="sdv"><g class="hd">'
        '<g class="h2"><g transform="translate(-252 -165)" clip-path="url(#cp-head)"><use href="#poses" x="-1024"/></g></g>'
        '<g class="h3"><g transform="translate(-259 -161)" clip-path="url(#cp-head)"><use href="#poses" x="-1536"/></g></g>'
        "</g></g>"
        "</g>"
        "</g></g></svg></svg>"
    ).encode("utf-8")


def main() -> int:
    poses_raw = POSES_WEBP.read_bytes()
    poses_b64 = base64.b64encode(poses_raw).decode("ascii")

    chosen_hz = SAMPLE_HZ
    css, _ = build_shared_animation(chosen_hz)
    # Automatically fall back from 30Hz -> 24Hz -> 20Hz only if any SVG would exceed 512 KiB.
    for hz in (30, 24, 20):
        css, _ = build_shared_animation(hz)
        sample_svg = build_svg(max(THEME_CONFIGS, key=lambda c: len(render_particles(c))), poses_b64, css)
        if len(sample_svg) <= MAX_SVG_BYTES - 2048:
            chosen_hz = hz
            break
    print(f"Star Chase atlas: {len(poses_raw) / 1024:.1f} KiB WebP ({len(poses_b64) / 1024:.1f} KiB b64), "
          f"sampled @ {chosen_hz} Hz, CSS {len(css) / 1024:.1f} KiB")

    for cfg in THEME_CONFIGS:
        svg = build_svg(cfg, poses_b64, css)
        out = ASSETS_DIR / cfg["out_svg"]
        out.write_bytes(svg)
        verify_svg_rules(out)
        print(f"Wrote {out.name}: {len(svg) / 1024:.1f} KiB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
