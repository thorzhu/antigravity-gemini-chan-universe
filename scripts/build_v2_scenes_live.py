#!/usr/bin/env python3
"""Build silky 8.0s (128f @ 16fps / 112f @ 14fps, <=3.94 MiB, Loop Count: 0)
multi-layer, multi-act 2.5D Live2D character + independent rigid child limb sprites
+ AI keyframe DIS optical-flow + interactive props & choreographed scene
Animated WebP wallpapers for Breakthrough v2 themes:
  - 05-rainy-cafe-home.webp     (Act I: double blink + 3D book page flip;
                                 Act II: head turn + hand-to-latte kf1, passing headlight sweep,
                                         cat ear perks + breathing, curling steam;
                                 Act III: ^_^ smile + joyful cafe sway + hair wave)
  - 06-sunset-train-home.webp   (Cruising ocean parallax + drifting sunset clouds + passing
                                 utility poles & catenary shadow sweep + 8 swinging straps;
                                 Act I-II: full-body railcar pendulum around gripped strap +
                                           wind-blown hair/tie/skirt;
                                 Act III: ^_^ headphone music groove bounce)
  - 07-sakura-study-home.webp   (Independent rigid scissoring lower legs with wall cast shadows
                                 over reconstructed wood wall/sill/tatami;
                                 Independent rigid catching right arm sprite;
                                 Act I-II: 3-stage hero petal catch, cradle & swirling release;
                                 Act III: ^_^ spring smile + double-time kicks + 48+ petals)
  - 08-cyber-rain-home.webp     (Independent rigid sweeping right forearm sprite;
                                 Act I: heavy slanted rain + umbrella ripples + storm wind;
                                 Act II: sweeping finger draws glowing Gemini constellation arc
                                         & rotating holographic astrolabe HUD ring;
                                 Act III: ^_^ confident smile + neon skyline pulse)

Reads ONLY repo-contained assets/0X-*-base.jpg and assets/v2-keyframes/*.webp.
Eye blinks are synthesized in memory from each scene's real AI-painted closed-eye
keyframe (kf2) with soft feathered eye ovals — zero procedural fake eyelids.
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
STORY_SEC = 10.0
LOOP_SEC = 8.0
TARGET_BYTES = int(3.85 * 1024 * 1024)
MAX_BYTES = int(3.94 * 1024 * 1024)

LADDER = [
    (16, 76, 1280, 800),
    (16, 72, 1280, 800),
    (16, 68, 1280, 800),
    (16, 62, 1280, 800),
    (16, 56, 1280, 800),
    (14, 62, 1280, 800),
    (16, 68, 1152, 720),
    (16, 62, 1152, 720),
    (14, 64, 1024, 640),
]

SCENES = ["05", "06", "07", "08"]

# Continuous 10.00s 3-Act storyboard (double blink in Act I, hero action in Act II, ^_^ smile in Act III)
TIMELINE = [
    (0.00, 0.42, "hold", "base", "base"),
    (0.42, 0.50, "morph", "base", "half"),
    (0.50, 0.57, "morph", "half", "closed"),
    (0.57, 0.64, "morph", "closed", "half"),
    (0.64, 0.72, "morph", "half", "base"),
    (0.72, 0.82, "hold", "base", "base"),
    (0.82, 0.90, "morph", "base", "half"),
    (0.90, 0.96, "morph", "half", "closed"),
    (0.96, 1.02, "morph", "closed", "half"),
    (1.02, 1.10, "morph", "half", "base"),
    (1.10, 1.55, "hold", "base", "base"),
    (1.55, 2.55, "morph", "base", "kf1"),
    (2.55, 4.35, "hold", "kf1", "kf1"),
    (4.35, 5.25, "morph", "kf1", "base"),
    (5.25, 5.55, "hold", "base", "base"),
    (5.55, 5.95, "morph", "base", "kf2"),
    (5.95, 8.65, "hold", "kf2", "kf2"),
    (8.65, 8.85, "morph", "kf2", "half"),
    (8.85, 9.10, "morph", "half", "base"),
    (9.10, 10.00, "hold", "base", "base"),
]

# Data-driven ROI boxes, keyframe stems, and exact |kf2-base| eye ovals (1280x800)
CHAR_CONFIGS = {
    "05": {
        "roi": (210, 760, 40, 605),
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


def polys_mask_u8(polys: list[list[tuple[float, float]]]) -> np.ndarray:
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    for pts in polys:
        d.polygon(pts, fill=255)
    return np.array(im, dtype=np.uint8)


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


def rot_disp(
    xx: np.ndarray,
    yy: np.ndarray,
    cx: float,
    cy: float,
    deg: float,
    weight: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    if abs(deg) < 1e-4:
        return np.zeros((H, W), dtype=np.float32), np.zeros((H, W), dtype=np.float32)
    rad = math.radians(deg)
    ca = math.cos(rad)
    sa = math.sin(rad)
    rx = xx - cx
    ry = yy - cy
    dx = ((ca * rx - sa * ry) - rx) * weight
    dy = ((sa * rx + ca * ry) - ry) * weight
    return dx.astype(np.float32), dy.astype(np.float32)


def rot_point(px: float, py: float, cx: float, cy: float, deg: float) -> tuple[float, float]:
    rad = math.radians(deg)
    rx, ry = px - cx, py - cy
    return (
        cx + math.cos(rad) * rx - math.sin(rad) * ry,
        cy + math.sin(rad) * rx + math.cos(rad) * ry,
    )


def guided_filter_alpha(guide_rgb: np.ndarray, raw_alpha: np.ndarray, radius: int = 3, eps: float = 1.5e-3) -> np.ndarray:
    g = cv2.cvtColor(np.clip(guide_rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
    p = np.clip(raw_alpha, 0.0, 1.0).astype(np.float32)
    ksize = (2 * radius + 1, 2 * radius + 1)
    mean_g = cv2.boxFilter(g, cv2.CV_32F, ksize)
    mean_p = cv2.boxFilter(p, cv2.CV_32F, ksize)
    mean_gp = cv2.boxFilter(g * p, cv2.CV_32F, ksize)
    cov_gp = mean_gp - mean_g * mean_p
    mean_gg = cv2.boxFilter(g * g, cv2.CV_32F, ksize)
    var_g = mean_gg - mean_g * mean_g
    a = cov_gp / (var_g + eps)
    b = mean_p - a * mean_g
    mean_a = cv2.boxFilter(a, cv2.CV_32F, ksize)
    mean_b = cv2.boxFilter(b, cv2.CV_32F, ksize)
    return np.clip(mean_a * g + mean_b, 0.0, 1.0)


def bleed_fg_rgb(fg_rgb: np.ndarray, alpha: np.ndarray, sigma: float = 4.0) -> np.ndarray:
    a = np.clip(alpha, 0.0, 1.0)
    core = (a > 0.80).astype(np.float32)
    num = np.zeros_like(fg_rgb, dtype=np.float32)
    for c in range(3):
        num[..., c] = cv2.GaussianBlur(fg_rgb[..., c] * core, (0, 0), sigma)
    den = cv2.GaussianBlur(core, (0, 0), sigma)[..., None]
    extrap = np.where(den > 1e-4, num / np.maximum(den, 1e-4), fg_rgb)
    keep = np.clip((a - 0.65) / 0.30, 0.0, 1.0)[..., None]
    return fg_rgb * keep + extrap * (1.0 - keep)


def extract_fg_bg(
    base_rgb: np.ndarray,
    char_polys: list[list[tuple[float, float]]],
    force_fg_polys: list[list[tuple[float, float]]] | None = None,
    force_bg_polys: list[list[tuple[float, float]]] | None = None,
    erode_px: int = 5,
    dilate_px: int = 7,
    inpaint_dilate_px: int = 5,
    inpaint_extra_fn=None,
    soften_interior_sigma: float = 3.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Tight-band GrabCut + Guided Filter matte + clean TELEA background inpaint."""
    poly_u8 = polys_mask_u8(char_polys)
    k_er = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * erode_px + 1, 2 * erode_px + 1))
    k_di = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * dilate_px + 1, 2 * dilate_px + 1))

    core = cv2.erode(poly_u8, k_er)
    outer = cv2.dilate(poly_u8, k_di)

    trimap = np.full((H, W), cv2.GC_BGD, dtype=np.uint8)
    trimap[outer > 127] = cv2.GC_PR_BGD
    trimap[poly_u8 > 127] = cv2.GC_PR_FGD
    trimap[core > 127] = cv2.GC_FGD

    if force_fg_polys:
        trimap[polys_mask_u8(force_fg_polys) > 127] = cv2.GC_FGD
    if force_bg_polys:
        trimap[polys_mask_u8(force_bg_polys) > 127] = cv2.GC_BGD

    bgr = np.clip(base_rgb, 0, 255).astype(np.uint8)[..., ::-1].copy()
    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    cv2.grabCut(bgr, trimap, None, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_MASK)

    fg_bin = ((trimap == cv2.GC_FGD) | (trimap == cv2.GC_PR_FGD)).astype(np.uint8)
    k_cl = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    fg_bin = cv2.morphologyEx(fg_bin, cv2.MORPH_CLOSE, k_cl)
    if force_fg_polys:
        fg_bin[polys_mask_u8(force_fg_polys) > 127] = 1
    if force_bg_polys:
        fg_bin[polys_mask_u8(force_bg_polys) > 127] = 0

    alpha = guided_filter_alpha(base_rgb, fg_bin.astype(np.float32), radius=3, eps=1.5e-3)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 0.7)
    alpha = np.clip((alpha - 0.10) / 0.80, 0.0, 1.0)
    if force_bg_polys:
        bg_f = cv2.GaussianBlur((polys_mask_u8(force_bg_polys) > 127).astype(np.float32), (0, 0), 0.9)
        alpha = alpha * (1.0 - bg_f)

    inp_mask = (alpha > 0.12).astype(np.uint8) * 255
    k_inp = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * inpaint_dilate_px + 1, 2 * inpaint_dilate_px + 1))
    inp_mask = cv2.dilate(inp_mask, k_inp)
    bg_bgr = cv2.inpaint(bgr, inp_mask, 6, cv2.INPAINT_TELEA)
    bg_clean = bg_bgr[..., ::-1].astype(np.float32)

    if soften_interior_sigma > 0.1:
        inp_f = cv2.GaussianBlur((inp_mask > 127).astype(np.float32), (0, 0), 3.0)[..., None]
        bg_soft = cv2.GaussianBlur(bg_clean, (0, 0), soften_interior_sigma)
        bg_clean = bg_clean * (1.0 - inp_f) + bg_soft * inp_f

    if inpaint_extra_fn is not None:
        bg_clean = inpaint_extra_fn(bg_clean, base_rgb, alpha)

    return alpha.astype(np.float32), np.clip(bg_clean, 0, 255).astype(np.float32), bleed_fg_rgb(base_rgb, alpha, sigma=4.0)


def extract_sublayer_rgba(
    fg_rgb: np.ndarray,
    fg_alpha: np.ndarray,
    poly_pts: list[tuple[float, float]],
    feather: float = 2.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Extract an independent rigid child limb sprite (rgb, alpha) clipped cleanly from fg_alpha."""
    pm = poly_mask(poly_pts, blur=feather)
    sub_a = np.clip(fg_alpha * pm, 0.0, 1.0).astype(np.float32)
    sub_rgb = bleed_fg_rgb(fg_rgb, sub_a, sigma=3.5)
    return sub_rgb, sub_a


def render_rigid_sublayer(
    canvas: np.ndarray,
    sub_rgb: np.ndarray,
    sub_alpha: np.ndarray,
    cx: float,
    cy: float,
    deg: float,
    tx: float = 0.0,
    ty: float = 0.0,
    shadow_offset: tuple[float, float] | None = None,
    shadow_mask: np.ndarray | None = None,
    shadow_color: tuple[float, float, float] = (92.0, 74.0, 56.0),
    shadow_strength: float = 0.16,
) -> np.ndarray:
    """Warp a child limb sprite rigidly around (cx, cy) via warpAffine (zero rubbery stretching)."""
    # cv2.getRotationMatrix2D uses CCW positive; negate deg so +deg matches rot_disp (CW on y-down screen)
    M = cv2.getRotationMatrix2D((cx, cy), -deg, 1.0)
    M[0, 2] += tx
    M[1, 2] += ty
    a_w = cv2.warpAffine(sub_alpha, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0.0)
    a_w = np.clip(a_w, 0.0, 1.0)

    out = canvas
    if shadow_offset is not None and shadow_mask is not None and shadow_strength > 0.005:
        Ms = M.copy()
        Ms[0, 2] += shadow_offset[0]
        Ms[1, 2] += shadow_offset[1]
        sh = cv2.warpAffine(sub_alpha, Ms, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0.0)
        sh = cv2.GaussianBlur(sh, (0, 0), 7.5)
        sh = np.clip(sh * shadow_mask * shadow_strength, 0.0, 0.4)[..., None]
        sc = np.array(shadow_color, dtype=np.float32)[None, None, :]
        out = out * (1.0 - sh) + sc * sh

    rgb_w = cv2.warpAffine(sub_rgb, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    aw3 = a_w[..., None]
    return out * (1.0 - aw3) + rgb_w * aw3


def warp_and_composite(
    bg_frame: np.ndarray,
    fg_rgb: np.ndarray,
    fg_alpha: np.ndarray,
    xx: np.ndarray,
    yy: np.ndarray,
    dx: np.ndarray,
    dy: np.ndarray,
    fg_color_tint: np.ndarray | None = None,
) -> np.ndarray:
    map_x = (xx - dx).astype(np.float32)
    map_y = (yy - dy).astype(np.float32)
    fg_w = cv2.remap(fg_rgb, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if fg_color_tint is not None:
        fg_w = np.clip(fg_w + fg_color_tint, 0.0, 255.0)
    a_w = cv2.remap(fg_alpha, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0.0)
    a_w = np.clip(a_w, 0.0, 1.0)[..., None]
    return bg_frame * (1.0 - a_w) + fg_w * a_w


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


def load_keyframe_roi(path: Path, roi_base: np.ndarray, rw: int, rh: int) -> np.ndarray:
    im = Image.open(path).convert("RGB")
    kw, kh = im.size
    if (kw, kh) == (rw, rh):
        return np.array(im, dtype=np.float32)
    if kw == rw and kh < rh:
        out = roi_base.copy()
        arr = np.array(im, dtype=np.float32)
        fade = 15
        w = np.ones((kh, 1, 1), dtype=np.float32)
        w[kh - fade :, 0, 0] = np.linspace(1.0, 0.0, fade, dtype=np.float32)
        out[:kh] = out[:kh] * (1.0 - w) + arr * w
        return out
    return np.array(im.resize((rw, rh), Image.Resampling.LANCZOS), dtype=np.float32)


def build_char_rig(key: str, clean_base: np.ndarray) -> dict:
    cfg = CHAR_CONFIGS[key]
    rx0, rx1, ry0, ry1 = cfg["roi"]
    rw, rh = rx1 - rx0, ry1 - ry0

    p1 = KF_DIR / f"{cfg['kf1']}.webp"
    p2 = KF_DIR / f"{cfg['kf2']}.webp"
    assert p1.is_file() and p2.is_file(), f"Missing keyframes for scene {key}: {p1}, {p2}"

    roi_base = clean_base[ry0:ry1, rx0:rx1].copy()
    roi_kf1 = load_keyframe_roi(p1, roi_base, rw, rh)
    roi_kf2 = load_keyframe_roi(p2, roi_base, rw, rh)

    em = Image.new("L", (rw, rh), 0)
    ed = ImageDraw.Draw(em)
    for x0, y0, x1, y1 in cfg["eyes"]:
        ed.ellipse([x0 - rx0, y0 - ry0, x1 - rx0, y1 - ry0], fill=255)
    eye_m = (np.array(em.filter(ImageFilter.GaussianBlur(radius=3.5)), dtype=np.float32) / 255.0)[..., None]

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
# Scene 05: Rainy Cafe Overhead (Warm Dark) — 3D Page Turn + Head Turn + Sway
# =============================================================================
def draw_book_page_flip(buf: np.ndarray, t: float) -> np.ndarray:
    """Smooth curved 3D anime paper page turning from right page over spine onto left page (t=0.45..1.85s)."""
    if not (0.45 <= t <= 1.85):
        return buf
    u = smoothstep((t - 0.45) / 1.40)
    # Spine endpoints verified pixel-by-pixel from grid_05_book.png
    sp_top = np.array([418.0, 600.0])
    sp_bot = np.array([336.0, 658.0])
    r_top = np.array([514.0, 622.0])
    r_bot = np.array([434.0, 686.0])
    l_top = np.array([328.0, 566.0])
    l_bot = np.array([236.0, 614.0])

    # Cosine sweep: 0=resting on right, 0.5=upright arc over spine, 1=resting on left
    ang = u * math.pi
    c = math.cos(ang)  # +1 -> -1
    s = math.sin(ang)  # 0 -> +1 -> 0
    edge_top = sp_top + (r_top - sp_top) * max(0.0, c) + (l_top - sp_top) * max(0.0, -c) + np.array([-8.0 * s, -36.0 * s])
    edge_bot = sp_bot + (r_bot - sp_bot) * max(0.0, c) + (l_bot - sp_bot) * max(0.0, -c) + np.array([-10.0 * s, -28.0 * s])
    mid_top = (sp_top + edge_top) * 0.5 + np.array([0.0, -18.0 * s])
    mid_bot = (sp_bot + edge_bot) * 0.5 + np.array([0.0, -14.0 * s])

    fade = smoothstep(u / 0.14) * (1.0 - smoothstep((u - 0.86) / 0.14))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Moving soft drop shadow beneath turning leaf
    sh_dx = 14.0 * c
    sh_pts = [
        tuple(sp_top),
        (edge_top[0] + sh_dx, edge_top[1] + 10.0),
        (edge_bot[0] + sh_dx, edge_bot[1] + 6.0),
        tuple(sp_bot),
    ]
    d.polygon(sh_pts, fill=(42, 26, 16, int(72 * s * fade)))
    ov_sh = ov.filter(ImageFilter.GaussianBlur(radius=6.0))

    # Turning curved page (front illuminated by desk lamp when tilted left, warm cream back when tilted right)
    pg_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pg_ov)
    pg_pts = [
        tuple(sp_top), tuple(mid_top), tuple(edge_top),
        tuple(edge_bot), tuple(mid_bot), tuple(sp_bot),
    ]
    # Inner shading strip for page curvature
    shade = 0.5 + 0.5 * (-c)
    col_r = int(208 + 38 * shade)
    col_g = int(182 + 44 * shade)
    col_b = int(146 + 38 * shade)
    pd.polygon(pg_pts, fill=(col_r, col_g, col_b, int(235 * fade)))
    # Subtle printed text lines bending along the turning page
    for li in range(1, 5):
        frac = li / 5.5
        a_pt = sp_top * (1.0 - frac) + edge_top * frac
        b_pt = sp_bot * (1.0 - frac) + edge_bot * frac
        pd.line([tuple(a_pt + np.array([0.0, 12.0 - 8.0 * s])), tuple(b_pt + np.array([0.0, -8.0]))],
                fill=(132, 108, 86, int(92 * fade)), width=1)
    # Bright warm gold rim highlight on outer curled paper edge
    pd.line([tuple(edge_top), tuple(edge_bot)], fill=(255, 240, 206, int(215 * fade)), width=2)

    sh_arr = np.array(ov_sh, dtype=np.float32)
    sa = sh_arr[..., 3:4] / 255.0
    out = buf * (1.0 - sa) + sh_arr[..., :3] * sa
    pg_arr = np.array(pg_ov, dtype=np.float32)
    pa = pg_arr[..., 3:4] / 255.0
    return out * (1.0 - pa) + pg_arr[..., :3] * pa


def build_cafe_state(base: np.ndarray, build_rig: bool = True) -> dict:
    char_poly = [[
        (406, 86), (408, 60), (434, 48), (452, 62), (446, 98),
        (482, 86), (518, 62), (546, 56), (552, 92), (548, 130),
        (572, 124), (596, 136), (618, 178), (620, 212), (648, 258),
        (696, 336), (726, 405), (750, 468), (748, 520), (708, 548),
        (718, 608), (696, 620), (540, 578), (412, 558), (336, 546),
        (334, 512), (350, 492), (344, 456), (346, 420), (356, 360),
        (344, 295), (348, 218), (336, 192), (346, 165), (358, 152),
        (344, 126), (342, 98), (376, 108),
    ]]
    force_fg = [
        [(378, 132), (518, 120), (546, 222), (566, 345), (586, 540), (392, 540), (366, 330), (360, 200)],
        [(406, 52), (444, 52), (438, 92), (408, 92)],
        [(340, 512), (395, 512), (395, 546), (340, 546)],
    ]
    force_bg = [
        [(235, 220), (328, 220), (328, 446), (235, 446)],
        [(240, 472), (318, 472), (318, 560), (240, 560)],
        [(265, 560), (545, 560), (545, 620), (265, 620)],
    ]
    fg_alpha, bg_clean, fg_base = extract_fg_bg(
        base, char_poly, force_fg_polys=force_fg, force_bg_polys=force_bg,
        erode_px=5, dilate_px=7, inpaint_dilate_px=5, soften_interior_sigma=3.0,
    )

    left_pane_1 = poly_mask([(0, 0), (88, 0), (80, 258), (0, 286)], blur=1.5)
    left_pane_2 = poly_mask([(108, 0), (164, 42), (184, 108), (180, 212), (104, 242)], blur=1.5)
    left_pane_3 = poly_mask([(0, 326), (76, 300), (70, 502), (0, 560)], blur=1.5)
    left_pane_4 = poly_mask([(96, 292), (156, 270), (154, 420), (104, 462), (92, 474)], blur=1.5)
    left_glass = np.clip(left_pane_1 + left_pane_2 + left_pane_3 + left_pane_4, 0.0, 1.0)

    right_glass = poly_mask([(920, 128), (1262, 108), (1262, 392), (920, 360)], blur=3.0)
    luma = 0.299 * base[..., 0] + 0.587 * base[..., 1] + 0.114 * base[..., 2]
    right_glass *= np.clip((luma - 52.0) / 48.0, 0.18, 1.0)

    sm = poly_mask([(230, 422), (288, 422), (296, 488), (274, 502), (236, 500), (222, 466)], blur=8.0)
    x0, x1, y0, y1 = 212, 310, 416, 508
    left_col = bg_clean[y0:y1, 212:222].mean(axis=1, keepdims=True)
    right_col = bg_clean[y0:y1, 296:308].mean(axis=1, keepdims=True)
    u = np.linspace(0.0, 1.0, x1 - x0, dtype=np.float32)[None, :, None]
    fill = ndimage.gaussian_filter(left_col * (1.0 - u) + right_col * u, sigma=(5.0, 4.0, 0.0))
    sm_roi = sm[y0:y1, x0:x1, None] * 0.62
    bg_clean[y0:y1, x0:x1] = bg_clean[y0:y1, x0:x1] * (1.0 - sm_roi) + fill * sm_roi

    yy, _ = np.mgrid[0:H, 0:W].astype(np.float32)
    table_free = np.clip((546.0 - yy) / 56.0, 0.0, 1.0)
    cat_mask = ellipse_mask((235, 385, 336, 446), blur=5.0) * np.clip((446.0 - yy) / 14.0, 0.0, 1.0)
    cat_ear = ellipse_mask((240, 384, 276, 410), blur=4.0)
    cat_tail = ellipse_mask((308, 420, 340, 446), blur=4.0)

    torso_w = poly_mask([(328, 546), (336, 165), (650, 130), (705, 536)], blur=22.0) * table_free
    head_w = ellipse_mask((346, 58, 578, 326), blur=16.0) * np.clip((342.0 - yy) / 40.0, 0.0, 1.0)
    ear_l = ellipse_mask((340, 92, 405, 160), blur=6.0)
    ear_r = ellipse_mask((476, 54, 554, 138), blur=6.0)
    ahoge = ellipse_mask((398, 44, 460, 106), blur=6.0)
    hair_r = poly_mask([(532, 215), (725, 220), (762, 550), (595, 560), (545, 410)], blur=16.0) * table_free
    hair_l = poly_mask([(322, 195), (382, 195), (386, 415), (318, 415)], blur=12.0) * table_free

    rng = np.random.default_rng(5050)
    left_drops = [(float(rng.uniform(10, 196)), float(rng.uniform(0, 1)), int(rng.choice([1, 2, 3])), float(rng.uniform(1.6, 3.3)), float(rng.uniform(24, 58))) for _ in range(24)]
    right_streaks = [(float(rng.uniform(930, 1252)), float(rng.uniform(120, 360)), float(rng.uniform(0, 1)), int(rng.choice([2, 3])), float(rng.uniform(20, 44))) for _ in range(16)]
    motes = [(float(rng.uniform(210, 980)), float(rng.uniform(110, 560)), float(rng.uniform(1.3, 3.0)), float(rng.uniform(0, 2 * math.pi)), float(rng.uniform(14, 30))) for _ in range(15)]

    # Keep car headlight sweep focused on rainy left window, cat, desk & character (right cafe walls stay crisp & static!)
    cafe_sweep_zone = poly_mask([(0, 0), (240, 0), (800, 140), (820, 799), (0, 799)], blur=28.0)

    return {
        "clean": fg_base,
        "bg_clean": bg_clean,
        "fg_alpha": fg_alpha,
        "rig": build_char_rig("05", fg_base) if build_rig else None,
        "left_glass": left_glass,
        "right_glass": right_glass,
        "cafe_sweep_zone": cafe_sweep_zone,
        "cat_mask": cat_mask,
        "cat_ear": cat_ear,
        "cat_tail": cat_tail,
        "torso_w": torso_w,
        "head_w": head_w,
        "ear_l": ear_l,
        "ear_r": ear_r,
        "ahoge": ahoge,
        "hair_r": hair_r,
        "hair_l": hair_l,
        "left_drops": left_drops,
        "right_streaks": right_streaks,
        "motes": motes,
    }


def render_cafe_frame(st: dict, xx: np.ndarray, yy: np.ndarray, phase: float) -> np.ndarray:
    t = phase * STORY_SEC
    ang = 2.0 * math.pi * phase

    # 1. Background + waking/breathing black cat with two distinct ear perks + tail curl
    cat_b = (0.5 - 0.5 * math.cos(2.0 * ang)) * 3.6
    perk1 = window_env(t, 2.2, 3.0, 0.25, 0.25)
    perk2 = window_env(t, 6.4, 7.2, 0.25, 0.25)
    perk = max(perk1, perk2)
    bg_dy = st["cat_mask"] * (-cat_b) + st["cat_ear"] * (-5.6 * perk) + st["cat_tail"] * (math.sin(ang * 3.0) * 2.5)
    bg_dx = st["cat_ear"] * (2.4 * perk) + st["cat_tail"] * (math.cos(ang * 2.0) * 3.2)
    bg_buf = apply_warp(st["bg_clean"], xx, yy, bg_dx, bg_dy)

    lamp_p = 0.5 + 0.5 * math.sin(ang)
    cozy_env = window_env(t, 5.4, 9.2, 0.7, 0.7)
    gaze_env = window_env(t, 1.5, 5.2, 0.8, 0.8)

    # Passing street car headlight sweep across rainy left window, desk & character (t=1.8..4.8s)
    car_env = window_env(t, 1.8, 4.8, 0.45, 0.45)
    car_u = smoothstep((t - 1.8) / 3.0) if 1.8 <= t <= 4.8 else 0.0
    sweep_cx = -160.0 + car_u * 1040.0
    sweep_band = np.exp(-(((xx - sweep_cx) + (yy - 360.0) * 0.42) / 140.0) ** 2) * car_env * st["cafe_sweep_zone"]

    add_radial_glow(bg_buf, xx, yy, 276, 294, 130, 105, (255, 196, 104), 0.065 + 0.065 * lamp_p + 0.035 * cozy_env)
    for idx, (ex, ey) in enumerate([(690, 136), (820, 148)]):
        ep = 0.5 + 0.5 * math.sin(ang * (1 if idx != 1 else 2) + idx * 1.7)
        add_radial_glow(bg_buf, xx, yy, ex, ey, 40, 46, (255, 200, 112), 0.075 + 0.095 * ep)

    # Diagonal golden headlight wash across background windows/desk
    bg_buf += sweep_band[..., None] * np.array([28.0, 20.0, 10.0], dtype=np.float32)

    r_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(r_ov)
    for rx, off, cyc, rad, tlen in st["left_drops"]:
        u = (phase * cyc + off) % 1.0
        ry = -30.0 + u * 560.0
        dx_p = rx + math.sin(u * 14.0 + off * 9.0) * 1.9
        for s in range(6):
            f0 = s / 6.0
            rd.line([(dx_p, ry - tlen * f0), (dx_p, ry - tlen * (f0 + 0.17))], fill=(215, 228, 245, int(92 * (1.0 - f0))), width=1)
        rd.ellipse([dx_p - rad * 0.72, ry - rad * 1.15, dx_p + rad * 0.72, ry + rad * 0.9], fill=(228, 238, 250, 160))
        rd.ellipse([dx_p - rad * 0.35, ry - rad * 0.65, dx_p + rad * 0.1, ry - rad * 0.15], fill=(255, 255, 255, 225))
    rr_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rrd = ImageDraw.Draw(rr_ov)
    for rx, y_base, off, cyc, slen in st["right_streaks"]:
        u = (phase * cyc + off) % 1.0
        ry = y_base - 90.0 + u * 320.0
        rrd.line([(rx, ry), (rx - slen * 0.18, ry + slen)], fill=(235, 215, 225, 84), width=1)
    l_arr = np.array(r_ov, dtype=np.float32)
    la = (l_arr[..., 3:4] / 255.0) * st["left_glass"][..., None]
    bg_buf = bg_buf * (1.0 - la) + l_arr[..., :3] * la
    r_arr = np.array(rr_ov, dtype=np.float32)
    ra = (r_arr[..., 3:4] / 255.0) * st["right_glass"][..., None]
    bg_buf = bg_buf * (1.0 - ra) + r_arr[..., :3] * ra

    # 2. Foreground Gemini-Chan (3D kf1/kf2/double-blink + expressive multi-act Live2D sway!)
    fg_rgb = composite_char(st["clean"], st["rig"], t) if st["rig"] is not None else st["clean"]

    torso_deg = math.sin(ang) * 2.4 - 3.6 * gaze_env + math.sin(ang * 2.0) * 3.4 * cozy_env
    dx, dy = rot_disp(xx, yy, 460.0, 535.0, torso_deg, st["torso_w"])
    dy += st["torso_w"] * (math.sin(ang * 2.0) * 3.6)

    head_deg = math.sin(ang + 0.3) * 3.6 - 4.8 * gaze_env + math.sin(ang * 2.0) * 5.6 * cozy_env
    hdx, hdy = rot_disp(xx, yy, 408.0, 336.0, head_deg, st["head_w"])
    dx += hdx
    dy += hdy

    e_perk = (math.sin(ang * 2.0 - 0.5) * 0.5 + 0.5) * 6.8 + ((math.sin(ang * 3.0 + 0.8) ** 5) * 4.2)
    dy += st["ear_l"] * (-e_perk * 0.9) + st["ear_r"] * (-e_perk)
    dx += st["ear_l"] * (-e_perk * 0.5) + st["ear_r"] * (e_perk * 0.45)
    dx += st["ahoge"] * (math.sin(ang * 2.0 + 0.4) * 12.0)
    dy += st["ahoge"] * (math.cos(ang * 2.0) * 6.0)

    wave_r = np.clip((yy - 215.0) / 255.0, 0.0, 1.0)
    dx += st["hair_r"] * wave_r * (np.sin(ang * 2.0 + (yy - 230.0) / 96.0) * 22.0 + np.sin(ang * 3.0) * 6.0)
    dy += st["hair_r"] * wave_r * (np.cos(ang * 2.0 + (xx - 540.0) / 115.0) * 5.0)
    dx += st["hair_l"] * (np.sin(ang * 2.0 + (yy - 200.0) / 92.0) * 8.5)

    fg_tint = sweep_band[..., None] * np.array([18.0, 12.5, 6.0], dtype=np.float32)
    buf = warp_and_composite(bg_buf, fg_rgb, st["fg_alpha"], xx, yy, dx, dy, fg_color_tint=fg_tint)

    # 3. Act I: 3D curved open book page turn!
    buf = draw_book_page_flip(buf, t)

    # 4. Rich multi-wisp curling hot cocoa steam + drifting golden bokeh motes
    st_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st_ov)
    for wi in range(6):
        for k in range(18):
            life = (phase * 2.0 + wi / 6.0 + k * 0.019) % 1.0
            fade = smoothstep(life / 0.14) * (1.0 - smoothstep((life - 0.56) / 0.44))
            if fade <= 0.02:
                continue
            rise = life * 165.0
            sway = math.sin(life * 5.6 + wi * 1.4 + ang * 2.0) * (6.0 + 16.0 * life) + life * 14.0 * gaze_env
            px = 254.0 + (wi - 2.5) * 4.2 + sway
            py = 496.0 - rise
            rad = 6.5 + 18.0 * (life ** 0.85)
            sd.ellipse([px - rad, py - rad * 0.85, px + rad, py + rad * 0.85], fill=(248, 234, 212, int(48 * fade)))
    steam_arr = np.array(st_ov.filter(ImageFilter.GaussianBlur(radius=7.5)), dtype=np.float32)
    sa = steam_arr[..., 3:4] / 255.0
    buf = buf * (1.0 - sa) + steam_arr[..., :3] * sa

    m_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(m_ov)
    for mx, my, mr, mph, amp in st["motes"]:
        px = mx + math.sin(ang + mph) * amp * 0.65
        py = my - math.cos(ang + mph * 0.8) * amp * 0.5
        ma = int(122 * (0.35 + 0.65 * (0.5 + 0.5 * math.sin(2.0 * ang + mph))))
        md.ellipse([px - mr, py - mr, px + mr, py + mr], fill=(255, 224, 160, ma))
    m_arr = np.array(m_ov, dtype=np.float32)
    ma_f = m_arr[..., 3:4] / 255.0
    buf = buf * (1.0 - ma_f) + m_arr[..., :3] * ma_f

    return np.clip(buf, 0, 255).astype(np.uint8)


# =============================================================================
# Scene 06: Sunset Coastal Train — Parallax Ocean/Clouds/Poles + Groove Sway
# =============================================================================
def inpaint_train_bg(bg_clean: np.ndarray, base_rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    """Keep cab wall pillar behind Gemini-Chan's left chest dark-warm so bright horizon never smears onto it."""
    out = bg_clean.copy()
    m = (alpha[320:560, 668:725] > 0.05).astype(np.float32)
    if m.max() > 0:
        m = cv2.GaussianBlur(cv2.dilate(m, np.ones((7, 7), np.uint8)), (0, 0), 3.0)[..., None]
        pillar = ndimage.gaussian_filter(base_rgb[320:560, 640:672].mean(axis=1, keepdims=True), sigma=(6.0, 1.0, 0.0))
        out[320:560, 668:725] = out[320:560, 668:725] * (1.0 - m * 0.72) + pillar * (m * 0.72)
    return out


def build_train_state(base: np.ndarray, build_rig: bool = True) -> dict:
    char_poly = [[
        (802, 122), (830, 126), (826, 150), (856, 150), (886, 144), (886, 182),
        (912, 190), (924, 210), (956, 208), (962, 232), (944, 272), (938, 305),
        (952, 342), (938, 385), (968, 412), (1000, 448), (1032, 505), (1018, 526),
        (1002, 502), (998, 558), (980, 560), (976, 512), (958, 542), (954, 592),
        (932, 598), (924, 560), (904, 548), (876, 570), (848, 576), (838, 610),
        (848, 665), (866, 738), (884, 799), (662, 799), (632, 762), (620, 740),
        (658, 660), (694, 588), (696, 508), (674, 495), (674, 456), (694, 415),
        (718, 378), (702, 345), (696, 300), (706, 245), (706, 196), (722, 180),
        (726, 140), (762, 152),
    ]]
    force_fg = [
        [(730, 195), (866, 195), (858, 440), (826, 799), (670, 799), (710, 470)],
        [(626, 735), (682, 650), (710, 799), (656, 799)],
        [(802, 124), (826, 124), (824, 152), (802, 152)],
        [(928, 212), (960, 212), (948, 272), (922, 272)],
    ]
    force_bg = [
        [(898, 120), (998, 120), (998, 206), (898, 206)],
        [(956, 260), (1048, 260), (1048, 398), (956, 398)],
        [(600, 320), (700, 320), (700, 425), (600, 425)],
        [(590, 560), (678, 560), (642, 690), (590, 690)],
    ]
    fg_alpha, bg_clean, fg_base = extract_fg_bg(
        base, char_poly, force_fg_polys=force_fg, force_bg_polys=force_bg,
        erode_px=5, dilate_px=7, inpaint_dilate_px=5,
        inpaint_extra_fn=inpaint_train_bg, soften_interior_sigma=4.0,
    )

    win_l1 = poly_mask([(0, 180), (92, 212), (92, 535), (0, 560)], blur=1.5)
    win_l2 = poly_mask([(154, 224), (275, 258), (275, 492), (154, 506)], blur=1.5)
    win_cab = poly_mask([(588, 326), (706, 326), (706, 442), (588, 442)], blur=1.5)
    win_r1 = poly_mask([(1035, 242), (1152, 206), (1152, 488), (1035, 498)], blur=1.5)
    win_r2 = poly_mask([(1192, 184), (1280, 152), (1280, 532), (1192, 514)], blur=1.5)
    side_win_l = np.clip(win_l1 + win_l2, 0.0, 1.0)
    side_win_r = np.clip(win_r1 + win_r2, 0.0, 1.0)
    side_win = np.clip(side_win_l + side_win_r, 0.0, 1.0)
    all_win = np.clip(side_win + win_cab, 0.0, 1.0)

    yy, _ = np.mgrid[0:H, 0:W].astype(np.float32)
    ocean_band = np.clip((yy - 380.0) / 22.0, 0.0, 1.0) * np.clip((555.0 - yy) / 24.0, 0.0, 1.0)
    sky_band = np.clip((390.0 - yy) / 22.0, 0.0, 1.0) * np.clip((yy - 165.0) / 18.0, 0.0, 1.0)
    ocean_mask = all_win * ocean_band
    side_ocean = side_win * ocean_band
    side_sky = side_win * sky_band

    floor_beam = poly_mask([(380, 500), (700, 485), (690, 799), (290, 799)], blur=22.0)

    straps = [
        (232, 92, 184, 0.0), (300, 130, 212, 0.5), (348, 155, 230, 1.1),
        (396, 180, 250, 1.7), (428, 204, 268, 2.3), (456, 222, 282, 2.9),
        (1054, 100, 194, 0.4), (988, 148, 224, 1.2),
    ]
    strap_masks = []
    for cx, yt, yb, ph in straps:
        m = poly_mask([(cx - 22, yt), (cx + 22, yt), (cx + 22, yb), (cx - 22, yb)], blur=2.5)
        strap_masks.append((m * np.clip((yy - yt) / max(1.0, yb - yt), 0.0, 1.0), ph))

    hand_pin = ellipse_mask((905, 196, 980, 272), blur=18.0)
    body_w = np.clip(1.0 - hand_pin, 0.0, 1.0)
    head_w = ellipse_mask((698, 126, 902, 336), blur=16.0) * body_w
    ear_l = ellipse_mask((714, 132, 770, 192), blur=6.0) * body_w
    ear_r = ellipse_mask((830, 132, 892, 194), blur=6.0) * body_w
    ahoge = ellipse_mask((788, 114, 848, 168), blur=6.0) * body_w
    hair_r = poly_mask([(822, 248), (1048, 260), (1048, 608), (850, 622), (816, 470)], blur=16.0) * body_w
    tie_w = poly_mask([(662, 385), (722, 385), (720, 505), (656, 505)], blur=10.0) * body_w
    skirt_w = poly_mask([(610, 588), (890, 588), (890, 799), (605, 799)], blur=16.0) * body_w

    rng = np.random.default_rng(6060)
    side_glints = []
    for _ in range(74):
        side = int(rng.choice([0, 1]))
        gy = float(rng.uniform(392, 518))
        side_glints.append((side, gy, float(rng.uniform(16, 40)), float(rng.uniform(0, 1)), int(rng.choice([4, 5]))))
    cab_glints = [(float(rng.uniform(594, 700)), float(rng.uniform(395, 438)), float(rng.uniform(8, 22)), float(rng.uniform(0, 2 * math.pi))) for _ in range(20)]
    clouds = [(int(rng.choice([0, 1])), float(rng.uniform(210, 355)), float(rng.uniform(34, 74)), float(rng.uniform(8, 16)), float(rng.uniform(0, 1))) for _ in range(10)]
    motes = [(float(rng.uniform(120, 1180)), float(rng.uniform(180, 700)), float(rng.uniform(1.4, 3.2)), float(rng.uniform(0, 2 * math.pi)), float(rng.uniform(18, 40))) for _ in range(32)]

    return {
        "clean": fg_base,
        "bg_clean": bg_clean,
        "fg_alpha": fg_alpha,
        "rig": build_char_rig("06", fg_base) if build_rig else None,
        "side_win_l": side_win_l,
        "side_win_r": side_win_r,
        "side_win": side_win,
        "side_ocean": side_ocean,
        "side_sky": side_sky,
        "ocean_mask": ocean_mask,
        "floor_beam": floor_beam,
        "strap_masks": strap_masks,
        "body_w": body_w,
        "head_w": head_w,
        "ear_l": ear_l,
        "ear_r": ear_r,
        "ahoge": ahoge,
        "hair_r": hair_r,
        "tie_w": tie_w,
        "skirt_w": skirt_w,
        "side_glints": side_glints,
        "cab_glints": cab_glints,
        "clouds": clouds,
        "motes": motes,
    }


def render_train_frame(st: dict, xx: np.ndarray, yy: np.ndarray, phase: float) -> np.ndarray:
    t = phase * STORY_SEC
    ang = 2.0 * math.pi * phase

    # 1. Background: 8 swinging leather straps + shimmering sunset ocean waves
    bg_dx = np.zeros((H, W), dtype=np.float32)
    for m_w, ph in st["strap_masks"]:
        bg_dx += m_w * (math.sin(ang * 2.0 + ph) * 14.0 + math.sin(ang + ph * 0.5) * 4.0)
    # Subtle continuous wave shimmer texture scrolling inside side windows
    bg_dx += st["side_ocean"] * (np.sin(ang * 6.0 + (yy - 390.0) / 11.0) * 6.5)
    bg_buf = apply_warp(st["bg_clean"], xx, yy, bg_dx, np.zeros((H, W), dtype=np.float32))

    # Passing coastal sunset light / utility-pole shadow bands (3 exact seamless cycles per 10s loop)
    cycle_u = (phase * 3.0) % 1.0
    pole_wave = 0.5 + 0.5 * np.sin(ang * 3.0 - (yy - 360.0) / 140.0 - (xx - 640.0) / 380.0)
    pole_band = pole_wave ** 2.0
    sun_p = 0.5 + 0.5 * math.sin(ang)
    add_radial_glow(bg_buf, xx, yy, 646, 376, 200, 110, (255, 168, 120), 0.055 + 0.055 * sun_p)
    add_radial_glow(bg_buf, xx, yy, 1140, 380, 210, 160, (255, 190, 125), 0.05 + 0.06 * (0.5 + 0.5 * math.cos(ang)))
    beam_boost = st["floor_beam"] * (5.0 + 24.0 * pole_band)
    bg_buf[..., 0] += beam_boost * 1.10
    bg_buf[..., 1] += beam_boost * 0.72
    bg_buf[..., 2] += beam_boost * 0.40

    # Drifting warm sunset cloud wisps outside side windows (1 seamless wrap per 10s)
    c_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(c_ov)
    for side, cy, rx, ry, off in st["clouds"]:
        u = (phase + off) % 1.0
        fade = smoothstep(u / 0.16) * (1.0 - smoothstep((u - 0.84) / 0.16))
        cx = (290.0 - u * 340.0) if side == 0 else (1010.0 + u * 320.0)
        cd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(255, 194, 152, int(72 * fade)))
    c_arr = np.array(c_ov.filter(ImageFilter.GaussianBlur(radius=6.0)), dtype=np.float32)
    ca = (c_arr[..., 3:4] / 255.0) * st["side_sky"][..., None]
    bg_buf = bg_buf * (1.0 - ca) + c_arr[..., :3] * ca

    # Passing coastal utility poles & dark catenary wires streaking across side windows (every 3.33s)
    p_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(p_ov)
    if cycle_u < 0.20:
        pu = cycle_u / 0.20
        px_r = 1020.0 + pu * 290.0
        px_l = 290.0 - pu * 310.0
        pw = int(12 + 12 * pu)
        pa_i = int(175 * math.sin(pu * math.pi) ** 0.4)
        pd.rectangle([px_r - pw // 2, 140, px_r + pw // 2, 550], fill=(38, 22, 34, pa_i))
        pd.rectangle([px_r - 28, 238, px_r + 28, 248], fill=(38, 22, 34, pa_i))
        pd.rectangle([px_l - pw // 2, 150, px_l + pw // 2, 560], fill=(38, 22, 34, pa_i))
        pd.rectangle([px_l - 28, 248, px_l + 28, 258], fill=(38, 22, 34, pa_i))
    p_arr = np.array(p_ov.filter(ImageFilter.GaussianBlur(radius=2.0)), dtype=np.float32)
    pm = (p_arr[..., 3:4] / 255.0) * st["side_win"][..., None]
    bg_buf = bg_buf * (1.0 - pm) + p_arr[..., :3] * pm

    # Dense rushing ocean glints
    g_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g_ov)
    for side, gy, glen, off, cyc in st["side_glints"]:
        u = (phase * cyc + off) % 1.0
        fade = smoothstep(u / 0.14) * (1.0 - smoothstep((u - 0.84) / 0.16))
        gx = (278.0 - u * 305.0) if side == 0 else (1028.0 + u * 280.0)
        gd.line([(gx - glen * 0.5, gy), (gx + glen * 0.5, gy)], fill=(255, 236, 196, int(205 * fade)), width=2)
    for gx, gy, glen, gph in st["cab_glints"]:
        pulse = 0.5 + 0.5 * math.sin(ang * 2.0 + gph)
        if pulse > 0.22:
            gd.line([(gx - glen * 0.5, gy), (gx + glen * 0.5, gy)], fill=(255, 232, 182, int(158 * (pulse - 0.22) / 0.78)), width=2)
    g_arr = np.array(g_ov, dtype=np.float32)
    ga = (g_arr[..., 3:4] / 255.0) * st["ocean_mask"][..., None]
    bg_buf = bg_buf * (1.0 - ga) + g_arr[..., :3] * ga

    # 2. Foreground Gemini-Chan: full-body railcar pendulum + Act II breeze lean + Act III 2Hz groove!
    fg_rgb = composite_char(st["clean"], st["rig"], t) if st["rig"] is not None else st["clean"]
    breeze_env = window_env(t, 1.5, 5.2, 0.75, 0.75)
    music_env = window_env(t, 5.4, 9.3, 0.65, 0.65)

    # Double track-joint ka-chunk vertical bounce every 5.0s
    jt = (t % 5.0)
    ka_chunk = (math.exp(-((jt - 0.4) / 0.08) ** 2) * 3.8 + math.exp(-((jt - 0.62) / 0.08) ** 2) * 2.6)

    pend_deg = math.sin(ang * 2.0) * 3.0 + math.sin(ang) * 1.1 + 2.8 * breeze_env
    dx, dy = rot_disp(xx, yy, 942.0, 232.0, pend_deg, st["body_w"])
    dy += st["body_w"] * (math.sin(ang * 4.0) * 2.4 + ka_chunk)

    head_deg = math.sin(ang * 2.0 + 0.4) * 4.2 - 3.6 * breeze_env + math.sin(ang * 4.0) * 4.8 * music_env
    hdx, hdy = rot_disp(xx, yy, 796.0, 330.0, head_deg, st["head_w"])
    dx += hdx
    dy += hdy + st["head_w"] * (abs(math.sin(ang * 4.0)) * 5.2 * music_env)

    eb = (0.5 + 0.5 * math.sin(ang * 4.0 - 0.4)) * 4.5 * (0.6 + 1.0 * music_env)
    dy += st["ear_l"] * (-eb) + st["ear_r"] * (-eb * 1.15)
    dx += st["ahoge"] * (math.sin(ang * 2.0 + 0.6) * 11.5)

    # Strong billowing coastal breeze on hair, sailor tie, and pleated skirt
    gust = 1.0 + 0.65 * breeze_env
    hw = np.clip((yy - 250.0) / 250.0, 0.0, 1.0)
    dx += st["hair_r"] * hw * gust * (np.sin(ang * 2.0 + (yy - 265.0) / 88.0) * 19.5 + np.sin(ang * 3.0) * 6.5)
    dy += st["hair_r"] * hw * gust * (np.cos(ang * 2.0 + (xx - 835.0) / 110.0) * 5.0)
    dx += st["tie_w"] * gust * (np.sin(ang * 3.0 + (yy - 385.0) / 60.0) * 10.5)
    sw = np.clip((yy - 590.0) / 145.0, 0.0, 1.0)
    dx += st["skirt_w"] * sw * gust * (np.sin(ang * 2.0 + (yy - 605.0) / 72.0) * 16.5)

    # Subtle golden sunset shadow/light sweep across Gemini-Chan synced with passing poles
    pole_dip = 1.0 - 0.55 * (1.0 - math.sin((cycle_u / 0.20) * math.pi)) if cycle_u < 0.20 else 0.0
    fg_tint = (pole_band[..., None] * np.array([15.0, 9.2, 3.0], dtype=np.float32)) - pole_dip * np.array([14.0, 12.0, 8.0], dtype=np.float32)
    buf = warp_and_composite(bg_buf, fg_rgb, st["fg_alpha"], xx, yy, dx, dy, fg_color_tint=fg_tint)

    m_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(m_ov)
    for mx, my, mr, mph, amp in st["motes"]:
        px = mx + math.sin(ang + mph) * amp
        py = my + math.cos(ang + mph * 0.7) * amp * 0.45
        ma = int(128 * (0.3 + 0.7 * (0.5 + 0.5 * math.sin(2.0 * ang + mph))))
        col = (255, 224, 165) if mph < 3.14 else (255, 178, 198)
        md.ellipse([px - mr, py - mr, px + mr, py + mr], fill=(*col, ma))
    m_arr = np.array(m_ov, dtype=np.float32)
    ma_f = m_arr[..., 3:4] / 255.0
    buf = buf * (1.0 - ma_f) + m_arr[..., :3] * ma_f

    return np.clip(buf, 0, 255).astype(np.uint8)


# =============================================================================
# Scene 07: Marumado Sakura Study — Independent Scissoring Legs & Catching Arm!
# =============================================================================
def inpaint_sakura_wall(bg_clean: np.ndarray, base_rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    out = bg_clean.copy()

    # 1. Razor-sharp cream wall + tatami floor trim below windowsill (y=648..799)
    y_wall, y_end = 648, H
    x0, x1 = 492, 765
    left_ref = base_rgb[y_wall:y_end, 448:488].mean(axis=1, keepdims=True)
    right_ref = base_rgb[y_wall:y_end, 845:905].mean(axis=1, keepdims=True)
    u = np.linspace(0.0, 1.0, x1 - x0, dtype=np.float32)[None, :, None]
    wall = ndimage.gaussian_filter(left_ref * (1.0 - u) + right_ref * u, sigma=(1.2, 1.0, 0.0))
    vx = np.ones((1, x1 - x0, 1), dtype=np.float32)
    vx[0, :10, 0] = np.linspace(0.0, 1.0, 10, dtype=np.float32)
    vx[0, -14:, 0] = np.linspace(1.0, 0.0, 14, dtype=np.float32)
    out[y_wall:y_end, x0:x1] = out[y_wall:y_end, x0:x1] * (1.0 - vx) + wall * vx

    # 2. Horizontal wooden windowsill lip (y=602..648, x=560..760 behind knees)
    ys0, ys1 = 602, 649
    xs0, xs1 = 560, 760
    sill_left = base_rgb[ys0:ys1, 450:500].mean(axis=1, keepdims=True)
    sill_right = base_rgb[ys0:ys1, 972:998].mean(axis=1, keepdims=True)
    us = np.linspace(0.0, 1.0, xs1 - xs0, dtype=np.float32)[None, :, None]
    sill = ndimage.gaussian_filter(sill_left * (1.0 - us) + sill_right * us, sigma=(0.8, 1.0, 0.0))
    m_sill = (alpha[ys0:ys1, xs0:xs1] > 0.05).astype(np.float32)
    m_sill = cv2.GaussianBlur(cv2.dilate(m_sill, np.ones((9, 9), np.uint8)), (0, 0), 2.5)[..., None]
    out[ys0:ys1, xs0:xs1] = out[ys0:ys1, xs0:xs1] * (1.0 - m_sill) + sill * m_sill

    # 3. Clean pale spring sky & sakura wash behind lifted right arm (x=590..750, y=355..510) and head/hair
    m_up = np.zeros((H, W), dtype=np.float32)
    m_up[195:555, 595:920] = (alpha[195:555, 595:920] > 0.05).astype(np.float32)
    m_up = cv2.GaussianBlur(cv2.dilate(m_up, np.ones((11, 11), np.uint8)), (0, 0), 4.0)[..., None]
    sky_prof = ndimage.gaussian_filter(base_rgb[:, 570:606].mean(axis=1, keepdims=True), sigma=(14.0, 1.0, 0.0))
    sky_col = np.broadcast_to(sky_prof, (H, W, 3))
    out = out * (1.0 - m_up * 0.88) + sky_col * (m_up * 0.88)
    return out


def build_sakura_state(base: np.ndarray, build_rig: bool = True) -> dict:
    char_poly = [[
        (792, 224), (796, 198), (822, 196), (814, 228), (848, 214), (860, 248),
        (884, 246), (908, 268), (898, 298), (886, 314), (918, 360), (944, 412),
        (984, 488), (976, 524), (948, 526), (944, 578), (968, 608), (966, 622),
        (912, 626), (874, 616), (862, 588), (848, 636), (820, 646), (766, 636),
        (728, 634), (696, 704), (658, 766), (644, 799), (582, 799), (602, 742),
        (618, 690), (576, 756), (552, 799), (508, 799), (546, 725), (588, 648),
        (614, 594), (646, 560), (682, 540), (702, 515), (674, 495), (650, 468),
        (634, 416), (608, 386), (618, 372), (648, 366), (684, 386), (710, 384),
        (730, 355), (744, 290), (754, 226), (780, 238),
    ]]
    force_fg = [
        [(762, 236), (856, 236), (882, 410), (846, 608), (748, 580), (736, 390)],
        [(618, 604), (658, 604), (636, 675), (566, 799), (518, 799), (586, 675)],
        [(664, 604), (698, 604), (682, 680), (634, 799), (584, 799), (630, 690)],
        [(794, 198), (820, 198), (812, 230), (796, 230)],
        [(626, 376), (670, 376), (670, 408), (626, 408)],
    ]
    force_bg = [
        [(605, 315), (685, 315), (685, 360), (605, 360)],
        [(430, 648), (545, 648), (506, 799), (430, 799)],
        [(712, 668), (860, 668), (860, 799), (656, 799)],
        [(626, 718), (634, 718), (598, 766), (592, 766)],
        [(870, 305), (960, 305), (960, 360), (890, 360)],
        [(876, 190), (960, 190), (960, 248), (876, 248)],
    ]
    fg_alpha, bg_clean, fg_base = extract_fg_bg(
        base, char_poly, force_fg_polys=force_fg, force_bg_polys=force_bg,
        erode_px=4, dilate_px=6, inpaint_dilate_px=5,
        inpaint_extra_fn=inpaint_sakura_wall, soften_interior_sigma=1.5,
    )

    # Extract 3 independent rigid child limb sprites verified from grid_07_legs.png!
    leg_l_poly = [(618, 598), (662, 600), (648, 650), (618, 704), (596, 756), (592, 799), (506, 799), (550, 744), (572, 696), (598, 646)]
    leg_r_poly = [(662, 598), (704, 600), (696, 652), (674, 702), (650, 754), (648, 799), (576, 799), (604, 748), (626, 698), (646, 648)]
    arm_r_poly = [(602, 360), (678, 364), (762, 410), (758, 502), (668, 492), (626, 428), (600, 396)]

    leg_l_rgb, leg_l_a = extract_sublayer_rgba(fg_base, fg_alpha, leg_l_poly, feather=2.0)
    leg_r_rgb, leg_r_a = extract_sublayer_rgba(fg_base, fg_alpha, leg_r_poly, feather=2.0)
    arm_r_rgb, arm_r_a = extract_sublayer_rgba(fg_base, fg_alpha, arm_r_poly, feather=7.5)

    # Subtract swinging legs strictly below knee y=624 & outer arm so knee/sill seam stays sealed!
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    limbs_cut = np.clip(
        poly_mask([(490, 624), (748, 624), (720, 799), (490, 799)], blur=3.0)
        + poly_mask([(598, 358), (726, 378), (722, 496), (598, 496)], blur=5.0),
        0.0, 1.0,
    )
    body_alpha = np.clip(fg_alpha * (1.0 - limbs_cut), 0.0, 1.0)
    wall_shadow_mask = poly_mask([(440, 648), (850, 648), (850, 774), (440, 774)], blur=2.0)

    cx, cy, r_inner = 640.0, 357.0, 300.0
    circle = np.clip((r_inner - np.hypot(xx - cx, yy - cy)) / 4.0, 0.0, 1.0)
    lattice_excl = np.clip((xx - 416.0) / 8.0, 0.0, 1.0) * np.clip((866.0 - xx) / 8.0, 0.0, 1.0)
    sill_excl = np.clip((602.0 - yy) / 4.0, 0.0, 1.0)
    bg_sakura = circle * lattice_excl * sill_excl

    upper_w = np.clip((596.0 - yy) / 42.0, 0.0, 1.0)
    torso_w = poly_mask([(665, 588), (722, 200), (928, 200), (975, 588)], blur=18.0) * upper_w
    head_w = ellipse_mask((735, 210, 888, 358), blur=14.0)
    ear_l = ellipse_mask((744, 214, 788, 266), blur=6.0)
    ear_r = ellipse_mask((820, 212, 868, 264), blur=6.0)
    ahoge = ellipse_mask((782, 190, 830, 238), blur=6.0)
    hair_r = poly_mask([(856, 290), (994, 315), (998, 545), (882, 545)], blur=15.0) * upper_w

    rng = np.random.default_rng(7070)
    palette = [(252, 186, 205), (248, 162, 188), (255, 208, 222), (244, 148, 178)]
    petals_bg = [(float(rng.uniform(430, 860)), float(rng.uniform(35, 320)), float(rng.uniform(0, 1)), float(rng.uniform(5.2, 9.8)), float(rng.uniform(0, 2 * math.pi)), int(rng.choice([1, 2])), palette[i % 4]) for i in range(26)]
    petals_fg = [(float(rng.uniform(320, 980)), float(rng.uniform(10, 420)), float(rng.uniform(0, 1)), float(rng.uniform(7.2, 13.0)), float(rng.uniform(0, 2 * math.pi)), int(rng.choice([1, 2])), palette[(i + 1) % 4]) for i in range(22)]
    motes = [(float(rng.uniform(390, 910)), float(rng.uniform(120, 560)), float(rng.uniform(1.4, 3.0)), float(rng.uniform(0, 2 * math.pi)), float(rng.uniform(16, 32))) for _ in range(20)]

    proj = (xx - 520.0) * 0.72 + (yy - 160.0) * 0.69
    perp = -(xx - 520.0) * 0.69 + (yy - 160.0) * 0.72
    ray1 = np.exp(-((perp + 45.0) / 85.0) ** 2) * np.clip((proj + 60.0) / 140.0, 0.0, 1.0) * np.clip((720.0 - proj) / 260.0, 0.0, 1.0)
    ray2 = np.exp(-((perp - 140.0) / 70.0) ** 2) * np.clip((proj - 20.0) / 160.0, 0.0, 1.0) * np.clip((680.0 - proj) / 240.0, 0.0, 1.0)

    return {
        "clean": fg_base,
        "bg_clean": bg_clean,
        "fg_alpha": fg_alpha,
        "body_alpha": body_alpha,
        "leg_l": (leg_l_rgb, leg_l_a),
        "leg_r": (leg_r_rgb, leg_r_a),
        "arm_r": (arm_r_rgb, arm_r_a),
        "wall_shadow_mask": wall_shadow_mask,
        "rig": build_char_rig("07", fg_base) if build_rig else None,
        "bg_sakura": bg_sakura,
        "torso_w": torso_w,
        "head_w": head_w,
        "ear_l": ear_l,
        "ear_r": ear_r,
        "ahoge": ahoge,
        "hair_r": hair_r,
        "petals_bg": petals_bg,
        "petals_fg": petals_fg,
        "motes": motes,
        "sunbeams": np.clip(ray1 + 0.75 * ray2, 0.0, 1.0),
    }


def render_sakura_frame(st: dict, xx: np.ndarray, yy: np.ndarray, phase: float) -> np.ndarray:
    t = phase * STORY_SEC
    ang = 2.0 * math.pi * phase
    catch_env = window_env(t, 1.5, 5.25, 0.75, 0.75)
    gust_env = window_env(t, 3.85, 5.35, 0.40, 0.55)
    spring_env = window_env(t, 5.4, 9.2, 0.7, 0.7)

    # 1. Swaying outdoor sakura branches (extra spring gust in Act II Stage C!)
    b_amp = 10.5 + 8.5 * gust_env
    bg_dx = st["bg_sakura"] * (np.sin(ang + yy / 125.0) * b_amp + np.sin(2.0 * ang + xx / 170.0) * 3.5)
    bg_dy = st["bg_sakura"] * (np.cos(ang + xx / 150.0) * 4.2)
    bg_buf = apply_warp(st["bg_clean"], xx, yy, bg_dx, bg_dy)

    bg_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bg_ov)
    for x0, y0, off, sz, a0, cyc, col in st["petals_bg"]:
        u = (phase * cyc + off) % 1.0
        px = x0 - u * 225.0 + math.sin(u * 2.0 * math.pi + a0) * 26.0
        py = y0 + u * 405.0
        fade = smoothstep(u / 0.14) * (1.0 - smoothstep((u - 0.80) / 0.20))
        draw_sakura_petal(bd, px, py, sz, a0 + u * 3.0 * math.pi, 0.45 + 0.55 * abs(math.cos(u * 4.0 * math.pi + a0)), col, int(230 * fade))
    bg_arr = np.array(bg_ov, dtype=np.float32)
    ba = (bg_arr[..., 3:4] / 255.0) * st["bg_sakura"][..., None]
    bg_buf = bg_buf * (1.0 - ba) + bg_arr[..., :3] * ba

    # 2. Main character torso/head/hair (soft seated breath + head tracking petal + ^_^ smile)
    fg_rgb = composite_char(st["clean"], st["rig"], t) if st["rig"] is not None else st["clean"]
    torso_deg = math.sin(ang) * 2.2 - 2.6 * catch_env + math.sin(ang * 2.0) * 1.4 * spring_env
    dx, dy = rot_disp(xx, yy, 825.0, 595.0, torso_deg, st["torso_w"])
    dy += st["torso_w"] * (math.sin(ang * 2.0) * 3.2)

    head_deg = math.sin(ang + 0.4) * 3.6 - 5.6 * catch_env + math.sin(ang * 2.0) * 5.0 * spring_env
    hdx, hdy = rot_disp(xx, yy, 810.0, 345.0, head_deg, st["head_w"])
    dx += hdx
    dy += hdy

    eb = (0.5 + 0.5 * math.sin(ang * 2.0 - 0.3)) * 5.5
    dy += st["ear_l"] * (-eb) + st["ear_r"] * (-eb * 1.1)
    dx += st["ahoge"] * (math.sin(ang * 2.0 + 0.4) * 10.5)
    hw = np.clip((yy - 285.0) / 225.0, 0.0, 1.0)
    dx += st["hair_r"] * hw * (np.sin(ang * 2.0 + (yy - 295.0) / 96.0) * (18.5 + 7.5 * gust_env))

    buf = warp_and_composite(bg_buf, fg_rgb, st["body_alpha"], xx, yy, dx, dy)

    # 3. Independent RIGID child limbs! Back leg (right) -> front leg (left) + moving wall shadows!
    leg_amp = 8.5 + 2.0 * spring_env
    leg_phase = 2.0 * ang if spring_env < 0.1 else (2.0 * ang + math.sin(4.0 * ang) * 0.25)
    leg_r_deg = math.sin(leg_phase + math.pi) * leg_amp
    leg_l_deg = math.sin(leg_phase) * leg_amp

    lr_rgb, lr_a = st["leg_r"]
    ll_rgb, ll_a = st["leg_l"]
    buf = render_rigid_sublayer(
        buf, lr_rgb, lr_a, 682.0, 602.0, leg_r_deg,
        shadow_offset=(18.0, 8.0), shadow_mask=st["wall_shadow_mask"],
        shadow_color=(118.0, 96.0, 74.0), shadow_strength=0.17,
    )
    buf = render_rigid_sublayer(
        buf, ll_rgb, ll_a, 640.0, 602.0, leg_l_deg,
        shadow_offset=(16.0, 7.0), shadow_mask=st["wall_shadow_mask"],
        shadow_color=(118.0, 96.0, 74.0), shadow_strength=0.19,
    )

    # Independent RIGID catching right arm (pivot shoulder 748, 442)!
    arm_deg = 10.5 * catch_env + math.sin(ang * 2.0) * 3.8 + 2.2 * window_env(t, 2.85, 3.95, 0.3, 0.3)
    ar_rgb, ar_a = st["arm_r"]
    buf = render_rigid_sublayer(buf, ar_rgb, ar_a, 748.0, 442.0, arm_deg)

    # 4. Sunbeams + foreground petals + hero petal catch & swirling 6-petal breeze release!
    beam_str = 6.0 + 9.5 * (0.5 + 0.5 * math.sin(ang)) + 4.5 * spring_env
    buf[..., 0] += st["sunbeams"] * beam_str * 1.0
    buf[..., 1] += st["sunbeams"] * beam_str * 0.94
    buf[..., 2] += st["sunbeams"] * beam_str * 0.78

    fg_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg_ov)
    for x0, y0, off, sz, a0, cyc, col in st["petals_fg"]:
        u = (phase * cyc + off) % 1.0
        px = x0 - u * 285.0 + math.sin(u * 3.0 * math.pi + a0) * 32.0
        py = y0 + u * 500.0
        fade = smoothstep(u / 0.12) * (1.0 - smoothstep((u - 0.78) / 0.22))
        draw_sakura_petal(fd, px, py, sz, a0 - u * 4.0 * math.pi, 0.42 + 0.58 * abs(math.cos(u * 4.0 * math.pi + a0 * 0.7)), col, int(234 * fade))

    palm_x, palm_y = rot_point(642.0, 386.0, 748.0, 442.0, arm_deg)
    if 1.55 <= t <= 5.25:
        if t < 2.85:
            u = smoothstep((t - 1.55) / 1.30)
            hx = 545.0 + (palm_x - 545.0) * u + math.sin(u * math.pi * 2.0) * 20.0
            hy = 185.0 + (palm_y - 185.0) * u
            ha = smoothstep((t - 1.55) / 0.30)
            hang = -0.6 + u * 1.0
        elif t < 3.95:
            u = (t - 2.85) / 1.10
            hx = palm_x + math.sin(u * math.pi * 2.0) * 3.5
            hy = palm_y - math.sin(u * math.pi) * 5.0
            ha = 1.0
            hang = 0.4 + math.sin(u * math.pi * 2.0) * 0.16
        else:
            u = smoothstep((t - 3.95) / 1.30)
            hx = palm_x - u * 140.0
            hy = palm_y - u * 42.0 + math.sin(u * math.pi * 2.0) * 18.0
            ha = 1.0 - smoothstep((t - 4.65) / 0.60)
            hang = 0.4 - u * 2.2
            # Swirling burst of 6 delicate pink petals carried up into the spring sunbeams!
            for bi in range(6):
                ba_ang = bi * (math.pi / 3.0) + u * 2.6
                dist = 10.0 + u * (58.0 + (bi % 2) * 28.0)
                bx = palm_x - u * 85.0 + math.cos(ba_ang) * dist
                by = palm_y - u * 48.0 + math.sin(ba_ang) * dist * 0.65
                draw_sakura_petal(fd, bx, by, 7.2, ba_ang, 0.72, (255, 198, 218), int(218 * ha))
        draw_sakura_petal(fd, hx, hy, 11.8, hang, 0.72, (255, 186, 208), int(244 * ha))
        if ha > 0.25:
            add_radial_glow(buf, xx, yy, hx, hy, 28, 28, (255, 220, 234), 0.10 * ha)

    for mx, my, mr, mph, amp in st["motes"]:
        px = mx + math.sin(ang + mph) * amp
        py = my - math.cos(ang + mph * 0.8) * amp * 0.4
        fd.ellipse([px - mr, py - mr, px + mr, py + mr], fill=(255, 248, 224, int(124 * (0.3 + 0.7 * (0.5 + 0.5 * math.sin(2.0 * ang + mph))))))
    fg_arr = np.array(fg_ov, dtype=np.float32)
    fa = fg_arr[..., 3:4] / 255.0
    buf = buf * (1.0 - fa) + fg_arr[..., :3] * fa

    return np.clip(buf, 0, 255).astype(np.uint8)


# =============================================================================
# Scene 08: Cyberpunk Neon Rain Rooftop — Sweeping Arm Draws Constellation!
# =============================================================================
def build_cyber_state(base: np.ndarray, build_rig: bool = True) -> dict:
    char_poly = [[
        (456, 136), (484, 166), (512, 168), (522, 134), (534, 148), (534, 174),
        (562, 164), (588, 160), (586, 200), (590, 228), (582, 270), (586, 332),
        (600, 355), (618, 368), (642, 344), (664, 304), (696, 298), (702, 348),
        (686, 378), (674, 428), (656, 468), (696, 515), (718, 560), (748, 635),
        (766, 718), (736, 799), (185, 799), (142, 745), (176, 668), (222, 588),
        (274, 520), (242, 488), (200, 442), (206, 385), (275, 340), (350, 286),
        (382, 232), (394, 180), (438, 178),
    ]]
    force_fg = [
        [(432, 185), (568, 185), (580, 415), (665, 799), (332, 799), (378, 380)],
        [(648, 302), (700, 302), (688, 382), (628, 455), (614, 405)],
        [(512, 132), (538, 132), (534, 172), (512, 172)],
    ]
    force_bg = [
        [(10, 10), (240, 10), (240, 320), (10, 320)],
        [(720, 10), (1270, 10), (1270, 480), (720, 480)],
        [(260, 80), (446, 80), (446, 174), (260, 174)],
        [(480, 60), (568, 60), (568, 146), (480, 146)],
        [(596, 150), (678, 150), (678, 290), (596, 290)],
    ]
    fg_alpha, bg_clean, fg_base = extract_fg_bg(
        base, char_poly, force_fg_polys=force_fg, force_bg_polys=force_bg,
        erode_px=5, dilate_px=7, inpaint_dilate_px=5, soften_interior_sigma=3.0,
    )

    # Extract independent RIGID pointing right forearm + hand sprite (pivot elbow 626, 448)!
    arm_r_poly = [(608, 425), (642, 336), (664, 296), (704, 294), (706, 356), (684, 394), (664, 464), (612, 474)]
    arm_r_rgb, arm_r_a = extract_sublayer_rgba(fg_base, fg_alpha, arm_r_poly, feather=3.0)
    arm_cut = poly_mask([(638, 294), (710, 294), (710, 405), (648, 412)], blur=4.0)
    body_alpha = np.clip(fg_alpha * (1.0 - arm_cut), 0.0, 1.0)

    char_head = poly_mask([(436, 138), (576, 146), (592, 232), (582, 345), (434, 345), (392, 212)], blur=6.0)
    canopy_raw = poly_mask([
        (102, 228), (218, 132), (370, 50), (528, 58), (632, 150),
        (666, 212), (620, 300), (578, 300), (566, 200), (492, 178),
        (420, 210), (376, 326), (264, 378), (170, 412), (144, 362), (118, 280),
    ], blur=3.0)
    canopy_mask = np.clip(canopy_raw * (1.0 - char_head), 0.0, 1.0)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    hero_corridor = np.clip((xx - 88.0) / 18.0, 0.0, 1.0) * np.clip((868.0 - xx) / 18.0, 0.0, 1.0)
    rain_bg = np.clip((1.0 - fg_alpha) * (1.0 - canopy_raw * 0.85), 0.0, 1.0) * hero_corridor

    thigh_anchor = np.clip((792.0 - yy) / 92.0, 0.25, 1.0)
    body_w = poly_mask([(310, 140), (635, 140), (650, 795), (295, 795)], blur=18.0) * thigh_anchor
    head_w = ellipse_mask((416, 132, 594, 336), blur=15.0)
    ear_l = ellipse_mask((442, 132, 488, 188), blur=5.0)
    ear_r = ellipse_mask((542, 150, 592, 205), blur=5.0)
    ahoge = ellipse_mask((502, 122, 550, 174), blur=6.0)

    hair_l = poly_mask([(178, 295), (376, 255), (368, 560), (176, 565)], blur=16.0)
    hair_r = poly_mask([(650, 445), (735, 445), (742, 575), (648, 575)], blur=12.0)
    coat_l = poly_mask([(122, 530), (362, 515), (345, 799), (120, 799)], blur=16.0) * thigh_anchor
    coat_r = poly_mask([(662, 535), (788, 535), (788, 799), (662, 799)], blur=14.0) * thigh_anchor

    ripples = [
        (190, 272, 38, 21, 0.00, 2), (264, 152, 42, 23, 0.14, 2),
        (345, 118, 40, 20, 0.28, 2), (472, 112, 38, 19, 0.42, 2),
        (572, 176, 34, 18, 0.56, 2), (212, 328, 32, 18, 0.70, 2),
        (316, 224, 38, 20, 0.84, 2), (528, 144, 32, 17, 0.36, 3),
    ]
    drips = [(142, 412, 0.05, 3), (262, 378, 0.38, 3), (618, 302, 0.62, 3), (662, 222, 0.18, 4)]

    rng = np.random.default_rng(8080)
    rain_streaks = [(float(rng.uniform(110, 855)), float(rng.uniform(0, 1)), int(rng.choice([3, 4, 5])), float(rng.uniform(38, 82)), int(rng.uniform(68, 132))) for _ in range(38)]
    motes = [(float(rng.uniform(590, 835)), float(rng.uniform(130, 580)), float(rng.uniform(1.3, 2.9)), float(rng.uniform(0, 2 * math.pi)), float(rng.uniform(14, 28))) for _ in range(14)]

    return {
        "clean": fg_base,
        "bg_clean": bg_clean,
        "fg_alpha": fg_alpha,
        "body_alpha": body_alpha,
        "arm_r": (arm_r_rgb, arm_r_a),
        "rig": build_char_rig("08", fg_base) if build_rig else None,
        "canopy_mask": canopy_mask,
        "rain_bg": rain_bg,
        "body_w": body_w,
        "head_w": head_w,
        "ear_l": ear_l,
        "ear_r": ear_r,
        "ahoge": ahoge,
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
    t = phase * STORY_SEC
    ang = 2.0 * math.pi * phase
    tap_env = window_env(t, 1.65, 5.20, 0.55, 0.70)
    smile_env = window_env(t, 5.45, 9.20, 0.65, 0.65)

    # 1. Background skyline + umbrella canopy rain-impact rock (±3.4 deg)
    canopy_deg = math.sin(ang * 2.0) * 3.0 + math.sin(ang) * 1.1
    cdx, cdy = rot_disp(xx, yy, 505.0, 595.0, canopy_deg, st["canopy_mask"])
    bg_buf = apply_warp(st["bg_clean"], xx, yy, cdx, cdy)

    # Keep dynamic glows strictly inside the hero action corridor (x < 868) so right skyscrapers stay byte-static!
    for idx, (bx, by, col) in enumerate([
        (815, 286, (92, 228, 255)),
        (752, 535, (255, 110, 180)),
    ]):
        add_radial_glow(bg_buf, xx, yy, bx, by, 28, 32, col, 0.045 + 0.08 * (0.5 + 0.5 * math.sin(2.0 * ang + idx * 1.25)) + 0.02 * smile_env)

    rain_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rain_ov)
    for rx0, off, cyc, slen, alpha_b in st["rain_streaks"]:
        u = (phase * cyc + off) % 1.0
        y_top = -90.0 + u * (H + 170.0)
        x_top = rx0 - u * 130.0
        col = (152, 236, 255, alpha_b) if alpha_b < 96 else (222, 248, 255, alpha_b)
        rd.line([(x_top, y_top), (x_top - slen * 0.17, y_top + slen)], fill=col, width=1)
    r_arr = np.array(rain_ov, dtype=np.float32)
    ra = (r_arr[..., 3:4] / 255.0) * st["rain_bg"][..., None]
    bg_buf = bg_buf * (1.0 - ra) + r_arr[..., :3] * ra

    rip_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rpd = ImageDraw.Draw(rip_ov)
    for cx, cy, max_rx, max_ry, off, cyc in st["ripples"]:
        u = (phase * cyc + off) % 1.0
        fade = smoothstep(u / 0.15) * (1.0 - smoothstep((u - 0.55) / 0.45))
        if fade <= 0.02:
            continue
        rx = 4.0 + u * max_rx
        ry = 2.5 + u * max_ry
        a = int(205 * fade)
        rpd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=(118, 242, 255, a), width=2)
        if u > 0.22:
            rpd.ellipse([cx - rx * 0.56, cy - ry * 0.56, cx + rx * 0.56, cy + ry * 0.56], outline=(224, 252, 255, int(a * 0.7)), width=1)
    rp_arr = np.array(rip_ov, dtype=np.float32)
    rpa = (rp_arr[..., 3:4] / 255.0) * st["canopy_mask"][..., None]
    bg_buf = bg_buf * (1.0 - rpa) + rp_arr[..., :3] * rpa

    # 2. Foreground body + storm wind hair & starry techwear coat hems (22-36 px!)
    fg_rgb = composite_char(st["clean"], st["rig"], t) if st["rig"] is not None else st["clean"]

    dx, dy = rot_disp(xx, yy, 505.0, 725.0, math.sin(ang) * 1.8 + math.sin(ang * 2.0) * 1.6 * smile_env, st["body_w"])
    dy += st["body_w"] * (math.sin(ang * 2.0) * 3.4)

    head_deg = math.sin(ang + 0.3) * 3.6 - 5.4 * tap_env + math.sin(ang * 2.0) * 4.2 * smile_env
    hdx, hdy = rot_disp(xx, yy, 520.0, 345.0, head_deg, st["head_w"])
    dx += hdx
    dy += hdy

    eb = (0.5 + 0.5 * math.sin(ang * 2.0 - 0.3)) * 5.8
    dy += st["ear_l"] * (-eb) + st["ear_r"] * (-eb * 1.1)
    dx += st["ahoge"] * (math.sin(ang * 2.0 + 0.5) * 12.0)

    hl_w = np.clip((yy - 260.0) / 210.0, 0.0, 1.0)
    dx += st["hair_l"] * hl_w * (np.sin(ang * 2.0 + (yy - 275.0) / 84.0) * 23.0 + np.sin(ang * 3.0) * 6.5)
    dy += st["hair_l"] * hl_w * (np.cos(ang * 2.0 + (xx - 290.0) / 108.0) * 5.5)
    hr_w = np.clip((yy - 445.0) / 110.0, 0.0, 1.0)
    dx += st["hair_r"] * hr_w * (np.sin(ang * 2.0 + (yy - 450.0) / 70.0) * 16.5)

    cl_w = np.clip((yy - 520.0) / 195.0, 0.0, 1.0)
    dx += st["coat_l"] * cl_w * (np.sin(ang * 2.0 + (yy - 530.0) / 88.0) * 26.0 + np.sin(ang * 3.0) * 6.5)
    cr_w = np.clip((yy - 530.0) / 180.0, 0.0, 1.0)
    dx += st["coat_r"] * cr_w * (np.sin(ang * 2.0 + 0.9 + (yy - 538.0) / 86.0) * 22.0)

    buf = warp_and_composite(bg_buf, fg_rgb, st["body_alpha"], xx, yy, dx, dy)

    # 3. Independent RIGID sweeping right forearm & pointing hand!
    arm_deg = -12.2 * tap_env + math.sin(ang * 2.0) * 4.4
    ar_rgb, ar_a = st["arm_r"]
    buf = render_rigid_sublayer(buf, ar_rgb, ar_a, 626.0, 448.0, arm_deg)

    # 4. Synced fingertip star + holographic Gemini constellation ribbon + rotating astrolabe HUD!
    star_x, star_y = rot_point(696.0, 276.0, 626.0, 448.0, arm_deg)
    star_y += math.sin(ang * 2.0) * 2.8
    star_p = 0.5 + 0.5 * math.sin(2.0 * ang + 0.3)
    add_radial_glow(buf, xx, yy, star_x, star_y, 44 + 28 * tap_env, 44 + 28 * tap_env, (92, 236, 255), 0.11 + 0.13 * star_p + 0.18 * tap_env)

    fg_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg_ov)
    for dx0, dy0, off, cyc in st["drips"]:
        u = (phase * cyc + off) % 1.0
        py = dy0 + (u ** 1.35) * 195.0
        px = dx0 - u * 16.0
        da = int(185 * (1.0 - smoothstep((u - 0.65) / 0.35)))
        if da > 4:
            fd.line([(px + 1.5, py - 9.0), (px, py)], fill=(155, 240, 255, int(da * 0.72)), width=1)
            fd.ellipse([px - 1.9, py - 2.5, px + 1.9, py + 2.5], fill=(224, 252, 255, da))

    # Interactive Gemini Constellation & Rotating Astrolabe HUD drawn by her sweeping fingertip!
    if 1.75 <= t <= 5.25:
        draw_u = smoothstep((t - 1.75) / 1.85)
        hud_fade = smoothstep((t - 1.75) / 0.35) * (1.0 - smoothstep((t - 4.35) / 0.90))
        nodes = [
            (658.0, 266.0), (710.0, 206.0), (778.0, 174.0),
            (832.0, 218.0), (788.0, 278.0),
        ]
        # Glowing cyan-to-magenta ribbon tracing the constellation
        n_segs = len(nodes) - 1
        for si in range(n_segs):
            seg_u = max(0.0, min(1.0, draw_u * n_segs - si))
            if seg_u <= 0.01:
                continue
            p0, p1 = nodes[si], nodes[si + 1]
            ex = p0[0] + (p1[0] - p0[0]) * seg_u
            ey = p0[1] + (p1[1] - p0[1]) * seg_u
            c_mix = si / max(1, n_segs - 1)
            col = (int(92 + 163 * c_mix), int(236 - 120 * c_mix), int(255 - 70 * c_mix), int(210 * hud_fade))
            fd.line([p0, (ex, ey)], fill=col, width=2)
        for ni, (nx, ny) in enumerate(nodes):
            if draw_u * n_segs >= ni - 0.15:
                na = int(238 * hud_fade)
                add_radial_glow(buf, xx, yy, nx, ny, 16, 16, (118, 244, 255), 0.11 * hud_fade)
                draw_star4(fd, nx, ny, 3.6 + 1.4 * math.sin(ang * 4.0 + ni), (228, 252, 255, na))

        # Rotating holographic astrolabe HUD ring around the constellation center (748, 224)
        if t >= 2.20:
            hud_cx, hud_cy = 748.0, 224.0
            hud_r = 78.0 + 10.0 * math.sin(ang * 2.0)
            hud_a = int(175 * hud_fade * smoothstep((t - 2.20) / 0.45))
            fd.ellipse([hud_cx - hud_r, hud_cy - hud_r, hud_cx + hud_r, hud_cy + hud_r], outline=(118, 246, 255, hud_a), width=1)
            fd.ellipse([hud_cx - hud_r * 0.72, hud_cy - hud_r * 0.72, hud_cx + hud_r * 0.72, hud_cy + hud_r * 0.72], outline=(255, 118, 196, int(hud_a * 0.85)), width=1)
            # Rotating orbital tick dots
            for ti in range(6):
                ta = ti * (math.pi / 3.0) + (t - 2.20) * 1.45
                tx = hud_cx + math.cos(ta) * hud_r
                ty = hud_cy + math.sin(ta) * hud_r
                fd.ellipse([tx - 2.8, ty - 2.8, tx + 2.8, ty + 2.8], fill=(224, 252, 255, hud_a))

    draw_star4(fd, star_x, star_y, 4.8 + 2.6 * star_p + 2.4 * tap_env, (232, 252, 255, int(135 + 115 * star_p)))

    for mx, my, mr, mph, amp in st["motes"]:
        px = mx + math.sin(ang + mph) * amp
        py = my - math.cos(ang + mph * 0.7) * amp * 0.45
        ma = int(112 * (0.3 + 0.7 * (0.5 + 0.5 * math.sin(2.0 * ang + mph))))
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


def save_seg_audit(scenes: list[str], audit_dir: Path) -> None:
    audit_dir.mkdir(parents=True, exist_ok=True)
    tw, th = 420, 262
    sheet = Image.new("RGB", (tw * 4, th * len(scenes)), (12, 14, 22))
    d = ImageDraw.Draw(sheet)

    yy, xx = np.mgrid[0:H, 0:W]
    chk = (((xx // 16) + (yy // 16)) % 2).astype(np.float32)[..., None]
    chk_bg = chk * np.array([34, 40, 56], dtype=np.float32) + (1.0 - chk) * np.array([18, 22, 32], dtype=np.float32)

    for ri, key in enumerate(scenes):
        stem, build_fn, _ = SCENE_SPECS[key]
        base = np.array(Image.open(ASSETS_DIR / f"{stem}-base.jpg").convert("RGB").resize((W, H), Image.Resampling.LANCZOS), dtype=np.float32)
        st = build_fn(base, build_rig=False)
        a = st["fg_alpha"]
        a_rgb = np.repeat((np.clip(a, 0, 1) * 255).astype(np.uint8)[..., None], 3, axis=2)
        fg_chk = np.clip(chk_bg * (1.0 - a[..., None]) + base * a[..., None], 0, 255).astype(np.uint8)
        cols = [
            (base.astype(np.uint8), f"{key} base"),
            (a_rgb, f"{key} fg_alpha"),
            (st["bg_clean"].astype(np.uint8), f"{key} bg_clean"),
            (fg_chk, f"{key} fg_on_checker"),
        ]
        for ci, (arr, lbl) in enumerate(cols):
            im = Image.fromarray(arr).resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(im, (ci * tw, ri * th))
            d.rectangle([ci * tw, ri * th, ci * tw + 165, ri * th + 20], fill=(0, 0, 0))
            d.text((ci * tw + 6, ri * th + 4), lbl, fill=(255, 240, 140))

    out = audit_dir / "seg_audit.png"
    sheet.save(out)
    print(f"Saved segmentation audit: {out}")


def save_pose_audit(scenes: list[str], audit_dir: Path) -> None:
    """Fast (~5s) extreme-pose storyboard check across 4 scenes without full 160-frame encoding."""
    audit_dir.mkdir(parents=True, exist_ok=True)
    tw, th = 384, 240
    ts = [0.25, 1.15, 3.30, 7.20]
    lbls = ["base", "act1", "act2_peak", "act3_groove"]
    sheet = Image.new("RGB", (tw * 5, th * len(scenes)), (12, 14, 22))
    d = ImageDraw.Draw(sheet)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    for ri, key in enumerate(scenes):
        stem, build_fn, render_fn = SCENE_SPECS[key]
        base = np.array(Image.open(ASSETS_DIR / f"{stem}-base.jpg").convert("RGB").resize((W, H), Image.Resampling.LANCZOS), dtype=np.float32)
        st = build_fn(base, build_rig=True)
        rendered = [render_fn(st, xx, yy, t / STORY_SEC) for t in ts]
        for ci, (arr, lbl, t) in enumerate(zip(rendered, lbls, ts)):
            im = Image.fromarray(arr).resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(im, (ci * tw, ri * th))
            d.rectangle([ci * tw, ri * th, ci * tw + 185, ri * th + 20], fill=(0, 0, 0))
            d.text((ci * tw + 6, ri * th + 4), f"{key} {lbl} ({t:.2f}s)", fill=(255, 240, 140))

        g0 = cv2.cvtColor(rendered[0], cv2.COLOR_RGB2GRAY)
        gp = cv2.cvtColor(rendered[2], cv2.COLOR_RGB2GRAY)
        ov = np.stack([gp, g0, g0], axis=2).astype(np.uint8)
        sheet.paste(Image.fromarray(ov).resize((tw, th), Image.Resampling.LANCZOS), (4 * tw, ri * th))
        d.rectangle([4 * tw, ri * th, 4 * tw + 220, ri * th + 20], fill=(0, 0, 0))
        d.text((4 * tw + 6, ri * th + 4), f"{key} cyan=base / red=act2", fill=(120, 255, 220))

    out = audit_dir / "pose_extremes_audit.png"
    sheet.save(out)
    print(f"Saved pose extremes audit: {out}")


def save_audit_sheet(frames: list[np.ndarray], fps: int, out_path: Path, title: str, zoom: tuple[int, int, int, int]) -> None:
    n = len(frames)
    sample_ts = [0.25, 1.15, 3.25, 4.45, 7.20, 9.70]
    idxs = [min(n - 1, int(round((t / STORY_SEC) * n))) for t in sample_ts]
    labels = ["base", "act1", "act2 peak", "act2 wind", "act3 ^_^", "loop end"]
    tw, th = 426, 266
    sheet = Image.new("RGB", (tw * 3, th * 2 + 230), (14, 16, 26))
    d = ImageDraw.Draw(sheet)
    for k, (idx, lbl) in enumerate(zip(idxs, labels)):
        im = Image.fromarray(frames[idx]).resize((tw, th), Image.Resampling.LANCZOS)
        gx, gy = (k % 3) * tw, (k // 3) * th
        sheet.paste(im, (gx, gy))
        d.rectangle([gx, gy, gx + 230, gy + 20], fill=(0, 0, 0))
        d.text((gx + 6, gy + 4), f"{title} {lbl} f{idx:03d} ({idx / fps:.2f}s)", fill=(255, 240, 140))

    zx0, zx1, zy0, zy1 = zoom
    peak_i = min(n - 1, int(round((3.25 / STORY_SEC) * n)))
    kf2_i = min(n - 1, int(round((7.20 / STORY_SEC) * n)))

    g0 = cv2.cvtColor(frames[0], cv2.COLOR_RGB2GRAY)
    gp = cv2.cvtColor(frames[peak_i], cv2.COLOR_RGB2GRAY)
    motion_ov = np.stack([gp, g0, g0], axis=2).astype(np.uint8)

    diff = np.clip(np.abs(frames[-1].astype(np.float32) - frames[0].astype(np.float32)) * 6.0, 0, 255).astype(np.uint8)
    row3 = [
        (frames[kf2_i][zy0:zy1, zx0:zx1], f"zoom act3 ^_^ (f{kf2_i:03d})"),
        (motion_ov, f"cyan=f000 / red=f{peak_i:03d} motion"),
        (diff, "seam diff x6 (last vs f000)"),
    ]
    for k, (arr, lbl) in enumerate(row3):
        im = Image.fromarray(arr).resize((tw, 220), Image.Resampling.LANCZOS)
        sheet.paste(im, (k * tw, th * 2 + 6))
        d.rectangle([k * tw, th * 2 + 6, k * tw + 240, th * 2 + 26], fill=(0, 0, 0))
        d.text((k * tw + 6, th * 2 + 10), lbl, fill=(140, 255, 200))
    sheet.save(out_path)
    print(f"  audit sheet: {out_path}")


def build_scene(key: str, audit_dir: Path | None) -> None:
    stem, build_fn, render_fn = SCENE_SPECS[key]
    base_path = ASSETS_DIR / f"{stem}-base.jpg"
    assert base_path.is_file(), f"Missing base plate: {base_path}"
    base = np.array(Image.open(base_path).convert("RGB").resize((W, H), Image.Resampling.LANCZOS), dtype=np.float32)
    st = build_fn(base, build_rig=True)

    ffmpeg = require_bin("ffmpeg")
    webpmux = require_bin("webpmux")
    out_anim = ASSETS_DIR / f"{stem}-home.webp"
    out_static = ASSETS_DIR / f"{stem}-home-static.webp"
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        chosen = None
        rendered_cache: dict[int, tuple[Path, list[np.ndarray], int]] = {}
        for rung in LADDER:
            if len(rung) == 4:
                fps, q, out_w, out_h = rung
            else:
                fps, q = rung
                out_w, out_h = W, H
            n_frames = int(round(LOOP_SEC * fps))
            if fps not in rendered_cache:
                fdir = tmp / f"{key}_{fps}"
                fdir.mkdir(parents=True, exist_ok=True)
                print(f"[{stem}] Rendering {n_frames} frames @ {fps}fps (cached for all q rungs)...")
                frames: list[np.ndarray] = []
                for i in range(n_frames):
                    phase = i / n_frames
                    arr = render_fn(st, xx, yy, phase)
                    frames.append(arr)
                    Image.fromarray(arr, mode="RGB").save(fdir / f"f_{i:03d}.png")
                rendered_cache[fps] = (fdir, frames, n_frames)
            fdir, frames, n_frames = rendered_cache[fps]

            cand = tmp / f"{stem}_{out_w}x{out_h}_{fps}_{q}.webp"
            vf_args = ["-vf", f"scale={out_w}:{out_h}:flags=lanczos"] if (out_w, out_h) != (W, H) else []
            subprocess.run(
                [
                    ffmpeg, "-y", "-v", "error",
                    "-framerate", str(fps),
                    "-i", str(fdir / "f_%03d.png"),
                    *vf_args,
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
            print(f"  candidate {out_w}x{out_h}@{fps}fps q={q} ({n_frames}f): {sz / 1024 / 1024:.2f} MiB")
            if sz <= TARGET_BYTES and sz <= MAX_BYTES:
                chosen = (cand, frames, fps, q, n_frames, sz, out_w, out_h)
                break

        if chosen is None:
            raise RuntimeError(f"{out_anim.name} exceeded {MAX_BYTES/1024/1024:.2f} MiB at all ladder rungs")

        cand, frames, fps, q, n_frames, sz, out_w, out_h = chosen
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
            f"VERIFIED {out_anim.name}: {sz} B ({sz / 1024 / 1024:.2f} MiB), {out_w}x{out_h}@{fps}fps q={q}, "
            f"frames={n_frames}, loop=0; static={out_static.stat().st_size} B"
        )
        if audit_dir is not None:
            audit_dir.mkdir(parents=True, exist_ok=True)
            save_audit_sheet(frames, fps, audit_dir / f"{key}_audit.png", stem, st["rig"]["zoom"])


def main() -> None:
    parser = argparse.ArgumentParser(description="Build 10.0s 16fps multi-act 2.5D Live2D character+scene WebPs for themes 05-08.")
    parser.add_argument("--scenes", nargs="+", choices=SCENES, default=SCENES)
    parser.add_argument("--audit-dir", type=Path, default=None)
    parser.add_argument("--seg-audit-only", action="store_true")
    parser.add_argument("--pose-audit-only", action="store_true")
    args = parser.parse_args()
    out_dir = args.audit_dir or (ROOT / "scratch")
    if args.seg_audit_only:
        save_seg_audit(args.scenes, out_dir)
    if args.pose_audit_only:
        save_pose_audit(args.scenes, out_dir)
    if args.seg_audit_only or args.pose_audit_only:
        return
    for key in args.scenes:
        build_scene(key, args.audit_dir)


if __name__ == "__main__":
    main()
