#!/usr/bin/env python3
"""Build 1280x800, 24 fps cinema Live2D Animated WebPs for Coastal Glass Conservatory (Day & Night)."""

import argparse
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
KF_DIR = ASSETS / "v5-keyframes"

W, H = 1280, 800
LOOP_SEC = 6.0
TARGET_BYTES = int(3.85 * 1024 * 1024)
MAX_BYTES = int(3.96 * 1024 * 1024)
LADDER = [(24, 80), (24, 76), (24, 72), (24, 68), (24, 64), (20, 72), (20, 68), (20, 64)]

ROI = (860, 1080, 165, 365)  # x0, x1, y0, y1 (220x200)

CHAR_POLY = [
    (972, 169), (987, 196), (1015, 176), (1054, 224),
    (1094, 302), (1125, 434), (1094, 468), (1044, 464),
    (1026, 524), (1000, 686), (984, 578), (924, 572),
    (868, 650), (834, 756), (785, 787), (751, 762),
    (812, 622), (776, 647), (838, 512), (838, 422),
    (884, 290), (906, 250), (924, 182), (954, 200),
]

OCEAN_STRIPS = [
    (168, 404, 290, 462),
    (306, 401, 512, 476),
    (534, 401, 636, 466),
    (782, 401, 845, 456),
    (1164, 401, 1246, 456),
]

SKY_BAYS = [
    (62, 100, 290, 390),
    (310, 120, 514, 390),
    (552, 160, 738, 390),
    (570, 20, 960, 130),
    (762, 170, 895, 340),
]


def require_bin(name: str) -> str:
    p = shutil.which(name)
    if not p:
        raise RuntimeError(f"Required binary not found on PATH: {name}")
    return p


def smoothstep(edge0: float, edge1: float, x: np.ndarray | float):
    t = np.clip((x - edge0) / (edge1 - edge0 + 1e-9), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def bump_env(t: float, t0: float, t1: float, rise: float, fall: float) -> float:
    if t <= t0 or t >= t1:
        return 0.0
    if t < t0 + rise:
        return float(smoothstep(t0, t0 + rise, t))
    if t > t1 - fall:
        return float(smoothstep(t1, t1 - fall, t))
    return 1.0


def piku_twitch(t: float, t0: float, dur: float = 0.28) -> float:
    if t < t0 or t > t0 + dur:
        return 0.0
    u = (t - t0) / dur
    return math.sin(u * math.pi) * (0.75 if u < 0.45 else -0.45 * math.sin((u - 0.45) / 0.55 * math.pi))


def poly_mask(pts: list[tuple[int, int]], blur: float = 0.0) -> np.ndarray:
    m = np.zeros((H, W), dtype=np.uint8)
    arr = np.array(pts, dtype=np.int32)
    cv2.fillPoly(m, [arr], 255)
    f = m.astype(np.float32) / 255.0
    if blur > 0:
        f = cv2.GaussianBlur(f, (0, 0), blur)
    return np.clip(f, 0.0, 1.0)


def make_cone_mask(x0: float, y0: float, x1: float, y1: float, w_base: float, w_tip: float, blur: float = 6.0) -> np.ndarray:
    """Root-projected outward cone mask (0.0 at/behind root so skull never tears)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vx, vy = x1 - x0, y1 - y0
    L = max(1.0, math.hypot(vx, vy))
    ux, uy = vx / L, vy / L
    proj = (xx - x0) * ux + (yy - y0) * uy
    perp = np.abs(-(xx - x0) * uy + (yy - y0) * ux)
    u = np.clip(proj / L, 0.0, 1.35)
    half_w = w_base + (w_tip - w_base) * np.clip(u, 0.0, 1.0)
    radial = smoothstep(half_w + blur, np.maximum(0.0, half_w - 2.0), perp)
    along = smoothstep(0.0, 0.35, u) * smoothstep(1.45, 1.05, u)
    return np.clip(radial * along, 0.0, 1.0)


def make_cranium_mask(cx: float, cy: float, rx: float, ry: float, y_neck: float, blur: float = 16.0) -> np.ndarray:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot((xx - cx) / rx, (yy - cy) / ry)
    head = smoothstep(1.12, 0.65, d)
    neck = smoothstep(y_neck + 22.0, y_neck - 24.0, yy)
    return cv2.GaussianBlur(head * neck, (0, 0), blur)


def rect_mask(x0: int, y0: int, x1: int, y1: int, blur: float = 14.0) -> np.ndarray:
    m = np.zeros((H, W), dtype=np.float32)
    m[max(0, y0) : min(H, y1), max(0, x0) : min(W, x1)] = 1.0
    if blur > 0:
        m = cv2.GaussianBlur(m, (0, 0), blur)
    return np.clip(m, 0.0, 1.0)


def rot_disp(px: float, py: float, deg: float, weight: np.ndarray, xx: np.ndarray, yy: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    if abs(deg) < 1e-4:
        return np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
    rad = math.radians(deg)
    ca, sa = math.cos(rad), math.sin(rad)
    dx0 = xx - px
    dy0 = yy - py
    dx = (ca * dx0 - sa * dy0 - dx0) * weight
    dy = (sa * dx0 + ca * dy0 - dy0) * weight
    return dx, dy


def extract_fg_bg_two_stage(img_rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Two-stage donor-excluded pure-BG inpainting around CHAR_POLY (far_bg diff == 0.00)."""
    bgr = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)
    poly_u8 = (poly_mask(CHAR_POLY, blur=0.0) > 0.5).astype(np.uint8)
    dil3 = cv2.dilate(poly_u8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    fg_alpha = cv2.GaussianBlur(dil3.astype(np.float32), (0, 0), 1.8)
    moat = cv2.dilate(poly_u8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
    bg_clean = cv2.inpaint(bgr, moat * 255, 11, cv2.INPAINT_TELEA)
    bg_rgb = cv2.cvtColor(bg_clean, cv2.COLOR_BGR2RGB).astype(np.float32)
    return img_rgb.astype(np.float32), fg_alpha, bg_rgb


def sharpen_luma_fg(rgb: np.ndarray, fg_alpha: np.ndarray, amount: float = 0.16) -> np.ndarray:
    """Gentle luminance-only unsharp mask strictly on foreground lineart."""
    ycrcb = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2YCrCb).astype(np.float32)
    y = ycrcb[..., 0]
    blur = cv2.GaussianBlur(y, (0, 0), 1.0)
    ycrcb[..., 0] = np.clip(y + amount * (y - blur) * np.clip(fg_alpha, 0.0, 1.0), 0, 255)
    return cv2.cvtColor(ycrcb.astype(np.uint8), cv2.COLOR_YCrCb2RGB).astype(np.float32)


def build_rim_mask(fg_alpha: np.ndarray, side: str = "left", width_px: float = 3.2) -> np.ndarray:
    """Crisp directional inner-edge silhouette rim mask hugging foreground contour."""
    a = np.clip(fg_alpha, 0.0, 1.0)
    k = max(3, int(round(width_px * 2)) | 1)
    er = cv2.erode(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    edge = np.clip(a - er, 0.0, 1.0)
    gx = cv2.Sobel(a, cv2.CV_32F, 1, 0, ksize=3)
    dir_w = np.clip(gx * 2.5, 0.0, 1.0) if side == "left" else np.clip(-gx * 2.5, 0.0, 1.0)
    yy = np.linspace(0, H - 1, H, dtype=np.float32)[:, None]
    y_w = smoothstep(610.0, 440.0, yy)
    return cv2.GaussianBlur(edge * dir_w * y_w, (0, 0), 0.9)


def apply_rim(frame: np.ndarray, rim_mask: np.ndarray, color_rgb: tuple[float, float, float], strength: float) -> np.ndarray:
    if strength <= 1e-4:
        return frame
    col = np.array(color_rgb, dtype=np.float32)[None, None, :]
    m = (rim_mask * strength)[..., None]
    return 255.0 - (255.0 - frame) * (1.0 - m * (col / 255.0))


def add_radial_glow(canvas: np.ndarray, cx: float, cy: float, rx: float, ry: float,
                    color_rgb: tuple[float, float, float], strength: float) -> None:
    """Compact-support glow (1.65*r, power 2.4) so far background never shifts."""
    if strength <= 1e-4:
        return
    pad_x, pad_y = int(math.ceil(rx * 1.65)) + 2, int(math.ceil(ry * 1.65)) + 2
    x0, x1 = max(0, int(cx) - pad_x), min(W, int(cx) + pad_x)
    y0, y1 = max(0, int(cy) - pad_y), min(H, int(cy) + pad_y)
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = np.hypot((xx - cx) / max(1.0, rx * 1.65), (yy - cy) / max(1.0, ry * 1.65))
    g = np.clip(1.0 - d, 0.0, 1.0) ** 2.4 * strength
    col = np.array(color_rgb, dtype=np.float32)[None, None, :]
    canvas[y0:y1, x0:x1] = np.clip(canvas[y0:y1, x0:x1] + col * g[..., None], 0, 255)


def compute_dis_flow(a_rgb: np.ndarray, b_rgb: np.ndarray) -> np.ndarray:
    ga = cv2.cvtColor(np.clip(a_rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    gb = cv2.cvtColor(np.clip(b_rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    dis.setFinestScale(1)
    return dis.calc(ga, gb, None).astype(np.float32)


def morph_roi(a_rgb: np.ndarray, b_rgb: np.ndarray, f_ab: np.ndarray, f_ba: np.ndarray, u: float) -> np.ndarray:
    u = float(np.clip(u, 0.0, 1.0))
    if u <= 0.002:
        return a_rgb
    if u >= 0.998:
        return b_rgb
    rh, rw = a_rgb.shape[:2]
    gy, gx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    wa = cv2.remap(a_rgb, gx - f_ab[..., 0] * u, gy - f_ab[..., 1] * u, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    wb = cv2.remap(b_rgb, gx - f_ba[..., 0] * (1.0 - u), gy - f_ba[..., 1] * (1.0 - u), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return wa * (1.0 - u) + wb * u


def align_roi_border(src_roi: np.ndarray, ref_roi: np.ndarray, mask_inner: np.ndarray) -> np.ndarray:
    """Match per-channel gain/bias across the feather ring so zero exposure patch appears."""
    ring = (mask_inner > 0.04) & (mask_inner < 0.72)
    if ring.sum() < 80:
        return src_roi
    out = src_roi.copy()
    for c in range(3):
        s_m = float(np.mean(src_roi[..., c][ring]))
        r_m = float(np.mean(ref_roi[..., c][ring]))
        s_sd = float(np.std(src_roi[..., c][ring]))
        r_sd = float(np.std(ref_roi[..., c][ring]))
        g = np.clip(r_sd / max(2.0, s_sd), 0.85, 1.15)
        out[..., c] = np.clip((out[..., c] - s_m) * g + r_m, 0, 255)
    return out


def apply_bbox_warp(img: np.ndarray, dx: np.ndarray, dy: np.ndarray, bbox: tuple[int, int, int, int]) -> np.ndarray:
    x0, y0, x1, y1 = bbox
    out = img.copy()
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    out[y0:y1, x0:x1] = cv2.remap(
        img,
        gx - dx[y0:y1, x0:x1],
        gy - dy[y0:y1, x0:x1],
        cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )
    return out


def draw_steam_plume(canvas: np.ndarray, ox: float, oy: float, height: float, phase: float,
                     color_rgb: tuple[float, float, float], opacity: float, width: float = 11.0) -> None:
    """Seamless periodic rising steam wisps (always moving upward!)."""
    y0, y1 = max(0, int(oy - height - 20)), min(H, int(oy + 10))
    x0, x1 = max(0, int(ox - 55)), min(W, int(ox + 55))
    if y1 <= y0 or x1 <= x0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    rise = np.clip((oy - yy) / height, 0.0, 1.0)
    env_y = smoothstep(0.0, 0.16, rise) * smoothstep(1.0, 0.35, rise)
    col = np.array(color_rgb, dtype=np.float32)[None, None, :]
    acc = np.zeros((y1 - y0, x1 - x0), dtype=np.float32)
    for k, (freq, amp, ph_off, sp) in enumerate([(2.1, 7.5, 0.0, 1.0), (2.7, 9.0, 2.2, 1.0), (1.7, 6.0, 4.1, 2.0)]):
        wave_x = ox + math.sin(phase * sp + ph_off) * 2.5 + np.sin(rise * freq * math.pi - phase * sp + ph_off) * (amp * (0.35 + 0.8 * rise))
        sigma = width * (0.65 + 1.15 * rise)
        band = np.exp(-0.5 * ((xx - wave_x) / sigma) ** 2)
        puff = 0.55 + 0.45 * np.sin((rise * 2.0 * math.pi) - phase * sp + k * 1.9)
        acc += band * env_y * puff
    a = np.clip(acc * opacity * 0.48, 0.0, opacity)[..., None]
    canvas[y0:y1, x0:x1] = np.clip(canvas[y0:y1, x0:x1] * (1.0 - a) + col * a, 0, 255)


def draw_star4(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, color_rgba: tuple[int, int, int, int]) -> None:
    pts = []
    for k in range(8):
        ang = k * math.pi / 4.0
        rr = r if k % 2 == 0 else r * 0.24
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=color_rgba)


def encode_webp_ladder(frames_rgb: list[np.ndarray], out_path: Path) -> tuple[int, int, float, int]:
    ffmpeg = require_bin("ffmpeg")
    chosen = None
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        frames_dir = tmp / "frames"
        frames_dir.mkdir()
        for i, fr in enumerate(frames_rgb):
            Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)).save(frames_dir / f"f{i:04d}.png")

        for fps, q in LADDER:
            step = 1 if fps == 24 else 24.0 / fps
            if fps == 24:
                pat = str(frames_dir / "f%04d.png")
                n_used = len(frames_rgb)
                in_fps = 24
            else:
                sub = tmp / f"sub_{fps}"
                sub.mkdir(exist_ok=True)
                idxs = [int(round(k * step)) % len(frames_rgb) for k in range(int(round(LOOP_SEC * fps)))]
                for k, idx in enumerate(idxs):
                    dst = sub / f"f{k:04d}.png"
                    if not dst.exists():
                        dst.symlink_to(frames_dir / f"f{idx:04d}.png")
                pat = str(sub / "f%04d.png")
                n_used = len(idxs)
                in_fps = fps
            cand = tmp / f"out_{fps}_{q}.webp"
            subprocess.run(
                [
                    ffmpeg, "-v", "error", "-y",
                    "-framerate", str(in_fps),
                    "-i", pat,
                    "-c:v", "libwebp_anim",
                    "-lossless", "0",
                    "-q:v", str(q),
                    "-compression_level", "5",
                    "-loop", "0",
                    "-pix_fmt", "yuva420p",
                    str(cand),
                ],
                check=True,
            )
            sz = cand.stat().st_size
            print(f"  try {fps}fps q={q} ({n_used}f) -> {sz/1048576:.2f} MiB")
            if sz <= MAX_BYTES:
                shutil.copyfile(cand, out_path)
                chosen = (fps, q, sz / 1048576.0, n_used)
                if sz <= TARGET_BYTES or (fps, q) == LADDER[-1]:
                    break
                break

    if not chosen:
        raise RuntimeError(f"Could not fit {out_path.name} under {MAX_BYTES/1048576:.2f} MiB")
    return chosen


def detect_fairy_bulbs(night_rgb: np.ndarray) -> list[tuple[float, float, float]]:
    nr, ng, nb = night_rgb[..., 0].astype(float), night_rgb[..., 1].astype(float), night_rgb[..., 2].astype(float)
    warm = (nr > 228) & (ng > 180) & (nr - nb > 62)
    warm[420:, :] = False
    warm[165:365, 860:1080] = False
    num, _, st, cents = cv2.connectedComponentsWithStats(warm.astype(np.uint8))
    bulbs = []
    for i in range(1, num):
        area = int(st[i, cv2.CC_STAT_AREA])
        if 3 <= area <= 160:
            bulbs.append((float(cents[i][0]), float(cents[i][1]), min(12.0, 5.0 + math.sqrt(area) * 0.8)))
    bulbs.sort(key=lambda b: b[0])
    return bulbs[:: max(1, len(bulbs) // 34)][:34]


def build_scene(mode: str, seed: int = 42) -> dict:
    is_night = mode == "night"
    rng = np.random.default_rng(seed)
    base_path = ASSETS / f"17-conservatory-{mode}-base.jpg"
    out_webp = ASSETS / f"17-conservatory-{mode}-home.webp"

    base_raw = np.array(Image.open(base_path).convert("RGB"))
    assert base_raw.shape == (H, W, 3), f"Expected {(H, W, 3)}, got {base_raw.shape}"

    fg_rgb, fg_alpha, bg_rgb = extract_fg_bg_two_stage(base_raw)
    fg_sharp = sharpen_luma_fg(fg_rgb, fg_alpha, amount=0.16)

    x0, x1, y0, y1 = ROI
    rh, rw = y1 - y0, x1 - x0
    roi_base = fg_sharp[y0:y1, x0:x1].copy()

    inner_face = np.zeros((rh, rw), dtype=np.float32)
    cy_f = 114 if is_night else 112
    cv2.ellipse(inner_face, (112, cy_f), (45, 42), 0, 0, 360, 1.0, -1)
    if is_night:
        inner_face[162:, :] = 0.0
    inner_face = cv2.GaussianBlur(inner_face, (0, 0), 7.5)

    def load_kf(fname: str) -> np.ndarray:
        arr = np.array(Image.open(KF_DIR / fname).convert("RGB")).astype(np.float32)
        return align_roi_border(arr, roi_base, inner_face)

    if is_night:
        kf1 = load_kf("night_wonder.webp")
        kf2 = load_kf("night_smile.webp")
        kf_bl = load_kf("night_blink.webp")
        ear_l_c = (941, 224, 925, 187)
        ear_r_c = (1001, 220, 1015, 181)
        head_pivot = (975.0, 332.0)
        head_cy, neck_y = 250.0, 334.0
    else:
        kf1 = load_kf("day_gaze.webp")
        kf2 = load_kf("day_bliss.webp")
        kf_bl = load_kf("day_blink.webp")
        ear_l_c = (941, 220, 925, 183)
        ear_r_c = (1001, 216, 1015, 177)
        head_pivot = (975.0, 326.0)
        head_cy, neck_y = 244.0, 328.0

    f_b_1 = compute_dis_flow(roi_base, kf1)
    f_1_b = compute_dis_flow(kf1, roi_base)
    f_1_bl = compute_dis_flow(kf1, kf_bl)
    f_bl_1 = compute_dis_flow(kf_bl, kf1)
    f_bl_2 = compute_dis_flow(kf_bl, kf2)
    f_2_bl = compute_dis_flow(kf2, kf_bl)
    f_bl_b = compute_dis_flow(kf_bl, roi_base)
    f_b_bl = compute_dis_flow(roi_base, kf_bl)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cranium_m = make_cranium_mask(978.0, head_cy, 128.0, 98.0, neck_y, blur=18.0) * fg_alpha
    ear_l_m = make_cone_mask(*ear_l_c, 22.0, 14.0, blur=5.0) * fg_alpha
    ear_r_m = make_cone_mask(*ear_r_c, 22.0, 14.0, blur=5.0) * fg_alpha
    ahoge_m = make_cone_mask(966.0, 204.0, 980.0, 172.0, 14.0, 12.0, blur=4.0) * fg_alpha
    hair_l_m = rect_mask(834, 365, 898, 468, blur=14.0) * smoothstep(355.0, 395.0, yy) * fg_alpha
    hair_r_m = rect_mask(1042, 315, 1130, 472, blur=16.0) * smoothstep(305.0, 345.0, yy) * fg_alpha
    torso_m = rect_mask(835, 315, 1085, 555, blur=24.0) * smoothstep(560.0, 470.0, yy) * fg_alpha
    cup_guard = 1.0 - rect_mask(898, 338, 956, 394, blur=6.0) * 0.65
    hair_l_m *= cup_guard

    rim_l = build_rim_mask(fg_alpha, side="left", width_px=3.0)
    rim_r = build_rim_mask(fg_alpha, side="right", width_px=3.0)
    face_clear = 1.0 - rect_mask(915, 225, 1045, 340, blur=18.0) * 0.88

    ocean_pts = []
    for _ in range(30):
        bx0, by0, bx1, by1 = OCEAN_STRIPS[int(rng.integers(0, len(OCEAN_STRIPS)))]
        px = float(rng.uniform(bx0 + 6, bx1 - 6))
        py = float(rng.uniform(by0 + 5, by1 - 5))
        ocean_pts.append((px, py, float(rng.uniform(7, 18)), float(rng.uniform(0, 2 * math.pi)), int(rng.integers(1, 4))))

    if is_night:
        fairy_bulbs = detect_fairy_bulbs(base_raw)
        print(f"  night fairy bulbs detected: {len(fairy_bulbs)}")
        fireflies = [
            (float(rng.uniform(60, 1210)), float(rng.uniform(110, 590)), float(rng.uniform(14, 34)),
             float(rng.uniform(10, 24)), float(rng.uniform(0, 2 * math.pi)), int(rng.integers(1, 3)),
             (160.0, 255.0, 195.0) if i % 2 == 0 else (255.0, 220.0, 125.0))
            for i in range(16)
        ]
        twinkles = [
            (float(rng.uniform(bx0 + 12, bx1 - 12)), float(rng.uniform(by0 + 12, by1 - 12)),
             float(rng.uniform(4.5, 9.5)), float(rng.uniform(0, 2 * math.pi)), int(rng.integers(1, 3)))
            for bx0, by0, bx1, by1 in SKY_BAYS
            for _ in range(4)
        ]
    else:
        petals = [
            (float(rng.uniform(40, 1180)), float(rng.uniform(0, 720)), float(rng.uniform(4.5, 8.5)),
             float(rng.uniform(0, 2 * math.pi)), float(rng.uniform(0, 360)),
             (255.0, 200.0, 225.0) if i % 3 == 0 else ((205.0, 232.0, 255.0) if i % 3 == 1 else (238.0, 212.0, 255.0)))
            for i in range(15)
        ]
        motes = [
            (float(rng.uniform(60, 740)), float(rng.uniform(60, 560)), float(rng.uniform(3.0, 7.0)),
             float(rng.uniform(0, 2 * math.pi)), int(rng.integers(1, 3)))
            for _ in range(18)
        ]

    n_frames = 144
    char_bbox = (720, 145, 1160, 795)
    frames: list[np.ndarray] = []

    def eval_expression(t: float) -> np.ndarray:
        if 0.42 <= t < 0.80:
            if t < 0.56:
                u = float(smoothstep(0.42, 0.56, t))
            elif t <= 0.66:
                return kf_bl
            else:
                u = float(smoothstep(0.80, 0.66, t))
            if u >= 0.92:
                return kf_bl
            if u >= 0.68:
                s_u = float(smoothstep(0.68, 0.92, u))
                return morph_roi(roi_base, kf_bl, f_b_bl, f_bl_b, u) * (1.0 - s_u) + kf_bl * s_u
            return morph_roi(roi_base, kf_bl, f_b_bl, f_bl_b, u)
        if 1.35 <= t < 1.85:
            return morph_roi(roi_base, kf1, f_b_1, f_1_b, float(smoothstep(1.35, 1.85, t)))
        if 1.85 <= t < 3.25:
            return kf1
        if 3.25 <= t < 3.50:
            u = float(smoothstep(3.25, 3.50, t))
            return kf_bl if u >= 0.92 else morph_roi(kf1, kf_bl, f_1_bl, f_bl_1, u)
        if 3.50 <= t < 3.75:
            u = float(smoothstep(3.50, 3.75, t))
            return morph_roi(kf_bl, kf2, f_bl_2, f_2_bl, u)
        if 3.75 <= t < 5.15:
            return kf2
        if 5.15 <= t < 5.45:
            u = float(smoothstep(5.15, 5.45, t))
            return kf_bl if u >= 0.92 else morph_roi(kf2, kf_bl, f_2_bl, f_bl_2, u)
        if 5.45 <= t < 5.80:
            u = float(smoothstep(5.45, 5.80, t))
            return morph_roi(kf_bl, roi_base, f_bl_b, f_b_bl, u)
        return roi_base

    for fi in range(n_frames):
        t = fi / 24.0
        omega = 2.0 * math.pi * t / LOOP_SEC

        char_src = fg_sharp.copy()
        expr_roi = eval_expression(t)
        char_src[y0:y1, x0:x1] = (
            char_src[y0:y1, x0:x1] * (1.0 - inner_face[..., None])
            + expr_roi * inner_face[..., None]
        )

        breath = math.sin(omega) * 2.0
        act2 = bump_env(t, 1.35, 3.45, 0.55, 0.55)
        act3 = bump_env(t, 3.45, 5.65, 0.55, 0.65)
        head_deg = -1.6 * act2 + 1.9 * act3 + 0.55 * math.sin(omega)
        ear_l_deg = -3.4 * (piku_twitch(t, 1.55) + 0.8 * piku_twitch(t, 3.90)) + 0.7 * math.sin(omega)
        ear_r_deg = 3.4 * (piku_twitch(t, 1.58) + 0.8 * piku_twitch(t, 3.93)) - 0.7 * math.sin(omega)
        ahoge_deg = 4.5 * math.sin(omega * 2.0) * (0.4 + 0.6 * (act2 + act3))

        dx = np.zeros((H, W), dtype=np.float32)
        dy = np.zeros((H, W), dtype=np.float32)
        dy -= breath * torso_m
        hdx, hdy = rot_disp(head_pivot[0], head_pivot[1], head_deg, cranium_m, xx, yy)
        dx += hdx; dy += hdy
        edx, edy = rot_disp(ear_l_c[0], ear_l_c[1], ear_l_deg, ear_l_m, xx, yy)
        dx += edx; dy += edy
        edx, edy = rot_disp(ear_r_c[0], ear_r_c[1], ear_r_deg, ear_r_m, xx, yy)
        dx += edx; dy += edy
        adx, ady = rot_disp(966.0, 204.0, ahoge_deg, ahoge_m, xx, yy)
        dx += adx; dy += ady
        breeze_l = 2.6 * np.sin(omega * 2.0 - yy * 0.032) * hair_l_m
        breeze_r = 3.2 * np.sin(omega * 2.0 - yy * 0.028 + 0.7) * hair_r_m
        dx += breeze_l + breeze_r

        char_w = apply_bbox_warp(char_src, dx, dy, char_bbox)
        alpha_w = np.clip(apply_bbox_warp(fg_alpha, dx, dy, char_bbox), 0.0, 1.0)
        frame = bg_rgb * (1.0 - alpha_w[..., None]) + char_w * alpha_w[..., None]

        if is_night:
            shoot_env = bump_env(t, 1.75, 2.75, 0.20, 0.45)
            frame = apply_rim(frame, rim_l, (135.0, 225.0, 255.0), 0.16 + 0.16 * shoot_env)
            frame = apply_rim(frame, rim_r, (255.0, 208.0, 128.0), 0.12 + 0.05 * math.sin(omega * 2.0))
        else:
            frame = apply_rim(frame, rim_l, (255.0, 240.0, 195.0), 0.18 + 0.05 * math.sin(omega))
            frame = apply_rim(frame, rim_r, (195.0, 238.0, 255.0), 0.08)

        steam_col = (255.0, 228.0, 185.0) if is_night else (255.0, 252.0, 248.0)
        draw_steam_plume(frame, 925.0, 342.0, 62.0, omega, steam_col, 0.28 if is_night else 0.32, width=8.5)
        draw_steam_plume(frame, 693.0, 437.0, 56.0, omega + 1.4, steam_col, 0.22 if is_night else 0.26, width=7.5)

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)

        for px, py, wlen, ph, freq in ocean_pts:
            tw = 0.5 + 0.5 * math.sin(omega * freq + ph)
            if tw < 0.35:
                continue
            vis = (tw - 0.35) / 0.65
            col = (205, 240, 255, int(130 * vis)) if is_night else (255, 255, 245, int(155 * vis))
            dr.line([(px - wlen * 0.5 * vis, py), (px + wlen * 0.5 * vis, py)], fill=col, width=2)

        if is_night:
            for idx_b, (bx, by, br) in enumerate(fairy_bulbs):
                pulse = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(omega * (1 if idx_b % 2 == 0 else 2) + idx_b * 0.9))
                add_radial_glow(frame, bx, by, br * 1.4, br * 1.4, (255.0, 200.0, 105.0), 0.22 * pulse)
            for sx, sy, sr, ph, freq in twinkles:
                tw = (0.5 + 0.5 * math.sin(omega * freq + ph)) ** 2
                draw_star4(dr, sx, sy, sr * (0.5 + 0.6 * tw), (225, 245, 255, int(195 * tw)))
            if 1.78 <= t <= 2.68:
                u = (t - 1.78) / 0.90
                sx_e = 560.0 - 290.0 * u
                sy_e = 85.0 + 165.0 * u
                tail_u = max(0.0, u - 0.22)
                sx_s = 560.0 - 290.0 * tail_u
                sy_s = 85.0 + 165.0 * tail_u
                fade = math.sin(u * math.pi)
                for seg in range(12):
                    f0, f1 = seg / 12.0, (seg + 1) / 12.0
                    a = int(215 * fade * f1)
                    dr.line(
                        [(sx_s + (sx_e - sx_s) * f0, sy_s + (sy_e - sy_s) * f0),
                         (sx_s + (sx_e - sx_s) * f1, sy_s + (sy_e - sy_s) * f1)],
                        fill=(210, 242, 255, a), width=max(1, int(round(1 + 2.2 * f1))),
                    )
                draw_star4(dr, sx_e, sy_e, 10.5 * fade, (255, 252, 230, int(245 * fade)))
            tea_pulse = 0.20 + 0.08 * math.sin(omega * 2.0)
            add_radial_glow(frame, 932.0, 372.0, 32.0, 26.0, (255.0, 175.0, 82.0), tea_pulse)
            add_radial_glow(frame, 728.0, 462.0, 30.0, 22.0, (255.0, 185.0, 95.0), tea_pulse * 0.72)
            for fx0, fy0, ax, ay, ph, freq, fcol in fireflies:
                fx = fx0 + ax * math.sin(omega * freq + ph)
                fy = fy0 + ay * math.cos(omega * 1.0 + ph * 0.7)
                blink_f = 0.25 + 0.75 * (0.5 + 0.5 * math.sin(omega * (freq + 1) + ph * 1.3))
                if 0 <= int(fy) < H and 0 <= int(fx) < W:
                    fc = float(face_clear[int(fy), int(fx)])
                    add_radial_glow(frame, fx, fy, 11.0, 11.0, fcol, 0.36 * blink_f * fc)
                    dr.ellipse((fx - 2.0, fy - 2.0, fx + 2.0, fy + 2.0),
                               fill=(255, 255, 235, int(225 * blink_f * fc)))
        else:
            for mx0, my0, mr, ph, freq in motes:
                mx = mx0 + 18.0 * math.sin(omega + ph)
                my = my0 - 14.0 * math.cos(omega + ph * 0.8)
                a = (0.35 + 0.65 * (0.5 + 0.5 * math.sin(omega * freq + ph)))
                dr.ellipse((mx - mr * 0.5, my - mr * 0.5, mx + mr * 0.5, my + mr * 0.5),
                           fill=(255, 250, 220, int(145 * a)))
            for px0, py0, pr, ph, rot0, pcol in petals:
                prog = ((t / LOOP_SEC) + ph / (2.0 * math.pi)) % 1.0
                px = (px0 + 170.0 * prog + 24.0 * math.sin(omega * 2.0 + ph)) % W
                py = (py0 + 240.0 * prog) % 720.0
                ang = math.radians(rot0 + prog * 360.0)
                fc = float(face_clear[min(H - 1, int(py)), min(W - 1, int(px))])
                fade_e = math.sin(prog * math.pi)
                al = int(175 * fade_e * fc)
                if al > 12:
                    pts = []
                    for k in range(8):
                        ca = k * math.pi / 4.0
                        lx, ly = pr * 1.15 * math.cos(ca), pr * 0.58 * math.sin(ca)
                        pts.append((px + lx * math.cos(ang) - ly * math.sin(ang),
                                    py + lx * math.sin(ang) + ly * math.cos(ang)))
                    dr.polygon(pts, fill=(int(pcol[0]), int(pcol[1]), int(pcol[2]), al))
            sh_a = 0.045 + 0.025 * math.sin(omega)
            ray_u = np.clip(1.0 - np.abs(((xx * 0.55 + yy * 0.82) - 390.0) / 210.0), 0.0, 1.0)
            ray_v = smoothstep(590.0, 40.0, yy)
            ray_m = (ray_u ** 2.0 * ray_v * sh_a)[..., None]
            frame = np.clip(frame + np.array([255.0, 244.0, 208.0])[None, None, :] * ray_m, 0, 255)

        ov_arr = np.array(ov, dtype=np.float32)
        ov_a = ov_arr[..., 3:4] / 255.0
        frame = frame * (1.0 - ov_a) + ov_arr[..., :3] * ov_a
        frames.append(np.clip(frame, 0, 255).astype(np.uint8))

    seam_mae = float(np.abs(frames[-1].astype(float) - frames[0].astype(float)).mean())
    print(f"[{mode.upper()}] rendered {len(frames)} frames, raw seam MAE={seam_mae:.2f}")
    fps, q, mib, n_used = encode_webp_ladder(frames, out_webp)
    print(f"[{mode.upper()}] SAVED {out_webp.name}: {mib:.2f} MiB ({n_used}f @ {fps}fps q={q})")
    return {"mode": mode, "fps": fps, "q": q, "frames": n_used, "mib": round(mib, 2), "seam_mae": round(seam_mae, 2)}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--modes", nargs="+", default=["day", "night"], choices=["day", "night"])
    args = parser.parse_args()
    stats = []
    for i, mode in enumerate(args.modes):
        stats.append(build_scene(mode, seed=42 + i * 17))
    print("DONE:", stats)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
