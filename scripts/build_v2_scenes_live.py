#!/usr/bin/env python3
"""Build silky 10.0s (160f @ 16fps, 1280x800, Loop Count: 0, <=3.85 MiB)
continuous bidirectional DIS optical-flow character + choreographed scene
Animated WebP wallpapers for Breakthrough v2 themes:
  - 05-rainy-cafe-home.webp     (rain, cocoa steam, lamp glow, cat flick, gaze + ^_^ smile)
  - 06-sunset-train-home.webp   (cruising ocean parallax, swaying straps, sea smile + music sway)
  - 07-sakura-study-home.webp   (hero petal catch, layered sakura, sunbeams, petal look + spring smile)
  - 08-cyber-rain-home.webp     (umbrella ripples, neon rain, star-tap holo burst, rain ^_^ smile)

Reads ONLY repo-contained assets/0X-*-base.jpg and assets/v2-keyframes/*.webp.
Eye blinks are synthesized in memory from each scene's real AI-painted closed-eye
keyframe (kf2) with soft feathered eye ovals — zero procedural fake eyelids.

Run with:
  uv run --offline --with pillow --with numpy --with scipy --with opencv-python-headless \
    python3 scripts/build_v2_scenes_live.py --audit-dir /path/to/audit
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
KF_DIR = ASSETS_DIR / "v2-keyframes"

W, H = 1280, 800
LOOP_SEC = 10.0
TARGET_BYTES = int(3.65 * 1024 * 1024)
MAX_BYTES = int(3.85 * 1024 * 1024)

LADDER = [
    (16, 80),
    (16, 76),
    (16, 72),
    (16, 68),
    (14, 72),
    (12, 74),
]

SCENES = ["05", "06", "07", "08"]

# Continuous 10.00s storyboard (zero stepped cuts):
# (t0, t1, kind, pose_a, pose_b)
TIMELINE = [
    (0.00, 0.65, "hold", "base", "base"),
    (0.65, 0.77, "morph", "base", "half"),
    (0.77, 0.86, "morph", "half", "closed"),
    (0.86, 0.94, "morph", "closed", "half"),
    (0.94, 1.05, "morph", "half", "base"),
    (1.05, 1.55, "hold", "base", "base"),
    (1.55, 2.55, "morph", "base", "kf1"),
    (2.55, 4.35, "hold", "kf1", "kf1"),
    (4.35, 5.25, "morph", "kf1", "base"),
    (5.25, 5.65, "hold", "base", "base"),
    (5.65, 6.05, "morph", "base", "kf2"),
    (6.05, 8.45, "hold", "kf2", "kf2"),
    (8.45, 8.65, "morph", "kf2", "half"),
    (8.65, 8.88, "morph", "half", "base"),
    (8.88, 10.00, "hold", "base", "base"),
]

# Data-driven ROI boxes, keyframe stems, and exact |kf2-base| eye ovals (1280x800)
CHAR_CONFIGS = {
    "05": {
        "roi": (210, 760, 40, 575),
        "kf1": "05_window_gaze",
        "kf2": "05_cozy_smile",
        "eyes": [(382, 232, 442, 290), (460, 214, 532, 268)],
        "zoom": (345, 555, 165, 345),
    },
    "06": {
        "roi": (660, 1070, 110, 640),
        "kf1": "06_sea_gaze",
        "kf2": "06_music_smile",
        "eyes": [(715, 243, 767, 293), (775, 252, 838, 300)],
        "zoom": (695, 875, 200, 365),
    },
    "07": {
        "roi": (610, 1010, 180, 620),
        "kf1": "07_petal_look",
        "kf2": "07_spring_smile",
        "eyes": [(760, 296, 799, 336), (803, 294, 850, 334)],
        "zoom": (630, 885, 245, 440),
    },
    "08": {
        "roi": (200, 756, 120, 580),
        "kf1": "08_star_tap",
        "kf2": "08_rain_smile",
        "eyes": [(454, 245, 511, 293), (518, 265, 568, 319)],
        "zoom": (420, 745, 195, 405),
    },
}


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


def poly_mask(pts: list[tuple[float, float]], blur: float = 0.0) -> np.ndarray:
    im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).polygon(pts, fill=255)
    if blur > 0:
        im = im.filter(ImageFilter.GaussianBlur(radius=blur))
    return np.array(im, dtype=np.float32) / 255.0


def ellipse_mask(box: tuple[float, float, float, float], blur: float = 0.0) -> np.ndarray:
    im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).ellipse(box, fill=255)
    if blur > 0:
        im = im.filter(ImageFilter.GaussianBlur(radius=blur))
    return np.array(im, dtype=np.float32) / 255.0


def apply_warp(src: np.ndarray, xx: np.ndarray, yy: np.ndarray, dx: np.ndarray, dy: np.ndarray) -> np.ndarray:
    return cv2.remap(
        src,
        (xx - dx).astype(np.float32),
        (yy - dy).astype(np.float32),
        cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REPLICATE,
    )


def add_radial_glow(
    buf: np.ndarray,
    xx: np.ndarray,
    yy: np.ndarray,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color_rgb: tuple[float, float, float],
    strength: float,
) -> None:
    if strength <= 0.001:
        return
    x0 = max(0, int(cx - rx * 2.2))
    x1 = min(W, int(cx + rx * 2.2) + 1)
    y0 = max(0, int(cy - ry * 2.2))
    y1 = min(H, int(cy + ry * 2.2) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    d2 = ((xx[y0:y1, x0:x1] - cx) / rx) ** 2 + ((yy[y0:y1, x0:x1] - cy) / ry) ** 2
    g = np.exp(-d2 * 1.45) * strength
    buf[y0:y1, x0:x1, 0] += g * color_rgb[0]
    buf[y0:y1, x0:x1, 1] += g * color_rgb[1]
    buf[y0:y1, x0:x1, 2] += g * color_rgb[2]


def draw_star4(draw: ImageDraw.ImageDraw, x: float, y: float, r: float, rgba: tuple[int, int, int, int]) -> None:
    pts = [
        (x, y - r * 2.1), (x + r * 0.34, y - r * 0.34),
        (x + r * 2.1, y), (x + r * 0.34, y + r * 0.34),
        (x, y + r * 2.1), (x - r * 0.34, y + r * 0.34),
        (x - r * 2.1, y), (x - r * 0.34, y - r * 0.34),
    ]
    draw.polygon(pts, fill=rgba)


def draw_sakura_petal(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    size: float,
    angle: float,
    squash: float,
    color_rgb: tuple[int, int, int],
    alpha: int,
) -> None:
    if alpha <= 4:
        return
    local = [
        (0.0, -size * 1.05),
        (size * 0.56, -size * 0.76),
        (size * 0.80, -size * 0.14),
        (size * 0.50, size * 0.62),
        (size * 0.18, size * 0.96),
        (0.0, size * 0.68),
        (-size * 0.18, size * 0.96),
        (-size * 0.50, size * 0.62),
        (-size * 0.80, -size * 0.14),
        (-size * 0.56, -size * 0.76),
    ]
    ca, sa = math.cos(angle), math.sin(angle)
    pts = [(cx + lx * ca - (ly * squash) * sa, cy + lx * sa + (ly * squash) * ca) for lx, ly in local]
    draw.polygon(pts, fill=(*color_rgb, alpha))
    inner = [
        (cx + (lx * 0.52) * ca - ((ly * 0.52 - size * 0.18) * squash) * sa,
         cy + (lx * 0.52) * sa + ((ly * 0.52 - size * 0.18) * squash) * ca)
        for lx, ly in local
    ]
    hi = (min(255, color_rgb[0] + 24), min(255, color_rgb[1] + 22), min(255, color_rgb[2] + 22))
    draw.polygon(inner, fill=(*hi, int(alpha * 0.68)))


def compute_dis_flow(img_a: np.ndarray, img_b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    dis.setFinestScale(1)
    dis.setGradientDescentIterations(32)
    dis.setPatchSize(16)
    dis.setPatchStride(4)
    ga = cv2.cvtColor(np.clip(img_a, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    gb = cv2.cvtColor(np.clip(img_b, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    f_ab = dis.calc(ga, gb, None).astype(np.float32)
    f_ba = dis.calc(gb, ga, None).astype(np.float32)
    for ch in range(2):
        f_ab[..., ch] = cv2.GaussianBlur(f_ab[..., ch], (0, 0), 2.2)
        f_ba[..., ch] = cv2.GaussianBlur(f_ba[..., ch], (0, 0), 2.2)
    return f_ab, f_ba


def morph_roi(
    a: np.ndarray,
    b: np.ndarray,
    f_ab: np.ndarray,
    f_ba: np.ndarray,
    gx: np.ndarray,
    gy: np.ndarray,
    u: float,
) -> np.ndarray:
    if u <= 0.002:
        return a
    if u >= 0.998:
        return b
    wa = cv2.remap(a, gx + u * f_ba[..., 0], gy + u * f_ba[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    wb = cv2.remap(b, gx + (1.0 - u) * f_ab[..., 0], gy + (1.0 - u) * f_ab[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    blend = smoothstep(u)
    return wa * (1.0 - blend) + wb * blend


def sample_timeline(t: float) -> tuple[str, str, str, float]:
    for t0, t1, kind, pa, pb in TIMELINE:
        if t0 <= t < t1:
            if kind == "morph":
                return kind, pa, pb, smoothstep((t - t0) / max(1e-4, t1 - t0))
            return kind, pa, pb, 0.0
    return "hold", "base", "base", 0.0


def build_char_rig(key: str, clean_base: np.ndarray) -> dict:
    cfg = CHAR_CONFIGS[key]
    rx0, rx1, ry0, ry1 = cfg["roi"]
    rw, rh = rx1 - rx0, ry1 - ry0

    p1 = KF_DIR / f"{cfg['kf1']}.webp"
    p2 = KF_DIR / f"{cfg['kf2']}.webp"
    assert p1.is_file() and p2.is_file(), f"Missing keyframes for scene {key}: {p1}, {p2}"

    roi_base = clean_base[ry0:ry1, rx0:rx1].copy()
    roi_kf1 = np.array(Image.open(p1).convert("RGB").resize((rw, rh), Image.Resampling.LANCZOS), dtype=np.float32)
    roi_kf2 = np.array(Image.open(p2).convert("RGB").resize((rw, rh), Image.Resampling.LANCZOS), dtype=np.float32)

    # Synthesize feathered eye-oval blink variants from REAL AI-painted closed eyes in kf2
    em = Image.new("L", (rw, rh), 0)
    ed = ImageDraw.Draw(em)
    for x0, y0, x1, y1 in cfg["eyes"]:
        ed.ellipse([x0 - rx0, y0 - ry0, x1 - rx0, y1 - ry0], fill=255)
    eye_m = (np.array(em.filter(ImageFilter.GaussianBlur(radius=3.5)), dtype=np.float32) / 255.0)[..., None]

    # Blend slightly inward for natural closed/half blink (zero synthetic eyelid smudge)
    roi_closed = roi_base * (1.0 - eye_m) + roi_kf2 * eye_m
    roi_half = roi_base * (1.0 - eye_m * 0.52) + roi_kf2 * (eye_m * 0.52)

    poses = {
        "base": roi_base,
        "half": roi_half,
        "closed": roi_closed,
        "kf1": roi_kf1,
        "kf2": roi_kf2,
    }

    print(f"[{key}] Computing bidirectional DIS flows ({rw}x{rh})...")
    f_b1_ab, f_b1_ba = compute_dis_flow(roi_base, roi_kf1)
    f_b2_ab, f_b2_ba = compute_dis_flow(roi_base, roi_kf2)
    f_bh_ab, f_bh_ba = compute_dis_flow(roi_base, roi_half)
    f_hc_ab, f_hc_ba = compute_dis_flow(roi_half, roi_closed)
    f_2h_ab, f_2h_ba = compute_dis_flow(roi_kf2, roi_half)
    flows = {
        ("base", "kf1"): (f_b1_ab, f_b1_ba),
        ("kf1", "base"): (f_b1_ba, f_b1_ab),
        ("base", "kf2"): (f_b2_ab, f_b2_ba),
        ("kf2", "base"): (f_b2_ba, f_b2_ab),
        ("base", "half"): (f_bh_ab, f_bh_ba),
        ("half", "base"): (f_bh_ba, f_bh_ab),
        ("half", "closed"): (f_hc_ab, f_hc_ba),
        ("closed", "half"): (f_hc_ba, f_hc_ab),
        ("kf2", "half"): (f_2h_ab, f_2h_ba),
        ("half", "kf2"): (f_2h_ba, f_2h_ab),
    }

    # Softly inset 18px-feathered ROI alpha so outer borders fuse invisibly into base
    rm = Image.new("L", (rw, rh), 0)
    ImageDraw.Draw(rm).rectangle([14, 14, rw - 14, rh - 14], fill=255)
    roi_alpha = (np.array(rm.filter(ImageFilter.GaussianBlur(radius=14.0)), dtype=np.float32) / 255.0)[..., None]

    gy, gx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    return {
        "roi": (rx0, rx1, ry0, ry1),
        "poses": poses,
        "flows": flows,
        "alpha": roi_alpha,
        "gx": gx,
        "gy": gy,
        "zoom": cfg["zoom"],
    }


def composite_char(clean_base: np.ndarray, rig: dict, t: float) -> np.ndarray:
    kind, pa, pb, u = sample_timeline(t)
    if kind == "hold":
        patch = rig["poses"][pa]
    else:
        f_ab, f_ba = rig["flows"][(pa, pb)]
        patch = morph_roi(rig["poses"][pa], rig["poses"][pb], f_ab, f_ba, rig["gx"], rig["gy"], u)
    rx0, rx1, ry0, ry1 = rig["roi"]
    out = clean_base.copy()
    a = rig["alpha"]
    out[ry0:ry1, rx0:rx1] = out[ry0:ry1, rx0:rx1] * (1.0 - a) + patch * a
    return out


# =============================================================================
# Scene 05: Rainy Cafe Overhead (Warm Dark)
# =============================================================================
def build_cafe_state(base: np.ndarray) -> dict:
    left_pane_1 = poly_mask([(0, 0), (88, 0), (80, 258), (0, 286)], blur=1.5)
    left_pane_2 = poly_mask([(108, 0), (164, 42), (184, 108), (180, 212), (104, 242)], blur=1.5)
    left_pane_3 = poly_mask([(0, 326), (76, 300), (70, 502), (0, 560)], blur=1.5)
    left_pane_4 = poly_mask([(96, 292), (156, 270), (154, 420), (104, 462), (92, 474)], blur=1.5)
    left_glass = np.clip(left_pane_1 + left_pane_2 + left_pane_3 + left_pane_4, 0.0, 1.0)

    right_glass = poly_mask([(920, 128), (1262, 108), (1262, 392), (920, 360)], blur=3.0)
    luma = 0.299 * base[..., 0] + 0.587 * base[..., 1] + 0.114 * base[..., 2]
    right_glass *= np.clip((luma - 52.0) / 48.0, 0.18, 1.0)

    # Lightly attenuate baked-in static steam plume above latte cup
    sm = poly_mask([(230, 422), (288, 422), (296, 488), (274, 502), (236, 500), (222, 466)], blur=8.0)
    clean = base.copy()
    x0, x1, y0, y1 = 212, 310, 416, 508
    left_col = base[y0:y1, 212:222].mean(axis=1, keepdims=True)
    right_col = base[y0:y1, 296:308].mean(axis=1, keepdims=True)
    u = np.linspace(0.0, 1.0, x1 - x0, dtype=np.float32)[None, :, None]
    fill = ndimage.gaussian_filter(left_col * (1.0 - u) + right_col * u, sigma=(5.0, 4.0, 0.0))
    sm_roi = sm[y0:y1, x0:x1, None] * 0.62
    clean[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1.0 - sm_roi) + fill * sm_roi

    yy, _ = np.mgrid[0:H, 0:W].astype(np.float32)
    cat_mask = ellipse_mask((226, 382, 336, 444), blur=5.0) * np.clip((444.0 - yy) / 14.0, 0.0, 1.0)
    breath = poly_mask([(336, 476), (350, 185), (618, 128), (676, 475), (566, 560), (356, 540)], blur=16.0)
    breath *= np.clip((555.0 - yy) / 48.0, 0.0, 1.0)
    ahoge = ellipse_mask((380, 50, 446, 106), blur=6.0)
    hair_r = poly_mask([(558, 292), (696, 275), (754, 535), (628, 560), (576, 458)], blur=14.0)

    rng = np.random.default_rng(5050)
    left_drops = [(float(rng.uniform(10, 196)), float(rng.uniform(0, 1)), int(rng.choice([1, 2])), float(rng.uniform(1.6, 3.0)), float(rng.uniform(22, 50))) for _ in range(18)]
    right_streaks = [(float(rng.uniform(930, 1252)), float(rng.uniform(120, 360)), float(rng.uniform(0, 1)), int(rng.choice([2, 3])), float(rng.uniform(18, 38))) for _ in range(16)]
    motes = [(float(rng.uniform(210, 980)), float(rng.uniform(110, 560)), float(rng.uniform(1.2, 2.5)), float(rng.uniform(0, 2 * math.pi)), float(rng.uniform(10, 22))) for _ in range(14)]

    return {
        "clean": clean,
        "rig": build_char_rig("05", clean),
        "left_glass": left_glass,
        "right_glass": right_glass,
        "cat_mask": cat_mask,
        "breath": breath,
        "ahoge": ahoge,
        "hair_r": hair_r,
        "left_drops": left_drops,
        "right_streaks": right_streaks,
        "motes": motes,
    }


def render_cafe_frame(st: dict, xx: np.ndarray, yy: np.ndarray, phase: float) -> np.ndarray:
    t = phase * LOOP_SEC
    ang = 2.0 * math.pi * phase
    frame_base = composite_char(st["clean"], st["rig"], t)

    cozy_env = window_env(t, 5.4, 9.0, 0.7, 0.7)
    cat_b = (0.5 - 0.5 * math.cos(2.0 * ang)) * 1.65
    dy = st["cat_mask"] * (-cat_b)
    dy += st["breath"] * (math.sin(ang) * 0.95 + math.sin(2.0 * ang) * 0.45 * cozy_env)
    dx = st["ahoge"] * (math.sin(ang + 0.5) * 1.8)
    dy += st["ahoge"] * (math.cos(2.0 * ang) * 1.0)
    dx += st["hair_r"] * (np.sin(ang + (yy - 290.0) / 145.0) * 1.8)

    buf = apply_warp(frame_base, xx, yy, dx, dy)

    lamp_p = 0.5 + 0.5 * math.sin(ang)
    add_radial_glow(buf, xx, yy, 276, 294, 125, 105, (255, 196, 104), 0.05 + 0.055 * lamp_p + 0.03 * cozy_env)
    for idx, (ex, ey) in enumerate([(690, 136), (820, 148), (1184, 118)]):
        ep = 0.5 + 0.5 * math.sin(ang * (1 if idx != 1 else 2) + idx * 1.7)
        add_radial_glow(buf, xx, yy, ex, ey, 42, 48, (255, 200, 112), 0.06 + 0.08 * ep)
    for bx, by, col, ph in [(1010, 295, (255, 155, 95), 0.6), (1165, 275, (255, 130, 165), 2.1), (960, 270, (255, 205, 130), 3.4)]:
        bp = 0.5 + 0.5 * math.sin(ang + ph)
        add_radial_glow(buf, xx, yy, bx, by, 44, 38, col, 0.03 + 0.045 * bp)

    # Soft rising cocoa steam plume from heart-latte rim
    st_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st_ov)
    for wi in range(4):
        for k in range(14):
            life = (phase * 2.0 + wi / 4.0 + k * 0.022) % 1.0
            fade = smoothstep(life / 0.16) * (1.0 - smoothstep((life - 0.58) / 0.42))
            if fade <= 0.02:
                continue
            rise = life * 114.0
            sway = math.sin(life * 5.2 + wi * 1.6 + ang * 2.0) * (4.0 + 11.0 * life)
            px = 254.0 + (wi - 1.5) * 4.5 + sway
            py = 496.0 - rise
            rad = 5.5 + 14.0 * (life ** 0.85)
            sd.ellipse([px - rad, py - rad * 0.85, px + rad, py + rad * 0.85], fill=(248, 232, 210, int(38 * fade * (1.0 - 0.2 * (wi % 2)))))
    steam_arr = np.array(st_ov.filter(ImageFilter.GaussianBlur(radius=7.0)), dtype=np.float32)
    sa = steam_arr[..., 3:4] / 255.0
    buf = buf * (1.0 - sa) + steam_arr[..., :3] * sa

    # Sliding raindrops on left glass + distant rain streaks
    r_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(r_ov)
    for rx, off, cyc, rad, tlen in st["left_drops"]:
        u = (phase * cyc + off) % 1.0
        ry = -30.0 + u * 540.0
        dx_p = rx + math.sin(u * 14.0 + off * 9.0) * 1.6
        for s in range(6):
            f0 = s / 6.0
            rd.line([(dx_p, ry - tlen * f0), (dx_p, ry - tlen * (f0 + 0.17))], fill=(215, 228, 245, int(68 * (1.0 - f0))), width=1)
        rd.ellipse([dx_p - rad * 0.72, ry - rad * 1.15, dx_p + rad * 0.72, ry + rad * 0.9], fill=(228, 238, 250, 125))
        rd.ellipse([dx_p - rad * 0.35, ry - rad * 0.65, dx_p + rad * 0.1, ry - rad * 0.15], fill=(255, 255, 255, 195))

    rr_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rrd = ImageDraw.Draw(rr_ov)
    for rx, y_base, off, cyc, slen in st["right_streaks"]:
        u = (phase * cyc + off) % 1.0
        ry = y_base - 90.0 + u * 310.0
        rrd.line([(rx, ry), (rx - slen * 0.18, ry + slen)], fill=(235, 215, 225, 62), width=1)

    l_arr = np.array(r_ov, dtype=np.float32)
    la = (l_arr[..., 3:4] / 255.0) * st["left_glass"][..., None]
    buf = buf * (1.0 - la) + l_arr[..., :3] * la
    r_arr = np.array(rr_ov, dtype=np.float32)
    ra = (r_arr[..., 3:4] / 255.0) * st["right_glass"][..., None]
    buf = buf * (1.0 - ra) + r_arr[..., :3] * ra

    m_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(m_ov)
    for mx, my, mr, mph, amp in st["motes"]:
        px = mx + math.sin(ang + mph) * amp * 0.55
        py = my - math.cos(ang + mph * 0.8) * amp * 0.4
        ma = int(95 * (0.35 + 0.65 * (0.5 + 0.5 * math.sin(2.0 * ang + mph))))
        md.ellipse([px - mr, py - mr, px + mr, py + mr], fill=(255, 220, 152, ma))
    m_arr = np.array(m_ov, dtype=np.float32)
    ma_f = m_arr[..., 3:4] / 255.0
    buf = buf * (1.0 - ma_f) + m_arr[..., :3] * ma_f

    return np.clip(buf, 0, 255).astype(np.uint8)


# =============================================================================
# Scene 06: Sunset Coastal Train Corridor (Dusk Dark) — Cruising Parallax!
# =============================================================================
def build_train_state(base: np.ndarray) -> dict:
    win_l1 = poly_mask([(0, 180), (92, 212), (92, 535), (0, 560)], blur=1.5)
    win_l2 = poly_mask([(154, 224), (275, 258), (275, 492), (154, 506)], blur=1.5)
    win_cab = poly_mask([(588, 326), (706, 326), (706, 442), (588, 442)], blur=1.5)
    win_r1 = poly_mask([(1035, 242), (1152, 206), (1152, 488), (1035, 498)], blur=1.5)
    win_r2 = poly_mask([(1192, 184), (1280, 152), (1280, 532), (1192, 514)], blur=1.5)
    all_win = np.clip(win_l1 + win_l2 + win_cab + win_r1 + win_r2, 0.0, 1.0)
    side_win_l = np.clip(win_l1 + win_l2, 0.0, 1.0)
    side_win_r = np.clip(win_r1 + win_r2, 0.0, 1.0)

    yy, _ = np.mgrid[0:H, 0:W].astype(np.float32)
    ocean_band = np.clip((yy - 375.0) / 28.0, 0.0, 1.0) * np.clip((555.0 - yy) / 25.0, 0.0, 1.0)
    ocean_mask = all_win * ocean_band

    floor_beam = poly_mask([(440, 540), (650, 520), (620, 795), (360, 795)], blur=18.0)

    straps = [
        (232, 92, 184, 0.0), (300, 130, 212, 0.5), (348, 155, 230, 1.1),
        (396, 180, 250, 1.7), (428, 204, 268, 2.3), (456, 222, 282, 2.9),
        (1054, 100, 194, 0.4), (988, 148, 224, 1.2),
    ]
    strap_masks = []
    for cx, yt, yb, ph in straps:
        m = poly_mask([(cx - 19, yt), (cx + 19, yt), (cx + 19, yb), (cx - 19, yb)], blur=2.5)
        strap_masks.append((m * np.clip((yy - yt) / max(1.0, yb - yt), 0.0, 1.0), ph))

    hand_pin = ellipse_mask((912, 215, 965, 285), blur=10.0)
    head_sway = ellipse_mask((710, 128, 920, 355), blur=18.0) * (1.0 - hand_pin)
    breath = poly_mask([(700, 550), (695, 165), (915, 165), (908, 550)], blur=16.0) * (1.0 - hand_pin)
    ahoge = ellipse_mask((792, 120, 846, 168), blur=6.0)
    hair_r = poly_mask([(826, 290), (968, 285), (1055, 535), (935, 628), (835, 560)], blur=14.0) * (1.0 - hand_pin)
    skirt = poly_mask([(612, 625), (812, 616), (805, 765), (610, 775)], blur=14.0)

    rng = np.random.default_rng(6060)
    # Cruising ocean glints drifting forward-to-back along left & right side windows
    side_glints = []
    for _ in range(36):
        side = int(rng.choice([0, 1]))
        gx0 = float(rng.uniform(0, 275)) if side == 0 else float(rng.uniform(1030, 1280))
        gy = float(rng.uniform(398, 508))
        side_glints.append((side, gx0, gy, float(rng.uniform(10, 26)), float(rng.uniform(0, 1)), int(rng.choice([2, 3]))))
    cab_glints = [(float(rng.uniform(594, 700)), float(rng.uniform(395, 438)), float(rng.uniform(6, 16)), float(rng.uniform(0, 2 * math.pi))) for _ in range(12)]
    motes = [(float(rng.uniform(120, 1180)), float(rng.uniform(180, 700)), float(rng.uniform(1.2, 2.8)), float(rng.uniform(0, 2 * math.pi)), float(rng.uniform(14, 32))) for _ in range(24)]

    return {
        "clean": base,
        "rig": build_char_rig("06", base),
        "ocean_mask": ocean_mask,
        "side_win_l": side_win_l,
        "side_win_r": side_win_r,
        "floor_beam": floor_beam,
        "strap_masks": strap_masks,
        "head_sway": head_sway,
        "breath": breath,
        "ahoge": ahoge,
        "hair_r": hair_r,
        "skirt": skirt,
        "side_glints": side_glints,
        "cab_glints": cab_glints,
        "motes": motes,
    }


def render_train_frame(st: dict, xx: np.ndarray, yy: np.ndarray, phase: float) -> np.ndarray:
    t = phase * LOOP_SEC
    ang = 2.0 * math.pi * phase
    frame_base = composite_char(st["clean"], st["rig"], t)

    dx = np.zeros((H, W), dtype=np.float32)
    dy = np.zeros((H, W), dtype=np.float32)

    # Swaying unoccupied leather hand straps (gentle railcar roll)
    for m_w, ph in st["strap_masks"]:
        dx += m_w * (math.sin(ang * 2.0 + ph) * 2.8 + math.sin(ang + ph * 0.5) * 1.0)

    # Gentle rhythmic music sway during kf_06_music_smile (5.6..9.0s)
    music_env = window_env(t, 5.5, 9.0, 0.7, 0.7)
    dx += st["head_sway"] * (math.sin(ang * 4.0) * 1.85 * music_env)
    dy += st["head_sway"] * (abs(math.sin(ang * 4.0)) * 0.9 * music_env)

    dy += st["breath"] * (math.sin(ang) * 0.95)
    dx += st["ahoge"] * (math.sin(ang + 0.6) * 1.9)
    dx += st["hair_r"] * (np.sin(ang * 2.0 + (yy - 290.0) / 110.0) * 2.5 + np.sin(ang + (xx - 835.0) / 120.0) * 1.1)
    dy += st["hair_r"] * (np.cos(ang * 2.0 + (xx - 835.0) / 140.0) * 0.9)
    dx += st["skirt"] * (np.sin(ang + (yy - 620.0) / 90.0) * 1.5)

    buf = apply_warp(frame_base, xx, yy, dx, dy)

    # Sunset warmth + cruising passing light-pole sunbeam sweep across aisle floor
    sun_p = 0.5 + 0.5 * math.sin(ang)
    add_radial_glow(buf, xx, yy, 646, 376, 170, 95, (255, 168, 120), 0.04 + 0.045 * sun_p)
    add_radial_glow(buf, xx, yy, 1140, 380, 180, 140, (255, 190, 125), 0.03 + 0.04 * (0.5 + 0.5 * math.cos(ang)))
    pole_sweep = 0.65 + 0.35 * np.sin(ang * 3.0 - (yy - 540.0) / 110.0)
    beam_boost = st["floor_beam"] * (3.5 + 7.5 * pole_sweep)
    buf[..., 0] += beam_boost * 1.05
    buf[..., 1] += beam_boost * 0.72
    buf[..., 2] += beam_boost * 0.42

    # Cruising coastal parallax ocean wave glints
    g_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g_ov)
    for side, _gx0, gy, glen, off, cyc in st["side_glints"]:
        u = (phase * cyc + off) % 1.0
        fade = smoothstep(u / 0.14) * (1.0 - smoothstep((u - 0.84) / 0.16))
        if side == 0:
            # Moves rearward (vanishing point -> left foreground)
            gx = 278.0 - u * 290.0
        else:
            gx = 1028.0 + u * 265.0
        gd.line([(gx - glen * 0.5, gy), (gx + glen * 0.5, gy)], fill=(255, 232, 188, int(150 * fade)), width=2)
    for gx, gy, glen, gph in st["cab_glints"]:
        pulse = 0.5 + 0.5 * math.sin(ang * 2.0 + gph)
        if pulse > 0.28:
            gd.line([(gx - glen * 0.5, gy), (gx + glen * 0.5, gy)], fill=(255, 228, 178, int(125 * (pulse - 0.28) / 0.72)), width=2)
    g_arr = np.array(g_ov, dtype=np.float32)
    ga = (g_arr[..., 3:4] / 255.0) * st["ocean_mask"][..., None]
    buf = buf * (1.0 - ga) + g_arr[..., :3] * ga

    m_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(m_ov)
    for mx, my, mr, mph, amp in st["motes"]:
        px = mx + math.sin(ang + mph) * amp
        py = my + math.cos(ang + mph * 0.7) * amp * 0.45
        ma = int(105 * (0.3 + 0.7 * (0.5 + 0.5 * math.sin(2.0 * ang + mph))))
        col = (255, 224, 165) if mph < 3.14 else (255, 178, 198)
        md.ellipse([px - mr, py - mr, px + mr, py + mr], fill=(*col, ma))
    m_arr = np.array(m_ov, dtype=np.float32)
    ma_f = m_arr[..., 3:4] / 255.0
    buf = buf * (1.0 - ma_f) + m_arr[..., :3] * ma_f

    return np.clip(buf, 0, 255).astype(np.uint8)


# =============================================================================
# Scene 07: Marumado Sakura Study (Warm Light) — Hero Petal Catch!
# =============================================================================
def build_sakura_state(base: np.ndarray) -> dict:
    cx, cy, r_inner = 640.0, 357.0, 300.0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    circle = np.clip((r_inner - np.hypot(xx - cx, yy - cy)) / 4.0, 0.0, 1.0)
    lattice_excl = np.clip((xx - 416.0) / 8.0, 0.0, 1.0) * np.clip((866.0 - xx) / 8.0, 0.0, 1.0)
    sill_excl = np.clip((614.0 - yy) / 4.0, 0.0, 1.0)
    window_open = circle * lattice_excl * sill_excl

    char_fg = poly_mask([
        (782, 195), (855, 195), (892, 260), (910, 336), (982, 440),
        (982, 565), (955, 625), (982, 645), (890, 660), (815, 660),
        (725, 640), (685, 660), (608, 660), (618, 565), (690, 520),
        (686, 440), (636, 405), (638, 376), (706, 376), (734, 342),
        (746, 270), (760, 224),
    ], blur=4.5)
    bg_sakura = window_open * (1.0 - char_fg)
    breath = poly_mask([(650, 560), (725, 205), (905, 205), (960, 560)], blur=16.0)
    ahoge = ellipse_mask((776, 196, 824, 240), blur=5.0)
    hair_r = poly_mask([(854, 298), (988, 320), (994, 565), (884, 562)], blur=14.0)

    rng = np.random.default_rng(7070)
    palette = [(252, 186, 205), (248, 162, 188), (255, 208, 222), (244, 148, 178)]
    petals_bg = [(float(rng.uniform(430, 860)), float(rng.uniform(35, 320)), float(rng.uniform(0, 1)), float(rng.uniform(5.2, 9.2)), float(rng.uniform(0, 2 * math.pi)), int(rng.choice([1, 2])), palette[i % 4]) for i in range(14)]
    petals_fg = [(float(rng.uniform(360, 960)), float(rng.uniform(10, 400)), float(rng.uniform(0, 1)), float(rng.uniform(6.4, 11.2)), float(rng.uniform(0, 2 * math.pi)), int(rng.choice([1, 2])), palette[(i + 1) % 4]) for i in range(12)]
    motes = [(float(rng.uniform(390, 910)), float(rng.uniform(120, 560)), float(rng.uniform(1.3, 2.7)), float(rng.uniform(0, 2 * math.pi)), float(rng.uniform(12, 24))) for _ in range(14)]

    proj = (xx - 520.0) * 0.72 + (yy - 160.0) * 0.69
    perp = -(xx - 520.0) * 0.69 + (yy - 160.0) * 0.72
    ray1 = np.exp(-((perp + 45.0) / 85.0) ** 2) * np.clip((proj + 60.0) / 140.0, 0.0, 1.0) * np.clip((720.0 - proj) / 260.0, 0.0, 1.0)
    ray2 = np.exp(-((perp - 140.0) / 70.0) ** 2) * np.clip((proj - 20.0) / 160.0, 0.0, 1.0) * np.clip((680.0 - proj) / 240.0, 0.0, 1.0)

    return {
        "clean": base,
        "rig": build_char_rig("07", base),
        "bg_sakura": bg_sakura,
        "breath": breath,
        "ahoge": ahoge,
        "hair_r": hair_r,
        "petals_bg": petals_bg,
        "petals_fg": petals_fg,
        "motes": motes,
        "sunbeams": np.clip(ray1 + 0.75 * ray2, 0.0, 1.0),
    }


def render_sakura_frame(st: dict, xx: np.ndarray, yy: np.ndarray, phase: float) -> np.ndarray:
    t = phase * LOOP_SEC
    ang = 2.0 * math.pi * phase
    frame_base = composite_char(st["clean"], st["rig"], t)

    dx = st["bg_sakura"] * (np.sin(ang + yy / 150.0) * 1.9 + np.sin(2.0 * ang + xx / 210.0) * 0.5)
    dy = st["bg_sakura"] * (np.cos(ang + xx / 180.0) * 0.9)
    dy += st["breath"] * (math.sin(ang) * 0.9)
    dx += st["ahoge"] * (math.sin(ang + 0.4) * 1.7)
    dx += st["hair_r"] * (np.sin(ang + (yy - 300.0) / 130.0) * 2.1)

    buf = apply_warp(frame_base, xx, yy, dx, dy)

    bg_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bg_ov)
    for x0, y0, off, sz, a0, cyc, col in st["petals_bg"]:
        u = (phase * cyc + off) % 1.0
        px = x0 - u * 195.0 + math.sin(u * 2.0 * math.pi + a0) * 22.0
        py = y0 + u * 380.0
        fade = smoothstep(u / 0.14) * (1.0 - smoothstep((u - 0.80) / 0.20))
        draw_sakura_petal(bd, px, py, sz, a0 + u * 3.0 * math.pi, 0.45 + 0.55 * abs(math.cos(u * 4.0 * math.pi + a0)), col, int(215 * fade))
    bg_arr = np.array(bg_ov, dtype=np.float32)
    ba = (bg_arr[..., 3:4] / 255.0) * st["bg_sakura"][..., None]
    buf = buf * (1.0 - ba) + bg_arr[..., :3] * ba

    spring_env = window_env(t, 5.4, 9.0, 0.8, 0.8)
    beam_str = 5.0 + 7.5 * (0.5 + 0.5 * math.sin(ang)) + 3.5 * spring_env
    buf[..., 0] += st["sunbeams"] * beam_str * 1.0
    buf[..., 1] += st["sunbeams"] * beam_str * 0.94
    buf[..., 2] += st["sunbeams"] * beam_str * 0.78

    fg_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg_ov)
    for x0, y0, off, sz, a0, cyc, col in st["petals_fg"]:
        u = (phase * cyc + off) % 1.0
        px = x0 - u * 255.0 + math.sin(u * 3.0 * math.pi + a0) * 28.0
        py = y0 + u * 470.0
        fade = smoothstep(u / 0.12) * (1.0 - smoothstep((u - 0.78) / 0.22))
        draw_sakura_petal(fd, px, py, sz, a0 - u * 4.0 * math.pi, 0.42 + 0.58 * abs(math.cos(u * 4.0 * math.pi + a0 * 0.7)), col, int(225 * fade))

    # Hero sakura petal gliding down onto her cupped palm during kf_07_petal_look (1.6..5.0s)
    if 1.60 <= t <= 5.10:
        if t < 2.85:
            u = smoothstep((t - 1.60) / 1.25)
            hx = 560.0 + (652.0 - 560.0) * u + math.sin(u * math.pi * 2.0) * 18.0
            hy = 205.0 + (366.0 - 205.0) * u
            ha = smoothstep((t - 1.60) / 0.35)
            hang = -0.6 + u * 0.9
        elif t < 3.95:
            u = (t - 2.85) / 1.10
            hx = 652.0 + math.sin(u * math.pi * 2.0) * 4.5
            hy = 366.0 - math.sin(u * math.pi) * 6.5
            ha = 1.0
            hang = 0.3 + math.sin(u * math.pi * 2.0) * 0.18
        else:
            u = smoothstep((t - 3.95) / 1.15)
            hx = 652.0 - u * 105.0
            hy = 366.0 + u * 92.0 + math.sin(u * math.pi) * -12.0
            ha = 1.0 - smoothstep((t - 4.45) / 0.65)
            hang = 0.3 - u * 1.4
        draw_sakura_petal(fd, hx, hy, 10.5, hang, 0.72, (255, 192, 212), int(238 * ha))
        # Subtle warm sunlight halo around hero petal as it meets her palm
        if ha > 0.3:
            add_radial_glow(buf, xx, yy, hx, hy, 22, 22, (255, 220, 232), 0.08 * ha)

    for mx, my, mr, mph, amp in st["motes"]:
        px = mx + math.sin(ang + mph) * amp
        py = my - math.cos(ang + mph * 0.8) * amp * 0.4
        fd.ellipse([px - mr, py - mr, px + mr, py + mr], fill=(255, 248, 224, int(115 * (0.3 + 0.7 * (0.5 + 0.5 * math.sin(2.0 * ang + mph))))))

    fg_arr = np.array(fg_ov, dtype=np.float32)
    fa = fg_arr[..., 3:4] / 255.0
    buf = buf * (1.0 - fa) + fg_arr[..., :3] * fa

    return np.clip(buf, 0, 255).astype(np.uint8)


# =============================================================================
# Scene 08: Cyberpunk Neon Rain Rooftop (Cyber Dark) — Holo Star-Tap Burst!
# =============================================================================
def build_cyber_state(base: np.ndarray) -> dict:
    char_fg = poly_mask([
        (450, 128), (578, 130), (620, 215), (605, 310), (722, 318),
        (728, 390), (684, 468), (758, 575), (760, 770), (218, 795),
        (215, 650), (318, 530), (318, 375), (362, 232), (402, 162),
    ], blur=5.0)
    char_head = poly_mask([(432, 128), (576, 132), (618, 224), (594, 345), (432, 345), (390, 212)], blur=6.0)
    canopy_raw = poly_mask([
        (102, 228), (218, 132), (370, 50), (528, 58), (632, 150),
        (666, 212), (620, 300), (578, 300), (566, 200), (492, 178),
        (420, 210), (376, 326), (264, 378), (170, 412), (144, 362), (118, 280),
    ], blur=3.0)
    canopy_mask = np.clip(canopy_raw * (1.0 - char_head), 0.0, 1.0)
    rain_bg = np.clip((1.0 - char_fg) * (1.0 - canopy_raw * 0.85), 0.0, 1.0)

    ahoge = ellipse_mask((494, 124, 550, 174), blur=5.0)
    hand_pin = ellipse_mask((646, 298, 725, 398), blur=10.0)
    breath = poly_mask([(420, 620), (428, 215), (625, 215), (620, 620)], blur=16.0) * (1.0 - hand_pin)
    hair_l = poly_mask([(200, 325), (368, 285), (358, 555), (206, 560)], blur=14.0)
    hair_r = poly_mask([(658, 465), (722, 465), (726, 560), (656, 558)], blur=10.0)
    coat_l = poly_mask([(142, 585), (350, 550), (320, 795), (138, 795)], blur=14.0)
    coat_r = poly_mask([(672, 560), (776, 560), (778, 775), (674, 775)], blur=12.0)

    ripples = [
        (190, 272, 34, 19, 0.00, 2), (264, 152, 38, 20, 0.14, 2),
        (345, 118, 36, 18, 0.28, 2), (472, 112, 34, 17, 0.42, 2),
        (572, 176, 30, 16, 0.56, 2), (212, 328, 28, 16, 0.70, 2),
        (316, 224, 34, 18, 0.84, 2), (528, 144, 28, 15, 0.36, 3),
    ]
    drips = [(142, 412, 0.05, 3), (262, 378, 0.38, 3), (618, 302, 0.62, 3), (662, 222, 0.18, 4)]

    rng = np.random.default_rng(8080)
    rain_streaks = [(float(rng.uniform(-40, W + 80)), float(rng.uniform(0, 1)), int(rng.choice([3, 4, 5])), float(rng.uniform(34, 74)), int(rng.uniform(48, 105))) for _ in range(52)]
    motes = [(float(rng.uniform(620, 1230)), float(rng.uniform(120, 620)), float(rng.uniform(1.1, 2.4)), float(rng.uniform(0, 2 * math.pi)), float(rng.uniform(12, 26))) for _ in range(18)]

    return {
        "clean": base,
        "rig": build_char_rig("08", base),
        "canopy_mask": canopy_mask,
        "rain_bg": rain_bg,
        "ahoge": ahoge,
        "breath": breath,
        "hair_l": hair_l,
        "hair_r": hair_r,
        "coat_l": coat_l,
        "coat_r": coat_r,
        "ripples": ripples,
        "drips": drips,
        "rain_streaks": rain_streaks,
        "motes": motes,
    }


def render_cyber_frame(st: dict, xx: np.ndarray, yy: np.ndarray, phase: float) -> np.ndarray:
    t = phase * LOOP_SEC
    ang = 2.0 * math.pi * phase
    frame_base = composite_char(st["clean"], st["rig"], t)

    dy = st["breath"] * (math.sin(ang) * 0.9)
    dx = st["ahoge"] * (math.sin(ang + 0.5) * 1.9)
    dy += st["ahoge"] * (math.cos(2.0 * ang) * 0.8)
    dx += st["hair_l"] * (np.sin(ang * 2.0 + (yy - 300.0) / 110.0) * 2.4 + np.sin(ang + (xx - 290.0) / 130.0) * 1.0)
    dx += st["hair_r"] * (np.sin(ang * 2.0 + (yy - 410.0) / 95.0) * 1.8)
    dx += st["coat_l"] * (np.sin(ang + (yy - 560.0) / 115.0) * 2.2)
    dx += st["coat_r"] * (np.sin(ang + 1.1 + (yy - 560.0) / 110.0) * 1.7)

    buf = apply_warp(frame_base, xx, yy, dx, dy)

    ring_p = 0.5 + 0.5 * math.sin(ang)
    add_radial_glow(buf, xx, yy, 940, 88, 210, 92, (82, 224, 255), 0.045 + 0.055 * ring_p)
    add_radial_glow(buf, xx, yy, 1184, 130, 74, 42, (92, 232, 255), 0.04 + 0.05 * (0.5 + 0.5 * math.cos(ang)))
    for idx, (bx, by, col) in enumerate([
        (846, 286, (92, 228, 255)), (942, 172, (114, 242, 224)), (1088, 210, (92, 228, 255)),
        (752, 535, (255, 110, 180)), (878, 608, (255, 110, 180)),
    ]):
        add_radial_glow(buf, xx, yy, bx, by, 38, 42, col, 0.03 + 0.055 * (0.5 + 0.5 * math.sin(2.0 * ang + idx * 1.35)))

    tap_env = window_env(t, 2.15, 4.45, 0.35, 0.65)
    star_p = 0.5 + 0.5 * math.sin(2.0 * ang + 0.3)
    star_y = 294.0 + math.sin(ang) * 2.2
    add_radial_glow(buf, xx, yy, 712, star_y, 38 + 20 * tap_env, 38 + 20 * tap_env, (92, 236, 255), 0.08 + 0.11 * star_p + 0.14 * tap_env)

    # Slanted neon rain streaks behind character & umbrella
    rain_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rain_ov)
    for rx0, off, cyc, slen, alpha_b in st["rain_streaks"]:
        u = (phase * cyc + off) % 1.0
        y_top = -90.0 + u * (H + 170.0)
        x_top = rx0 - u * 118.0
        col = (152, 236, 255, alpha_b) if alpha_b < 82 else (218, 246, 255, alpha_b)
        rd.line([(x_top, y_top), (x_top - slen * 0.16, y_top + slen)], fill=col, width=1)
    r_arr = np.array(rain_ov, dtype=np.float32)
    ra = (r_arr[..., 3:4] / 255.0) * st["rain_bg"][..., None]
    buf = buf * (1.0 - ra) + r_arr[..., :3] * ra

    # Umbrella canopy expanding luminous cyan concentric raindrop ripples
    rip_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rpd = ImageDraw.Draw(rip_ov)
    for cx, cy, max_rx, max_ry, off, cyc in st["ripples"]:
        u = (phase * cyc + off) % 1.0
        fade = smoothstep(u / 0.15) * (1.0 - smoothstep((u - 0.55) / 0.45))
        if fade <= 0.02:
            continue
        rx = 4.0 + u * max_rx
        ry = 2.5 + u * max_ry
        a = int(175 * fade)
        rpd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=(118, 242, 255, a), width=2)
        if u > 0.22:
            rpd.ellipse([cx - rx * 0.56, cy - ry * 0.56, cx + rx * 0.56, cy + ry * 0.56], outline=(224, 252, 255, int(a * 0.65)), width=1)
    rp_arr = np.array(rip_ov, dtype=np.float32)
    rpa = (rp_arr[..., 3:4] / 255.0) * st["canopy_mask"][..., None]
    buf = buf * (1.0 - rpa) + rp_arr[..., :3] * rpa

    fg_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg_ov)
    for dx0, dy0, off, cyc in st["drips"]:
        u = (phase * cyc + off) % 1.0
        py = dy0 + (u ** 1.35) * 195.0
        px = dx0 - u * 16.0
        da = int(165 * (1.0 - smoothstep((u - 0.65) / 0.35)))
        if da > 4:
            fd.line([(px + 1.5, py - 9.0), (px, py)], fill=(155, 240, 255, int(da * 0.7)), width=1)
            fd.ellipse([px - 1.8, py - 2.4, px + 1.8, py + 2.4], fill=(224, 252, 255, da))

    # Holographic star tap pulse ring & 8 bursting mini cyan sparkles during kf_08_star_tap!
    if 2.20 <= t <= 4.35:
        u_b = (t - 2.20) / 2.15
        for ring_off in (0.0, 0.34):
            ur = (u_b * 1.45 - ring_off)
            if 0.0 < ur < 1.0:
                rad = 10.0 + ur * 56.0
                ra_i = int(195 * (1.0 - smoothstep(ur)))
                fd.ellipse([712 - rad, star_y - rad, 712 + rad, star_y + rad], outline=(118, 246, 255, ra_i), width=2)
        for si in range(8):
            sa_ang = si * (math.pi / 4.0) + 0.25
            dist = 12.0 + smoothstep(min(1.0, u_b * 1.25)) * (38.0 + (si % 2) * 14.0)
            sx = 712.0 + math.cos(sa_ang) * dist
            sy = star_y + math.sin(sa_ang) * dist
            sp_a = int(220 * math.sin(min(1.0, u_b) * math.pi))
            draw_star4(fd, sx, sy, 2.2 + 1.4 * tap_env, (205, 252, 255, sp_a))

    draw_star4(fd, 712, star_y, 4.2 + 2.2 * star_p + 2.0 * tap_env, (228, 252, 255, int(120 + 115 * star_p)))

    for mx, my, mr, mph, amp in st["motes"]:
        px = mx + math.sin(ang + mph) * amp
        py = my - math.cos(ang + mph * 0.7) * amp * 0.45
        ma = int(96 * (0.3 + 0.7 * (0.5 + 0.5 * math.sin(2.0 * ang + mph))))
        col = (92, 228, 255) if mph < 3.6 else (255, 118, 186)
        fd.ellipse([px - mr, py - mr, px + mr, py + mr], fill=(*col, ma))

    fg_arr = np.array(fg_ov, dtype=np.float32)
    fa = fg_arr[..., 3:4] / 255.0
    buf = buf * (1.0 - fa) + fg_arr[..., :3] * fa

    return np.clip(buf, 0, 255).astype(np.uint8)


SCENE_SPECS = {
    "05": ("05-rainy-cafe", build_cafe_state, render_cafe_frame),
    "06": ("06-sunset-train", build_train_state, render_train_frame),
    "07": ("07-sakura-study", build_sakura_state, render_sakura_frame),
    "08": ("08-cyber-rain", build_cyber_state, render_cyber_frame),
}


def save_audit_sheet(frames: list[np.ndarray], fps: int, out_path: Path, title: str, zoom: tuple[int, int, int, int]) -> None:
    n = len(frames)
    # Show key acting states: base, blink, kf1 peak, base, kf2 ^_^ smile, loop end
    sample_ts = [0.25, 0.85, 3.40, 4.80, 7.20, 9.65]
    idxs = [min(n - 1, int(round((t / LOOP_SEC) * n))) for t in sample_ts]
    labels = ["base", "blink", "kf1 peak", "kf1->base", "kf2 smile", "loop end"]
    tw, th = 426, 266
    sheet = Image.new("RGB", (tw * 3, th * 2 + 230), (14, 16, 26))
    d = ImageDraw.Draw(sheet)
    for k, (idx, lbl) in enumerate(zip(idxs, labels)):
        im = Image.fromarray(frames[idx]).resize((tw, th), Image.Resampling.LANCZOS)
        gx, gy = (k % 3) * tw, (k // 3) * th
        sheet.paste(im, (gx, gy))
        d.text((gx + 8, gy + 6), f"{title} {lbl} f{idx:03d} ({idx / fps:.2f}s)", fill=(255, 240, 140))

    # Row 3: zoomed face/eye checks (blink closed | kf2 smile | seam diff x6)
    zx0, zx1, zy0, zy1 = zoom
    blink_i = min(n - 1, int(round((0.85 / LOOP_SEC) * n)))
    kf2_i = min(n - 1, int(round((7.20 / LOOP_SEC) * n)))
    diff = np.clip(np.abs(frames[-1].astype(np.float32) - frames[0].astype(np.float32)) * 6.0, 0, 255).astype(np.uint8)
    row3 = [
        (frames[blink_i][zy0:zy1, zx0:zx1], f"zoom blink closed (f{blink_i:03d})"),
        (frames[kf2_i][zy0:zy1, zx0:zx1], f"zoom kf2 ^_^ smile (f{kf2_i:03d})"),
        (diff, "seam diff x6 (last vs f000)"),
    ]
    for k, (arr, lbl) in enumerate(row3):
        im = Image.fromarray(arr).resize((tw, 220), Image.Resampling.LANCZOS)
        sheet.paste(im, (k * tw, th * 2 + 6))
        d.text((k * tw + 8, th * 2 + 10), lbl, fill=(140, 255, 200))
    sheet.save(out_path)
    print(f"  audit sheet: {out_path}")


def build_scene(key: str, audit_dir: Path | None) -> None:
    stem, build_fn, render_fn = SCENE_SPECS[key]
    base_path = ASSETS_DIR / f"{stem}-base.jpg"
    assert base_path.is_file(), f"Missing base plate: {base_path}"
    base = np.array(Image.open(base_path).convert("RGB").resize((W, H), Image.Resampling.LANCZOS), dtype=np.float32)
    st = build_fn(base)

    ffmpeg = require_bin("ffmpeg")
    webpmux = require_bin("webpmux")
    out_anim = ASSETS_DIR / f"{stem}-home.webp"
    out_static = ASSETS_DIR / f"{stem}-home-static.webp"
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        chosen = None
        for fps, q in LADDER:
            n_frames = int(round(LOOP_SEC * fps))
            fdir = tmp / f"{key}_{fps}_{q}"
            fdir.mkdir(parents=True, exist_ok=True)
            print(f"[{stem}] Rendering {n_frames} frames @ {fps}fps (q={q})...")
            frames: list[np.ndarray] = []
            for i in range(n_frames):
                phase = i / n_frames
                arr = render_fn(st, xx, yy, phase)
                frames.append(arr)
                Image.fromarray(arr, mode="RGB").save(fdir / f"f_{i:03d}.png")

            cand = tmp / f"{stem}_{fps}_{q}.webp"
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
            raise RuntimeError(f"{out_anim.name} exceeded {MAX_BYTES/1024/1024:.2f} MiB at all ladder rungs")

        cand, frames, fps, q, n_frames, sz = chosen
        shutil.copy2(cand, out_anim)
        subprocess.run([webpmux, "-get", "frame", "1", str(out_anim), "-o", str(out_static)], check=True)

        info = subprocess.run([webpmux, "-info", str(out_anim)], check=True, stdout=subprocess.PIPE, text=True).stdout
        m_f = re.search(r"Number of frames:\s*(\d+)", info, re.IGNORECASE)
        m_l = re.search(r"Loop Count\s*:\s*(\d+)", info, re.IGNORECASE)
        assert m_f and int(m_f.group(1)) == n_frames, f"{out_anim.name} frame mismatch"
        assert m_l and int(m_l.group(1)) == 0, f"{out_anim.name} loop count != 0"

        diffs = [
            float(np.abs(frames[(i + 1) % n_frames].astype(np.float32) - frames[i].astype(np.float32)).mean())
            for i in range(n_frames)
        ]
        print(
            f"SMOOTHNESS {out_anim.name}: med={np.median(diffs):.2f}, p95={np.percentile(diffs, 95):.2f}, "
            f"max={max(diffs):.2f}, loop_seam={diffs[-1]:.2f}"
        )
        print(
            f"VERIFIED {out_anim.name}: {sz} B ({sz / 1024 / 1024:.2f} MiB), {W}x{H}@{fps}fps q={q}, "
            f"frames={n_frames}, loop=0; static={out_static.stat().st_size} B"
        )
        if audit_dir is not None:
            audit_dir.mkdir(parents=True, exist_ok=True)
            save_audit_sheet(frames, fps, audit_dir / f"{key}_audit.png", stem, st["rig"]["zoom"])


def main() -> None:
    parser = argparse.ArgumentParser(description="Build 10.0s 16fps DIS character+scene WebPs for themes 05-08.")
    parser.add_argument("--scenes", nargs="+", choices=SCENES, default=SCENES)
    parser.add_argument("--audit-dir", type=Path, default=None)
    args = parser.parse_args()
    for key in args.scenes:
        build_scene(key, args.audit_dir)


if __name__ == "__main__":
    main()
