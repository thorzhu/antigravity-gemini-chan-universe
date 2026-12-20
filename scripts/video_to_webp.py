#!/usr/bin/env python3
"""Convert a video clip into a feathered, seamlessly looping <=4 MiB Animated WebP for Antigravity."""

import argparse
import math
import shutil
import struct
import subprocess
import tempfile
import zlib
from pathlib import Path

MAX_WEBP_BYTES = 4 * 1024 * 1024

DEFAULT_LADDER = [
    (1280, 720, 16, 76),
    (1280, 720, 14, 70),
    (1024, 576, 16, 74),
    (1024, 576, 14, 70),
    (960, 540, 12, 64),
    (960, 540, 10, 56),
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


def make_rect_mask(w: int, h: int, left: int, right: int, top: int, bottom: int) -> bytearray:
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
            buf[y * w + x] = max(0, min(255, int(round(ax * ay * 255))))
    return buf


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a feathered, looping Animated WebP wallpaper for Antigravity.")
    parser.add_argument("--input", required=True, help="Source video file (for example .mp4)")
    parser.add_argument("--output", required=True, help="Destination .webp path")
    parser.add_argument("--bg", default="#0B0E1A", help="Canvas hex background color (default: #0B0E1A)")
    parser.add_argument("--canvas", default="1280x720", help="Intermediate canvas WxH (default: 1280x720)")
    parser.add_argument("--crop", help="Optional crop rectangle w:h:x:y")
    parser.add_argument("--place", default="0:0", help="Overlay position x:y on canvas (default: 0:0)")
    parser.add_argument("--feather", default="0:0:0:0", help="Cosine feather px left:right:top:bottom")
    parser.add_argument("--start", type=float, default=0.0, help="Trim start time in seconds")
    parser.add_argument("--end", type=float, required=True, help="Trim end time in seconds")
    parser.add_argument("--loop-mode", choices=["xfade", "pingpong"], default="xfade", help="Loop transition mode")
    parser.add_argument("--fade", type=float, default=0.6, help="Crossfade duration in seconds for xfade mode")
    parser.add_argument("--max-mb", type=float, default=3.85, help="Max target size in MiB (hard limit is 4.0 MiB)")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("ffmpeg not found on PATH. Install ffmpeg with libwebp_anim support first.")

    src = Path(args.input).resolve()
    dst = Path(args.output).resolve()
    if not src.is_file():
        raise SystemExit(f"Input video not found: {src}")
    if args.end <= args.start:
        raise SystemExit("--end must be greater than --start")
    if args.max_mb > 4.0:
        raise SystemExit("--max-mb cannot exceed 4.0 (Antigravity wallpaper limit)")

    bg_hex = "0x" + args.bg.lstrip("#")
    cw, ch = (int(v) for v in args.canvas.split("x"))
    px, py = (int(v) for v in args.place.split(":"))
    fl, fr, ft, fb = (int(v) for v in args.feather.split(":"))
    target_bytes = int(args.max_mb * 1024 * 1024)
    duration = args.end - args.start

    if args.crop:
        mw, mh, cx, cy = (int(v) for v in args.crop.split(":"))
        crop_filter = f"format=rgba,crop={mw}:{mh}:{cx}:{cy}"
    else:
        mw, mh = cw, ch
        crop_filter = f"format=rgba,scale={cw}:{ch}:flags=lanczos"

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        mask_path = tmp / "mask.png"
        use_mask = any(v > 0 for v in (fl, fr, ft, fb))
        if use_mask:
            write_gray_png(mask_path, mw, mh, make_rect_mask(mw, mh, fl, fr, ft, fb))

        for w, h, fps, q in DEFAULT_LADDER:
            cand = tmp / f"out_{w}x{h}_{fps}_{q}.webp"
            inputs = ["-i", str(src)]
            parts = [
                f"color=c={bg_hex}:s={cw}x{ch}:r={fps}[bg]",
                f"[0:v]trim=start={args.start}:end={args.end},setpts=PTS-STARTPTS,fps={fps},{crop_filter}[fg]",
            ]
            if use_mask:
                inputs.extend(["-i", str(mask_path)])
                parts.append("[1:v]format=gray[al]")
                parts.append("[fg][al]alphamerge[fg_a]")
                fg_label = "fg_a"
            else:
                fg_label = "fg"

            parts.append(f"[bg][{fg_label}]overlay={px}:{py}:shortest=1,scale={w}:{h}:flags=lanczos[comp]")

            if args.loop_mode == "pingpong":
                parts.append("[comp]split=2[fwd][rev_in]")
                parts.append("[rev_in]reverse,setpts=PTS-STARTPTS[rev]")
                parts.append("[fwd][rev]concat=n=2:v=1:a=0,format=yuv420p[out]")
            else:
                fade = min(args.fade, duration * 0.4)
                offset = max(0.1, duration - 2.0 * fade)
                parts.append("[comp]split=2[full1][full2]")
                parts.append(f"[full1]trim=start={fade}:end={duration},setpts=PTS-STARTPTS,fps={fps}[body]")
                parts.append(f"[full2]trim=start=0:end={fade},setpts=PTS-STARTPTS,fps={fps}[tail]")
                parts.append(f"[body][tail]xfade=transition=fade:duration={fade}:offset={offset},format=yuv420p[out]")

            cmd = [
                ffmpeg,
                "-y",
                "-v",
                "error",
                *inputs,
                "-filter_complex",
                ";".join(parts),
                "-map",
                "[out]",
                "-c:v",
                "libwebp_anim",
                "-loop",
                "0",
                "-q:v",
                str(q),
                "-compression_level",
                "4",
                str(cand),
            ]
            subprocess.run(cmd, check=True)
            size = cand.stat().st_size
            print(f"Candidate {w}x{h}@{fps}fps q={q}: {size / 1024 / 1024:.2f} MiB")
            if size <= target_bytes and size <= MAX_WEBP_BYTES:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(cand, dst)
                print(f"Wrote {dst} ({size} bytes)")
                return

    raise SystemExit("Could not fit Animated WebP under target size limit. Trim duration or lower --max-mb.")


if __name__ == "__main__":
    main()
