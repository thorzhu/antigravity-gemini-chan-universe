#!/usr/bin/env python3
"""Build silky 8.0s (128f @ 16fps, 1280x800, Loop Count: 0, <=3.65 MiB)
periodic-harmonic Animated WebP wallpapers for Breakthrough v2 scenes:
  - 05-rainy-cafe-home.webp     (overhead rainy cafe, steam, lamp glow, rain, cat breath)
  - 06-sunset-train-home.webp   (coastal train corridor, ocean shimmer, swaying straps, hair breeze)
  - 07-sakura-study-home.webp   (marumado sakura room, layered petals, morning sunbeams, hair breeze)
  - 08-cyber-rain-home.webp     (low-angle cyber rooftop, umbrella ripples, neon rain, star hologram)

Reads ONLY assets/05-rainy-cafe-base.jpg, assets/06-sunset-train-base.jpg,
assets/07-sakura-study-base.jpg, and assets/08-cyber-rain-base.jpg. No procedural
eyelids are drawn over Gemini-Chan's eyes so painted facial crispness is preserved 100%.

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

W, H = 1280, 800
LOOP_SEC = 8.0
TARGET_BYTES = int(3.65 * 1024 * 1024)
MAX_BYTES = 4 * 1024 * 1024

LADDER = [
    (16, 82),
    (16, 78),
    (16, 74),
    (16, 70),
    (14, 72),
]

SCENES = ["05", "06", "07", "08"]


def require_bin(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f"Required binary '{name}' not found on PATH.")
    return path


def smoothstep(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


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


def draw_iris_twinkle(
    ov: ImageDraw.ImageDraw,
    pos: tuple[float, float],
    alpha: int,
    r: float = 2.0,
) -> None:
    if alpha <= 2:
        return
    x, y = pos
    ov.ellipse([x - r, y - r, x + r, y + r], fill=(255, 252, 245, alpha))
    s = r * 2.4
    pts = [
        (x, y - s), (x + r * 0.35, y - r * 0.35),
        (x + s, y), (x + r * 0.35, y + r * 0.35),
        (x, y + s), (x - r * 0.35, y + r * 0.35),
        (x - s, y), (x - r * 0.35, y - r * 0.35),
    ]
    ov.polygon(pts, fill=(255, 250, 240, int(alpha * 0.72)))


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
    # Delicate notched sakura petal silhouette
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
    pts = []
    for lx, ly in local:
        sx = lx
        sy = ly * squash
        pts.append((cx + sx * ca - sy * sa, cy + sx * sa + sy * ca))
    draw.polygon(pts, fill=(*color_rgb, alpha))
    # Bright inner blush highlight
    inner = []
    for lx, ly in local:
        sx = lx * 0.52
        sy = (ly * 0.52 - size * 0.18) * squash
        inner.append((cx + sx * ca - sy * sa, cy + sx * sa + sy * ca))
    hi = (min(255, color_rgb[0] + 24), min(255, color_rgb[1] + 22), min(255, color_rgb[2] + 22))
    draw.polygon(inner, fill=(*hi, int(alpha * 0.68)))


def overlay_mask_rgb(base: np.ndarray, masks: list[tuple[np.ndarray, tuple[int, int, int]]]) -> Image.Image:
    out = base.astype(np.float32).copy()
    for m, col in masks:
        a = np.clip(m, 0.0, 1.0)[..., None] * 0.42
        c = np.array(col, dtype=np.float32)[None, None, :]
        out = out * (1.0 - a) + c * a
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


# =============================================================================
# Scene 05: Rainy Cafe Overhead (Warm Dark)
# =============================================================================
def build_cafe_state(base: np.ndarray) -> dict:
    # Left arched rain-streaked glass panes (strictly inside wood mullions & left of brass lamp)
    left_pane_1 = poly_mask([(0, 0), (88, 0), (80, 258), (0, 286)], blur=1.5)
    left_pane_2 = poly_mask([(108, 0), (164, 42), (184, 108), (180, 212), (104, 242)], blur=1.5)
    left_pane_3 = poly_mask([(0, 326), (76, 300), (70, 502), (0, 560)], blur=1.5)
    left_pane_4 = poly_mask([(96, 292), (156, 270), (154, 420), (104, 462), (92, 474)], blur=1.5)
    left_glass = np.clip(left_pane_1 + left_pane_2 + left_pane_3 + left_pane_4, 0.0, 1.0)

    # Right distant storefront rain glass (behind Edison lamps & mullions)
    right_glass = poly_mask([(920, 128), (1262, 108), (1262, 392), (920, 360)], blur=3.0)
    # Exclude dark wood mullions inside right storefront by luminance softness
    luma = 0.299 * base[..., 0] + 0.587 * base[..., 1] + 0.114 * base[..., 2]
    right_glass *= np.clip((luma - 52.0) / 48.0, 0.18, 1.0)

    # Lightly attenuate baked-in static steam plume above the heart-latte cup (rim ~ (255, 515))
    sm = poly_mask([(230, 422), (288, 422), (296, 488), (274, 502), (236, 500), (222, 466)], blur=8.0)
    clean = base.copy()
    x0, x1, y0, y1 = 212, 310, 416, 508
    # Reference fill blends smoothly across neighboring wood/wall tone (avoid touching lamp pole x<218)
    left_col = base[y0:y1, 212:222].mean(axis=1, keepdims=True)
    right_col = base[y0:y1, 296:308].mean(axis=1, keepdims=True)
    u = np.linspace(0.0, 1.0, x1 - x0, dtype=np.float32)[None, :, None]
    fill = left_col * (1.0 - u) + right_col * u
    fill = ndimage.gaussian_filter(fill, sigma=(5.0, 4.0, 0.0))
    # Attenuate 62% so original warmth stays cohesive without double-steam look
    sm_roi = sm[y0:y1, x0:x1, None] * 0.62
    clean[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1.0 - sm_roi) + fill * sm_roi

    # Sleeping black cat curled body behind mug
    cat_mask = ellipse_mask((226, 382, 336, 444), blur=5.0)
    yy, _ = np.mgrid[0:H, 0:W].astype(np.float32)
    cat_mask *= np.clip((444.0 - yy) / 14.0, 0.0, 1.0)

    # Gemini-Chan breathing, ahoge, lower lavender hair tail
    breath = poly_mask([(336, 476), (350, 185), (618, 128), (676, 475), (566, 560), (356, 540)], blur=16.0)
    breath *= np.clip((555.0 - yy) / 48.0, 0.0, 1.0)
    ahoge = ellipse_mask((380, 50, 446, 106), blur=6.0)
    hair_r = poly_mask([(558, 292), (696, 275), (754, 535), (628, 560), (576, 458)], blur=14.0)

    rng = np.random.default_rng(5050)
    left_drops = []
    for _ in range(16):
        left_drops.append((
            float(rng.uniform(10, 196)),
            float(rng.uniform(0.0, 1.0)),
            int(rng.choice([1, 2])),
            float(rng.uniform(1.6, 3.0)),
            float(rng.uniform(22.0, 50.0)),
        ))
    right_streaks = []
    for _ in range(14):
        right_streaks.append((
            float(rng.uniform(930, 1252)),
            float(rng.uniform(120, 360)),
            float(rng.uniform(0.0, 1.0)),
            int(rng.choice([2, 3])),
            float(rng.uniform(18.0, 38.0)),
        ))
    motes = []
    for _ in range(14):
        motes.append((
            float(rng.uniform(210, 980)),
            float(rng.uniform(110, 560)),
            float(rng.uniform(1.2, 2.5)),
            float(rng.uniform(0, 2 * math.pi)),
            float(rng.uniform(10.0, 22.0)),
        ))

    return {
        "clean": clean,
        "left_glass": left_glass,
        "right_glass": right_glass,
        "cat_mask": cat_mask,
        "breath": breath,
        "ahoge": ahoge,
        "hair_r": hair_r,
        "steam_mask": sm,
        "left_drops": left_drops,
        "right_streaks": right_streaks,
        "motes": motes,
        "audit_masks": [
            (left_glass, (60, 200, 255)),
            (right_glass, (60, 200, 255)),
            (cat_mask, (255, 190, 60)),
            (sm, (255, 255, 255)),
            (ahoge, (255, 100, 180)),
            (hair_r, (180, 120, 255)),
        ],
    }


def render_cafe_frame(st: dict, xx: np.ndarray, yy: np.ndarray, phase: float) -> np.ndarray:
    ang = 2.0 * math.pi * phase
    # Displacement field: cat breath (2 cycles/loop), gentle body breath, ahoge bob, hair tail sway
    cat_b = (0.5 - 0.5 * math.cos(2.0 * ang)) * 1.6
    dy = st["cat_mask"] * (-cat_b)
    dy += st["breath"] * (math.sin(ang) * 0.95)
    dx = st["ahoge"] * (math.sin(ang + 0.5) * 1.9)
    dy += st["ahoge"] * (math.cos(ang * 2.0) * 1.1)
    hr_wave = np.sin(ang + (yy - 290.0) / 145.0) * 2.0 + np.sin(2.0 * ang + (yy - 290.0) / 90.0) * 0.6
    dx += st["hair_r"] * hr_wave

    buf = apply_warp(st["clean"], xx, yy, dx, dy)

    # Warm honey-amber lamp glow breathing (strictly integer harmonics)
    lamp_p = 0.5 + 0.5 * math.sin(ang)
    add_radial_glow(buf, xx, yy, 276, 294, 125, 105, (255, 196, 104), 0.05 + 0.055 * lamp_p)
    for idx, (ex, ey) in enumerate([(690, 136), (820, 148), (1184, 118)]):
        ep = 0.5 + 0.5 * math.sin(ang * (1 if idx != 1 else 2) + idx * 1.7)
        add_radial_glow(buf, xx, yy, ex, ey, 42, 48, (255, 200, 112), 0.06 + 0.08 * ep)
    # Distant street amber/magenta bokeh shimmer
    for bx, by, col, ph in [(1010, 295, (255, 155, 95), 0.6), (1165, 275, (255, 130, 165), 2.1), (960, 270, (255, 205, 130), 3.4)]:
        bp = 0.5 + 0.5 * math.sin(ang + ph)
        add_radial_glow(buf, xx, yy, bx, by, 44, 38, col, 0.03 + 0.045 * bp)

    # Overlay soft rising cocoa steam plume above cup rim (256, 514)
    st_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st_ov)
    for wi in range(4):
        for k in range(14):
            life = (phase * 2.0 + wi / 4.0 + k * 0.022) % 1.0
            fade = smoothstep(life / 0.16) * (1.0 - smoothstep((life - 0.58) / 0.42))
            if fade <= 0.02:
                continue
            rise = life * 112.0
            sway = math.sin(life * 5.2 + wi * 1.6 + ang * 2.0) * (4.0 + 11.0 * life)
            px = 254.0 + (wi - 1.5) * 4.5 + sway
            py = 496.0 - rise
            rad = 5.5 + 14.0 * (life ** 0.85)
            alpha = int(38 * fade * (1.0 - 0.2 * (wi % 2)))
            sd.ellipse([px - rad, py - rad * 0.85, px + rad, py + rad * 0.85], fill=(248, 232, 210, alpha))
    steam_arr = np.array(st_ov.filter(ImageFilter.GaussianBlur(radius=7.0)), dtype=np.float32)
    sa = steam_arr[..., 3:4] / 255.0
    buf = buf * (1.0 - sa) + steam_arr[..., :3] * sa

    # Raindrops on left glass + faint rain streaks on distant right glass
    r_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(r_ov)
    for rx, off, cyc, rad, tlen in st["left_drops"]:
        u = (phase * cyc + off) % 1.0
        ry = -30.0 + u * 540.0
        wob = math.sin(u * 14.0 + off * 9.0) * 1.6
        dx_p = rx + wob
        # Water trail
        for s in range(6):
            f0 = s / 6.0
            a = int(68 * (1.0 - f0))
            rd.line([(dx_p, ry - tlen * f0), (dx_p, ry - tlen * (f0 + 0.17))], fill=(215, 228, 245, a), width=1)
        rd.ellipse([dx_p - rad * 0.72, ry - rad * 1.15, dx_p + rad * 0.72, ry + rad * 0.9], fill=(228, 238, 250, 125))
        rd.ellipse([dx_p - rad * 0.35, ry - rad * 0.65, dx_p + rad * 0.1, ry - rad * 0.15], fill=(255, 255, 255, 195))

    # Distant outdoor rain streaks visible through right storefront glass
    rr_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rrd = ImageDraw.Draw(rr_ov)
    for rx, y_base, off, cyc, slen in st["right_streaks"]:
        u = (phase * cyc + off) % 1.0
        ry = y_base - 90.0 + u * 310.0
        rrd.line([(rx, ry), (rx - slen * 0.18, ry + slen)], fill=(235, 215, 225, 58), width=1)

    l_arr = np.array(r_ov, dtype=np.float32)
    la = (l_arr[..., 3:4] / 255.0) * st["left_glass"][..., None]
    buf = buf * (1.0 - la) + l_arr[..., :3] * la

    r_arr = np.array(rr_ov, dtype=np.float32)
    ra = (r_arr[..., 3:4] / 255.0) * st["right_glass"][..., None]
    buf = buf * (1.0 - ra) + r_arr[..., :3] * ra

    # Subtle warm dust motes + iris specular twinkle
    m_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(m_ov)
    for mx, my, mr, mph, amp in st["motes"]:
        px = mx + math.sin(ang + mph) * amp * 0.55
        py = my - math.cos(ang + mph * 0.8) * amp * 0.4
        ma = int(95 * (0.35 + 0.65 * (0.5 + 0.5 * math.sin(2.0 * ang + mph))))
        md.ellipse([px - mr, py - mr, px + mr, py + mr], fill=(255, 220, 152, ma))

    tw = int(28 + 38 * (0.5 + 0.5 * math.sin(2.0 * ang + 0.4)))
    draw_iris_twinkle(md, (405, 260), tw, r=1.8)
    draw_iris_twinkle(md, (462, 248), tw, r=1.8)

    m_arr = np.array(m_ov, dtype=np.float32)
    ma_f = m_arr[..., 3:4] / 255.0
    buf = buf * (1.0 - ma_f) + m_arr[..., :3] * ma_f

    return np.clip(buf, 0, 255).astype(np.uint8)


# =============================================================================
# Scene 06: Sunset Coastal Train Corridor (Dusk Dark)
# =============================================================================
def build_train_state(base: np.ndarray) -> dict:
    # Sky & ocean glass windows (strictly excluding mullions & character)
    win_l1 = poly_mask([(0, 180), (92, 212), (92, 535), (0, 560)], blur=1.5)
    win_l2 = poly_mask([(154, 224), (275, 258), (275, 492), (154, 506)], blur=1.5)
    win_cab = poly_mask([(588, 326), (706, 326), (706, 442), (588, 442)], blur=1.5)
    win_r1 = poly_mask([(1035, 242), (1152, 206), (1152, 488), (1035, 498)], blur=1.5)
    win_r2 = poly_mask([(1192, 184), (1280, 152), (1280, 532), (1192, 514)], blur=1.5)
    all_win = np.clip(win_l1 + win_l2 + win_cab + win_r1 + win_r2, 0.0, 1.0)

    # Ocean reflection band strictly inside lower window panes
    yy, _ = np.mgrid[0:H, 0:W].astype(np.float32)
    ocean_band = np.clip((yy - 375.0) / 28.0, 0.0, 1.0) * np.clip((555.0 - yy) / 25.0, 0.0, 1.0)
    ocean_mask = all_win * ocean_band

    # Floor sunbeam reflection zone (stays left of her skirt)
    floor_beam = poly_mask([(440, 540), (650, 520), (620, 795), (360, 795)], blur=18.0)

    # Unoccupied overhead hand straps (skipping held strap near x=935..975!)
    # Each tuple: (cx, y_top, y_bot, phase_off)
    straps = [
        (232, 92, 184, 0.0),
        (300, 130, 212, 0.5),
        (348, 155, 230, 1.1),
        (396, 180, 250, 1.7),
        (428, 204, 268, 2.3),
        (456, 222, 282, 2.9),
        (1054, 100, 194, 0.4),
        (988, 148, 224, 1.2),
    ]
    strap_masks = []
    for cx, yt, yb, ph in straps:
        m = poly_mask([(cx - 19, yt), (cx + 19, yt), (cx + 19, yb), (cx - 19, yb)], blur=2.5)
        v = np.clip((yy - yt) / max(1.0, yb - yt), 0.0, 1.0)
        strap_masks.append((m * v, ph))

    # Character breathing, ahoge, flowing backlit lavender hair, pleated skirt hem
    breath = poly_mask([(700, 550), (695, 165), (915, 165), (908, 550)], blur=16.0)
    # Keep her raised right hand & held strap steady
    hand_pin = ellipse_mask((912, 215, 965, 285), blur=10.0)
    breath *= (1.0 - hand_pin)
    ahoge = ellipse_mask((792, 120, 846, 168), blur=6.0)
    hair_r = poly_mask([(826, 290), (968, 285), (1055, 535), (935, 628), (835, 560)], blur=14.0)
    hair_r *= (1.0 - hand_pin)
    skirt = poly_mask([(612, 625), (812, 616), (805, 765), (610, 775)], blur=14.0)

    rng = np.random.default_rng(6060)
    glints = []
    for _ in range(44):
        side = int(rng.integers(0, 5))
        if side == 0:
            gx, gy = float(rng.uniform(4, 88)), float(rng.uniform(400, 520))
        elif side == 1:
            gx, gy = float(rng.uniform(160, 270)), float(rng.uniform(398, 488))
        elif side == 2:
            gx, gy = float(rng.uniform(594, 700)), float(rng.uniform(395, 438))
        elif side == 3:
            gx, gy = float(rng.uniform(1040, 1146)), float(rng.uniform(400, 484))
        else:
            gx, gy = float(rng.uniform(1198, 1276)), float(rng.uniform(400, 512))
        glints.append((gx, gy, float(rng.uniform(6.0, 22.0)), float(rng.uniform(0, 2 * math.pi)), int(rng.choice([1, 2]))))

    motes = []
    for _ in range(24):
        motes.append((
            float(rng.uniform(120, 1180)),
            float(rng.uniform(180, 700)),
            float(rng.uniform(1.2, 2.8)),
            float(rng.uniform(0, 2 * math.pi)),
            float(rng.uniform(14.0, 32.0)),
        ))

    return {
        "clean": base,
        "all_win": all_win,
        "ocean_mask": ocean_mask,
        "floor_beam": floor_beam,
        "strap_masks": strap_masks,
        "breath": breath,
        "ahoge": ahoge,
        "hair_r": hair_r,
        "skirt": skirt,
        "glints": glints,
        "motes": motes,
        "audit_masks": [
            (ocean_mask, (255, 160, 60)),
            (floor_beam, (255, 220, 90)),
            (np.clip(sum(m for m, _ in strap_masks), 0, 1), (80, 230, 255)),
            (hair_r, (200, 120, 255)),
            (skirt, (255, 100, 170)),
            (ahoge, (255, 255, 120)),
        ],
    }


def render_train_frame(st: dict, xx: np.ndarray, yy: np.ndarray, phase: float) -> np.ndarray:
    ang = 2.0 * math.pi * phase
    dx = np.zeros((H, W), dtype=np.float32)
    dy = np.zeros((H, W), dtype=np.float32)

    # Swaying overhead hand straps (2 gentle railcars swings per 8s)
    for m_w, ph in st["strap_masks"]:
        dx += m_w * (math.sin(ang * 2.0 + ph) * 2.6 + math.sin(ang + ph * 0.5) * 0.9)

    # Hair breeze & skirt flutter + calm breath
    dy += st["breath"] * (math.sin(ang) * 0.95)
    dx += st["ahoge"] * (math.sin(ang + 0.6) * 1.9)
    hr_w = np.sin(ang * 2.0 + (yy - 290.0) / 110.0) * 2.4 + np.sin(ang + (xx - 835.0) / 120.0) * 1.2
    dx += st["hair_r"] * hr_w
    dy += st["hair_r"] * (np.cos(ang * 2.0 + (xx - 835.0) / 140.0) * 0.9)
    dx += st["skirt"] * (np.sin(ang + (yy - 620.0) / 90.0) * 1.45)

    buf = apply_warp(st["clean"], xx, yy, dx, dy)

    # Warm sunset sky breathing + aisle floor golden beam pulse
    sun_p = 0.5 + 0.5 * math.sin(ang)
    add_radial_glow(buf, xx, yy, 646, 376, 170, 95, (255, 168, 120), 0.04 + 0.045 * sun_p)
    add_radial_glow(buf, xx, yy, 1140, 380, 180, 140, (255, 190, 125), 0.03 + 0.04 * (0.5 + 0.5 * math.cos(ang)))
    beam_boost = st["floor_beam"] * (4.0 + 7.5 * (0.5 + 0.5 * math.sin(ang - 0.8)))
    buf[..., 0] += beam_boost * 1.05
    buf[..., 1] += beam_boost * 0.72
    buf[..., 2] += beam_boost * 0.42

    # Subtle ocean shimmer glints masked strictly inside window water bands
    g_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g_ov)
    for gx, gy, glen, gph, cyc in st["glints"]:
        pulse = 0.5 + 0.5 * math.sin(ang * cyc + gph)
        if pulse < 0.25:
            continue
        sh_x = gx + math.sin(ang + gph) * 4.5
        a = int(145 * ((pulse - 0.25) / 0.75))
        gd.line([(sh_x - glen * 0.5, gy), (sh_x + glen * 0.5, gy)], fill=(255, 232, 188, a), width=2)
    g_arr = np.array(g_ov, dtype=np.float32)
    ga = (g_arr[..., 3:4] / 255.0) * st["ocean_mask"][..., None]
    buf = buf * (1.0 - ga) + g_arr[..., :3] * ga

    # Drifting coral-gold dust motes + iris twinkle
    m_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(m_ov)
    for mx, my, mr, mph, amp in st["motes"]:
        px = mx + math.sin(ang + mph) * amp
        py = my + math.cos(ang + mph * 0.7) * amp * 0.45
        ma = int(105 * (0.3 + 0.7 * (0.5 + 0.5 * math.sin(2.0 * ang + mph))))
        col = (255, 224, 165) if mph < 3.14 else (255, 178, 198)
        md.ellipse([px - mr, py - mr, px + mr, py + mr], fill=(*col, ma))

    tw = int(26 + 38 * (0.5 + 0.5 * math.sin(2.0 * ang + 1.0)))
    draw_iris_twinkle(md, (778, 286), tw, r=1.9)
    draw_iris_twinkle(md, (828, 280), tw, r=1.9)

    m_arr = np.array(m_ov, dtype=np.float32)
    ma_f = m_arr[..., 3:4] / 255.0
    buf = buf * (1.0 - ma_f) + m_arr[..., :3] * ma_f

    return np.clip(buf, 0, 255).astype(np.uint8)


# =============================================================================
# Scene 07: Marumado Sakura Study (Warm Light)
# =============================================================================
def build_sakura_state(base: np.ndarray) -> dict:
    cx, cy, r_inner = 640.0, 357.0, 300.0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    circle = np.clip((r_inner - np.hypot(xx - cx, yy - cy)) / 4.0, 0.0, 1.0)
    # Exclude inner wooden lattice strips on far left/right of circle & wooden sill below y=614
    lattice_excl = np.clip((xx - 416.0) / 8.0, 0.0, 1.0) * np.clip((866.0 - xx) / 8.0, 0.0, 1.0)
    sill_excl = np.clip((614.0 - yy) / 4.0, 0.0, 1.0)
    window_open = circle * lattice_excl * sill_excl

    # Foreground character silhouette mask (covers head, ears, hair, hand, knees & legs strictly)
    char_fg = poly_mask([
        (782, 195), (855, 195), (892, 260), (910, 336), (982, 440),
        (982, 565), (955, 625), (982, 645), (890, 660), (815, 660),
        (725, 640), (685, 660), (608, 660), (618, 565), (690, 520),
        (686, 440), (636, 405), (638, 376), (706, 376), (734, 342),
        (746, 270), (760, 224),
    ], blur=4.5)

    # Background blooming sakura branches outside window (strictly behind char & inside glass)
    bg_sakura = window_open * (1.0 - char_fg)
    # Protect wooden lattice bars on sky edges softly
    breath = poly_mask([(650, 560), (725, 205), (905, 205), (960, 560)], blur=16.0)
    ahoge = ellipse_mask((776, 196, 824, 240), blur=5.0)
    hair_r = poly_mask([(854, 298), (988, 320), (994, 565), (884, 562)], blur=14.0)

    # Layered periodic sakura petals (14 behind character inside marumado, 12 drifting across foreground)
    rng = np.random.default_rng(7070)
    palette = [
        (252, 186, 205),
        (248, 162, 188),
        (255, 208, 222),
        (244, 148, 178),
    ]
    petals_bg = []
    for i in range(14):
        petals_bg.append((
            float(rng.uniform(430, 860)),
            float(rng.uniform(35, 320)),
            float(rng.uniform(0.0, 1.0)),
            float(rng.uniform(5.2, 9.2)),
            float(rng.uniform(0, 2 * math.pi)),
            int(rng.choice([1, 2])),
            palette[i % len(palette)],
        ))
    petals_fg = []
    for i in range(12):
        petals_fg.append((
            float(rng.uniform(360, 960)),
            float(rng.uniform(10, 400)),
            float(rng.uniform(0.0, 1.0)),
            float(rng.uniform(6.4, 11.2)),
            float(rng.uniform(0, 2 * math.pi)),
            int(rng.choice([1, 2])),
            palette[(i + 1) % len(palette)],
        ))

    motes = []
    for _ in range(14):
        motes.append((
            float(rng.uniform(390, 910)),
            float(rng.uniform(120, 560)),
            float(rng.uniform(1.3, 2.7)),
            float(rng.uniform(0, 2 * math.pi)),
            float(rng.uniform(12.0, 24.0)),
        ))

    # Diagonal morning sunbeam mask across the circle & cream wall
    proj = (xx - 520.0) * 0.72 + (yy - 160.0) * 0.69
    perp = -(xx - 520.0) * 0.69 + (yy - 160.0) * 0.72
    ray1 = np.exp(-((perp + 45.0) / 85.0) ** 2) * np.clip((proj + 60.0) / 140.0, 0.0, 1.0) * np.clip((720.0 - proj) / 260.0, 0.0, 1.0)
    ray2 = np.exp(-((perp - 140.0) / 70.0) ** 2) * np.clip((proj - 20.0) / 160.0, 0.0, 1.0) * np.clip((680.0 - proj) / 240.0, 0.0, 1.0)
    sunbeams = np.clip(ray1 + 0.75 * ray2, 0.0, 1.0)

    return {
        "clean": base,
        "window_open": window_open,
        "bg_sakura": bg_sakura,
        "char_fg": char_fg,
        "breath": breath,
        "ahoge": ahoge,
        "hair_r": hair_r,
        "petals_bg": petals_bg,
        "petals_fg": petals_fg,
        "motes": motes,
        "sunbeams": sunbeams,
        "audit_masks": [
            (bg_sakura, (255, 140, 190)),
            (char_fg, (80, 180, 255)),
            (hair_r, (180, 120, 255)),
            (ahoge, (255, 220, 70)),
            (sunbeams * 0.6, (255, 210, 90)),
        ],
    }


def render_sakura_frame(st: dict, xx: np.ndarray, yy: np.ndarray, phase: float) -> np.ndarray:
    ang = 2.0 * math.pi * phase
    # Gentle outdoor cherry branch breeze + character breath/hair/ahoge
    dx = st["bg_sakura"] * (np.sin(ang + yy / 150.0) * 1.9 + np.sin(2.0 * ang + xx / 210.0) * 0.5)
    dy = st["bg_sakura"] * (np.cos(ang + xx / 180.0) * 0.9)
    dy += st["breath"] * (math.sin(ang) * 0.9)
    dx += st["ahoge"] * (math.sin(ang + 0.4) * 1.7)
    dx += st["hair_r"] * (np.sin(ang + (yy - 300.0) / 130.0) * 2.1)

    buf = apply_warp(st["clean"], xx, yy, dx, dy)

    # Background petals (strictly clipped inside circle & behind Gemini-Chan)
    bg_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bg_ov)
    for x0, y0, off, sz, a0, cyc, col in st["petals_bg"]:
        u = (phase * cyc + off) % 1.0
        px = x0 - u * 195.0 + math.sin(u * 2.0 * math.pi + a0) * 22.0
        py = y0 + u * 380.0
        fade = smoothstep(u / 0.14) * (1.0 - smoothstep((u - 0.80) / 0.20))
        ang_p = a0 + u * 2.0 * math.pi * 1.5
        squash = 0.45 + 0.55 * abs(math.cos(u * 2.0 * math.pi * 2.0 + a0))
        draw_sakura_petal(bd, px, py, sz, ang_p, squash, col, int(215 * fade))
    bg_arr = np.array(bg_ov, dtype=np.float32)
    ba = (bg_arr[..., 3:4] / 255.0) * st["bg_sakura"][..., None]
    buf = buf * (1.0 - ba) + bg_arr[..., :3] * ba

    # Soft morning Tyndall sunbeam breathing
    beam_str = 5.0 + 7.5 * (0.5 + 0.5 * math.sin(ang))
    buf[..., 0] += st["sunbeams"] * beam_str * 1.0
    buf[..., 1] += st["sunbeams"] * beam_str * 0.94
    buf[..., 2] += st["sunbeams"] * beam_str * 0.78

    # Foreground petals drifting gracefully across the window & into warm room
    fg_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg_ov)
    for x0, y0, off, sz, a0, cyc, col in st["petals_fg"]:
        u = (phase * cyc + off) % 1.0
        px = x0 - u * 255.0 + math.sin(u * 2.0 * math.pi * 1.5 + a0) * 28.0
        py = y0 + u * 470.0
        fade = smoothstep(u / 0.12) * (1.0 - smoothstep((u - 0.78) / 0.22))
        ang_p = a0 - u * 2.0 * math.pi * 2.0
        squash = 0.42 + 0.58 * abs(math.cos(u * 2.0 * math.pi * 2.0 + a0 * 0.7))
        draw_sakura_petal(fd, px, py, sz, ang_p, squash, col, int(225 * fade))

    # Sunlit dust motes + iris twinkle
    for mx, my, mr, mph, amp in st["motes"]:
        px = mx + math.sin(ang + mph) * amp
        py = my - math.cos(ang + mph * 0.8) * amp * 0.4
        ma = int(115 * (0.3 + 0.7 * (0.5 + 0.5 * math.sin(2.0 * ang + mph))))
        fd.ellipse([px - mr, py - mr, px + mr, py + mr], fill=(255, 248, 224, ma))

    tw = int(26 + 34 * (0.5 + 0.5 * math.sin(2.0 * ang + 0.7)))
    draw_iris_twinkle(fd, (782, 306), tw, r=1.7)
    draw_iris_twinkle(fd, (825, 305), tw, r=1.7)

    fg_arr = np.array(fg_ov, dtype=np.float32)
    fa = fg_arr[..., 3:4] / 255.0
    buf = buf * (1.0 - fa) + fg_arr[..., :3] * fa

    return np.clip(buf, 0, 255).astype(np.uint8)


# =============================================================================
# Scene 08: Cyberpunk Neon Rain Rooftop (Cyber Dark)
# =============================================================================
def build_cyber_state(base: np.ndarray) -> dict:
    # Foreground character silhouette mask (keeps face, ears, hands & torso crisp behind falling rain)
    char_fg = poly_mask([
        (450, 128), (578, 130), (620, 215), (605, 310), (722, 318),
        (728, 390), (684, 468), (758, 575), (760, 770), (218, 795),
        (215, 650), (318, 530), (318, 375), (362, 232), (402, 162),
    ], blur=5.0)
    # Character head/ears exclusion for umbrella canopy ripple overlay
    char_head = poly_mask([
        (432, 128), (576, 132), (618, 224), (594, 345), (432, 345), (390, 212),
    ], blur=6.0)

    # Translucent cyan holographic umbrella canopy (minus her head/ears!)
    canopy_raw = poly_mask([
        (102, 228), (218, 132), (370, 50), (528, 58), (632, 150),
        (666, 212), (620, 300), (578, 300), (566, 200), (492, 178),
        (420, 210), (376, 326), (264, 378), (170, 412), (144, 362), (118, 280),
    ], blur=3.0)
    canopy_mask = np.clip(canopy_raw * (1.0 - char_head), 0.0, 1.0)

    # Background rain region (skyline & sky behind character & umbrella canopy)
    rain_bg = np.clip((1.0 - char_fg) * (1.0 - canopy_raw * 0.85), 0.0, 1.0)

    # Micro-life regions
    ahoge = ellipse_mask((494, 124, 550, 174), blur=5.0)
    breath = poly_mask([(420, 620), (428, 215), (625, 215), (620, 620)], blur=16.0)
    # Pin her raised right hand touching the floating star hologram
    hand_pin = ellipse_mask((646, 298, 725, 398), blur=10.0)
    breath *= (1.0 - hand_pin)
    hair_l = poly_mask([(200, 325), (368, 285), (358, 555), (206, 560)], blur=14.0)
    hair_r = poly_mask([(658, 465), (722, 465), (726, 560), (656, 558)], blur=10.0)
    coat_l = poly_mask([(142, 585), (350, 550), (320, 795), (138, 795)], blur=14.0)
    coat_r = poly_mask([(672, 560), (776, 560), (778, 775), (674, 775)], blur=12.0)

    # Canopy raindrop ripple sites: (cx, cy, max_rx, max_ry, phase_off, cycles)
    ripples = [
        (190, 272, 34, 19, 0.00, 2),
        (264, 152, 38, 20, 0.14, 2),
        (345, 118, 36, 18, 0.28, 2),
        (472, 112, 34, 17, 0.42, 2),
        (572, 176, 30, 16, 0.56, 2),
        (212, 328, 28, 16, 0.70, 2),
        (316, 224, 34, 18, 0.84, 2),
        (528, 144, 28, 15, 0.36, 3),
    ]

    # Dripping droplets from umbrella rim tips
    drips = [
        (142, 412, 0.05, 3),
        (262, 378, 0.38, 3),
        (618, 302, 0.62, 3),
        (662, 222, 0.18, 4),
    ]

    rng = np.random.default_rng(8080)
    rain_streaks = []
    for _ in range(52):
        rain_streaks.append((
            float(rng.uniform(-40, W + 80)),
            float(rng.uniform(0.0, 1.0)),
            int(rng.choice([3, 4, 5])),
            float(rng.uniform(34.0, 74.0)),
            int(rng.uniform(48, 105)),
        ))

    motes = []
    for _ in range(18):
        motes.append((
            float(rng.uniform(620, 1230)),
            float(rng.uniform(120, 620)),
            float(rng.uniform(1.1, 2.4)),
            float(rng.uniform(0, 2 * math.pi)),
            float(rng.uniform(12.0, 26.0)),
        ))

    return {
        "clean": base,
        "char_fg": char_fg,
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
        "audit_masks": [
            (canopy_mask, (92, 228, 255)),
            (char_head, (255, 110, 180)),
            (hair_l, (190, 130, 255)),
            (hair_r, (190, 130, 255)),
            (coat_l, (94, 242, 182)),
            (coat_r, (94, 242, 182)),
            (ahoge, (255, 220, 90)),
        ],
    }


def render_cyber_frame(st: dict, xx: np.ndarray, yy: np.ndarray, phase: float) -> np.ndarray:
    ang = 2.0 * math.pi * phase
    dy = st["breath"] * (math.sin(ang) * 0.9)
    dx = st["ahoge"] * (math.sin(ang + 0.5) * 1.9)
    dy += st["ahoge"] * (math.cos(2.0 * ang) * 0.8)

    # Rooftop breeze sweeping left/right hair tails & billowing techwear coat straps
    hl_w = np.sin(ang * 2.0 + (yy - 300.0) / 110.0) * 2.4 + np.sin(ang + (xx - 290.0) / 130.0) * 1.0
    dx += st["hair_l"] * hl_w
    dx += st["hair_r"] * (np.sin(ang * 2.0 + (yy - 410.0) / 95.0) * 1.8)
    dx += st["coat_l"] * (np.sin(ang + (yy - 560.0) / 115.0) * 2.1)
    dx += st["coat_r"] * (np.sin(ang + 1.1 + (yy - 560.0) / 110.0) * 1.6)

    buf = apply_warp(st["clean"], xx, yy, dx, dy)

    # Orbital sky-rings & distant spire beacons gentle additive breathing
    ring_p = 0.5 + 0.5 * math.sin(ang)
    add_radial_glow(buf, xx, yy, 940, 88, 210, 92, (82, 224, 255), 0.045 + 0.055 * ring_p)
    add_radial_glow(buf, xx, yy, 1184, 130, 74, 42, (92, 232, 255), 0.04 + 0.05 * (0.5 + 0.5 * math.cos(ang)))
    for idx, (bx, by, col) in enumerate([
        (846, 286, (92, 228, 255)),
        (942, 172, (114, 242, 224)),
        (1088, 210, (92, 228, 255)),
        (752, 535, (255, 110, 180)),
        (878, 608, (255, 110, 180)),
    ]):
        bp = 0.5 + 0.5 * math.sin(2.0 * ang + idx * 1.35)
        add_radial_glow(buf, xx, yy, bx, by, 38, 42, col, 0.03 + 0.055 * bp)

    # Floating cyan 4-pointed star hologram near raised fingertip (712, 294)
    star_p = 0.5 + 0.5 * math.sin(2.0 * ang + 0.3)
    star_y = 294.0 + math.sin(ang) * 2.5
    add_radial_glow(buf, xx, yy, 712, star_y, 38, 38, (92, 236, 255), 0.08 + 0.11 * star_p)

    # Slanted neon rain streaks behind character & umbrella
    rain_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rain_ov)
    for rx0, off, cyc, slen, alpha_b in st["rain_streaks"]:
        u = (phase * cyc + off) % 1.0
        y_top = -90.0 + u * (H + 170.0)
        x_top = rx0 - u * 118.0
        x_bot = x_top - slen * 0.16
        y_bot = y_top + slen
        col = (152, 236, 255, alpha_b) if alpha_b < 82 else (218, 246, 255, alpha_b)
        rd.line([(x_top, y_top), (x_bot, y_bot)], fill=col, width=1)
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
            rx2 = rx * 0.56
            ry2 = ry * 0.56
            rpd.ellipse([cx - rx2, cy - ry2, cx + rx2, cy + ry2], outline=(224, 252, 255, int(a * 0.65)), width=1)
    rp_arr = np.array(rip_ov, dtype=np.float32)
    rpa = (rp_arr[..., 3:4] / 255.0) * st["canopy_mask"][..., None]
    buf = buf * (1.0 - rpa) + rp_arr[..., :3] * rpa

    # Foreground umbrella rim drips, floating star sparkle, neon motes & iris twinkle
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

    # Crisp twinkling sparkle overlay on the floating 4-point hologram star
    sc = 4.2 + 2.2 * star_p
    sa_i = int(120 + 115 * star_p)
    pts = [
        (712, star_y - sc * 2.1), (712 + sc * 0.28, star_y - sc * 0.28),
        (712 + sc * 2.1, star_y), (712 + sc * 0.28, star_y + sc * 0.28),
        (712, star_y + sc * 2.1), (712 - sc * 0.28, star_y + sc * 0.28),
        (712 - sc * 2.1, star_y), (712 - sc * 0.28, star_y - sc * 0.28),
    ]
    fd.polygon(pts, fill=(228, 252, 255, sa_i))

    for mx, my, mr, mph, amp in st["motes"]:
        px = mx + math.sin(ang + mph) * amp
        py = my - math.cos(ang + mph * 0.7) * amp * 0.45
        ma = int(96 * (0.3 + 0.7 * (0.5 + 0.5 * math.sin(2.0 * ang + mph))))
        col = (92, 228, 255) if mph < 3.6 else (255, 118, 186)
        fd.ellipse([px - mr, py - mr, px + mr, py + mr], fill=(*col, ma))

    tw = int(26 + 38 * (0.5 + 0.5 * math.sin(2.0 * ang + 0.9)))
    draw_iris_twinkle(fd, (472, 272), tw, r=1.8)
    draw_iris_twinkle(fd, (528, 268), tw, r=1.8)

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


def save_audit_sheet(frames: list[np.ndarray], fps: int, out_path: Path, title: str) -> None:
    n = len(frames)
    idxs = [int(round(i * (n - 1) / 5.0)) for i in range(6)]
    tw, th = 426, 266
    sheet = Image.new("RGB", (tw * 3, th * 2 + 180), (14, 16, 26))
    d = ImageDraw.Draw(sheet)
    for k, idx in enumerate(idxs):
        im = Image.fromarray(frames[idx]).resize((tw, th), Image.Resampling.LANCZOS)
        gx, gy = (k % 3) * tw, (k // 3) * th
        sheet.paste(im, (gx, gy))
        d.text((gx + 8, gy + 6), f"{title} f{idx:03d} ({idx / fps:.2f}s)", fill=(255, 240, 140))

    # Bottom row: seam compare (last frame | frame 0 | 6x amplified diff)
    f_last = frames[-1]
    f_first = frames[0]
    diff = np.clip(np.abs(f_last.astype(np.float32) - f_first.astype(np.float32)) * 6.0, 0, 255).astype(np.uint8)
    for k, (arr, lbl) in enumerate([(f_last, "last frame"), (f_first, "frame 0"), (diff, "seam diff x6")]):
        im = Image.fromarray(arr).resize((tw, 174), Image.Resampling.LANCZOS)
        sheet.paste(im, (k * tw, th * 2 + 4))
        d.text((k * tw + 8, th * 2 + 8), lbl, fill=(140, 255, 200))
    sheet.save(out_path)
    print(f"  audit sheet: {out_path}")


def build_scene(key: str, audit_dir: Path | None, masks_only: bool) -> None:
    stem, build_fn, render_fn = SCENE_SPECS[key]
    base_path = ASSETS_DIR / f"{stem}-base.jpg"
    assert base_path.is_file(), f"Missing base plate: {base_path}"
    base = np.array(Image.open(base_path).convert("RGB").resize((W, H), Image.Resampling.LANCZOS), dtype=np.float32)
    st = build_fn(base)

    if masks_only:
        if audit_dir is None:
            raise ValueError("--audit-masks requires --audit-dir")
        audit_dir.mkdir(parents=True, exist_ok=True)
        ov = overlay_mask_rgb(st["clean"], st["audit_masks"])
        out_m = audit_dir / f"{key}_mask_audit.png"
        ov.resize((960, 600), Image.Resampling.LANCZOS).save(out_m)
        print(f"Saved mask audit: {out_m}")
        return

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
            raise RuntimeError(f"{out_anim.name} exceeded 3.65 MiB at all ladder rungs")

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
            save_audit_sheet(frames, fps, audit_dir / f"{key}_audit.png", stem)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build 16fps looping Animated WebPs for themes 05, 06, 07.")
    parser.add_argument("--scenes", nargs="+", choices=SCENES, default=SCENES)
    parser.add_argument("--audit-dir", type=Path, default=None)
    parser.add_argument("--audit-masks", action="store_true", help="Only render mask overlay audit PNGs.")
    args = parser.parse_args()
    for key in args.scenes:
        build_scene(key, args.audit_dir, args.audit_masks)


if __name__ == "__main__":
    main()
