#!/usr/bin/env python3
"""Build a seamless 10.0s 7-pose ghost-free Anime Animated WebP (1280x800, Loop Count: 0, <=3.85 MiB)
for the Night Observatory ('星穹观测站') theme using:
  - Smooth bidirectional DIS optical flow ONLY for the 0-px-mug-jump head turn (base -> turn_stars)
  - 100% opaque 2D-anime breakdown cels ("on twos" at 12fps) with directional micro-momentum
    and cushioned anticipation/settle easing for all arm/mug actions (zero double-mug ghosting)
  - Continuous 12fps secondary physics, meteors, twinkling stars, and mug-tracking volumetric steam

Run with:
  uv run --with pillow --with numpy --with scipy --with opencv-python-headless \
    python3 scripts/build_night_observatory_live.py --preview-out /path/to/overview.png
"""

import argparse
import math
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
BASE_PATH = ASSETS_DIR / "03b-night-observatory-base.jpg"
KF_DIR = ASSETS_DIR / "night-keyframes"
OUT_ANIM = ASSETS_DIR / "03b-night-observatory-home.webp"
OUT_STATIC = ASSETS_DIR / "03b-night-observatory-home-static.webp"

W, H = 1280, 800
# Character action ROI matching assets/night-keyframes/pose_*.webp (540x536)
RX0, RX1, RY0, RY1 = 720, 1260, 24, 560
RW, RH = RX1 - RX0, RY1 - RY0

LOOP_SEC = 10.0
TARGET_BYTES = int(3.85 * 1024 * 1024)
MAX_BYTES = 4 * 1024 * 1024

LADDER = [
    (12, 78),
    (12, 74),
    (12, 70),
    (10, 72),
    (10, 66),
]

# Verified (mug_cx, mug_rim_y, steam_strength) per pose in full 1280x800 coordinates
POSE_STEAM = {
    "base": (832.0, 316.0, 1.00),
    "turn_stars": (832.0, 316.0, 1.00),
    "lift_1": (944.0, 286.0, 0.92),
    "mug_mid": (956.0, 276.0, 0.85),
    "mug_mid_closed": (956.0, 276.0, 0.85),
    "mug_mid_half": (956.0, 276.0, 0.85),
    "sip_approach": (1000.0, 230.0, 0.55),
    "sip_approach_closed": (1000.0, 230.0, 0.50),
    "sip_drink": (986.0, 224.0, 0.30),  # gentle during active sip so face stays crisp
    "hug_mug": (924.0, 422.0, 1.05),
}

# Exact 120-frame (10.00s @ 12fps) intuitive multi-action storyboard:
#   (t_start, t_end, kind, pose_a, pose_b, dir_xy)
#   kind in {"hold", "morph" (tiny/zero-jump DIS flow only), "step" (100% opaque breakdown cel)}
TIMELINE = [
    (0 / 12.0, 11 / 12.0, "hold", "base", "base", (0.0, 0.0)),
    (11 / 12.0, 17 / 12.0, "morph", "base", "turn_stars", (0.0, 0.0)),
    (17 / 12.0, 34 / 12.0, "hold", "turn_stars", "turn_stars", (0.0, 0.0)),
    (34 / 12.0, 39 / 12.0, "morph", "turn_stars", "base", (0.0, 0.0)),
    (39 / 12.0, 42 / 12.0, "hold", "base", "base", (0.0, 0.0)),
    (42 / 12.0, 44 / 12.0, "step", "lift_1", "lift_1", (1.0, -0.35)),
    (44 / 12.0, 46 / 12.0, "step", "mug_mid", "mug_mid", (0.7, -0.60)),
    (46 / 12.0, 48 / 12.0, "step", "sip_approach", "sip_approach", (0.4, -0.90)),
    (48 / 12.0, 50 / 12.0, "morph", "sip_approach", "sip_drink", (0.0, 0.0)),
    (50 / 12.0, 67 / 12.0, "hold", "sip_drink", "sip_drink", (0.0, 0.0)),
    (67 / 12.0, 69 / 12.0, "morph", "sip_drink", "sip_approach_closed", (0.0, 0.0)),
    (69 / 12.0, 71 / 12.0, "step", "sip_approach_closed", "sip_approach_closed", (-0.4, 0.90)),
    (71 / 12.0, 74 / 12.0, "step", "mug_mid_closed", "mug_mid_closed", (-0.2, 1.00)),
    (74 / 12.0, 98 / 12.0, "hold", "hug_mug", "hug_mug", (0.0, 0.0)),
    (98 / 12.0, 100 / 12.0, "step", "mug_mid_half", "mug_mid_half", (-0.5, -0.70)),
    (100 / 12.0, 102 / 12.0, "step", "lift_1", "lift_1", (-1.0, 0.35)),
    (102 / 12.0, 120 / 12.0, "hold", "base", "base", (0.0, 0.0)),
]


def require_bin(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f"Required binary '{name}' not found on PATH.")
    return path


def smoothstep(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def window_env(t: float, t0: float, t1: float, ramp_in: float, ramp_out: float) -> float:
    if t <= t0 or t >= t1:
        return 0.0
    if t < t0 + ramp_in:
        return smoothstep((t - t0) / max(1e-4, ramp_in))
    if t > t1 - ramp_out:
        return smoothstep((t1 - t) / max(1e-4, ramp_out))
    return 1.0


def build_steam_knots() -> list[tuple[float, float, float, float]]:
    """Build sorted periodic knots so volumetric steam glides smoothly across every pose & step."""
    knots: list[tuple[float, float, float, float]] = []
    for t0, t1, kind, pa, pb, _ in TIMELINE:
        if kind == "hold":
            cx, ry, st = POSE_STEAM[pa]
            knots.append((t0, cx, ry, st))
            if t1 - t0 > 0.25:
                knots.append((t1 - 0.02, cx, ry, st))
        elif kind == "step":
            cx, ry, st = POSE_STEAM[pa]
            knots.append((0.5 * (t0 + t1), cx, ry, st))
        elif kind == "morph":
            cx_a, ry_a, st_a = POSE_STEAM[pa]
            cx_b, ry_b, st_b = POSE_STEAM[pb]
            knots.append((t0, cx_a, ry_a, st_a))
            knots.append((t1, cx_b, ry_b, st_b))
    knots.sort(key=lambda item: item[0])
    # Deduplicate knots that are practically identical in time
    dedup: list[tuple[float, float, float, float]] = []
    for k in knots:
        if not dedup or k[0] - dedup[-1][0] > 1e-3:
            dedup.append(k)
    return dedup


def sample_steam(t: float, knots: list[tuple[float, float, float, float]]) -> tuple[float, float, float]:
    t = t % LOOP_SEC
    n = len(knots)
    for i in range(n):
        t0, x0, y0, s0 = knots[i]
        t1, x1, y1, s1 = knots[(i + 1) % n]
        span = (t1 - t0) % LOOP_SEC
        if span <= 1e-4:
            continue
        dt = (t - t0) % LOOP_SEC
        if dt <= span:
            u = 0.5 - 0.5 * math.cos(math.pi * (dt / span))
            return (
                x0 + (x1 - x0) * u,
                y0 + (y1 - y0) * u,
                s0 + (s1 - s0) * u,
            )
    return knots[0][1], knots[0][2], knots[0][3]


def clean_static_steam(base: np.ndarray) -> np.ndarray:
    """Attenuate the baked-in static coffee steam plume over sky while protecting bright blue hair."""
    clean = base.copy()
    sm = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(sm)
    sd.polygon(
        [(796, 200), (870, 194), (906, 220), (898, 276), (866, 317), (806, 317), (794, 282)],
        fill=255,
    )
    mask = (np.array(sm.filter(ImageFilter.GaussianBlur(radius=11.0)), dtype=np.float32) / 255.0)[..., None]

    luma_b = 0.299 * base[..., 0] + 0.587 * base[..., 1] + 0.114 * base[..., 2]
    blue_excess = base[..., 2] - base[..., 0]
    right_ramp = np.clip((np.arange(W, dtype=np.float32)[None, :] - 860.0) / 16.0, 0.0, 1.0)
    bright_hair = np.clip((luma_b - 105.0) / 38.0, 0.0, 1.0) * np.clip((blue_excess - 26.0) / 20.0, 0.0, 1.0)
    hx = np.clip((np.arange(W, dtype=np.float32)[None, :] - 896.0) / 14.0, 0.0, 1.0)
    hy = np.clip((np.arange(H, dtype=np.float32)[:, None] - 246.0) / 16.0, 0.0, 1.0)
    hair_keep = np.maximum(hx * hy, bright_hair * right_ramp)[..., None]
    mug_keep = np.clip((np.arange(H, dtype=np.float32)[:, None] - 312.0) / 5.0, 0.0, 1.0)[..., None]
    mask = mask * (1.0 - hair_keep) * (1.0 - mug_keep)

    x0, x1, y0, y1 = 772, 916, 178, 326
    left_col = base[y0:y1, x0 - 12 : x0 + 4].mean(axis=1, keepdims=True)
    right_col = base[y0:y1, x1 - 4 : x1 + 12].mean(axis=1, keepdims=True)
    u = np.linspace(0.0, 1.0, x1 - x0, dtype=np.float32)[None, :, None]
    fill = left_col * (1.0 - u) + right_col * u
    fill = ndimage.gaussian_filter(fill, sigma=(7.0, 4.0, 0.0))

    clean[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1.0 - mask[y0:y1, x0:x1]) + fill * mask[y0:y1, x0:x1]

    rng = np.random.default_rng(3031)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for _ in range(18):
        sx = float(rng.uniform(798, 888))
        sy = float(rng.uniform(204, 304))
        if sx > 876 and sy > 246:
            continue
        r = float(rng.uniform(0.7, 1.4))
        a = int(rng.uniform(95, 195))
        od.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(224, 236, 255, a))
    ov = np.array(overlay.filter(ImageFilter.GaussianBlur(radius=0.35)), dtype=np.float32)
    oa = (ov[..., 3] / 255.0)[..., None] * mask
    clean = clean * (1.0 - oa) + ov[..., :3] * oa
    return np.clip(clean, 0.0, 255.0)


def build_sky_mask(base: np.ndarray) -> np.ndarray:
    m = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(m)
    md.rectangle([0, 0, 84, 460], fill=255)
    md.rectangle([362, 0, 474, 412], fill=255)
    md.rectangle([500, 0, 1020, 412], fill=255)
    # Keep character, arms, and mug (including lift_1 / mug_mid / sip positions) strictly foreground
    md.polygon(
        [
            (945, 58), (1055, 42), (1120, 88), (1185, 160), (1280, 320),
            (1280, 440), (885, 440), (866, 392), (802, 392), (802, 312),
            (866, 312), (870, 260), (924, 170),
        ],
        fill=0,
    )
    md.ellipse([368, 212, 538, 378], fill=0)
    md.polygon([(408, 370), (492, 370), (484, 420), (416, 420)], fill=0)

    arr = np.array(m.filter(ImageFilter.GaussianBlur(radius=2.5)), dtype=np.float32) / 255.0
    luma = 0.299 * base[..., 0] + 0.587 * base[..., 1] + 0.114 * base[..., 2]
    fg_block = np.clip((luma - 145.0) / 55.0, 0.0, 1.0)
    zone = np.zeros((H, W), dtype=np.float32)
    zone[:, 855:] = 1.0
    zone[200:390, 360:550] = 1.0
    return arr * (1.0 - 0.85 * fg_block * zone)


def build_region_masks() -> dict[str, np.ndarray]:
    def blur_mask(draw_fn, radius: float) -> np.ndarray:
        im = Image.new("L", (W, H), 0)
        draw_fn(ImageDraw.Draw(im))
        return np.array(im.filter(ImageFilter.GaussianBlur(radius=radius)), dtype=np.float32) / 255.0

    yy, _ = np.mgrid[0:H, 0:W].astype(np.float32)

    # Tight character action ROI feather (inside RX0..RX1, RY0..RY1) so static room walls/sill never show seams
    roi_m = Image.new("L", (RW, RH), 0)
    rd = ImageDraw.Draw(roi_m)
    rd.polygon(
        [
            (72, 16), (480, 16), (528, 380), (508, 520), (140, 518),
            (68, 430), (68, 220),
        ],
        fill=255,
    )
    roi_m_arr = np.array(roi_m.filter(ImageFilter.GaussianBlur(radius=14.0)), dtype=np.float32) / 255.0

    # Eye closed patch mask for quick blink on resting base
    closed_eye = blur_mask(lambda d: (d.ellipse([983, 176, 1020, 204], fill=255), d.ellipse([1039, 171, 1084, 201], fill=255)), 3.0)

    # Breathing & subtle upper-body momentum/tilt/sway (strictly 0 on chair & legs)
    breath = blur_mask(
        lambda d: d.polygon([(788, 280), (890, 220), (925, 42), (1185, 42), (1240, 390), (1180, 480), (900, 480), (788, 405)], fill=255),
        22.0,
    )
    breath *= np.clip((490.0 - yy) / 56.0, 0.0, 1.0)

    # Ahoge curl
    ahoge = blur_mask(lambda d: d.ellipse([1006, 36, 1058, 92], fill=255), 6.0)

    # Independent cat ears
    ear_l = blur_mask(lambda d: d.polygon([(958, 60), (1006, 62), (1002, 118), (962, 116)], fill=255), 5.0)
    ear_l *= np.clip((118.0 - yy) / 24.0, 0.0, 1.0)
    ear_r = blur_mask(lambda d: d.polygon([(1052, 54), (1104, 58), (1096, 118), (1056, 114)], fill=255), 5.0)
    ear_r *= np.clip((118.0 - yy) / 24.0, 0.0, 1.0)

    # Flowing hair locks
    hair_l = blur_mask(lambda d: d.polygon([(856, 200), (966, 155), (976, 395), (866, 405)], fill=255), 14.0)
    hair_r = blur_mask(lambda d: d.polygon([(1092, 150), (1200, 150), (1256, 510), (1112, 520)], fill=255), 16.0)

    # Potted plant crown anchored at pot rim y=374
    plant = blur_mask(lambda d: d.ellipse([362, 208, 546, 376], fill=255), 10.0)
    plant *= np.clip((374.0 - yy) / 36.0, 0.0, 1.0)

    # Sheer right curtain breeze
    curtain = blur_mask(lambda d: d.rectangle([1182, 0, 1280, 470], fill=255), 16.0)

    # Cozy front left shoe toe-tap mask (heel anchored near (670, 744), toe around (582, 754))
    shoe_l = blur_mask(lambda d: d.polygon([(574, 718), (642, 696), (674, 714), (664, 766), (574, 774)], fill=255), 4.5)

    return {
        "roi": roi_m_arr[..., None],
        "closed_eye": closed_eye[..., None],
        "breath": breath,
        "ahoge": ahoge,
        "ear_l": ear_l,
        "ear_r": ear_r,
        "hair_l": hair_l,
        "hair_r": hair_r,
        "plant": plant,
        "curtain": curtain,
        "shoe_l": shoe_l,
    }


def compute_dis_flow(img_a: np.ndarray, img_b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Compute smooth bidirectional DIS optical flow fields (A->B and B->A) for small head turns."""
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    dis.setFinestScale(1)
    dis.setGradientDescentIterations(28)
    dis.setPatchSize(12)
    dis.setPatchStride(4)

    ga = cv2.cvtColor(np.clip(img_a, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    gb = cv2.cvtColor(np.clip(img_b, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    f_ab = dis.calc(ga, gb, None).astype(np.float32)
    f_ba = dis.calc(gb, ga, None).astype(np.float32)

    for ch in range(2):
        f_ab[..., ch] = cv2.GaussianBlur(f_ab[..., ch], (0, 0), 2.4)
        f_ba[..., ch] = cv2.GaussianBlur(f_ba[..., ch], (0, 0), 2.4)
    return f_ab, f_ba


def morph_roi(
    a: np.ndarray, b: np.ndarray, f_ab: np.ndarray, f_ba: np.ndarray,
    gx: np.ndarray, gy: np.ndarray, u: float,
) -> np.ndarray:
    """Bidirectional DIS optical-flow morph strictly for the 0-px-mug-jump head turn."""
    if u <= 0.002:
        return a
    if u >= 0.998:
        return b
    map_ax = gx + u * f_ba[..., 0]
    map_ay = gy + u * f_ba[..., 1]
    map_bx = gx + (1.0 - u) * f_ab[..., 0]
    map_by = gy + (1.0 - u) * f_ab[..., 1]
    wa = cv2.remap(a, map_ax, map_ay, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    wb = cv2.remap(b, map_bx, map_by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    blend = smoothstep(u)
    return wa * (1.0 - blend) + wb * blend


def detect_constellation_stars(base: np.ndarray, sky_mask: np.ndarray) -> list[tuple[float, float, float, float]]:
    luma = (0.299 * base[..., 0] + 0.587 * base[..., 1] + 0.114 * base[..., 2]) * (sky_mask > 0.7)
    mx = ndimage.maximum_filter(luma, size=19)
    peaks = (luma == mx) & (luma > 165.0)
    ys, xs = np.nonzero(peaks)
    rng = np.random.default_rng(7712)
    nodes = []
    for y, x in zip(ys, xs):
        b = float(luma[y, x])
        r = 3.2 + (b - 165.0) / 35.0
        nodes.append((float(x), float(y), min(7.0, r), float(rng.uniform(0.0, 2.0 * math.pi))))
    return nodes[:28]


def make_twinkling_sparkles() -> list[tuple[float, float, float, tuple[int, int, int], float, int]]:
    rng = np.random.default_rng(202612)
    palette = [(232, 236, 248), (125, 211, 252), (196, 155, 255), (242, 201, 107)]
    out = []
    for i in range(32):
        if i < 6:
            x, y = float(rng.uniform(8, 76)), float(rng.uniform(22, 420))
        else:
            x, y = float(rng.uniform(376, 985)), float(rng.uniform(20, 390))
        out.append((x, y, float(rng.uniform(2.6, 5.2)), palette[int(rng.integers(0, 4))], float(rng.uniform(0, 2 * math.pi)), int(rng.choice([1, 2]))))
    return out


def make_dust_motes() -> list[tuple[float, float, float, float, float, tuple[int, int, int]]]:
    rng = np.random.default_rng(9090)
    cols = [(220, 232, 255), (125, 211, 252), (242, 201, 107), (196, 155, 255)]
    return [
        (float(rng.uniform(140, 1180)), float(rng.uniform(90, 620)), float(rng.uniform(1.1, 2.3)),
         float(rng.uniform(0, 2 * math.pi)), float(rng.uniform(14.0, 28.0)), cols[int(rng.integers(0, 4))])
        for _ in range(14)
    ]


def draw_star4(draw: ImageDraw.ImageDraw, x: float, y: float, r: float, rgba: tuple[int, int, int, int]) -> None:
    pts = [
        (x, y - r * 2.1), (x + r * 0.42, y - r * 0.42),
        (x + r * 2.1, y), (x + r * 0.42, y + r * 0.42),
        (x, y + r * 2.1), (x - r * 0.42, y + r * 0.42),
        (x - r * 2.1, y), (x - r * 0.42, y - r * 0.42),
    ]
    draw.polygon(pts, fill=rgba)


def draw_shooting_star(draw: ImageDraw.ImageDraw, t: float, t0: float, t1: float,
                       p_start: tuple[float, float], p_end: tuple[float, float],
                       color_rgb: tuple[int, int, int], length: float) -> None:
    if not (t0 <= t <= t1):
        return
    u = (t - t0) / (t1 - t0)
    alpha_env = math.sin(u * math.pi) ** 0.75
    hx = p_start[0] + (p_end[0] - p_start[0]) * u
    hy = p_start[1] + (p_end[1] - p_start[1]) * u
    dx, dy = p_end[0] - p_start[0], p_end[1] - p_start[1]
    d = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / d, dy / d
    for s in range(14):
        f0, f1 = s / 14.0, (s + 1) / 14.0
        a = int(235 * alpha_env * ((1.0 - f0) ** 1.7))
        if a <= 3:
            continue
        draw.line(
            [(hx - ux * length * f0, hy - uy * length * f0), (hx - ux * length * f1, hy - uy * length * f1)],
            fill=(*color_rgb, a), width=max(1, int(round(3.6 * (1.0 - f0 * 0.75)))),
        )
    hr = 2.6 + 1.4 * alpha_env
    draw.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=(255, 255, 255, int(250 * alpha_env)))
    draw_star4(draw, hx, hy, 2.8 * alpha_env + 0.8, (*color_rgb, int(225 * alpha_env)))


def draw_steam_plume(phase: float, mug_cx: float, mug_rim_y: float, strength: float) -> np.ndarray:
    if strength <= 0.02:
        return np.zeros((H, W, 4), dtype=np.float32)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    n_wisps = 5
    for wi in range(n_wisps):
        for k in range(18):
            life = (phase * 2.0 + wi / n_wisps + k * 0.019) % 1.0
            fade = smoothstep(life / 0.14) * (1.0 - smoothstep((life - 0.56) / 0.44))
            if fade <= 0.02:
                continue
            rise = life * (155.0 * (0.65 + 0.35 * strength))
            sway = (
                math.sin(life * 5.0 + wi * 1.4 + phase * 2.0 * math.pi * 2.0) * (5.0 + 16.0 * life)
                + math.cos(life * 2.6 + wi * 2.1) * 4.5 * life
            )
            px = mug_cx + (wi - 2.0) * 5.0 + sway + life * 9.0
            py = mug_rim_y - 6.0 - rise
            rad = 6.0 + 20.0 * (life ** 0.85)
            alpha = int(38 * strength * fade * (1.0 - 0.25 * (wi % 2)))
            d.ellipse([px - rad, py - rad * 0.88, px + rad, py + rad * 0.88], fill=(228, 236, 250, alpha))
    return np.array(ov.filter(ImageFilter.GaussianBlur(radius=9.0)), dtype=np.float32)


def sample_timeline(t: float) -> tuple[str, str, str, float, float, float, float]:
    """Return (kind, pose_a, pose_b, u, seg_t0, seg_t1, dir_x_y...) -> (kind, pa, pb, u, s, dir_x, dir_y)."""
    for t0, t1, kind, pa, pb, (dir_x, dir_y) in TIMELINE:
        if t0 <= t < t1:
            span = max(1e-4, t1 - t0)
            s = (t - t0) / span
            if kind == "morph":
                return kind, pa, pb, smoothstep(s), s, dir_x, dir_y
            return kind, pa, pb, 0.0, s, dir_x, dir_y
    return "hold", "base", "base", 0.0, 0.0, 0.0, 0.0


def render_frame(
    clean_base: np.ndarray,
    pose_rois: dict[str, np.ndarray],
    flows: dict[tuple[str, str], tuple[np.ndarray, np.ndarray]],
    steam_knots: list[tuple[float, float, float, float]],
    closed_eye_full: np.ndarray,
    masks: dict[str, np.ndarray],
    sky_mask: np.ndarray,
    star_nodes: list[tuple[float, float, float, float]],
    sparkles: list[tuple[float, float, float, tuple[int, int, int], float, int]],
    motes: list[tuple[float, float, float, float, float, tuple[int, int, int]]],
    gx: np.ndarray,
    gy: np.ndarray,
    yy: np.ndarray,
    xx: np.ndarray,
    t: float,
) -> np.ndarray:
    phase = t / LOOP_SEC
    omega = 2.0 * math.pi * phase

    kind, pa, pb, u, seg_s, dir_x, dir_y = sample_timeline(t)
    # 1. Pose selection: smooth DIS optical flow ONLY for base -> turn_stars; 100% opaque solid cels otherwise
    if kind == "morph" and 0.002 < u < 0.998:
        f_ab, f_ba = flows[(pa, pb)]
        roi_rgb = morph_roi(pose_rois[pa], pose_rois[pb], f_ab, f_ba, gx, gy, u)
    else:
        roi_rgb = pose_rois[pa].copy()

    src = clean_base.copy()
    rm = masks["roi"]
    src[RY0:RY1, RX0:RX1] = src[RY0:RY1, RX0:RX1] * (1.0 - rm) + roi_rgb * rm

    # Quick natural blinks during resting base holds (t=0.28..0.65s and t=9.15..9.52s)
    blink_w = max(
        window_env(t, 0.28, 0.65, 0.10, 0.11),
        window_env(t, 9.15, 9.52, 0.10, 0.11),
    )
    if blink_w > 0.01:
        mc = masks["closed_eye"] * blink_w
        src = src * (1.0 - mc) + closed_eye_full * mc

    # 2. Subpixel secondary physics + directional breakdown micro-momentum + cushioned settles
    dx = np.zeros((H, W), dtype=np.float32)
    dy = np.zeros((H, W), dtype=np.float32)

    breath_dy = -2.6 * math.sin(omega * 2.0)
    dy += masks["breath"] * breath_dy

    # Subtle inward anticipation before lifting the mug (t=3.33..3.50s)
    if 3.33 <= t <= 3.50:
        dx += masks["breath"] * (3.5 * smoothstep((t - 3.33) / 0.17))

    # Directional micro-momentum on 100% opaque anime "step" breakdown cels (zero alpha ghosting)
    if kind == "step":
        mom = (seg_s - 0.5) * 3.4
        dx += masks["breath"] * (dir_x * mom)
        dy += masks["breath"] * (dir_y * mom)

    # Live gentle sip micro-tilt during hold sip_drink (t=4.35..5.35s): rotate breath mask +1.4 deg around (1025, 295)
    if 4.35 <= t <= 5.35:
        su = (t - 4.35) / 1.00
        tilt = math.sin(su * math.pi) ** 1.4
        rad = math.radians(1.4 * tilt)
        ca, sa = math.cos(rad), math.sin(rad)
        px = xx - 1025.0
        py = yy - 295.0
        dx += masks["breath"] * ((ca * px - sa * py) - px)
        dy += masks["breath"] * ((sa * px + ca * py) - py)

    # Cushioned lap-drop settle bounce on hug_mug entry (t=6.167..6.42s)
    if 6.167 <= t <= 6.42:
        bu = (t - 6.167) / (6.42 - 6.167)
        dy += masks["breath"] * (3.8 * ((1.0 - bu) ** 1.7))

    # Gentle cozy horizontal sway during hug_mug (synced with double toe-tap, t=6.45..7.90s)
    if 6.45 <= t <= 7.90:
        sw_u = (t - 6.45) / 1.45
        sw_env = window_env(t, 6.45, 7.90, 0.20, 0.20)
        dx += masks["breath"] * (1.8 * math.sin(sw_u * math.pi * 2.0) * sw_env)

    # Soft upward anticipation lift on hug_mug exit (t=7.92..8.17s)
    if 7.92 <= t <= 8.17:
        au = (t - 7.92) / 0.25
        dy += masks["breath"] * (-2.4 * smoothstep(au))

    # Gentle settle ease on return to resting base (t=8.50..8.72s)
    if 8.50 <= t <= 8.72:
        ru = (t - 8.50) / (8.72 - 8.50)
        dy += masks["breath"] * (1.8 * ((1.0 - ru) ** 1.8))

    dx += masks["ahoge"] * (2.4 * math.sin(omega * 2.0 - 0.6))
    dy += masks["ahoge"] * (-1.6 * math.cos(omega * 2.0 - 0.5))

    # Cute right cat-ear double-twitch while watching Meteor #1 (t=1.75..2.35s)
    if 1.75 <= t <= 2.35:
        eu = (t - 1.75) / 0.60
        flick = math.sin(eu * math.pi * 3.0) * (1.0 - eu)
        dx += masks["ear_r"] * (4.4 * flick)
        dy += masks["ear_r"] * (-2.6 * abs(flick))
    # Cute left cat-ear perk during cozy post-sip mug hug (t=6.75..7.35s)
    if 6.75 <= t <= 7.35:
        eu = (t - 6.75) / 0.60
        perk = math.sin(eu * math.pi) ** 1.6
        dx += masks["ear_l"] * (-3.6 * perk)
        dy += masks["ear_l"] * (-3.2 * perk)

    hl_p = np.clip((yy - 165.0) / 225.0, 0.0, 1.0)
    dx += masks["hair_l"] * (np.sin(omega * 2.0 - hl_p * 3.8) * 3.2 * (hl_p ** 1.15))
    hr_p = np.clip((yy - 155.0) / 340.0, 0.0, 1.0)
    dx += masks["hair_r"] * (np.sin(omega * 2.0 - hr_p * 4.2 + 0.8) * 4.4 * (hr_p ** 1.15))

    # Potted plant gentle breeze sway (anchored strictly at pot rim y=374)
    pp = np.clip((374.0 - yy) / 156.0, 0.0, 1.0)
    dx += masks["plant"] * (np.sin(omega * 1.0 - pp * 1.5) * 4.8 * (pp ** 1.25))

    # Sheer right curtain breeze
    cp = np.clip(yy / 460.0, 0.0, 1.0)
    dx += masks["curtain"] * ((np.sin(omega * 2.0 - cp * 3.6 + 0.4) * 5.2 + np.sin(omega * 1.0 + 0.2) * 2.2) * (0.35 + 0.65 * cp))

    # Cozy happy left-foot double toe-tap anchored at heel (670, 744) during post-sip mug hug (t=6.45..7.90s)
    if 6.45 <= t <= 7.90:
        fu = (t - 6.45) / 1.45
        tap = max(0.0, math.sin(fu * math.pi * 2.0)) * window_env(t, 6.45, 7.90, 0.16, 0.16)
        rad = math.radians(3.4 * tap)
        ca, sa = math.cos(rad), math.sin(rad)
        fx = xx - 670.0
        fy = yy - 744.0
        dx += masks["shoe_l"] * ((ca * fx - sa * fy) - fx)
        dy += masks["shoe_l"] * ((sa * fx + ca * fy) - fy)

    sy = np.clip(yy - dy, 0.0, H - 1.001)
    sx = np.clip(xx - dx, 0.0, W - 1.001)
    frame = cv2.remap(src, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    # 3. Starry sky VFX across BOTH windows (strictly behind mullions, plant & girl!)
    sky_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sky_ov)
    for nx, ny, nr, nphase in star_nodes:
        tw = 0.5 + 0.5 * math.sin(omega * 2.0 + nphase)
        gr = nr * (0.85 + 0.55 * tw)
        sd.ellipse([nx - gr, ny - gr, nx + gr, ny + gr], fill=(196, 224, 255, int(34 + 72 * tw)))
    for x, y, r, col, sp, freq in sparkles:
        tw = (0.5 + 0.5 * math.sin(omega * freq + sp)) ** 2.6
        if tw < 0.06:
            continue
        draw_star4(sd, x, y, r * (0.45 + 0.72 * tw), (*col, int(235 * tw)))

    # Meteor #1 (t=1.55..2.65s): bright cyan-white right as she watches the starry window
    draw_shooting_star(sd, t, 1.55, 2.65, (920.0, 26.0), (495.0, 238.0), (145, 225, 255), length=160.0)
    # Meteor #2 (t=6.55..7.65s): warm gold-pink during happy post-sip mug hug
    draw_shooting_star(sd, t, 6.55, 7.65, (785.0, 20.0), (415.0, 188.0), (248, 208, 165), length=120.0)

    sky_arr = np.array(sky_ov.filter(ImageFilter.GaussianBlur(radius=0.75)), dtype=np.float32)
    sa = (sky_arr[..., 3] / 255.0 * sky_mask)[..., None]
    frame = 255.0 - (255.0 - frame) * (255.0 - sky_arr[..., :3] * sa) / 255.0

    # 4. Dynamic volumetric coffee steam smoothly tracking the mug rim trajectory
    mug_cx, mug_rim_y, st_strength = sample_steam(t, steam_knots)
    steam_arr = draw_steam_plume(phase, mug_cx, mug_rim_y + breath_dy * 0.75, st_strength)
    sta = (steam_arr[..., 3] / 255.0)[..., None]
    frame = 255.0 - (255.0 - frame) * (255.0 - steam_arr[..., :3] * sta) / 255.0

    # 5. Subtle interior drifting dust motes + gentle moonlight breath
    mote_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(mote_ov)
    for x0, y0, r, mp, amp, col in motes:
        mx = x0 + math.sin(omega + mp) * amp
        my = y0 + math.cos(omega + mp * 1.3) * (amp * 0.55)
        tw = 0.25 + 0.75 * (0.5 + 0.5 * math.sin(omega * 2.0 + mp))
        md.ellipse([mx - r, my - r, mx + r, my + r], fill=(*col, int(105 * tw)))
    m_arr = np.array(mote_ov.filter(ImageFilter.GaussianBlur(radius=0.8)), dtype=np.float32)
    ma = (m_arr[..., 3] / 255.0)[..., None]
    frame = frame * (1.0 - ma) + m_arr[..., :3] * ma
    frame *= 1.0 + 0.022 * math.sin(omega)

    return np.clip(frame, 0.0, 255.0).astype(np.uint8)


def save_audit_sheets(frames: list[np.ndarray], fps: int, out_path: Path) -> None:
    # 12-panel (4x3) full-frame storyboard covering every beat & eye-continuity pose
    times = [0.46, 1.17, 2.10, 3.00, 3.58, 3.75, 4.08, 4.85, 5.67, 6.00, 7.00, 8.25]
    cw, ch = 400, 250
    sheet = Image.new("RGB", (cw * 4, ch * 3), (11, 14, 26))
    sd = ImageDraw.Draw(sheet)
    for pos, ts in enumerate(times):
        idx = min(len(frames) - 1, int(round(ts * fps)))
        im = Image.fromarray(frames[idx]).resize((cw, ch), Image.Resampling.LANCZOS)
        gx, gy = (pos % 4) * cw, (pos // 4) * ch
        sheet.paste(im, (gx, gy))
        sd.rectangle([gx + 4, gy + 4, gx + 128, gy + 26], fill=(11, 14, 26))
        sd.text((gx + 10, gy + 9), f"t={ts:.2f}s (f{idx})", fill=(125, 211, 252))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)

    # 8-panel (4x2) tight zoom crop [95:510, 775:1190] verifying zero ghosting & serene eye continuity
    trans_times = [
        (1.17, "base->turn"),
        (3.00, "turn->base"),
        (3.58, "lift_1"),
        (4.08, "sip->sip_d"),
        (4.85, "sip_drink"),
        (6.00, "mid_closed"),
        (7.00, "hug_mug"),
        (8.25, "mid_half"),
    ]
    zw, zh = 320, 320
    zsheet = Image.new("RGB", (zw * 4, zh * 2), (11, 14, 26))
    zd = ImageDraw.Draw(zsheet)
    for pos, (ts, lbl) in enumerate(trans_times):
        idx = min(len(frames) - 1, int(round(ts * fps)))
        crop = Image.fromarray(frames[idx][95:510, 775:1190]).resize((zw, zh), Image.Resampling.LANCZOS)
        gx, gy = (pos % 4) * zw, (pos // 4) * zh
        zsheet.paste(crop, (gx, gy))
        zd.rectangle([gx + 4, gy + 4, gx + 170, gy + 26], fill=(11, 14, 26))
        zd.text((gx + 10, gy + 9), f"{lbl} ({ts:.2f}s)", fill=(242, 201, 107))
    zpath = out_path.with_name(out_path.stem + "_transitions.png")
    zsheet.save(zpath)

    # Shoe toe-tap check (rest t=0.20s vs peak tap t=6.81s vs abs diff x4)
    i0 = min(len(frames) - 1, int(round(0.20 * fps)))
    i1 = min(len(frames) - 1, int(round(6.81 * fps)))
    c0 = frames[i0][680:785, 560:700]
    c1 = frames[i1][680:785, 560:700]
    cd = np.clip(np.abs(c1.astype(np.float32) - c0.astype(np.float32)) * 4.0, 0, 255).astype(np.uint8)
    lpath = out_path.with_name(out_path.stem + "_foot_tap.png")
    l_im = Image.new("RGB", (280 * 3, 210))
    for k, a in enumerate([c0, c1, cd]):
        l_im.paste(Image.fromarray(a).resize((280, 210), Image.Resampling.LANCZOS), (k * 280, 0))
    l_im.save(lpath)
    print(f"Saved audit sheets: {out_path}, {zpath}, {lpath}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build 10.0s 7-pose ghost-free animated WebP for Night Observatory.")
    parser.add_argument("--out-anim", type=Path, default=OUT_ANIM)
    parser.add_argument("--out-static", type=Path, default=OUT_STATIC)
    parser.add_argument("--preview-out", type=Path, default=None)
    args = parser.parse_args()

    ffmpeg = require_bin("ffmpeg")
    webpmux = require_bin("webpmux")

    base = np.array(Image.open(BASE_PATH).convert("RGB").resize((W, H), Image.Resampling.LANCZOS), dtype=np.float32)
    clean_base = clean_static_steam(base)

    pose_rois = {"base": clean_base[RY0:RY1, RX0:RX1].copy()}
    for name in ["turn_stars", "lift_1", "mug_mid", "sip_approach", "sip_drink", "hug_mug"]:
        p = KF_DIR / f"pose_{name}.webp"
        assert p.is_file(), f"Missing pose keyframe patch: {p}"
        roi = np.array(Image.open(p).convert("RGB"), dtype=np.float32)
        if name == "turn_stars":
            # Also remove baked-in static steam plume from turn_stars for a completely clean live plume
            tmp_full = base.copy()
            tmp_full[RY0:RY1, RX0:RX1] = roi
            roi = clean_static_steam(tmp_full)[RY0:RY1, RX0:RX1].copy()
        pose_rois[name] = roi

    # Synthesize 3 serene eye-continuity variants in memory (no extra files needed)
    em = Image.new("L", (RW, RH), 0)
    ed = ImageDraw.Draw(em)
    ed.ellipse([980 - RX0, 173 - RY0, 1022 - RX0, 206 - RY0], fill=255)
    ed.ellipse([1037 - RX0, 168 - RY0, 1086 - RX0, 203 - RY0], fill=255)
    eye_m = (np.array(em.filter(ImageFilter.GaussianBlur(radius=3.0)), dtype=np.float32) / 255.0)[..., None]
    pose_rois["sip_approach_closed"] = pose_rois["sip_approach"] * (1.0 - eye_m) + pose_rois["sip_drink"] * eye_m
    pose_rois["mug_mid_closed"] = pose_rois["mug_mid"] * (1.0 - eye_m) + pose_rois["sip_drink"] * eye_m
    pose_rois["mug_mid_half"] = pose_rois["mug_mid"] * (1.0 - eye_m) + pose_rois["sip_approach"] * eye_m

    closed_patch_p = KF_DIR / "closed_patch.png"
    assert closed_patch_p.is_file(), f"Missing {closed_patch_p}"
    closed_eye_full = clean_base.copy()
    closed_eye_full[155:225, 960:1110] = np.array(Image.open(closed_patch_p).convert("RGB"), dtype=np.float32)

    # Precompute DIS optical flow ONLY for verified tiny/zero-jump pose pairs
    print("Computing DIS optical flow for tiny/zero-jump pairs...")
    f_bt_ab, f_bt_ba = compute_dis_flow(pose_rois["base"], pose_rois["turn_stars"])
    flows = {
        ("base", "turn_stars"): (f_bt_ab, f_bt_ba),
        ("turn_stars", "base"): (f_bt_ba, f_bt_ab),
        ("sip_approach", "sip_drink"): compute_dis_flow(pose_rois["sip_approach"], pose_rois["sip_drink"]),
        ("sip_drink", "sip_approach_closed"): compute_dis_flow(pose_rois["sip_drink"], pose_rois["sip_approach_closed"]),
    }
    print("  flows ready (4 pairs)")

    steam_knots = build_steam_knots()
    sky_mask = build_sky_mask(base)
    masks = build_region_masks()
    star_nodes = detect_constellation_stars(base, sky_mask)
    sparkles = make_twinkling_sparkles()
    motes = make_dust_motes()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    gy, gx = np.mgrid[0:RH, 0:RW].astype(np.float32)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        chosen = None
        for fps, q in LADDER:
            n_frames = int(round(LOOP_SEC * fps))
            fdir = tmp / f"f_{fps}_{q}"
            fdir.mkdir(parents=True, exist_ok=True)
            print(f"Rendering {n_frames} frames at {fps}fps (q={q})...")
            frames = []
            for i in range(n_frames):
                t = (i / n_frames) * LOOP_SEC
                arr = render_frame(
                    clean_base, pose_rois, flows, steam_knots, closed_eye_full, masks, sky_mask,
                    star_nodes, sparkles, motes, gx, gy, yy, xx, t,
                )
                frames.append(arr)
                Image.fromarray(arr, mode="RGB").save(fdir / f"f_{i:03d}.png")

            cand = tmp / f"03b_7pose_{fps}_{q}.webp"
            subprocess.run(
                [
                    ffmpeg, "-y", "-v", "error",
                    "-framerate", str(fps),
                    "-i", str(fdir / "f_%03d.png"),
                    "-c:v", "libwebp_anim",
                    "-loop", "0",
                    "-pix_fmt", "yuv420p",
                    "-q:v", str(q),
                    "-compression_level", "4",
                    str(cand),
                ],
                check=True,
            )
            sz = cand.stat().st_size
            print(f"  candidate {W}x{H}@{fps}fps q={q} ({n_frames}f): {sz / 1024 / 1024:.2f} MiB")
            if sz <= TARGET_BYTES and sz <= MAX_BYTES:
                chosen = (cand, frames, fps, q, n_frames, sz)
                break
        if chosen is None:
            raise RuntimeError("03b-night-observatory-home.webp exceeded 3.85 MiB at all ladder rungs")

        cand, frames, fps, q, n_frames, sz = chosen
        shutil.copy2(cand, args.out_anim)
        subprocess.run([webpmux, "-get", "frame", "1", str(args.out_anim), "-o", str(args.out_static)], check=True)

        info = subprocess.run([webpmux, "-info", str(args.out_anim)], check=True, stdout=subprocess.PIPE, text=True).stdout
        m_f = re.search(r"Number of frames:\s*(\d+)", info, re.IGNORECASE)
        m_l = re.search(r"Loop Count\s*:\s*(\d+)", info, re.IGNORECASE)
        assert m_f and int(m_f.group(1)) == n_frames
        assert m_l and int(m_l.group(1)) == 0
        print(
            f"VERIFIED {args.out_anim.name}: {sz} B ({sz/1024/1024:.2f} MiB), {W}x{H}@{fps}fps q={q}, "
            f"frames={n_frames}, loop=0; static={args.out_static.stat().st_size} B"
        )
        if args.preview_out is not None:
            save_audit_sheets(frames, fps, args.preview_out)


if __name__ == "__main__":
    main()
