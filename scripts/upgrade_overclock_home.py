#!/usr/bin/env python3
"""Composite 04-overclock-home.webp onto a full-bleed animated cosmic stage (1280x720, <=3.85 MiB).

Uses an existing 04-overclock-home.webp (which has 3 cropped patches over solid #0B0E1A)
and bridges the empty margins with a seamless animated nebula, tilted orbital rings,
perspective horizon grid, twinkling starfield, and gently pulsing light rays.
"""

import argparse
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageSequence

ROOT = Path(__file__).resolve().parent.parent
MAX_WEBP_BYTES = 4 * 1024 * 1024
TARGET_WEBP_BYTES = int(3.85 * 1024 * 1024)

W, H = 1280, 720
BG_RGB = np.array([11.0, 14.0, 26.0], dtype=np.float32)


def make_base_backdrop() -> tuple[np.ndarray, np.ndarray, list[tuple]]:
    """Precompute static cosmic nebula + deterministic stars + grid params."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = xx / W
    ny = yy / H

    base = np.zeros((H, W, 3), dtype=np.float32)
    base[..., 0] = 10.0 + 18.0 * (1.0 - ny) ** 1.4
    base[..., 1] = 13.0 + 16.0 * (1.0 - ny) ** 1.2
    base[..., 2] = 28.0 + 36.0 * (1.0 - np.abs(nx - 0.5) * 1.4).clip(0, 1) * (1.0 - ny * 0.45)

    # Rich multi-lobe nebula clouds bridging EQ (left), chibi vortex (center), and vinyl (right)
    # Keep hero core slightly darker navy so dark-backed chibi/vinyl blend seamlessly with zero oval cutout
    lobes = [
        (0.50, 0.34, 0.48, 0.40, np.array([54.0, 62.0, 152.0]), 0.38),   # smooth indigo hero aura
        (0.20, 0.50, 0.28, 0.32, np.array([48.0, 162.0, 224.0]), 0.26),  # cyan glow behind EQ
        (0.84, 0.38, 0.28, 0.34, np.array([216.0, 68.0, 148.0]), 0.28),  # magenta glow behind vinyl
        (0.50, 0.88, 0.62, 0.32, np.array([104.0, 52.0, 212.0]), 0.24),  # deep violet floor glow
        (0.08, 0.14, 0.24, 0.24, np.array([76.0, 88.0, 210.0]), 0.22),   # top-left nebula fill
        (0.92, 0.10, 0.24, 0.24, np.array([170.0, 128.0, 238.0]), 0.22), # top-right nebula fill
    ]
    for cx, cy, rx, ry, col, strength in lobes:
        d2 = ((nx - cx) / rx) ** 2 + ((ny - cy) / ry) ** 2
        g = np.exp(-d2 * 1.8) * strength
        base += g[..., None] * col[None, None, :]

    # Subtle radial light sweep mask centered on chibi (x=640, y=245)
    dx = xx - 640.0
    dy = yy - 245.0
    ang = np.arctan2(dy, dx)
    rad = np.hypot(dx, dy) / 760.0
    rays = (0.5 + 0.5 * np.cos(ang * 10.0)) ** 3 * np.exp(-rad * 1.6) * (1.0 - np.exp(-rad * 5.0))

    rng = np.random.default_rng(42026)
    stars = []
    for _ in range(110):
        sx = float(rng.uniform(12, W - 12))
        sy = float(rng.uniform(12, H - 12))
        sr = float(rng.choice([1.0, 1.4, 1.8, 2.5, 3.2], p=[0.42, 0.28, 0.15, 0.10, 0.05]))
        phase = float(rng.uniform(0, 2 * math.pi))
        speed = int(rng.choice([1, 2]))
        col = rng.choice(["#E8ECF8", "#7DD3FC", "#C49BFF", "#FF66A8", "#F2C96B"])
        sparkle = sr >= 2.4
        stars.append((sx, sy, sr, phase, speed, col, sparkle))

    return np.clip(base, 0, 255), rays.astype(np.float32), stars


def hex_rgba(h: str, a: int) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def draw_star4(draw: ImageDraw.ImageDraw, x: float, y: float, r: float, color: tuple[int, int, int, int]) -> None:
    pts = [
        (x, y - r * 2.1),
        (x + r * 0.45, y - r * 0.45),
        (x + r * 2.1, y),
        (x + r * 0.45, y + r * 0.45),
        (x, y + r * 2.1),
        (x - r * 0.45, y + r * 0.45),
        (x - r * 2.1, y),
        (x - r * 0.45, y - r * 0.45),
    ]
    draw.polygon(pts, fill=color)


def build_animated_stage(base: np.ndarray, rays: np.ndarray, stars: list[tuple], phase: float) -> Image.Image:
    """Render one animated full-bleed cosmic frame (0 <= phase < 1)."""
    t = phase * 2.0 * math.pi
    pulse = 0.5 + 0.5 * math.sin(t * 2.0)

    # Breathing nebula + subtle rotating ray shimmer
    frame = base * (0.94 + 0.08 * math.sin(t))
    ray_tint = np.array([125.0, 211.0, 252.0], dtype=np.float32) * (0.5 + 0.5 * math.sin(t)) + \
               np.array([255.0, 102.0, 168.0], dtype=np.float32) * (0.5 - 0.5 * math.sin(t))
    frame += (rays * (0.045 + 0.025 * pulse))[..., None] * ray_tint[None, None, :]

    img = Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # Perspective cyber-grid on the lower half (y=462..720) flowing forward beneath chibi/EQ
    horizon_y = 462
    vp_x = W // 2
    for i in range(-12, 13):
        bot_x = vp_x + i * 115
        d.line([(vp_x + i * 18, horizon_y), (bot_x, H)], fill=(96, 125, 255, 26), width=1)
    n_h = 8
    for k in range(n_h):
        u = (k + phase) / n_h
        gy = horizon_y + (H - horizon_y) * (u ** 2.15)
        alpha = int(12 + 46 * u * (1.0 - 0.35 * max(0.0, u - 0.7) / 0.3))
        d.line([(0, gy), (W, gy)], fill=(125, 211, 252, alpha), width=1)
    # Glowing horizon seam bridging EQ -> chibi -> vinyl
    d.line([(0, horizon_y), (W, horizon_y)], fill=(196, 155, 255, int(48 + 20 * pulse)), width=2)

    # Wide panoramic orbital ellipses bridging the whole 1280px canvas
    d.ellipse([60, 118, 1220, 560], outline=(130, 148, 255, 42), width=2)
    d.ellipse([-120, 165, 1400, 625], outline=(255, 102, 168, 28), width=1)
    # Orbiting glowing beads along the main ellipse (2 beads, opposite sides)
    for b_idx, b_col in enumerate(["#7DD3FC", "#FF66A8"]):
        ang = t + b_idx * math.pi
        bx = 640.0 + 580.0 * math.cos(ang)
        by = 339.0 + 221.0 * math.sin(ang)
        d.ellipse([bx - 12, by - 12, bx + 12, by + 12], fill=hex_rgba(b_col, 42))
        d.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=hex_rgba("#FFFFFF", 220))

    # Subtle edge equalizer/signal brackets at far corners
    bar_c = (125, 211, 252, int(45 + 30 * pulse))
    d.line([(20, 26), (110, 26)], fill=bar_c, width=2)
    d.line([(20, 26), (20, 96)], fill=bar_c, width=2)
    d.line([(W - 20, 26), (W - 110, 26)], fill=(255, 102, 168, int(45 + 30 * pulse)), width=2)
    d.line([(W - 20, 26), (W - 20, 96)], fill=(255, 102, 168, int(45 + 30 * pulse)), width=2)

    # Twinkling stars across the entire frame
    for sx, sy, sr, ph, speed, col, sparkle in stars:
        tw = 0.30 + 0.70 * (0.5 + 0.5 * math.sin(t * speed + ph))
        a = int(min(235, tw * (210 if sparkle else 165)))
        if sparkle:
            draw_star4(d, sx, sy, sr * (0.85 + 0.35 * tw), hex_rgba(col, a))
        else:
            d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=hex_rgba(col, a))

    # Occasional subtle ambient rising bokeh specks along outer columns
    for i in range(14):
        ox = (i * 97 + 40) % W
        oy = (H - ((i * 53 + phase * H) % H))
        if 340 < ox < 940 and 80 < oy < 440:
            continue
        r = 1.6 + (i % 3) * 0.9
        c = "#7DD3FC" if i % 3 == 0 else ("#FF66A8" if i % 3 == 1 else "#C49BFF")
        d.ellipse([ox - r, oy - r, ox + r, oy + r], fill=hex_rgba(c, 90))

    return Image.alpha_composite(img, overlay)


def make_soft_ellipse_alpha(w: int, h: int, inner: float = 0.62) -> np.ndarray:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - (w - 1) / 2.0) / (w / 2.0)
    ny = (yy - (h - 1) / 2.0) / (h / 2.0)
    r = np.hypot(nx, ny)
    t = np.clip((1.0 - r) / max(1e-4, 1.0 - inner), 0.0, 1.0)
    return 0.5 * (1.0 - np.cos(np.pi * t))


def make_soft_rect_alpha(w: int, h: int, pad: int = 24) -> np.ndarray:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ax = np.minimum(xx / pad, (w - 1 - xx) / pad).clip(0, 1)
    ay = np.minimum(yy / pad, (h - 1 - yy) / pad).clip(0, 1)
    t = ax * ay
    return 0.5 * (1.0 - np.cos(np.pi * t))


def composite_patch(
    canvas_rgb: np.ndarray,
    patch_rgb: np.ndarray,
    dest_x: int,
    dest_y: int,
    edge_mask: np.ndarray,
    preserve_dark_mask: np.ndarray | None = None,
) -> np.ndarray:
    """Seamlessly blend a dark-backed animated region onto canvas_rgb."""
    ph, pw, _ = patch_rgb.shape
    x0, y0 = max(0, dest_x), max(0, dest_y)
    x1, y1 = min(W, dest_x + pw), min(H, dest_y + ph)
    if x1 <= x0 or y1 <= y0:
        return canvas_rgb
    sx0, sy0 = x0 - dest_x, y0 - dest_y
    sx1, sy1 = sx0 + (x1 - x0), sy0 + (y1 - y0)

    src = patch_rgb[sy0:sy1, sx0:sx1].astype(np.float32)
    dst = canvas_rgb[y0:y1, x0:x1]
    em = edge_mask[sy0:sy1, sx0:sx1]

    # Suppress faint baked-in source macro-blocks around #0B0E1A while keeping vivid stars/fireworks/chibi
    delta = np.maximum(0.0, src - BG_RGB[None, None, :])
    lum_alpha = np.clip((delta.max(axis=2) - 15.0) / 30.0, 0.0, 1.0)
    em3 = em[..., None]
    screen = 255.0 - (255.0 - dst) * (255.0 - delta * lum_alpha[..., None]) / 255.0
    if preserve_dark_mask is not None:
        # Only protect truly dark interior pixels (strictly inside vinyl center)
        lum_alpha = np.maximum(lum_alpha, preserve_dark_mask[sy0:sy1, sx0:sx1])
    alpha = (lum_alpha * em)[..., None]
    blended = src * alpha + screen * (1.0 - alpha)
    out = blended * em3 + dst * (1.0 - em3)
    if preserve_dark_mask is not None:
        core = (preserve_dark_mask[sy0:sy1, sx0:sx1] * em)[..., None]
        out = out * core + np.maximum(dst, out) * (1.0 - core)
    else:
        out = np.maximum(dst, out)

    result = canvas_rgb.copy()
    result[y0:y1, x0:x1] = np.clip(out, 0, 255)
    return result


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Upgrade 04-overclock-home.webp to a full-bleed cosmic stage.")
    p.add_argument("--input", required=True, type=Path, help="Original 04-overclock-home.webp")
    p.add_argument("--output", default=ROOT / "assets" / "04-overclock-home.webp", type=Path)
    p.add_argument("--static-output", default=ROOT / "assets" / "04-overclock-home-static.webp", type=Path)
    return p.parse_args()


def main() -> None:
    args = parse_args()
    src_im = Image.open(args.input.expanduser().resolve())
    frames_orig = [f.convert("RGB") for f in ImageSequence.Iterator(src_im)]
    print(f"Loaded {len(frames_orig)} frames from {args.input}")

    base, rays, stars = make_base_backdrop()

    # Scale patches up slightly so hero, vinyl, and EQ fill the 1280x720 stage harmoniously
    c_box = (275, 25, 965, 455)   # 690x430 center vortex + chibi + fireworks
    v_box = (960, 145, 1265, 465) # 305x320 vinyl
    e_box = (18, 338, 260, 458)   # 242x120 eq

    c_size = (812, 506)   # ~1.18x larger hero, placed x=234, y=0 (fills upper 70% right above fade!)
    v_size = (318, 334)   # slightly larger vinyl, placed x=952, y=132
    e_size = (270, 134)   # slightly larger EQ, placed x=20, y=312

    c_em = make_soft_ellipse_alpha(c_size[0], c_size[1], inner=0.58)
    # Do NOT stamp a dark oval around chibi: luminance-key cleanly lets nebula shine right behind her!
    c_core_full = None

    v_em = make_soft_ellipse_alpha(v_size[0], v_size[1], inner=0.64)
    v_core = make_soft_ellipse_alpha(v_size[0] - 92, v_size[1] - 108, inner=0.80)
    v_core_full = np.zeros((v_size[1], v_size[0]), dtype=np.float32)
    vy0 = (v_size[1] - v_core.shape[0]) // 2
    vx0 = (v_size[0] - v_core.shape[1]) // 2
    v_core_full[vy0 : vy0 + v_core.shape[0], vx0 : vx0 + v_core.shape[1]] = v_core

    e_em = make_soft_rect_alpha(e_size[0], e_size[1], pad=22)

    ladder = [
        (112, 16, 1280, 720, 82),
        (96, 14, 1280, 720, 80),
        (84, 12, 1280, 720, 78),
        (72, 11, 1280, 720, 74),
        (72, 11, 1024, 576, 76),
    ]

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found on PATH")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for n_out, fps, ow, oh, q in ladder:
            fdir = tmp / f"run_{n_out}_{ow}_{q}"
            fdir.mkdir(parents=True, exist_ok=True)
            for i in range(n_out):
                phase = i / n_out
                src_idx = int(round(phase * (len(frames_orig) - 1)))
                orig = frames_orig[src_idx]

                stage = build_animated_stage(base, rays, stars, phase).convert("RGB")
                canvas = np.array(stage, dtype=np.float32)

                c_p = np.array(orig.crop(c_box).resize(c_size, Image.Resampling.LANCZOS), dtype=np.float32)
                v_p = np.array(orig.crop(v_box).resize(v_size, Image.Resampling.LANCZOS), dtype=np.float32)
                e_p = np.array(orig.crop(e_box).resize(e_size, Image.Resampling.LANCZOS), dtype=np.float32)

                canvas = composite_patch(canvas, c_p, 234, 0, c_em, c_core_full)
                canvas = composite_patch(canvas, v_p, 952, 132, v_em, v_core_full)
                canvas = composite_patch(canvas, e_p, 20, 312, e_em, None)

                out_im = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGB")
                if (ow, oh) != (W, H):
                    out_im = out_im.resize((ow, oh), Image.Resampling.LANCZOS)
                out_im.save(fdir / f"f_{i:03d}.png")

            cand = tmp / f"04_{n_out}_{ow}_{q}.webp"
            subprocess.run([
                ffmpeg, "-y", "-v", "error",
                "-framerate", str(fps), "-i", str(fdir / "f_%03d.png"),
                "-c:v", "libwebp_anim", "-loop", "0", "-pix_fmt", "yuv420p",
                "-q:v", str(q), "-compression_level", "4", str(cand),
            ], check=True)
            sz = cand.stat().st_size
            print(f"  04-fullbleed candidate {ow}x{oh} {n_out}f@{fps}fps q={q}: {sz / 1024 / 1024:.2f} MiB")
            if sz <= TARGET_WEBP_BYTES and sz <= MAX_WEBP_BYTES:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(cand, args.output)
                # Extract frame 1 still WebP
                subprocess.run([
                    "webpmux", "-get", "frame", "1", str(args.output), "-o", str(args.static_output)
                ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                print(f"WROTE {args.output} ({sz} B) and {args.static_output} ({args.static_output.stat().st_size} B)")
                return

    raise RuntimeError("Could not fit full-bleed 04-overclock-home.webp under 3.85 MiB")


if __name__ == "__main__":
    main()
