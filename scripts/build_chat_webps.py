#!/usr/bin/env python3
"""Build 5 cute, transparent, viewport-safe Animated WebP chat companions (1024x960, <=3.85 MiB).

Why 1024x960 (1.07:1) with mascot at x=71%..93%, y=55%..80%:
- Antigravity renders `wallpapers.chat` with `object-cover` centered across panes ranging from
  narrow side-panel splits (~0.8:1) to wide 16:9 monitors (1.78:1).
- On a 16:9 wide pane, `object-cover` crops only y<20% and y>80%; on a 0.8:1 narrow pane, it
  crops only x<12% and x>88%. Keeping the companion inside x=71%..93%, y=55%..80% keeps it
  unmistakably visible beside/above the right shoulder of the chat composer across every layout.
- Central reading column x=180..700, y=80..860 is strictly asserted alpha == 0.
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
ASSETS_DIR = ROOT / "assets"

CW, CH = 1024, 960
MAX_WEBP_BYTES = 4 * 1024 * 1024
TARGET_WEBP_BYTES = int(3.85 * 1024 * 1024)
OC_BG = np.array([11.0, 14.0, 26.0], dtype=np.float32)


def hex_rgba(h: str, a: int) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), max(0, min(255, int(a))))


def draw_star4(draw: ImageDraw.ImageDraw, x: float, y: float, r: float, color: tuple[int, int, int, int]) -> None:
    pts = [
        (x, y - r * 2.1),
        (x + r * 0.44, y - r * 0.44),
        (x + r * 2.1, y),
        (x + r * 0.44, y + r * 0.44),
        (x, y + r * 2.1),
        (x - r * 0.44, y + r * 0.44),
        (x - r * 2.1, y),
        (x - r * 0.44, y - r * 0.44),
    ]
    draw.polygon(pts, fill=color)


def draw_heart(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float, color: tuple[int, int, int, int]) -> None:
    r = size * 0.36
    draw.ellipse([cx - r * 1.65, cy - r * 1.2, cx + r * 0.15, cy + r * 0.6], fill=color)
    draw.ellipse([cx - r * 0.15, cy - r * 1.2, cx + r * 1.65, cy + r * 0.6], fill=color)
    draw.polygon([(cx - r * 1.5, cy + r * 0.05), (cx + r * 1.5, cy + r * 0.05), (cx, cy + r * 2.05)], fill=color)


def circle_mask(size: int, feather: int = 3) -> Image.Image:
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([feather, feather, size - feather - 1, size - feather - 1], fill=255)
    if feather > 1:
        m = m.filter(ImageFilter.GaussianBlur(radius=feather * 0.5))
    return m


def scale_alpha(img: Image.Image, factor: float) -> Image.Image:
    arr = np.array(img, dtype=np.float32)
    arr[..., 3] = np.clip(arr[..., 3] * factor, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")


def assert_center_clear(img: Image.Image, label: str) -> None:
    arr = np.array(img)
    center = arr[80:860, 180:700, 3]
    mx = int(center.max())
    assert mx == 0, f"{label}: central reading zone leaked alpha={mx}!"


def encode_rgba_frames(frames_dir: Path, fps: int, out_path: Path, q_ladder: tuple[int, ...] = (84, 76, 68, 60)) -> int:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found on PATH")
    with tempfile.TemporaryDirectory() as td:
        for q in q_ladder:
            cand = Path(td) / f"cand_q{q}.webp"
            subprocess.run([
                ffmpeg, "-y", "-v", "error",
                "-framerate", str(fps),
                "-i", str(frames_dir / "f_%03d.png"),
                "-c:v", "libwebp_anim",
                "-loop", "0",
                "-pix_fmt", "yuva420p",
                "-q:v", str(q),
                "-compression_level", "4",
                str(cand),
            ], check=True)
            sz = cand.stat().st_size
            print(f"  {out_path.name} @{fps}fps q={q}: {sz / 1024:.1f} KiB")
            if sz <= TARGET_WEBP_BYTES and sz <= MAX_WEBP_BYTES:
                out_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(cand, out_path)
                return sz
    raise RuntimeError(f"{out_path.name} exceeded size budget at all quality levels")


def extract_video_frames(video: Path, start: float, end: float, fps: int, crop_spec: tuple[int, int, int, int], out_size: int) -> list[Image.Image]:
    ffmpeg = shutil.which("ffmpeg")
    x, y, w, h = crop_spec
    raw = subprocess.check_output([
        ffmpeg, "-v", "error",
        "-ss", str(start), "-to", str(end),
        "-i", str(video),
        "-vf", f"fps={fps},crop={w}:{h}:{x}:{y},scale={out_size}:{out_size}:flags=lanczos,format=rgb24",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ])
    arr = np.frombuffer(raw, dtype=np.uint8).reshape(-1, out_size, out_size, 3)
    return [Image.fromarray(f, mode="RGB").convert("RGBA") for f in arr]


def draw_dashed_ring(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, n_seg: int, duty: float, rot_deg: float, width: int, color: tuple[int, int, int, int]) -> None:
    step = 360.0 / n_seg
    bbox = [cx - r, cy - r, cx + r, cy + r]
    for i in range(n_seg):
        a0 = rot_deg + i * step
        a1 = a0 + step * duty
        draw.arc(bbox, start=a0, end=a1, fill=color, width=width)


def build_01_hologram_chat(out_path: Path) -> None:
    print("Building 01-hologram-chat.webp...")
    portrait_src = Image.open(ASSETS_DIR / "gemini-night.png").convert("RGBA")
    pw, ph = portrait_src.size
    crop_box = (int(pw * 0.14), int(ph * 0.03), int(pw * 0.86), int(ph * 0.57))
    pod_size = 156
    face = portrait_src.crop(crop_box).resize((pod_size, pod_size), Image.Resampling.LANCZOS)
    cmask = circle_mask(pod_size, feather=3)

    pod_bg = Image.new("RGBA", (pod_size, pod_size), (0, 0, 0, 0))
    ImageDraw.Draw(pod_bg).ellipse([2, 2, pod_size - 3, pod_size - 3], fill=(16, 22, 46, 240))
    pod_base = Image.alpha_composite(pod_bg, Image.composite(face, Image.new("RGBA", (pod_size, pod_size), (0, 0, 0, 0)), cmask))

    fps = 12
    n_frames = 48
    # Universal viewport-safe zone: x=706..902 (68.9%..88.1%), y=506..740
    cx, base_cy = 804, 608
    eq_colors = ["#7DD3FC", "#7CA2FF", "#8294FF", "#C49BFF", "#FF66A8", "#C49BFF", "#8294FF", "#7CA2FF", "#7DD3FC"]

    with tempfile.TemporaryDirectory() as td:
        fdir = Path(td)
        for i in range(n_frames):
            ph_t = i / n_frames
            t = ph_t * 2.0 * math.pi
            cy = base_cy + 5.5 * math.sin(t)

            canvas = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
            d = ImageDraw.Draw(canvas)

            # Subtle stars strictly outside x=180..700
            for sx, sy, sr, sp, col in [
                (118, 250, 3.0, 0.2, "#7DD3FC"), (95, 510, 2.5, 1.8, "#C49BFF"),
                (130, 710, 2.8, 3.2, "#FF66A8"), (820, 235, 3.2, 0.7, "#7DD3FC"),
                (905, 340, 2.6, 2.4, "#F2C96B"), (860, 445, 2.8, 4.1, "#FF66A8"),
                (755, 495, 2.5, 1.1, "#7DD3FC"), (935, 520, 2.6, 5.0, "#C49BFF"),
            ]:
                tw = 0.28 + 0.72 * (0.5 + 0.5 * math.sin(t + sp))
                draw_star4(d, sx, sy, sr * (0.8 + 0.4 * tw), hex_rgba(col, int(tw * 185)))

            for rr, aa, col in [(98, 30, "#5561E0"), (89, 55, "#7DD3FC")]:
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=hex_rgba(col, aa), width=4)

            pod_frame = pod_base.copy()
            scan_y = int((ph_t * (pod_size + 32)) - 16)
            scan_ov = Image.new("RGBA", (pod_size, pod_size), (0, 0, 0, 0))
            sd = ImageDraw.Draw(scan_ov)
            for dy in range(-10, 11):
                yy = scan_y + dy
                if 0 <= yy < pod_size:
                    a = int(85 * max(0.0, 1.0 - abs(dy) / 11.0))
                    sd.line([(0, yy), (pod_size, yy)], fill=(125, 211, 252, a), width=1)
            pod_frame = Image.alpha_composite(pod_frame, Image.composite(scan_ov, Image.new("RGBA", (pod_size, pod_size), (0, 0, 0, 0)), cmask))
            pod_frame = scale_alpha(pod_frame, 0.88)
            canvas.alpha_composite(pod_frame, (int(cx - pod_size / 2), int(cy - pod_size / 2)))

            draw_dashed_ring(d, cx, cy, 82, 12, 0.55, ph_t * 360.0, 2, hex_rgba("#7DD3FC", 195))
            draw_dashed_ring(d, cx, cy, 90, 6, 0.40, -ph_t * 360.0, 2, hex_rgba("#FF66A8", 175))

            sig_r = 80 + 18 * ph_t
            sig_a = int(145 * (1.0 - ph_t))
            if sig_a > 4:
                d.ellipse([cx - sig_r, cy - sig_r, cx + sig_r, cy + sig_r], outline=hex_rgba("#7DD3FC", sig_a), width=2)

            bx = cx + 86 * math.cos(t - 0.5)
            by = cy + 86 * math.sin(t - 0.5)
            d.ellipse([bx - 6, by - 6, bx + 6, by + 6], fill=hex_rgba("#7DD3FC", 90))
            draw_star4(d, bx, by, 3.6, hex_rgba("#F2C96B", 240))

            # Pulsing cute heart status badge
            hx, hy = cx - 68, cy - 68 - 4 * math.sin(t * 2.0)
            d.ellipse([hx - 15, hy - 15, hx + 15, hy + 15], fill=(18, 22, 41, 215), outline=hex_rgba("#FF66A8", 210), width=2)
            draw_heart(d, hx, hy - 1, 7.8 + 1.4 * math.sin(t * 2.0), hex_rgba("#FF66A8", 245))

            # Dancing 9-bar EQ neatly below pod (inside y<=740)
            eq_y = int(cy + 110)
            for bi, bcol in enumerate(eq_colors):
                bx0 = cx - 49 + bi * 11
                bh = 5 + 15 * (0.5 + 0.5 * math.sin(t * 2.0 + bi * 0.75))
                d.rounded_rectangle([bx0, eq_y - bh, bx0 + 7, eq_y], radius=3, fill=hex_rgba(bcol, 215))

            assert_center_clear(canvas, "01-hologram-chat")
            canvas.save(fdir / f"f_{i:03d}.png")

        encode_rgba_frames(fdir, fps, out_path)


def build_02_twin_theater_chat(out_path: Path) -> None:
    print("Building 02-twin-theater-chat.webp...")
    fps = 12
    n_frames = 72
    stage_cx = 804
    base_cy = 594
    feet_y = 724
    eq_colors = ["#7DD3FC", "#8294FF", "#C49BFF", "#FF66A8", "#F2C96B", "#5CE1B8", "#7DD3FC"]

    with tempfile.TemporaryDirectory() as td:
        fdir = Path(td)
        for i in range(n_frames):
            u = i / n_frames
            t = u * 2.0 * math.pi
            cy = base_cy + 5.0 * math.sin(t)
            canvas = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
            d = ImageDraw.Draw(canvas)

            # Floating pastel pixel particles on outer edges (safe zone y=220..740)
            for px, py, sz, ph_p, col in [
                (118, 640, 5, 0.1, "#7DD3FC"), (96, 480, 5, 0.4, "#FF66A8"),
                (128, 320, 6, 0.7, "#C49BFF"), (895, 290, 5, 0.25, "#F2C96B"),
                (850, 410, 5, 0.65, "#7DD3FC"), (920, 470, 5, 0.9, "#FF66A8"),
            ]:
                v = (u + ph_p) % 1.0
                al = int(160 * math.sin(math.pi * v))
                d.rectangle([px - sz, py - v * 65 - sz, px + sz, py - v * 65 + sz], fill=hex_rgba(col, al))

            # Glowing pixel stage platform (bottom edge of corner ornament)
            d.ellipse([stage_cx - 88, feet_y - 11, stage_cx + 88, feet_y + 16], fill=hex_rgba("#5561E0", 65))
            d.rounded_rectangle([stage_cx - 82, feet_y - 2, stage_cx + 82, feet_y + 5], radius=4, fill=hex_rgba("#7DD3FC", 155))
            d.rounded_rectangle([stage_cx - 58, feet_y + 7, stage_cx + 58, feet_y + 10], radius=2, fill=hex_rgba("#FF66A8", 115))

            # Twin Starlight Holo-Prism & Pixel Code Terminal (no duplicate Q-chibi)
            d.ellipse([stage_cx - 72, cy - 72, stage_cx + 72, cy + 72], fill=(16, 20, 42, 185), outline=hex_rgba("#5561E0", 120), width=2)
            draw_dashed_ring(d, stage_cx, cy, 68, 10, 0.46, u * 360.0, 2, hex_rgba("#7DD3FC", 185))
            draw_dashed_ring(d, stage_cx, cy, 78, 6, 0.36, -u * 360.0, 2, hex_rgba("#FF66A8", 170))

            # Glowing </> pixel terminal badge inside center prism
            bw, bh_b = 46, 28
            d.rounded_rectangle(
                [stage_cx - bw, cy - bh_b, stage_cx + bw, cy + bh_b],
                radius=11, fill=(22, 28, 54, 235), outline=hex_rgba("#7DD3FC", 220), width=2,
            )
            gc = hex_rgba("#5CE1B8", 240)
            d.line([(stage_cx - 24, cy), (stage_cx - 13, cy - 10)], fill=gc, width=3)
            d.line([(stage_cx - 24, cy), (stage_cx - 13, cy + 10)], fill=gc, width=3)
            d.line([(stage_cx + 24, cy), (stage_cx + 13, cy - 10)], fill=gc, width=3)
            d.line([(stage_cx + 24, cy), (stage_cx + 13, cy + 10)], fill=gc, width=3)
            d.line([(stage_cx - 5, cy + 11), (stage_cx + 5, cy - 11)], fill=hex_rgba("#F2C96B", 245), width=3)

            # Twin orbiting starlight gems (cyan & pink)
            g1x = stage_cx + 74 * math.cos(t)
            g1y = cy + 74 * math.sin(t)
            g2x = stage_cx + 74 * math.cos(t + math.pi)
            g2y = cy + 74 * math.sin(t + math.pi)
            draw_star4(d, g1x, g1y, 5.2, hex_rgba("#7DD3FC", 245))
            draw_star4(d, g2x, g2y, 5.0, hex_rgba("#FF66A8", 245))

            # Pixel equalizer bars above stage platform (y=684..716)
            eq_y = feet_y - 8
            for bi, bcol in enumerate(eq_colors):
                bx0 = stage_cx - 46 + bi * 13
                bh = 6 + 18 * (0.5 + 0.5 * math.sin(t * 2.0 + bi * 0.85))
                d.rounded_rectangle([bx0, eq_y - bh, bx0 + 8, eq_y], radius=2, fill=hex_rgba(bcol, 220))

            assert_center_clear(canvas, "02-twin-theater-chat")
            canvas.save(fdir / f"f_{i:03d}.png")

        encode_rgba_frames(fdir, fps, out_path)


def build_03a_day_chat(video: Path, out_path: Path) -> None:
    print("Building 03a-day-terrace-chat.webp...")
    fps = 10
    size = 152
    raw_frames = extract_video_frames(video, 0.20, 3.60, fps, (830, 108, 320, 320), size)
    seq = raw_frames + raw_frames[-2:0:-1]
    cmask = circle_mask(size, feather=3)
    cx, base_cy = 812, 600

    with tempfile.TemporaryDirectory() as td:
        fdir = Path(td)
        n = len(seq)
        for i, vframe in enumerate(seq):
            ph_t = i / n
            t = ph_t * 2.0 * math.pi
            cy = base_cy + 4.5 * math.sin(t)

            canvas = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
            d = ImageDraw.Draw(canvas)

            # Vivid pastel sparkles/petals in Light mode (strictly outside x=180..700)
            for sx, sy, sr, sp, col in [
                (115, 290, 3.6, 0.3, "#4353D6"), (105, 620, 3.2, 2.2, "#E11D74"),
                (825, 250, 3.8, 0.8, "#F59E0B"), (915, 360, 3.2, 2.9, "#7C3AED"),
                (875, 465, 3.5, 4.4, "#EC4899"), (748, 498, 3.0, 1.5, "#4353D6"),
            ]:
                drift_y = 12.0 * math.sin(t + sp)
                tw = 0.40 + 0.60 * (0.5 + 0.5 * math.sin(t * 2.0 + sp))
                draw_star4(d, sx, sy + drift_y, sr * (0.85 + 0.3 * tw), hex_rgba(col, int(tw * 205)))

            # Soft frosted halo + vivid blinking/tea-sipping cameo
            d.ellipse([cx - 88, cy - 88, cx + 88, cy + 88], fill=(255, 255, 255, 195), outline=hex_rgba("#4353D6", 160), width=3)
            cameo = Image.composite(vframe, Image.new("RGBA", (size, size), (0, 0, 0, 0)), cmask)
            cameo = scale_alpha(cameo, 0.92)
            canvas.alpha_composite(cameo, (int(cx - size / 2), int(cy - size / 2)))

            draw_dashed_ring(d, cx, cy, 85, 8, 0.48, ph_t * 360.0, 2, hex_rgba("#4353D6", 175))
            draw_dashed_ring(d, cx, cy, 92, 4, 0.32, -ph_t * 360.0, 2, hex_rgba("#EC4899", 165))

            # Floating cute hearts & golden stars rising beside cameo (no duplicate Q-chibi)
            for wi in range(2):
                wu = (ph_t * 2.0 + wi * 0.5) % 1.0
                wx = 738 + wi * 16 + 5.0 * math.sin(wu * 2.0 * math.pi)
                wy = 602 - wu * 68
                wa = int(215 * math.sin(math.pi * wu))
                if wi == 0:
                    draw_heart(d, wx, wy, 7.5, hex_rgba("#EC4899", wa))
                else:
                    draw_star4(d, wx, wy, 4.5, hex_rgba("#F59E0B", wa))

            assert_center_clear(canvas, "03a-day-terrace-chat")
            canvas.save(fdir / f"f_{i:03d}.png")

        encode_rgba_frames(fdir, fps, out_path)


def build_03b_night_chat(video: Path, out_path: Path) -> None:
    print("Building 03b-night-observatory-chat.webp...")
    fps = 12
    size = 152
    raw_frames = extract_video_frames(video, 5.50, 9.85, fps, (800, 76, 360, 360), size)
    xf = min(10, len(raw_frames) // 4)
    body = raw_frames[xf:]
    head = raw_frames[:xf]
    seq = []
    for i in range(len(body)):
        if i >= len(body) - xf:
            k = i - (len(body) - xf)
            a = (k + 1) / (xf + 1)
            seq.append(Image.blend(body[i], head[k], a))
        else:
            seq.append(body[i])

    cmask = circle_mask(size, feather=3)
    cx, base_cy = 812, 600

    with tempfile.TemporaryDirectory() as td:
        fdir = Path(td)
        n = len(seq)
        for i, vframe in enumerate(seq):
            ph_t = i / n
            t = ph_t * 2.0 * math.pi
            cy = base_cy + 4.5 * math.sin(t)

            canvas = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
            d = ImageDraw.Draw(canvas)

            # Twinkling outer stars inside the 16:9-safe vertical window (y=210..740)
            for sx, sy, sr, sp, col in [
                (112, 260, 3.0, 0.4, "#F2C96B"), (95, 520, 2.5, 2.1, "#C49BFF"),
                (125, 710, 2.8, 3.6, "#7DD3FC"), (755, 240, 2.8, 1.2, "#F2C96B"),
                (855, 275, 3.4, 0.1, "#C49BFF"), (920, 385, 2.6, 2.7, "#7DD3FC"),
                (885, 480, 2.8, 4.3, "#F2C96B"), (742, 492, 2.6, 1.8, "#C49BFF"),
            ]:
                tw = 0.30 + 0.70 * (0.5 + 0.5 * math.sin(t + sp))
                draw_star4(d, sx, sy, sr * (0.8 + 0.4 * tw), hex_rgba(col, int(tw * 205)))

            # Shooting star streaking cleanly in viewport-safe upper-right zone (y=218..313, x=710..890)
            if 0.15 < ph_t < 0.72:
                su = (ph_t - 0.15) / 0.57
                sx_s = 890 - 175 * su
                sy_s = 218 + 95 * su
                sa = int(235 * math.sin(math.pi * su))
                d.line([(sx_s + 45, sy_s - 22), (sx_s, sy_s)], fill=hex_rgba("#7DD3FC", int(sa * 0.75)), width=2)
                draw_star4(d, sx_s, sy_s, 4.4, hex_rgba("#FFFFFF", sa))

            # Astrolabe porthole cameo
            d.ellipse([cx - 88, cy - 88, cx + 88, cy + 88], fill=(11, 14, 26, 200), outline=hex_rgba("#C49BFF", 165), width=3)
            cameo = Image.composite(vframe, Image.new("RGBA", (size, size), (0, 0, 0, 0)), cmask)
            cameo = scale_alpha(cameo, 0.92)
            canvas.alpha_composite(cameo, (int(cx - size / 2), int(cy - size / 2)))

            draw_dashed_ring(d, cx, cy, 85, 16, 0.36, ph_t * 360.0, 2, hex_rgba("#F2C96B", 195))
            draw_dashed_ring(d, cx, cy, 93, 6, 0.42, -ph_t * 360.0, 2, hex_rgba("#C49BFF", 175))

            bx = cx + 89 * math.cos(t + 2.4)
            by = cy + 89 * math.sin(t + 2.4)
            draw_star4(d, bx, by, 4.8, hex_rgba("#F2C96B", 245))

            assert_center_clear(canvas, "03b-night-observatory-chat")
            canvas.save(fdir / f"f_{i:03d}.png")

        encode_rgba_frames(fdir, fps, out_path)


def extract_dark_keyed_sprite(img_rgb: np.ndarray, edge_mask: np.ndarray, opacity: float) -> Image.Image:
    src = img_rgb.astype(np.float32)
    delta = np.maximum(0.0, src - OC_BG[None, None, :])
    mx = delta.max(axis=2)
    lum_a = np.clip((mx - 15.0) / 48.0, 0.0, 1.0) ** 0.82
    a = np.clip(lum_a * edge_mask * opacity * 255.0, 0, 255).astype(np.uint8)
    rgba = np.dstack([np.clip(src, 0, 255).astype(np.uint8), a])
    return Image.fromarray(rgba, mode="RGBA")


def ellipse_feather(w: int, h: int, inner: float = 0.58) -> np.ndarray:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot((xx - (w - 1) / 2.0) / (w / 2.0), (yy - (h - 1) / 2.0) / (h / 2.0))
    t = np.clip((1.0 - r) / max(1e-4, 1.0 - inner), 0.0, 1.0)
    return 0.5 * (1.0 - np.cos(np.pi * t))


def build_04_overclock_chat(overclock_src: Path, out_path: Path) -> None:
    print("Building 04-overclock-chat.webp...")
    src_im = Image.open(overclock_src)
    orig_frames = [f.convert("RGB") for f in ImageSequence.Iterator(src_im)]
    fps = 12
    n_out = 56

    v_box = (975, 165, 1255, 445)
    e_box = (20, 340, 256, 456)

    v_sz = (114, 114)
    e_sz = (140, 64)

    v_em = ellipse_feather(v_sz[0], v_sz[1], inner=0.64)
    e_em = ellipse_feather(e_sz[0], e_sz[1], inner=0.72)

    halo_base = Image.new("RGBA", (200, 190), (0, 0, 0, 0))
    ImageDraw.Draw(halo_base).ellipse([36, 36, 164, 154], fill=hex_rgba("#5561E0", 72))
    halo_base = halo_base.filter(ImageFilter.GaussianBlur(radius=18))

    with tempfile.TemporaryDirectory() as td:
        fdir = Path(td)
        for i in range(n_out):
            ph_t = i / n_out
            t = ph_t * 2.0 * math.pi
            src = orig_frames[int(round(ph_t * (len(orig_frames) - 1)))]

            canvas = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
            d = ImageDraw.Draw(canvas)
            pulse = 0.5 + 0.5 * math.sin(t * 2.0)

            for sx, sy, sr, sp, col in [
                (110, 310, 2.8, 0.2, "#7DD3FC"), (120, 620, 2.6, 2.4, "#FF66A8"),
                (790, 290, 3.0, 1.1, "#C49BFF"), (865, 430, 2.8, 3.7, "#7DD3FC"),
            ]:
                tw = 0.30 + 0.70 * (0.5 + 0.5 * math.sin(t * 2.0 + sp))
                draw_star4(d, sx, sy, sr * (0.85 + 0.35 * tw), hex_rgba(col, int(tw * 185)))

            canvas.alpha_composite(scale_alpha(halo_base, 0.60 + 0.40 * pulse), (703, 508))

            bob = 4.0 * math.sin(t * 2.0)
            vcx, vcy = 803, int(583 + bob)
            draw_dashed_ring(d, vcx, vcy, 62, 10, 0.42, ph_t * 360.0, 2, hex_rgba("#FF66A8", 180))
            draw_dashed_ring(d, vcx, vcy, 69, 6, 0.35, -ph_t * 360.0, 2, hex_rgba("#7DD3FC", 160))

            v_arr = np.array(src.crop(v_box).resize(v_sz, Image.Resampling.LANCZOS))
            e_arr = np.array(src.crop(e_box).resize(e_sz, Image.Resampling.LANCZOS))

            v_sp = extract_dark_keyed_sprite(v_arr, v_em, 0.92)
            e_sp = extract_dark_keyed_sprite(e_arr, e_em, 0.90)

            canvas.alpha_composite(v_sp, (vcx - v_sz[0] // 2, vcy - v_sz[1] // 2))
            canvas.alpha_composite(e_sp, (734, 650))

            assert_center_clear(canvas, "04-overclock-chat")
            canvas.save(fdir / f"f_{i:03d}.png")

        encode_rgba_frames(fdir, fps, out_path)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Build 5 viewport-safe animated transparent chat WebP companions.")
    p.add_argument("--day-night-video", required=True, type=Path, help="Source Day/Night MP4 for 03a and 03b chat cameos.")
    p.add_argument("--overclock-source", required=True, type=Path, help="Original 04-overclock-home.webp for extracting chibi/vinyl/EQ.")
    p.add_argument("--out-dir", default=ASSETS_DIR, type=Path)
    return p.parse_args()


def main() -> None:
    args = parse_args()
    out_dir = args.out_dir.expanduser().resolve()
    dn_video = args.day_night_video.expanduser().resolve()
    oc_src = args.overclock_source.expanduser().resolve()
    assert dn_video.is_file(), f"Missing --day-night-video: {dn_video}"
    assert oc_src.is_file(), f"Missing --overclock-source: {oc_src}"
    out_dir.mkdir(parents=True, exist_ok=True)

    build_01_hologram_chat(out_dir / "01-hologram-chat.webp")
    build_02_twin_theater_chat(out_dir / "02-twin-theater-chat.webp")
    build_03a_day_chat(dn_video, out_dir / "03a-day-terrace-chat.webp")
    build_03b_night_chat(dn_video, out_dir / "03b-night-observatory-chat.webp")
    build_04_overclock_chat(oc_src, out_dir / "04-overclock-chat.webp")
    print("ALL 5 VIEWPORT-SAFE ANIMATED CHAT WEBPS BUILT & CENTER-CLEAR VERIFIED")


if __name__ == "__main__":
    main()
