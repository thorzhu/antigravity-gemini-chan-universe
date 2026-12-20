#!/usr/bin/env python3
"""Rebuild strictly 4-equal-cell 1424x756 gemini-chibi-sheet.png from chibi-frames/ and verify zero bleed."""

import shutil
import struct
import subprocess
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
CHIBI_DIR = ASSETS_DIR / "chibi-frames"
SHEET_PATH = ASSETS_DIR / "gemini-chibi-sheet.png"

FRAMES = [
    "chibi-1-toss.png",
    "chibi-2-typing.png",
    "chibi-3-run.png",
    "chibi-4-cheer.png",
]


def read_rgba_png(path: Path) -> tuple[int, int, bytearray]:
    with path.open("rb") as f:
        assert f.read(8) == b"\x89PNG\r\n\x1a\n", f"{path} invalid PNG"
        idat = bytearray()
        w = h = bd = ct = 0
        while True:
            hdr = f.read(8)
            if not hdr:
                break
            ln, typ = struct.unpack(">I4s", hdr)
            data = f.read(ln)
            f.read(4)
            if typ == b"IHDR":
                w, h, bd, ct = struct.unpack(">IIBB", data[:10])
                assert bd == 8 and ct == 6, f"{path} expected 8-bit RGBA (ct=6), got bd={bd}, ct={ct}"
            elif typ == b"IDAT":
                idat.extend(data)
            elif typ == b"IEND":
                break
    raw = zlib.decompress(bytes(idat))
    bpp = 4
    stride = w * bpp
    recon = bytearray(h * stride)
    pos = 0
    for y in range(h):
        ft = raw[pos]
        pos += 1
        rs = y * stride
        for x in range(stride):
            v = raw[pos]
            pos += 1
            a = recon[rs + x - bpp] if x >= bpp else 0
            b = recon[rs - stride + x] if y > 0 else 0
            c = recon[rs - stride + x - bpp] if (x >= bpp and y > 0) else 0
            if ft == 0:
                r = v
            elif ft == 1:
                r = (v + a) & 0xFF
            elif ft == 2:
                r = (v + b) & 0xFF
            elif ft == 3:
                r = (v + ((a + b) >> 1)) & 0xFF
            elif ft == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                r = (v + pr) & 0xFF
            else:
                raise ValueError(f"Unsupported PNG filter {ft}")
            recon[rs + x] = r
    return w, h, recon


def main() -> None:
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("Required tool 'ffmpeg' not found on PATH.")

    tmp_out = SHEET_PATH.with_suffix(".tmp.png")
    inputs = []
    for name in FRAMES:
        inputs.extend(["-i", str(CHIBI_DIR / name)])
    subprocess.run(
        [
            ffmpeg_bin,
            "-y",
            *inputs,
            "-filter_complex",
            "[0:v][1:v][2:v][3:v]hstack=inputs=4",
            "-pix_fmt",
            "rgba",
            str(tmp_out),
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    tmp_out.replace(SHEET_PATH)

    sw, sh, s_rgba = read_rgba_png(SHEET_PATH)
    assert (sw, sh) == (1424, 756), f"Expected 1424x756, got {sw}x{sh}"

    # Verify all 3 divider seam bands have max_alpha == 0
    seam_bands = [(350, 362), (706, 718), (1062, 1074)]
    for x0, x1 in seam_bands:
        max_a = 0
        for y in range(sh):
            row = y * sw * 4
            for x in range(x0, x1 + 1):
                a = s_rgba[row + x * 4 + 3]
                if a > max_a:
                    max_a = a
        assert max_a == 0, f"Seam [{x0}..{x1}] has non-zero alpha={max_a}"
        print(f"Seam x=[{x0}..{x1}] max_alpha = {max_a}")

    # Verify pixel-for-pixel equality per 356x756 quarter
    for idx, name in enumerate(FRAMES):
        fw, fh, f_rgba = read_rgba_png(CHIBI_DIR / name)
        assert (fw, fh) == (356, 756)
        x_start = idx * 356
        for y in range(sh):
            s0 = (y * sw + x_start) * 4
            f0 = y * fw * 4
            if s_rgba[s0 : s0 + fw * 4] != f_rgba[f0 : f0 + fw * 4]:
                raise AssertionError(f"Quarter {idx} ({name}) pixel mismatch at row {y}")
        print(f"Quarter {idx} [{x_start}..{x_start + 356}): exact pixel-for-pixel match with {name}")

    print(f"REBUILD PASSED: {SHEET_PATH} ({sw}x{sh}, {SHEET_PATH.stat().st_size} B)")


if __name__ == "__main__":
    main()
