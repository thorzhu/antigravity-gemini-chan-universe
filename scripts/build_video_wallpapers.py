#!/usr/bin/env python3
"""Extract clean UI-free animated regions from user-supplied source videos into <=4 MiB Animated WebP Home wallpapers.

Note: The original source videos used to generate the published WebP wallpapers are not distributed in this repository.
Pass your own clips via --day-night-video and --overclock-video.
"""

import argparse
import math
import re
import shutil
import struct
import subprocess
import tempfile
import zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT_DIR = ROOT / "assets"
DEFAULT_DAY_BASE = DEFAULT_OUT_DIR / "03a-day-terrace-base.jpg"
DEFAULT_NIGHT_BASE = DEFAULT_OUT_DIR / "03b-night-observatory-base.jpg"

MAX_WEBP_BYTES = 4 * 1024 * 1024
TARGET_WEBP_BYTES = int(3.85 * 1024 * 1024)


def require_bin(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f"Required tool '{name}' not found on PATH.")
    return path

# Quality/resolution/fps ladder ordered from highest visual fidelity to smallest footprint
LADDER = [
    (1280, 720, 16, 76),
    (1280, 720, 14, 70),
    (1024, 576, 16, 74),
    (1024, 576, 14, 70),
    (960, 540, 12, 64),
    (960, 540, 10, 56),
]

LADDER_16X10 = [
    (1280, 800, 16, 76),
    (1280, 800, 14, 70),
    (1024, 640, 16, 74),
    (1024, 640, 14, 70),
    (960, 600, 12, 64),
]


def cos_ramp(t: float) -> float:
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    return 0.5 * (1.0 - math.cos(math.pi * t))


def write_gray_png(path: Path, w: int, h: int, buf: bytearray) -> None:
    def chunk(tag: bytes, payload: bytes) -> bytes:
        return (
            struct.pack(">I", len(payload))
            + tag
            + payload
            + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)
        )

    raw = bytearray((w + 1) * h)
    for y in range(h):
        raw[y * (w + 1)] = 0
        raw[y * (w + 1) + 1 : (y + 1) * (w + 1)] = buf[y * w : (y + 1) * w]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=6)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b""))


def make_rect_mask(w: int, h: int, left: int, right: int, top: int, bottom: int, notch_tl: tuple[int, int, int] | None = None) -> bytearray:
    buf = bytearray(w * h)
    for y in range(h):
        ay = 1.0
        if top > 0 and y < top:
            ay = min(ay, cos_ramp(y / top))
        if bottom > 0 and y >= h - bottom:
            ay = min(ay, cos_ramp((h - 1 - y) / bottom))
        for x in range(w):
            ax = 1.0
            if left > 0 and x < left:
                ax = min(ax, cos_ramp(x / left))
            if right > 0 and x >= w - right:
                ax = min(ax, cos_ramp((w - 1 - x) / right))
            a = ax * ay
            if notch_tl is not None:
                nw, nh, feather = notch_tl
                # Cut out top-left rectangular corner patch smoothly
                dx = max(0, x - nw)
                dy = max(0, y - nh)
                dist = math.hypot(dx, dy)
                a *= cos_ramp(dist / feather)
            buf[y * w + x] = max(0, min(255, int(round(a * 255))))
    return buf


def make_ellipse_mask(w: int, h: int, inner_frac: float = 0.72) -> bytearray:
    buf = bytearray(w * h)
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
    rx, ry = w / 2.0 - 2.0, h / 2.0 - 2.0
    for y in range(h):
        dy = (y - cy) / ry
        for x in range(w):
            dx = (x - cx) / rx
            r = math.hypot(dx, dy)
            if r <= inner_frac:
                a = 1.0
            elif r >= 1.0:
                a = 0.0
            else:
                a = cos_ramp((1.0 - r) / (1.0 - inner_frac))
            buf[y * w + x] = max(0, min(255, int(round(a * 255))))
    return buf


def build_masks(tmp: Path) -> dict[str, Path]:
    specs = {
        "v1_center": (720, 426, make_rect_mask(720, 426, left=72, right=72, top=36, bottom=68, notch_tl=(68, 32, 24))),
        "v1_vinyl": (290, 310, make_ellipse_mask(290, 310, inner_frac=0.66)),
        "v1_eq": (230, 110, make_rect_mask(230, 110, left=18, right=18, top=18, bottom=18)),
    }
    paths = {}
    for key, (w, h, buf) in specs.items():
        p = tmp / f"mask_{key}.png"
        write_gray_png(p, w, h, buf)
        paths[key] = p
    return paths


def run_ffmpeg(args: list[str]) -> None:
    subprocess.run([require_bin("ffmpeg"), "-y", "-v", "error", *args], check=True)


def encode_overclock_webp(overclock_video: Path, masks: dict[str, Path], tmp: Path, out_path: Path) -> tuple[int, int, int, int, list[Path]]:
    """Video 1 (2.40..10.0s, zero intro text) -> 04-overclock-home.webp (seamless 7.0s forward xfade loop)."""
    for w, h, fps, q in LADDER:
        cand = tmp / f"04_{w}x{h}_{fps}_{q}.webp"
        snaps = [tmp / f"04_snap_{i}.png" for i in range(3)]
        n_total = int(7.0 * fps)
        s0, s1, s2 = 3, n_total // 2, int(n_total * 0.85)
        fc = (
            f"color=c=0x0B0E1A:s=1280x720:r={fps}[bg];"
            f"[0:v]trim=start=2.40:end=10.0,setpts=PTS-STARTPTS,fps={fps},split=3[v_c][v_r][v_e];"
            f"[v_c]format=rgba,crop=720:426:265:42[c_rgb];"
            f"[1:v]format=gray[m_c];[c_rgb][m_c]alphamerge[c_rgba];"
            f"[v_r]format=rgba,crop=290:310:975:225[r_rgb];"
            f"[2:v]format=gray[m_r];[r_rgb][m_r]alphamerge[r_rgba];"
            f"[v_e]format=rgba,crop=230:110:12:585[e_rgb];"
            f"[3:v]format=gray[m_e];[e_rgb][m_e]alphamerge[e_rgba];"
            f"[bg][c_rgba]overlay=280:28:shortest=1[s1];"
            f"[s1][r_rgba]overlay=965:165:shortest=1[s2];"
            f"[s2][e_rgba]overlay=24:345:shortest=1,scale={w}:{h}:flags=lanczos,split=2[full1][full2];"
            f"[full1]trim=start=0.6:end=7.6,setpts=PTS-STARTPTS,fps={fps}[body];"
            f"[full2]trim=start=0.0:end=0.6,setpts=PTS-STARTPTS,fps={fps}[tail];"
            f"[body][tail]xfade=transition=fade:duration=0.6:offset=6.4,format=yuv420p,split=4[out][p0][p1][p2];"
            f"[p0]select=eq(n\\,{s0})[f0];"
            f"[p1]select=eq(n\\,{s1})[f1];"
            f"[p2]select=eq(n\\,{s2})[f2]"
        )
        run_ffmpeg([
            "-i", str(overclock_video),
            "-i", str(masks["v1_center"]),
            "-i", str(masks["v1_vinyl"]),
            "-i", str(masks["v1_eq"]),
            "-filter_complex", fc,
            "-map", "[out]", "-c:v", "libwebp_anim", "-loop", "0", "-q:v", str(q), "-compression_level", "4", str(cand),
            "-map", "[f0]", "-frames:v", "1", "-update", "1", str(snaps[0]),
            "-map", "[f1]", "-frames:v", "1", "-update", "1", str(snaps[1]),
            "-map", "[f2]", "-frames:v", "1", "-update", "1", str(snaps[2]),
        ])
        sz = cand.stat().st_size
        print(f"  04-overclock candidate {w}x{h}@{fps}fps q={q}: {sz / 1024 / 1024:.2f} MiB")
        if sz <= TARGET_WEBP_BYTES:
            shutil.copy2(cand, out_path)
            return w, h, fps, q, snaps
    raise RuntimeError("04-overclock-home.webp exceeded size budget at all ladder rungs")


def decode_video_rgb(video: Path, start: float, end: float, fps: int) -> np.ndarray:
    """Decode video segment at 1280x720 RGB24 via ffmpeg pipe."""
    raw = subprocess.check_output([
        require_bin("ffmpeg"), "-v", "error",
        "-ss", str(start), "-to", str(end),
        "-i", str(video),
        "-vf", f"fps={fps},scale=1280:720:flags=lanczos,format=rgb24",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ])
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, 720, 1280, 3).astype(np.float32)


def transform_16x10_subregion(img_720: Image.Image) -> Image.Image:
    """Map a 1280x720 video/mask frame onto the (240, 0)-(1280, 540) subregion of 1280x800 outpaint bases."""
    return img_720.crop((0, 56, 1280, 720)).resize((1040, 540), Image.Resampling.LANCZOS)


def encode_frames_webp(frames: list[np.ndarray], fps: int, w: int, h: int, q: int, tmp: Path, prefix: str) -> tuple[Path, list[Path]]:
    """Encode RGB uint8 frames to looping Animated WebP and save 3 sample PNG snapshots."""
    fdir = tmp / f"{prefix}_{w}x{h}_{fps}_{q}"
    fdir.mkdir(parents=True, exist_ok=True)
    n_total = len(frames)
    snap_idxs = [min(3, n_total - 1), n_total // 2, min(int(n_total * 0.85), n_total - 1)]
    snaps = [tmp / f"{prefix}_snap_{k}.png" for k in range(3)]
    for i, arr in enumerate(frames):
        im = Image.fromarray(arr, mode="RGB")
        if (w, h) != (arr.shape[1], arr.shape[0]):
            im = im.resize((w, h), Image.Resampling.LANCZOS)
        p = fdir / f"f_{i:03d}.png"
        im.save(p)
        for k, sidx in enumerate(snap_idxs):
            if i == sidx:
                shutil.copy2(p, snaps[k])
    cand = tmp / f"{prefix}_{w}x{h}_{fps}_{q}.webp"
    run_ffmpeg([
        "-framerate", str(fps),
        "-i", str(fdir / "f_%03d.png"),
        "-c:v", "libwebp_anim",
        "-loop", "0",
        "-pix_fmt", "yuv420p",
        "-q:v", str(q),
        "-compression_level", "4",
        str(cand),
    ])
    return cand, snaps


def build_bottom_ramp_16x10() -> np.ndarray:
    ramp = np.ones((540, 1, 1), dtype=np.float32)
    for r in range(24):
        ramp[540 - 24 + r, 0, 0] = cos_ramp((23 - r) / 23.0)
    return ramp


def encode_day_webp(day_night_video: Path, day_base_path: Path, tmp: Path, out_path: Path) -> tuple[int, int, int, int, list[Path]]:
    """Video 2 Day (0.20..3.60s) -> 16:10 full-body 03a-day-terrace-home.webp (seamless ping-pong loop)."""
    day_base = np.array(
        Image.open(day_base_path).convert("RGB").resize((1280, 800), Image.Resampling.LANCZOS),
        dtype=np.float32,
    )
    # Surgical L-shaped live-video mask in 1280x720 source space, mapped cleanly to (240,0)-(1280,540)
    m_img = Image.new("L", (1280, 720), 0)
    md = ImageDraw.Draw(m_img)
    md.rectangle([560, 94, 1280, 526], fill=255)
    md.rectangle([902, 518, 1280, 720], fill=255)
    m_img = m_img.filter(ImageFilter.GaussianBlur(radius=14))
    m_sub = transform_16x10_subregion(m_img)
    mask_s = (np.array(m_sub, dtype=np.float32) / 255.0)[..., None] * build_bottom_ramp_16x10()

    for w, h, fps, q in LADDER_16X10:
        vid_frames = decode_video_rgb(day_night_video, 0.20, 3.60, fps)
        fwd = []
        for f in vid_frames:
            vf_s = np.array(transform_16x10_subregion(Image.fromarray(f.astype(np.uint8), mode="RGB")), dtype=np.float32)
            out = day_base.copy()
            out[0:540, 240:1280] = vf_s * mask_s + out[0:540, 240:1280] * (1.0 - mask_s)
            fwd.append(np.clip(out, 0, 255).astype(np.uint8))
        seq = fwd + fwd[-2:0:-1]
        cand, snaps = encode_frames_webp(seq, fps, w, h, q, tmp, "03a")
        sz = cand.stat().st_size
        print(f"  03a-day candidate {w}x{h}@{fps}fps q={q} ({len(seq)}f): {sz / 1024 / 1024:.2f} MiB")
        if sz <= TARGET_WEBP_BYTES:
            shutil.copy2(cand, out_path)
            return w, h, fps, q, snaps
    raise RuntimeError("03a-day-terrace-home.webp exceeded size budget at all ladder rungs")


def encode_night_webp(day_night_video: Path, night_base_path: Path, tmp: Path, out_path: Path) -> tuple[int, int, int, int, list[Path]]:
    """Video 2 Night (5.50..9.85s) -> 16:10 full-body 03b-night-observatory-home.webp (seamless forward xfade loop)."""
    night_base = np.array(
        Image.open(night_base_path).convert("RGB").resize((1280, 800), Image.Resampling.LANCZOS),
        dtype=np.float32,
    )
    m_img = Image.new("L", (1280, 720), 0)
    mn = ImageDraw.Draw(m_img)
    mn.rectangle([400, 78, 1075, 418], fill=255)
    mn.rectangle([282, 96, 1280, 418], fill=255)
    mn.rectangle([832, 410, 1280, 526], fill=255)
    mn.rectangle([908, 518, 1280, 720], fill=255)
    mn.ellipse([682, 338, 822, 456], fill=0)
    m_img = m_img.filter(ImageFilter.GaussianBlur(radius=14))
    m_sub = transform_16x10_subregion(m_img)
    mask_s = (np.array(m_sub, dtype=np.float32) / 255.0)[..., None] * build_bottom_ramp_16x10()

    ref_zone = np.zeros((540, 1040), dtype=bool)
    ref_zone[40:300, 260:920] = True
    base_sub = night_base[0:540, 240:1280]

    sy, sx = np.mgrid[0:89, 0:89].astype(np.float32)
    steam_feath = np.exp(-(((sx - 44.0) / 32.0) ** 2 + ((sy - 44.0) / 35.0) ** 2) * 1.4)[..., None]

    for w, h, fps, q in LADDER_16X10:
        vid_frames = decode_video_rgb(day_night_video, 5.50, 9.85, fps)
        vid_s = [
            np.array(transform_16x10_subregion(Image.fromarray(f.astype(np.uint8), mode="RGB")), dtype=np.float32)
            for f in vid_frames
        ]
        # Match live video exposure/color to night_base so feathered transitions vanish seamlessly
        v0 = vid_s[0]
        gain = np.zeros(3, dtype=np.float32)
        bias = np.zeros(3, dtype=np.float32)
        for ch in range(3):
            vx = v0[ref_zone, ch]
            bx = base_sub[ref_zone, ch]
            gain[ch] = np.std(bx) / max(1e-3, np.std(vx))
            bias[ch] = np.mean(bx) - gain[ch] * np.mean(vx)

        # Extract moving coffee steam delta from 1280x720 source (620..730, 405..515) and map onto mug rim (794..883, 225..314)
        steam_clip = vid_frames[:, 405:515, 620:730, :]
        steam_floor = np.percentile(steam_clip, 10, axis=0)

        comp_raw = []
        for idx, vf_s in enumerate(vid_s):
            adj = np.clip(vf_s * gain[None, None, :] + bias[None, None, :], 0, 255)
            out = night_base.copy()
            out[0:540, 240:1280] = adj * mask_s + out[0:540, 240:1280] * (1.0 - mask_s)
            raw_delta = np.clip(steam_clip[idx] - steam_floor, 0, 255).astype(np.uint8)
            s_delta_r = np.array(Image.fromarray(raw_delta, mode="RGB").resize((89, 89), Image.Resampling.LANCZOS), dtype=np.float32)
            s_delta = s_delta_r * steam_feath * 0.85
            patch = out[225:314, 794:883]
            out[225:314, 794:883] = 255.0 - (255.0 - patch) * (255.0 - s_delta) / 255.0
            comp_raw.append(np.clip(out, 0, 255))

        # Seamless 0.85s forward crossfade loop (shooting star & steam always move forward!)
        xf = max(4, int(round(0.85 * fps)))
        body = comp_raw[xf:]
        head = comp_raw[:xf]
        seq = []
        for i in range(len(body)):
            if i >= len(body) - xf:
                k = i - (len(body) - xf)
                a = (k + 1) / (xf + 1)
                blended = body[i] * (1.0 - a) + head[k] * a
                seq.append(np.clip(blended, 0, 255).astype(np.uint8))
            else:
                seq.append(body[i].astype(np.uint8))

        cand, snaps = encode_frames_webp(seq, fps, w, h, q, tmp, "03b")
        sz = cand.stat().st_size
        print(f"  03b-night candidate {w}x{h}@{fps}fps q={q} ({len(seq)}f): {sz / 1024 / 1024:.2f} MiB")
        if sz <= TARGET_WEBP_BYTES:
            shutil.copy2(cand, out_path)
            return w, h, fps, q, snaps
    raise RuntimeError("03b-night-observatory-home.webp exceeded size budget at all ladder rungs")


def validate_and_tile(
    outputs: dict[str, tuple[Path, tuple[int, int, int, int, list[Path]]]],
    tmp: Path,
    preview_out: Path | None,
) -> None:
    webpmux = require_bin("webpmux")
    tile_inputs = []
    for name, (path, (w, h, fps, q, snaps)) in outputs.items():
        sz = path.stat().st_size
        assert 100 * 1024 <= sz <= MAX_WEBP_BYTES, f"{path.name} invalid size {sz}"
        info = subprocess.run([webpmux, "-info", str(path)], check=True, stdout=subprocess.PIPE, text=True).stdout
        m_frames = re.search(r"Number of frames:\s*(\d+)", info, re.IGNORECASE)
        m_loop = re.search(r"Loop Count\s*:\s*(\d+)", info, re.IGNORECASE)
        assert m_frames and m_loop, f"Unexpected webpmux -info for {path.name}:\n{info}"
        n_frames = int(m_frames.group(1))
        loop_cnt = int(m_loop.group(1))
        assert n_frames >= 35, f"{path.name} too few frames: {n_frames}"
        assert loop_cnt == 0, f"{path.name} loop count != 0: {loop_cnt}"

        # Confirm frame 1 of actual .webp extracts & decodes cleanly
        f1_webp = tmp / f"{name}_f1.webp"
        f1_png = tmp / f"{name}_f1.png"
        subprocess.run([webpmux, "-get", "frame", "1", str(path), "-o", str(f1_webp)], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        run_ffmpeg(["-i", str(f1_webp), str(f1_png)])
        assert f1_png.stat().st_size > 5000

        print(f"VERIFIED {path.name}: {sz} B ({sz/1024/1024:.2f} MiB), {w}x{h}@{fps}fps q={q}, frames={n_frames}, loop={loop_cnt}")
        tile_inputs.extend(snaps)

    if preview_out is not None:
        preview_out.parent.mkdir(parents=True, exist_ok=True)
        n_rows = len(outputs)
        inputs_args = []
        for p in tile_inputs:
            inputs_args.extend(["-i", str(p)])
        filter_parts = [f"[{i}:v]scale=560:-1[v{i}]" for i in range(n_rows * 3)]
        row_labels = []
        for r in range(n_rows):
            row_labels.append(f"[r{r}]")
            filter_parts.append(f"[v{r*3}][v{r*3+1}][v{r*3+2}]hstack=inputs=3[r{r}]")
        if n_rows == 1:
            fc = ";".join(filter_parts)
            out_map = "[r0]"
        else:
            fc = ";".join(filter_parts + [f"{''.join(row_labels)}vstack=inputs={n_rows}[out]"])
            out_map = "[out]"
        run_ffmpeg([*inputs_args, "-filter_complex", fc, "-map", out_map, str(preview_out)])
        print(f"Contact sheet saved: {preview_out} ({preview_out.stat().st_size} B)")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Rebuild Animated WebP Home wallpapers from source videos.")
    parser.add_argument("--day-night-video", default=None, type=Path, help="Source MP4 used for 03a (day) and 03b (night).")
    parser.add_argument("--day-base", default=DEFAULT_DAY_BASE, type=Path, help="Clean UI-free 16:9 Day base plate.")
    parser.add_argument("--night-base", default=DEFAULT_NIGHT_BASE, type=Path, help="Clean UI-free 16:9 Night base plate.")
    parser.add_argument("--overclock-video", default=None, type=Path, help="Source MP4 used for 04 (overclock).")
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR, type=Path, help="Output directory for generated .webp files (default: assets/).")
    parser.add_argument("--preview-out", default=None, type=Path, help="Optional path to write the keyframe contact sheet PNG.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not args.day_night_video and not args.overclock_video:
        raise SystemExit("Provide at least one of --day-night-video or --overclock-video.")
    day_night_video = args.day_night_video.expanduser().resolve() if args.day_night_video else None
    overclock_video = args.overclock_video.expanduser().resolve() if args.overclock_video else None
    day_base = args.day_base.expanduser().resolve()
    night_base = args.night_base.expanduser().resolve()
    out_dir = args.out_dir.expanduser().resolve()
    preview_out = args.preview_out.expanduser().resolve() if args.preview_out else None

    if overclock_video is not None:
        assert overclock_video.is_file(), f"Missing --overclock-video: {overclock_video}"
    if day_night_video is not None:
        assert day_night_video.is_file(), f"Missing --day-night-video: {day_night_video}"
        assert day_base.is_file(), f"Missing --day-base: {day_base}"
        assert night_base.is_file(), f"Missing --night-base: {night_base}"
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        outputs = {}
        print("Encoding Animated WebP Home wallpapers...")
        if overclock_video is not None:
            masks = build_masks(tmp)
            p_04 = out_dir / "04-overclock-home.webp"
            outputs["04_overclock"] = (p_04, encode_overclock_webp(overclock_video, masks, tmp, p_04))
        if day_night_video is not None:
            p_03a = out_dir / "03a-day-terrace-home.webp"
            p_03b = out_dir / "03b-night-observatory-home.webp"
            outputs["03a_day"] = (p_03a, encode_day_webp(day_night_video, day_base, tmp, p_03a))
            outputs["03b_night"] = (p_03b, encode_night_webp(day_night_video, night_base, tmp, p_03b))

        validate_and_tile(outputs, tmp, preview_out)


if __name__ == "__main__":
    main()
