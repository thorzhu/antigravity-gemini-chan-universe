#!/usr/bin/env python3
"""Build 1280x800, 24 fps cinema Live2D Animated WebP for Theme #18: Crimson Torii Storm."""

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
KF_DIR = ASSETS / "v6-keyframes"

W, H = 1280, 800
LOOP_SEC = 6.0
TARGET_BYTES = int(3.85 * 1024 * 1024)
MAX_BYTES = int(3.96 * 1024 * 1024)
LADDER = [(24, 80), (24, 76), (24, 72), (24, 68), (24, 64), (20, 72), (20, 68), (20, 64)]

ROI = (530, 750, 50, 250)  # x0, x1, y0, y1 (220x200)
EYE_L = (620.0, 150.0)
EYE_R = (660.0, 150.0)
HEAD_PIVOT = (640.0, 208.0)
EAR_L = (602, 100, 586, 68)
EAR_R = (677, 100, 693, 68)
AHOGE = (639, 86, 651, 61)

CHAR_POLY = [
    (640, 55), (657, 87), (693, 68), (723, 114),
    (755, 174), (820, 248), (848, 263), (868, 297),
    (960, 355), (902, 368), (740, 360), (758, 496),
    (754, 566), (726, 502), (692, 464), (714, 588),
    (710, 704), (674, 704), (646, 502), (667, 742),
    (648, 756), (624, 728), (592, 558), (566, 476),
    (524, 566), (510, 494), (536, 358), (376, 368),
    (318, 355), (414, 297), (432, 263), (458, 248),
    (526, 174), (556, 114), (586, 68),
]

SLEEVE_L = (316, 308, 490, 368)
SLEEVE_R = (790, 308, 962, 368)
HAIR_L = (454, 180, 560, 282)
HAIR_R = (720, 180, 824, 282)
SKIRT_HEM = (522, 378, 750, 452)

LIGHTNING_L = [(206, 158), (224, 214), (252, 266), (290, 326), (322, 420)]
LIGHTNING_R = [(1080, 130), (1052, 200), (1022, 280), (988, 320), (954, 392)]

LANTERN_ZONES = [
    (12, 60, 275, 555),
    (1005, 60, 1268, 555),
]

OFUDA_CENTERS = [
    (504, 177), (438, 206), (406, 252), (396, 314), (496, 386),
    (774, 177), (838, 208), (874, 252), (883, 314), (784, 386),
]

WAVE_Y_RANGE = (606, 792)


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
    return math.sin(u * math.pi) * (0.78 if u < 0.45 else -0.45 * math.sin((u - 0.45) / 0.55 * math.pi))


def poly_mask(pts: list[tuple[int, int]], blur: float = 0.0) -> np.ndarray:
    m = np.zeros((H, W), dtype=np.uint8)
    cv2.fillPoly(m, [np.array(pts, dtype=np.int32)], 255)
    f = m.astype(np.float32) / 255.0
    if blur > 0:
        f = cv2.GaussianBlur(f, (0, 0), blur)
    return np.clip(f, 0.0, 1.0)


def make_cone_mask(x0: float, y0: float, x1: float, y1: float, w_base: float, w_tip: float, blur: float = 5.0) -> np.ndarray:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vx, vy = x1 - x0, y1 - y0
    L = max(1.0, math.hypot(vx, vy))
    ux, uy = vx / L, vy / L
    proj = (xx - x0) * ux + (yy - y0) * uy
    perp = np.abs(-(xx - x0) * uy + (yy - y0) * ux)
    u = np.clip(proj / L, 0.0, 1.4)
    half_w = w_base + (w_tip - w_base) * np.clip(u, 0.0, 1.0)
    radial = smoothstep(half_w + blur, np.maximum(0.0, half_w - 2.0), perp)
    along = smoothstep(0.0, 0.35, u) * smoothstep(1.5, 1.08, u)
    return np.clip(radial * along, 0.0, 1.0)


def make_cranium_mask(cx: float, cy: float, rx: float, ry: float, y_neck: float, blur: float = 14.0) -> np.ndarray:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot((xx - cx) / rx, (yy - cy) / ry)
    head = smoothstep(1.12, 0.65, d)
    neck = smoothstep(y_neck + 18.0, y_neck - 20.0, yy)
    return cv2.GaussianBlur(head * neck, (0, 0), blur)


def rect_mask(box: tuple[int, int, int, int], blur: float = 12.0) -> np.ndarray:
    x0, y0, x1, y1 = box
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
    return (ca * dx0 - sa * dy0 - dx0) * weight, (sa * dx0 + ca * dy0 - dy0) * weight


def extract_fg_bg_two_stage(img_rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Two-stage donor-excluded pure-BG inpainting around CHAR_POLY so torii beams never ghost."""
    bgr = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)
    poly_u8 = (poly_mask(CHAR_POLY, blur=0.0) > 0.5).astype(np.uint8)
    dil3 = cv2.dilate(poly_u8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    fg_alpha = cv2.GaussianBlur(dil3.astype(np.float32), (0, 0), 1.7)
    moat = cv2.dilate(poly_u8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
    bg_clean = cv2.inpaint(bgr, moat * 255, 11, cv2.INPAINT_TELEA)
    return img_rgb.astype(np.float32), fg_alpha, cv2.cvtColor(bg_clean, cv2.COLOR_BGR2RGB).astype(np.float32)


def sharpen_luma_fg(rgb: np.ndarray, fg_alpha: np.ndarray, amount: float = 0.16) -> np.ndarray:
    ycrcb = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2YCrCb).astype(np.float32)
    y = ycrcb[..., 0]
    blur = cv2.GaussianBlur(y, (0, 0), 1.0)
    ycrcb[..., 0] = np.clip(y + amount * (y - blur) * np.clip(fg_alpha, 0.0, 1.0), 0, 255)
    return cv2.cvtColor(ycrcb.astype(np.uint8), cv2.COLOR_YCrCb2RGB).astype(np.float32)


def build_rim_mask(fg_alpha: np.ndarray, side: str = "left", width_px: float = 3.2) -> np.ndarray:
    a = np.clip(fg_alpha, 0.0, 1.0)
    k = max(3, int(round(width_px * 2)) | 1)
    er = cv2.erode(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    edge = np.clip(a - er, 0.0, 1.0)
    gx = cv2.Sobel(a, cv2.CV_32F, 1, 0, ksize=3)
    dir_w = np.clip(gx * 2.5, 0.0, 1.0) if side == "left" else np.clip(-gx * 2.5, 0.0, 1.0)
    yy = np.linspace(0, H - 1, H, dtype=np.float32)[:, None]
    y_w = smoothstep(690.0, 500.0, yy)
    return cv2.GaussianBlur(edge * dir_w * y_w, (0, 0), 0.9)


def apply_rim(frame: np.ndarray, rim_mask: np.ndarray, color_rgb: tuple[float, float, float], strength: float) -> np.ndarray:
    if strength <= 1e-4:
        return frame
    col = np.array(color_rgb, dtype=np.float32)[None, None, :]
    m = (rim_mask * strength)[..., None]
    return 255.0 - (255.0 - frame) * (1.0 - m * (col / 255.0))


def add_radial_glow(canvas: np.ndarray, cx: float, cy: float, rx: float, ry: float,
                    color_rgb: tuple[float, float, float], strength: float) -> None:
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


def draw_star4(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, color_rgba: tuple[int, int, int, int]) -> None:
    pts = []
    for k in range(8):
        ang = k * math.pi / 4.0
        rr = r if k % 2 == 0 else r * 0.24
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=color_rgba)


def draw_lightning_bolt(frame: np.ndarray, ov_draw: ImageDraw.ImageDraw, pts: list[tuple[int, int]],
                        strength: float, color_outer=(185.0, 115.0, 255.0)) -> None:
    if strength <= 0.02:
        return
    # Compact-support glow along bolt spine
    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        for s in (0.25, 0.6, 0.9):
            gx = p0[0] + (p1[0] - p0[0]) * s
            gy = p0[1] + (p1[1] - p0[1]) * s
            add_radial_glow(frame, gx, gy, 34.0, 34.0, color_outer, 0.30 * strength)
    # Crisp additive-style violet-gold filament & white-gold plasma core
    a_out = int(175 * strength)
    a_core = int(245 * strength)
    for i in range(len(pts) - 1):
        ov_draw.line([pts[i], pts[i + 1]], fill=(215, 160, 255, a_out), width=6)
        ov_draw.line([pts[i], pts[i + 1]], fill=(255, 244, 195, a_core), width=2)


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


def save_decoded_audit(out_webp: Path, audit_png: Path) -> None:
    from PIL import ImageSequence
    im = Image.open(out_webp)
    fr = [np.array(f.convert("RGB")) for f in ImageSequence.Iterator(im)]
    n = len(fr)
    picks = [
        ("f000 base", fr[0]),
        ("blink apex", fr[int(round(0.58 / LOOP_SEC * n)) % n]),
        ("Act II lightning", fr[int(round(2.15 / LOOP_SEC * n)) % n]),
        ("Act III ^ ^ smile", fr[int(round(4.25 / LOOP_SEC * n)) % n]),
        ("seam last", fr[-1]),
    ]
    hero = Image.new("RGB", (320 * 5 + 16, 224), (16, 14, 28))
    dr = ImageDraw.Draw(hero)
    for i, (lbl, arr) in enumerate(picks):
        hero.paste(Image.fromarray(arr).resize((320, 200), Image.Resampling.LANCZOS), (i * 324, 22))
        dr.text((i * 324 + 6, 5), lbl, fill=(242, 232, 250))

    x0, x1, y0, y1 = ROI
    zoom = Image.new("RGB", (320 * 5 + 16, 300), (12, 10, 22))
    for i, (_, arr) in enumerate(picks):
        zoom.paste(Image.fromarray(arr[y0:y1, x0:x1]).resize((320, 290), Image.Resampling.LANCZOS), (i * 324, 8))

    sheet = Image.new("RGB", (hero.width, hero.height + zoom.height + 8), (8, 7, 16))
    sheet.paste(hero, (0, 0))
    sheet.paste(zoom, (0, hero.height + 8))
    audit_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(audit_png)
    d_seam = float(np.abs(fr[-1].astype(float) - fr[0].astype(float)).mean())
    print(f"[AUDIT] decoded frames={n}, size={im.size}, seam_mae={d_seam:.2f} -> {audit_png}")


def build(audit_png: Path | None = None) -> dict:
    rng = np.random.default_rng(18)
    base_raw = np.array(Image.open(ASSETS / "18-crimson-torii-base.jpg").convert("RGB"))
    assert base_raw.shape == (H, W, 3)

    fg_rgb, fg_alpha, bg_rgb = extract_fg_bg_two_stage(base_raw)
    fg_sharp = sharpen_luma_fg(fg_rgb, fg_alpha, amount=0.16)

    x0, x1, y0, y1 = ROI
    rh, rw = y1 - y0, x1 - x0
    roi_base = fg_sharp[y0:y1, x0:x1].copy()

    # Tight inner face oval mask strictly clamped above chin outline (y_chin = 195 -> roi_y = 145)
    inner_face = np.zeros((rh, rw), dtype=np.float32)
    cv2.ellipse(inner_face, (110, 112), (38, 31), 0, 0, 360, 1.0, -1)
    inner_face[142:, :] = 0.0
    inner_face = cv2.GaussianBlur(inner_face, (0, 0), 5.5)

    def load_kf(name: str) -> np.ndarray:
        arr = np.array(Image.open(KF_DIR / name).convert("RGB")).astype(np.float32)
        return align_roi_border(arr, roi_base, inner_face)

    kf_bl = load_kf("torii_blink.webp")
    kf_sm = load_kf("torii_smile.webp")

    f_b_bl = compute_dis_flow(roi_base, kf_bl)
    f_bl_b = compute_dis_flow(kf_bl, roi_base)
    f_bl_sm = compute_dis_flow(kf_bl, kf_sm)
    f_sm_bl = compute_dis_flow(kf_sm, kf_bl)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cranium_m = make_cranium_mask(640.0, 134.0, 108.0, 82.0, 208.0, blur=14.0) * fg_alpha
    ear_l_m = make_cone_mask(*EAR_L, 18.0, 12.0, blur=4.5) * fg_alpha
    ear_r_m = make_cone_mask(*EAR_R, 18.0, 12.0, blur=4.5) * fg_alpha
    ahoge_m = make_cone_mask(*AHOGE, 10.0, 9.0, blur=3.5) * fg_alpha
    sleeve_l_m = rect_mask(SLEEVE_L, blur=14.0) * smoothstep(495.0, 420.0, xx) * fg_alpha
    sleeve_r_m = rect_mask(SLEEVE_R, blur=14.0) * smoothstep(785.0, 860.0, xx) * fg_alpha
    hair_l_m = rect_mask(HAIR_L, blur=12.0) * smoothstep(565.0, 515.0, xx) * fg_alpha
    hair_r_m = rect_mask(HAIR_R, blur=12.0) * smoothstep(715.0, 765.0, xx) * fg_alpha
    skirt_m = rect_mask(SKIRT_HEM, blur=16.0) * smoothstep(372.0, 405.0, yy) * fg_alpha
    torso_m = rect_mask((510, 210, 770, 520), blur=22.0) * fg_alpha

    rim_l = build_rim_mask(fg_alpha, side="left", width_px=3.0)
    rim_r = build_rim_mask(fg_alpha, side="right", width_px=3.0)
    face_clear = 1.0 - rect_mask((575, 100, 705, 205), blur=16.0) * 0.90

    # Procedural lanterns (strictly left & right flanking sky zones)
    lanterns = []
    for i in range(22):
        zx0, zy0, zx1, zy1 = LANTERN_ZONES[i % 2]
        lanterns.append((
            float(rng.uniform(zx0, zx1)),
            float(rng.uniform(0.0, 1.0)),
            float(rng.uniform(5.5, 10.5)),
            float(rng.uniform(0.0, 2.0 * math.pi)),
            float(zy0), float(zy1),
        ))

    # Swirling crimson sakura storm petals
    petals = [
        (float(rng.uniform(20, 1260)), float(rng.uniform(0, 740)), float(rng.uniform(4.5, 8.8)),
         float(rng.uniform(0, 2 * math.pi)), float(rng.uniform(0, 360)),
         (255.0, 118.0, 158.0) if i % 3 == 0 else ((255.0, 168.0, 196.0) if i % 3 == 1 else (238.0, 72.0, 112.0)))
        for i in range(26)
    ]

    # Storm-lit wave reflection glints
    wave_pts = [
        (float(rng.uniform(40, 1240)), float(rng.uniform(WAVE_Y_RANGE[0], WAVE_Y_RANGE[1])),
         float(rng.uniform(10, 26)), float(rng.uniform(0, 2 * math.pi)), int(rng.integers(1, 4)))
        for _ in range(30)
    ]

    # Subtle native iris masks (soft pigment glow boost ONLY during lightning peak — zero stamped dots!)
    iris_m = np.zeros((H, W), dtype=np.float32)
    cv2.ellipse(iris_m, (int(EYE_L[0]), int(EYE_L[1]) + 1), (9, 10), 0, 0, 360, 1.0, -1)
    cv2.ellipse(iris_m, (int(EYE_R[0]), int(EYE_R[1]) + 1), (9, 10), 0, 0, 360, 1.0, -1)
    iris_m = cv2.GaussianBlur(iris_m, (0, 0), 3.0)

    blush_m = np.zeros((H, W), dtype=np.float32)
    cv2.ellipse(blush_m, (606, 167), (10, 5), 0, 0, 360, 1.0, -1)
    cv2.ellipse(blush_m, (674, 167), (10, 5), 0, 0, 360, 1.0, -1)
    blush_m = cv2.GaussianBlur(blush_m, (0, 0), 4.5)

    def eval_expression(t: float) -> np.ndarray:
        # Act I blink (0.40..0.78)
        if 0.40 <= t < 0.78:
            if t < 0.54:
                u = float(smoothstep(0.40, 0.54, t))
            elif t <= 0.64:
                return kf_bl
            else:
                u = float(smoothstep(0.78, 0.64, t))
            if u >= 0.92:
                return kf_bl
            if u >= 0.68:
                su = float(smoothstep(0.68, 0.92, u))
                return morph_roi(roi_base, kf_bl, f_b_bl, f_bl_b, u) * (1.0 - su) + kf_bl * su
            return morph_roi(roi_base, kf_bl, f_b_bl, f_bl_b, u)
        # Act III ^ ^ smile transition (3.15..3.40) -> hold (3.40..5.20) -> return (5.20..5.85)
        if 3.15 <= t < 3.40:
            u = float(smoothstep(3.15, 3.40, t))
            return kf_bl if u >= 0.92 else morph_roi(roi_base, kf_bl, f_b_bl, f_bl_b, u)
        if 3.40 <= t < 3.68:
            u = float(smoothstep(3.40, 3.68, t))
            return morph_roi(kf_bl, kf_sm, f_bl_sm, f_sm_bl, u)
        if 3.68 <= t < 5.20:
            return kf_sm
        if 5.20 <= t < 5.48:
            u = float(smoothstep(5.20, 5.48, t))
            return kf_bl if u >= 0.92 else morph_roi(kf_sm, kf_bl, f_sm_bl, f_bl_sm, u)
        if 5.48 <= t < 5.82:
            u = float(smoothstep(5.48, 5.82, t))
            return morph_roi(kf_bl, roi_base, f_bl_b, f_b_bl, u)
        return roi_base

    n_frames = 144
    char_bbox = (290, 35, 990, 785)
    frames: list[np.ndarray] = []

    for fi in range(n_frames):
        t = fi / 24.0
        omega = 2.0 * math.pi * t / LOOP_SEC

        # Lightning pulses (Act II peak + distant Act III shimmer)
        bolt_main = bump_env(t, 1.75, 2.55, 0.08, 0.42) * (0.68 + 0.32 * math.sin((t - 1.75) * 28.0))
        bolt_echo = bump_env(t, 4.45, 4.95, 0.08, 0.30) * 0.45
        lightning = max(bolt_main, bolt_echo)

        act2 = bump_env(t, 1.45, 3.15, 0.45, 0.45)
        act3 = bump_env(t, 3.40, 5.25, 0.45, 0.55)

        char_src = fg_sharp.copy()
        expr_roi = eval_expression(t)
        char_src[y0:y1, x0:x1] = (
            char_src[y0:y1, x0:x1] * (1.0 - inner_face[..., None])
            + expr_roi * inner_face[..., None]
        )
        # Subtle real-iris brightness pulse during Act II lightning & warm rosy cheek blush
        if act2 > 0.01:
            boost = (iris_m * (0.14 * act2 + 0.14 * lightning))[..., None]
            char_src = np.clip(char_src + char_src * boost, 0, 255)
        blush_s = 0.16 * act2 + 0.24 * act3
        if blush_s > 0.01:
            bm = (blush_m * blush_s)[..., None]
            char_src = np.clip(char_src * (1.0 - bm) + np.array([255.0, 128.0, 152.0])[None, None, :] * bm, 0, 255)

        # Periodic Live2D levitation + storm-wind waves
        float_y = math.sin(omega) * 3.0
        breath = math.sin(omega * 2.0) * 1.1
        head_deg = -2.0 * act2 + 2.2 * act3 + 0.45 * math.sin(omega)
        ear_l_deg = -4.0 * (piku_twitch(t, 1.78) + 0.85 * piku_twitch(t, 3.72)) + 0.8 * math.sin(omega)
        ear_r_deg = 4.0 * (piku_twitch(t, 1.81) + 0.85 * piku_twitch(t, 3.75)) - 0.8 * math.sin(omega)
        ahoge_deg = 6.0 * math.sin(omega * 2.0) * (0.5 + 0.5 * (act2 + act3))

        dx = np.zeros((H, W), dtype=np.float32)
        dy = np.zeros((H, W), dtype=np.float32)
        dy -= float_y * fg_alpha + breath * torso_m

        hdx, hdy = rot_disp(HEAD_PIVOT[0], HEAD_PIVOT[1], head_deg, cranium_m, xx, yy)
        dx += hdx; dy += hdy
        edx, edy = rot_disp(EAR_L[0], EAR_L[1], ear_l_deg, ear_l_m, xx, yy)
        dx += edx; dy += edy
        edx, edy = rot_disp(EAR_R[0], EAR_R[1], ear_r_deg, ear_r_m, xx, yy)
        dx += edx; dy += edy
        adx, ady = rot_disp(AHOGE[0], AHOGE[1], ahoge_deg, ahoge_m, xx, yy)
        dx += adx; dy += ady

        # Storm wind outward ripples on sleeves, outer hair, and skirt hem
        wind_amp = 1.0 + 0.45 * lightning
        dy += 3.2 * wind_amp * np.sin(omega * 2.0 - xx * 0.035) * sleeve_l_m
        dy += 3.2 * wind_amp * np.sin(omega * 2.0 + xx * 0.035 + 0.5) * sleeve_r_m
        dx += 2.8 * wind_amp * np.sin(omega * 2.0 - yy * 0.032) * hair_l_m
        dx += 2.8 * wind_amp * np.sin(omega * 2.0 - yy * 0.032 + 0.6) * hair_r_m
        dx += 2.6 * np.sin(omega * 2.0 + yy * 0.045) * skirt_m

        char_w = apply_bbox_warp(char_src, dx, dy, char_bbox)
        alpha_w = np.clip(apply_bbox_warp(fg_alpha, dx, dy, char_bbox), 0.0, 1.0)
        frame = bg_rgb * (1.0 - alpha_w[..., None]) + char_w * alpha_w[..., None]

        # Dual-tone violet-gold silhouette rim-lighting synced to lightning bolts
        rim_s_l = 0.14 + 0.28 * lightning
        rim_s_r = 0.14 + 0.24 * lightning + 0.04 * math.sin(omega * 2.0)
        frame = apply_rim(frame, rim_l, (198.0, 138.0, 255.0), rim_s_l)
        frame = apply_rim(frame, rim_r, (255.0, 206.0, 118.0), rim_s_r)

        # Breathing golden halo pulses on all 10 orbiting ofuda talismans
        for idx_o, (ox, oy) in enumerate(OFUDA_CENTERS):
            opulse = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(omega * 2.0 + idx_o * 0.7))
            add_radial_glow(frame, ox, oy, 18.0, 24.0, (255.0, 208.0, 96.0), 0.18 * opulse + 0.12 * lightning)

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)

        # Twin violet-gold lightning arcs
        draw_lightning_bolt(frame, dr, LIGHTNING_L, lightning, color_outer=(188.0, 118.0, 255.0))
        draw_lightning_bolt(frame, dr, LIGHTNING_R, lightning, color_outer=(255.0, 198.0, 115.0))

        # Rising warm amber sky lanterns in left/right flanks
        for lx0, ph_u, lr, sway_ph, zy0, zy1 in lanterns:
            prog = (t / LOOP_SEC + ph_u) % 1.0
            ly = zy1 - prog * (zy1 - zy0)
            lx = lx0 + 10.0 * math.sin(omega + sway_ph)
            fade_l = math.sin(prog * math.pi)
            glow_l = 0.24 * fade_l * (0.8 + 0.2 * math.sin(omega * 2.0 + sway_ph))
            add_radial_glow(frame, lx, ly, lr * 1.9, lr * 2.2, (255.0, 178.0, 72.0), glow_l)
            dr.rounded_rectangle(
                (lx - lr * 0.42, ly - lr * 0.58, lx + lr * 0.42, ly + lr * 0.58),
                radius=2,
                fill=(255, 224, 146, int(195 * fade_l)),
            )

        # Orbiting golden star sparks near talismans
        for idx_o, (ox, oy) in enumerate(OFUDA_CENTERS):
            sp_tw = (0.5 + 0.5 * math.sin(omega * 2.0 + idx_o * 1.3)) ** 2
            if sp_tw > 0.35:
                draw_star4(dr, ox + 10.0 * math.sin(omega + idx_o), oy - 10.0 * sp_tw, 5.5 * sp_tw, (255, 232, 145, int(205 * sp_tw)))

        # Swirling fiery crimson sakura storm petals (dimmed over face & fish hairpins!)
        for px0, py0, pr, ph, rot0, pcol in petals:
            prog = ((t / LOOP_SEC) + ph / (2.0 * math.pi)) % 1.0
            px = (px0 + 190.0 * prog + 28.0 * math.sin(omega * 2.0 + ph)) % W
            py = (py0 - 210.0 * prog) % 740.0
            ang = math.radians(rot0 + prog * 360.0)
            fc = float(face_clear[min(H - 1, int(py)), min(W - 1, int(px))])
            fade_e = math.sin(prog * math.pi)
            al = int(192 * fade_e * fc)
            if al > 12:
                pts = []
                for k in range(8):
                    ca = k * math.pi / 4.0
                    lx, ly = pr * 1.2 * math.cos(ca), pr * 0.56 * math.sin(ca)
                    pts.append((px + lx * math.cos(ang) - ly * math.sin(ang),
                                py + lx * math.sin(ang) + ly * math.cos(ang)))
                dr.polygon(pts, fill=(int(pcol[0]), int(pcol[1]), int(pcol[2]), al))

        # Storm-lit ocean wave glints
        for wx, wy, wlen, ph, freq in wave_pts:
            tw = 0.5 + 0.5 * math.sin(omega * freq + ph)
            if tw < 0.35:
                continue
            vis = (tw - 0.35) / 0.65
            col = (255, 196, 128, int(135 * vis)) if int(wx) % 2 == 0 else (208, 165, 255, int(120 * vis))
            dr.line([(wx - wlen * 0.5 * vis, wy), (wx + wlen * 0.5 * vis, wy)], fill=col, width=2)

        ov_arr = np.array(ov, dtype=np.float32)
        ov_a = ov_arr[..., 3:4] / 255.0
        frame = frame * (1.0 - ov_a) + ov_arr[..., :3] * ov_a
        frames.append(np.clip(frame, 0, 255).astype(np.uint8))

    seam_mae = float(np.abs(frames[-1].astype(float) - frames[0].astype(float)).mean())
    print(f"[TORII] rendered {len(frames)} frames, raw seam MAE={seam_mae:.2f}")
    out_webp = ASSETS / "18-crimson-torii-home.webp"
    fps, q, mib, n_used = encode_webp_ladder(frames, out_webp)
    print(f"[TORII] SAVED {out_webp.name}: {mib:.2f} MiB ({n_used}f @ {fps}fps q={q})")
    if audit_png is not None:
        save_decoded_audit(out_webp, audit_png)
    return {"fps": fps, "q": q, "frames": n_used, "mib": round(mib, 2), "seam_mae": round(seam_mae, 2)}


def main() -> int:
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--audit-out", type=Path, default=None)
    args = p.parse_args()
    print("DONE:", build(args.audit_out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
