#!/usr/bin/env python3
"""Deterministic generator and validator for the Gemini-Chan Universe Antigravity theme plugin."""

import base64
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
CHIBI_FRAMES_DIR = ASSETS_DIR / "chibi-frames"
THEMES_DIR = ROOT / "themes"

STATIC_HOME_PAIRS = [
    ("03a-day-terrace-home.webp", "03a-day-terrace-home-static.webp", 1),
    ("03b-night-observatory-home.webp", "03b-night-observatory-home-static.webp", 1),
    ("04-overclock-home.webp", "04-overclock-home-static.webp", 1),
    ("05-rainy-cafe-home.webp", "05-rainy-cafe-home-static.webp", 1),
    ("06-sunset-train-home.webp", "06-sunset-train-home-static.webp", 1),
    ("07-sakura-study-home.webp", "07-sakura-study-home-static.webp", 1),
    ("08-cyber-rain-home.webp", "08-cyber-rain-home-static.webp", 1),
]

MAX_SVG_BYTES = 512 * 1024
MAX_THEME_JSON_BYTES = 64 * 1024

ALLOWED_THEME_TOP_KEYS = {"id", "label", "mode", "seeds", "syntax", "wallpapers"}
ALLOWED_PLUGIN_TOP_KEYS = {
    "name",
    "description",
    "logo",
    "suggestedPrompts",
    "displayName",
    "version",
    "author",
    "homepage",
    "repository",
    "disabled",
}

PNG_FILES_ROOT = [
    "gemini-night.png",
    "gemini-day.png",
    "gemini-chibi-sheet.png",
]
PNG_FILES_CHIBI = [
    "chibi-1-toss.png",
    "chibi-2-typing.png",
    "chibi-3-run.png",
    "chibi-4-cheer.png",
]

DARK_SEEDS_BASE = {
    "background": "#0B0E1A",
    "foreground": "#E8ECF8",
    "primary": "#5561E0",
    "primaryForeground": "#FFFFFF",
    "codeForeground": "#7DD3FC",
    "sidebar": "#121629",
    "card": "#1A203A",
    "border": "#252E4D",
    "cardBorder": "#252E4D",
    "link": "#8294FF",
    "success": "#5CE1B8",
    "warning": "#F2C96B",
    "error": "#FF6B8B",
    "sidebarStrong": "#0F1324",
    "cardStrong": "#161C33",
    "borderStrong": "#3A4878",
    "cardBorderStrong": "#3A4878",
}

DARK_SYNTAX = {
    "comment": "#7B88A8",
    "punctuation": "#A3B0CC",
    "operator": "#A3B0CC",
    "keyword": "#FF66A8",
    "string": "#F2C96B",
    "attrValue": "#F2C96B",
    "function": "#7CA2FF",
    "builtin": "#7CA2FF",
    "className": "#C49BFF",
    "variable": "#7DD3FC",
    "property": "#7DD3FC",
    "attrName": "#7DD3FC",
    "number": "#FF9470",
    "constant": "#FF9470",
    "regex": "#5CE1B8",
    "inserted": "#5CE1B8",
    "tag": "#FF6B8B",
    "deleted": "#FF6B8B",
}

LIGHT_SEEDS = {
    "background": "#F7F9FE",
    "foreground": "#1B223D",
    "primary": "#4353D6",
    "primaryForeground": "#FFFFFF",
    "codeForeground": "#006B8F",
    "sidebar": "#EEF2FB",
    "card": "#FFFFFF",
    "homeGlow": "#7CA2FF38",
    "border": "#D5DDF0",
    "cardBorder": "#D5DDF0",
    "link": "#2855C7",
    "success": "#0A704E",
    "warning": "#8F5300",
    "error": "#C92646",
    "sidebarStrong": "#E5ECFA",
    "cardStrong": "#FFFFFF",
    "borderStrong": "#A7B6DA",
    "cardBorderStrong": "#A7B6DA",
}

LIGHT_SYNTAX = {
    "comment": "#5C688A",
    "punctuation": "#465173",
    "operator": "#465173",
    "keyword": "#C2186A",
    "string": "#8F5300",
    "attrValue": "#8F5300",
    "function": "#2855C7",
    "builtin": "#2855C7",
    "className": "#7338C2",
    "variable": "#006B8F",
    "property": "#006B8F",
    "attrName": "#006B8F",
    "number": "#B84414",
    "constant": "#B84414",
    "regex": "#0A704E",
    "inserted": "#0A704E",
    "tag": "#C92646",
    "deleted": "#C92646",
}

RAINY_CAFE_SEEDS = {
    "background": "#141016",
    "foreground": "#F4EDE6",
    "primary": "#AD5737",
    "primaryForeground": "#FFFFFF",
    "codeForeground": "#F7CA88",
    "sidebar": "#1C161E",
    "card": "#241D26",
    "border": "#382D3B",
    "cardBorder": "#382D3B",
    "link": "#F2A872",
    "success": "#7BD8B3",
    "warning": "#F7CA88",
    "error": "#FF8FA3",
    "sidebarStrong": "#171219",
    "cardStrong": "#1F1922",
    "borderStrong": "#544459",
    "cardBorderStrong": "#544459",
    "homeGlow": "#F2A8722E",
}

RAINY_CAFE_SYNTAX = {
    "comment": "#9B8D86",
    "punctuation": "#B8ABA4",
    "operator": "#B8ABA4",
    "keyword": "#FF8FA3",
    "string": "#F7CA88",
    "attrValue": "#F7CA88",
    "function": "#F2A872",
    "builtin": "#F2A872",
    "className": "#D7A8F5",
    "variable": "#8AD7E6",
    "property": "#8AD7E6",
    "attrName": "#8AD7E6",
    "number": "#FFAB76",
    "constant": "#FFAB76",
    "regex": "#7BD8B3",
    "inserted": "#7BD8B3",
    "tag": "#FF8FA3",
    "deleted": "#FF8FA3",
}

SUNSET_TRAIN_SEEDS = {
    "background": "#151022",
    "foreground": "#F5EEF8",
    "primary": "#B84062",
    "primaryForeground": "#FFFFFF",
    "codeForeground": "#87D4F5",
    "sidebar": "#1E1730",
    "card": "#281F3E",
    "border": "#3C3057",
    "cardBorder": "#3C3057",
    "link": "#FF9D7E",
    "success": "#6FE0B8",
    "warning": "#FFD07B",
    "error": "#FF82A9",
    "sidebarStrong": "#181228",
    "cardStrong": "#211934",
    "borderStrong": "#584780",
    "cardBorderStrong": "#584780",
    "homeGlow": "#FF9D7E30",
}

SUNSET_TRAIN_SYNTAX = {
    "comment": "#9A8BB0",
    "punctuation": "#B9AAC9",
    "operator": "#B9AAC9",
    "keyword": "#FF82A9",
    "string": "#FFD07B",
    "attrValue": "#FFD07B",
    "function": "#FF9D7E",
    "builtin": "#FF9D7E",
    "className": "#D3A4FF",
    "variable": "#87D4F5",
    "property": "#87D4F5",
    "attrName": "#87D4F5",
    "number": "#FFB070",
    "constant": "#FFB070",
    "regex": "#6FE0B8",
    "inserted": "#6FE0B8",
    "tag": "#FF82A9",
    "deleted": "#FF82A9",
}

SAKURA_STUDY_SEEDS = {
    "background": "#FBF8F6",
    "foreground": "#2E2326",
    "primary": "#B83760",
    "primaryForeground": "#FFFFFF",
    "codeForeground": "#176360",
    "sidebar": "#F4EDE9",
    "card": "#FFFFFF",
    "border": "#E3D6D0",
    "cardBorder": "#E3D6D0",
    "link": "#245499",
    "success": "#166343",
    "warning": "#824700",
    "error": "#B5245B",
    "sidebarStrong": "#ECE2DC",
    "cardStrong": "#FFFFFF",
    "borderStrong": "#C4B0A8",
    "cardBorderStrong": "#C4B0A8",
    "homeGlow": "#F472B634",
}

SAKURA_STUDY_SYNTAX = {
    "comment": "#69565B",
    "punctuation": "#5F4E52",
    "operator": "#5F4E52",
    "keyword": "#B5245B",
    "string": "#824700",
    "attrValue": "#824700",
    "function": "#245499",
    "builtin": "#245499",
    "className": "#7539A8",
    "variable": "#176360",
    "property": "#176360",
    "attrName": "#176360",
    "number": "#A8401B",
    "constant": "#A8401B",
    "regex": "#166343",
    "inserted": "#166343",
    "tag": "#B5245B",
    "deleted": "#B5245B",
}

CYBER_RAIN_SEEDS = {
    "background": "#090F17",
    "foreground": "#E6F2FA",
    "primary": "#0C768C",
    "primaryForeground": "#FFFFFF",
    "codeForeground": "#72F2E0",
    "sidebar": "#0F1824",
    "card": "#162233",
    "border": "#24374F",
    "cardBorder": "#24374F",
    "link": "#5CE4FF",
    "success": "#5EF2B6",
    "warning": "#FFD166",
    "error": "#FF6EB4",
    "sidebarStrong": "#0C141E",
    "cardStrong": "#121D2C",
    "borderStrong": "#355175",
    "cardBorderStrong": "#355175",
    "homeGlow": "#5CE4FF2E",
}

CYBER_RAIN_SYNTAX = {
    "comment": "#768FA6",
    "punctuation": "#9BB2C7",
    "operator": "#9BB2C7",
    "keyword": "#FF6EB4",
    "string": "#FFD166",
    "attrValue": "#FFD166",
    "function": "#5CE4FF",
    "builtin": "#5CE4FF",
    "className": "#C89BFF",
    "variable": "#72F2E0",
    "property": "#72F2E0",
    "attrName": "#72F2E0",
    "number": "#FF9B71",
    "constant": "#FF9B71",
    "regex": "#5EF2B6",
    "inserted": "#5EF2B6",
    "tag": "#FF6EB4",
    "deleted": "#FF6EB4",
}


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def require_bin(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f"Required tool '{name}' not found on PATH. Install webp tools (e.g. brew install webp).")
    return path


def encode_webp_b64(src_png: Path, tmp_dir: Path, name: str, quality: int, alpha_q: int, resize_w: int, resize_h: int) -> str:
    out_webp = tmp_dir / f"{name}.webp"
    cmd = [
        require_bin("cwebp"),
        "-quiet",
        "-q",
        str(quality),
        "-alpha_q",
        str(alpha_q),
        "-m",
        "6",
        "-resize",
        str(resize_w),
        str(resize_h),
        str(src_png),
        "-o",
        str(out_webp),
    ]
    run(cmd)
    return base64.b64encode(out_webp.read_bytes()).decode("ascii")


def read_rgba_png(path: Path) -> tuple[int, int, bytearray]:
    """Decode an 8-bit RGBA (color_type=6) PNG into (width, height, rgba_bytes)."""
    with path.open("rb") as f:
        sig = f.read(8)
        assert sig == b"\x89PNG\r\n\x1a\n", f"{path} invalid PNG signature"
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
                assert bd == 8 and ct == 6, f"{path} must be 8-bit RGBA (got bd={bd}, ct={ct})"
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


def write_rgba_png(path: Path, w: int, h: int, rgba: bytes | bytearray) -> None:
    """Encode 8-bit RGBA buffer to PNG using zlib."""
    def chunk(tag: bytes, payload: bytes) -> bytes:
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

    stride = w * 4
    raw = bytearray((stride + 1) * h)
    for y in range(h):
        raw[y * (stride + 1)] = 0
        raw[y * (stride + 1) + 1 : (y + 1) * (stride + 1)] = rgba[y * stride : (y + 1) * stride]

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=6)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b""))


def crop_rgba(w: int, h: int, rgba: bytearray, x0: int, y0: int, cw: int, ch: int) -> tuple[int, int, bytearray]:
    assert 0 <= x0 and x0 + cw <= w and 0 <= y0 and y0 + ch <= h
    out = bytearray(cw * ch * 4)
    src_stride = w * 4
    dst_stride = cw * 4
    for dy in range(ch):
        s0 = (y0 + dy) * src_stride + x0 * 4
        d0 = dy * dst_stride
        out[d0 : d0 + dst_stride] = rgba[s0 : s0 + dst_stride]
    return cw, ch, out


def hstack_rgba(frames: list[tuple[int, int, bytearray]]) -> tuple[int, int, bytearray]:
    h = frames[0][1]
    assert all(fh == h for _, fh, _ in frames)
    total_w = sum(fw for fw, _, _ in frames)
    out = bytearray(total_w * h * 4)
    out_stride = total_w * 4
    x_off = 0
    for fw, _, frgba in frames:
        fstride = fw * 4
        for y in range(h):
            s0 = y * fstride
            d0 = y * out_stride + x_off * 4
            out[d0 : d0 + fstride] = frgba[s0 : s0 + fstride]
        x_off += fw
    return total_w, h, out


def build_webp_assets(tmp_dir: Path) -> dict[str, str]:
    night_png = ASSETS_DIR / "gemini-night.png"
    day_png = ASSETS_DIR / "gemini-day.png"

    nw, nh, n_rgba = read_rgba_png(night_png)
    bw, bh, bust_rgba = crop_rgba(nw, nh, n_rgba, 182, 20, 500, 500)
    night_bust_png = tmp_dir / "night-bust.png"
    write_rgba_png(night_bust_png, bw, bh, bust_rgba)

    chibi_names = [
        "chibi-1-toss.png",
        "chibi-2-typing.png",
        "chibi-3-run.png",
        "chibi-4-cheer.png",
    ]
    cropped_frames = {}
    for cname in chibi_names:
        cw, ch, crgba = read_rgba_png(CHIBI_FRAMES_DIR / cname)
        cropped_frames[cname] = crop_rgba(cw, ch, crgba, 0, 168, 356, 440)

    sw, sh, strip_rgba = hstack_rgba([cropped_frames[n] for n in chibi_names])
    chibi_strip_png = tmp_dir / "chibi-strip-4.png"
    write_rgba_png(chibi_strip_png, sw, sh, strip_rgba)

    pw, ph, pair_rgba = hstack_rgba([
        cropped_frames["chibi-2-typing.png"],
        cropped_frames["chibi-4-cheer.png"],
    ])
    chibi_pair_png = tmp_dir / "chibi-pair-24.png"
    write_rgba_png(chibi_pair_png, pw, ph, pair_rgba)

    tw, th, typing_rgba = cropped_frames["chibi-2-typing.png"]
    chibi_typing_png = tmp_dir / "chibi-typing-crop.png"
    write_rgba_png(chibi_typing_png, tw, th, typing_rgba)

    return {
        "night_home": encode_webp_b64(night_png, tmp_dir, "night_home", 86, 95, 0, 880),
        "night_chat": encode_webp_b64(night_png, tmp_dir, "night_chat", 84, 92, 0, 540),
        "night_bust": encode_webp_b64(night_bust_png, tmp_dir, "night_bust", 86, 95, 360, 360),
        "day_home": encode_webp_b64(day_png, tmp_dir, "day_home", 86, 95, 0, 880),
        "day_chat": encode_webp_b64(day_png, tmp_dir, "day_chat", 84, 92, 0, 540),
        "chibi_strip_4": encode_webp_b64(chibi_strip_png, tmp_dir, "chibi_strip_4", 88, 96, 1120, 346),
        "chibi_pair_24": encode_webp_b64(chibi_pair_png, tmp_dir, "chibi_pair_24", 88, 96, 560, 346),
        "chibi_typing_chat": encode_webp_b64(chibi_typing_png, tmp_dir, "chibi_typing_chat", 86, 95, 220, 272),
    }


def make_logo_svg() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128">
  <defs>
    <linearGradient id="bg-g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#1A203A"/>
      <stop offset="100%" stop-color="#0B0E1A"/>
    </linearGradient>
    <linearGradient id="ring-g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#7DD3FC"/>
      <stop offset="50%" stop-color="#8294FF"/>
      <stop offset="100%" stop-color="#FF66A8"/>
    </linearGradient>
    <linearGradient id="star-pink" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FF88BE"/>
      <stop offset="100%" stop-color="#FF66A8"/>
    </linearGradient>
    <linearGradient id="star-gold" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFE18D"/>
      <stop offset="100%" stop-color="#F2C96B"/>
    </linearGradient>
  </defs>
  <circle cx="64" cy="64" r="50" fill="url(#bg-g)" stroke="url(#ring-g)" stroke-width="3.2"/>
  <ellipse cx="64" cy="64" rx="44" ry="20" transform="rotate(-24 64 64)" fill="none" stroke="#8294FF" stroke-opacity="0.55" stroke-width="1.6" stroke-dasharray="6 4"/>
  <ellipse cx="64" cy="64" rx="44" ry="20" transform="rotate(24 64 64)" fill="none" stroke="#7DD3FC" stroke-opacity="0.45" stroke-width="1.4" stroke-dasharray="3 5"/>
  <path d="M51 32 Q51 54 73 54 Q51 54 51 76 Q51 54 29 54 Q51 54 51 32 Z" fill="url(#star-pink)"/>
  <path d="M80 54 Q80 71 97 71 Q80 71 80 88 Q80 71 63 71 Q80 71 80 54 Z" fill="url(#star-gold)"/>
  <path d="M40 78 Q40 84 46 84 Q40 84 40 90 Q40 84 34 84 Q40 84 40 78 Z" fill="#7DD3FC"/>
  <path d="M84 34 Q84 39 89 39 Q84 39 84 44 Q84 39 79 39 Q84 39 84 34 Z" fill="#E8ECF8"/>
</svg>
"""


def make_01_hologram_home(b64_night: str) -> str:
    import math
    ticks = []
    for deg in range(0, 360, 15):
        r1 = 314
        r2 = 326 if deg % 45 == 0 else 320
        rad = math.radians(deg)
        x1 = 1420 + r1 * math.cos(rad)
        y1 = 385 + r1 * math.sin(rad)
        x2 = 1420 + r2 * math.cos(rad)
        y2 = 385 + r2 * math.sin(rad)
        ticks.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
    ticks_svg = "\n      ".join(ticks)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
  <defs>
    <style>
      @keyframes holo-cw {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes holo-ccw {{ from {{ transform: rotate(360deg); }} to {{ transform: rotate(0deg); }} }}
      @keyframes holo-3d-pad-cw {{
        from {{ transform: perspective(850px) rotateX(72deg) rotateZ(0deg); }}
        to {{ transform: perspective(850px) rotateX(72deg) rotateZ(360deg); }}
      }}
      @keyframes holo-3d-pad-ccw {{
        from {{ transform: perspective(850px) rotateX(72deg) rotateZ(360deg); }}
        to {{ transform: perspective(850px) rotateX(72deg) rotateZ(0deg); }}
      }}
      @keyframes holo-3d-gyro {{
        from {{ transform: perspective(900px) rotateX(62deg) rotateY(22deg) rotateZ(0deg); }}
        to {{ transform: perspective(900px) rotateX(62deg) rotateY(22deg) rotateZ(360deg); }}
      }}
      @keyframes hud-flow {{ from {{ stroke-dashoffset: 320; }} to {{ stroke-dashoffset: 0; }} }}
      @keyframes beam-pulse {{ 0%, 100% {{ opacity: 0.34; }} 50% {{ opacity: 0.62; }} }}
      @keyframes char-float {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-9px); }} }}
      @keyframes sweep-scan {{ 0% {{ transform: translateY(0px); opacity: 0; }} 12% {{ opacity: 0.55; }} 88% {{ opacity: 0.55; }} 100% {{ transform: translateY(680px); opacity: 0; }} }}
      @keyframes sheen-move {{ 0% {{ transform: translateX(-340px); }} 100% {{ transform: translateX(920px); }} }}
      @keyframes rgb-shift-r {{
        0%, 96.4% {{ transform: translateX(0px); opacity: 0; }}
        96.6% {{ transform: translateX(-7px); opacity: 0.72; }}
        97.2% {{ transform: translateX(5px); opacity: 0.52; }}
        97.9%, 100% {{ transform: translateX(0px); opacity: 0; }}
      }}
      @keyframes rgb-shift-c {{
        0%, 96.4% {{ transform: translateX(0px); opacity: 0; }}
        96.6% {{ transform: translateX(7px); opacity: 0.72; }}
        97.2% {{ transform: translateX(-5px); opacity: 0.52; }}
        97.9%, 100% {{ transform: translateX(0px); opacity: 0; }}
      }}
      @keyframes eq-dance {{
        0%, 100% {{ transform: scaleY(0.26); }}
        50% {{ transform: scaleY(1); }}
      }}
      @keyframes star-blink {{
        0%, 100% {{ opacity: 0.32; transform: scale(0.78); }}
        50% {{ opacity: 1; transform: scale(1.22); }}
      }}
      .ring-outer {{ animation: holo-cw 44s linear infinite; transform-origin: 1420px 385px; }}
      .ring-inner {{ animation: holo-ccw 28s linear infinite; transform-origin: 1420px 385px; }}
      .sonar-sweep {{ animation: holo-cw 9s linear infinite; transform-origin: 1420px 385px; }}
      .pad-3d-cw {{ animation: holo-3d-pad-cw 18s linear infinite; transform-origin: 1425px 650px; }}
      .pad-3d-ccw {{ animation: holo-3d-pad-ccw 12s linear infinite; transform-origin: 1425px 650px; }}
      .gyro-3d {{ animation: holo-3d-gyro 22s linear infinite; transform-origin: 1420px 385px; }}
      .hud-pulse {{ stroke-dasharray: 48 272; animation: hud-flow 3.6s linear infinite; }}
      .hud-pulse-slow {{ stroke-dasharray: 36 284; animation: hud-flow 5.4s linear infinite reverse; }}
      .beam {{ animation: beam-pulse 5.2s ease-in-out infinite; }}
      .char-main {{ animation: char-float 8s ease-in-out infinite; }}
      .rgb-r {{ animation: rgb-shift-r 15s linear infinite; }}
      .rgb-c {{ animation: rgb-shift-c 15s linear infinite; }}
      .scan-sweep {{ animation: sweep-scan 6.5s linear infinite; }}
      .sheen-bar {{ animation: sheen-move 8s ease-in-out infinite; }}
      .eq {{ transform-box: fill-box; transform-origin: 50% 100%; }}
      .eq1 {{ animation: eq-dance 1.15s ease-in-out infinite; }}
      .eq2 {{ animation: eq-dance 1.55s ease-in-out infinite 0.15s; }}
      .eq3 {{ animation: eq-dance 1.05s ease-in-out infinite 0.35s; }}
      .eq4 {{ animation: eq-dance 1.75s ease-in-out infinite 0.1s; }}
      .eq5 {{ animation: eq-dance 1.3s ease-in-out infinite 0.45s; }}
      .eq6 {{ animation: eq-dance 1.5s ease-in-out infinite 0.25s; }}
      .eq7 {{ animation: eq-dance 1.1s ease-in-out infinite 0.6s; }}
      .eq8 {{ animation: eq-dance 1.65s ease-in-out infinite 0.38s; }}
      .eq9 {{ animation: eq-dance 1.25s ease-in-out infinite 0.52s; }}
      .tw1 {{ animation: star-blink 5.5s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      .tw2 {{ animation: star-blink 7.5s ease-in-out infinite 1.8s; transform-box: fill-box; transform-origin: center; }}
      .smil-static {{ opacity: 0; }}
      @media (prefers-reduced-motion: reduce) {{
        .ring-outer, .ring-inner, .sonar-sweep, .pad-3d-cw, .pad-3d-ccw, .gyro-3d,
        .hud-pulse, .hud-pulse-slow, .beam, .char-main, .scan-sweep, .sheen-bar,
        .eq1, .eq2, .eq3, .eq4, .eq5, .eq6, .eq7, .eq8, .eq9, .tw1, .tw2 {{ animation: none !important; }}
        .pad-3d-cw, .pad-3d-ccw {{ transform: perspective(850px) rotateX(72deg); }}
        .gyro-3d {{ transform: perspective(900px) rotateX(62deg) rotateY(22deg); }}
        .rgb-r, .rgb-c {{ animation: none !important; opacity: 0 !important; }}
        .eq {{ transform: scaleY(0.68); }}
        .scan-sweep, .sheen-bar {{ opacity: 0; }}
        .tw1, .tw2 {{ opacity: 0.85; }}
        .smil-live {{ display: none; }}
        .smil-static {{ opacity: 0.85; }}
      }}
    </style>
    <radialGradient id="holo-aura" cx="74%" cy="42%" r="44%">
      <stop offset="0%" stop-color="#5561E0" stop-opacity="0.44"/>
      <stop offset="48%" stop-color="#7DD3FC" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#0B0E1A" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="emitter-pad" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#7DD3FC" stop-opacity="0.72"/>
      <stop offset="55%" stop-color="#5561E0" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#0B0E1A" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="holo-cone" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0%" stop-color="#7DD3FC" stop-opacity="0.46"/>
      <stop offset="48%" stop-color="#8294FF" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#0B0E1A" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="sonar-grad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#7DD3FC" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#7DD3FC" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="sweep-grad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#7DD3FC" stop-opacity="0"/>
      <stop offset="50%" stop-color="#7DD3FC" stop-opacity="0.44"/>
      <stop offset="100%" stop-color="#7DD3FC" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="sheen-white" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <mask id="holo-sheen-mask">
      <g transform="rotate(-18 1435 390)">
        <rect class="sheen-bar" x="1080" y="-40" width="140" height="920" fill="url(#sheen-white)"/>
      </g>
    </mask>
    <pattern id="holo-scan" width="8" height="4" patternUnits="userSpaceOnUse">
      <rect width="8" height="1" fill="#7DD3FC" fill-opacity="0.11"/>
    </pattern>
    <filter id="tint-r">
      <feColorMatrix type="matrix" values="1 0 0 0 0  0 0.15 0 0 0  0 0.25 0 0 0  0 0 0 0.78 0"/>
    </filter>
    <filter id="tint-c">
      <feColorMatrix type="matrix" values="0.15 0 0 0 0  0 0.9 0 0 0  0 0 1 0 0  0 0 0 0.78 0"/>
    </filter>
    <clipPath id="holo-zone">
      <polygon points="1210,655 1660,655 1785,42 1085,42"/>
    </clipPath>
    <path id="holo-sat-orb-1" d="M 1095 385 A 325 112 0 1 1 1745 385 A 325 112 0 1 1 1095 385" fill="none"/>
    <path id="holo-sat-orb-2" d="M 1420 140 A 138 250 0 1 0 1420 630 A 138 250 0 1 0 1420 140" fill="none"/>
    <g id="star4">
      <path d="M0 -13 Q0 0 13 0 Q0 0 0 13 Q0 0 -13 0 Q0 0 0 -13 Z"/>
    </g>
    <image id="night-hero" width="710" height="947" href="data:image/webp;base64,{b64_night}"/>
  </defs>

  <rect width="100%" height="100%" fill="#0B0E1A"/>
  <rect width="100%" height="100%" fill="url(#holo-aura)"/>

  <!-- 3D Perspective Holographic Emitter Pad & Upward Cone -->
  <ellipse cx="1425" cy="656" rx="310" ry="58" fill="url(#emitter-pad)"/>
  <g class="pad-3d-cw" fill="none">
    <circle cx="1425" cy="650" r="245" stroke="#7DD3FC" stroke-opacity="0.68" stroke-width="2.6" stroke-dasharray="34 14 10 14"/>
    <circle cx="1425" cy="650" r="215" stroke="#8294FF" stroke-opacity="0.45" stroke-width="1.4"/>
  </g>
  <g class="pad-3d-ccw" fill="none">
    <circle cx="1425" cy="650" r="165" stroke="#FF66A8" stroke-opacity="0.62" stroke-width="2.2" stroke-dasharray="18 14"/>
  </g>
  <polygon class="beam" points="1210,655 1660,655 1785,42 1085,42" fill="url(#holo-cone)"/>

  <!-- Counter-rotating 2D Radar Rings + 3D Gyroscopic Ring + Sonar Sweep -->
  <g class="sonar-sweep">
    <path d="M1420 385 L1420 75 A310 310 0 0 1 1688 230 Z" fill="url(#sonar-grad)"/>
  </g>
  <g class="ring-outer" fill="none" stroke="#8294FF">
    <circle cx="1420" cy="385" r="328" stroke-opacity="0.42" stroke-width="1.6" stroke-dasharray="22 10 6 10"/>
    <circle cx="1420" cy="385" r="348" stroke-opacity="0.20" stroke-width="1"/>
    <g stroke-opacity="0.58" stroke-width="1.4">
      {ticks_svg}
    </g>
  </g>
  <g class="gyro-3d" fill="none">
    <circle cx="1420" cy="385" r="295" stroke="#7DD3FC" stroke-opacity="0.55" stroke-width="2.2" stroke-dasharray="48 20 12 20"/>
    <circle cx="1420" cy="385" r="275" stroke="#C49BFF" stroke-opacity="0.32" stroke-width="1.2"/>
  </g>
  <g class="ring-inner" fill="none">
    <circle cx="1420" cy="385" r="244" stroke="#FF66A8" stroke-opacity="0.38" stroke-width="1.5" stroke-dasharray="10 12"/>
    <circle cx="1420" cy="385" r="214" stroke="#7DD3FC" stroke-opacity="0.32" stroke-width="1"/>
    <line x1="1176" y1="385" x2="1664" y2="385" stroke="#7DD3FC" stroke-opacity="0.22" stroke-width="1" stroke-dasharray="4 8"/>
    <line x1="1420" y1="141" x2="1420" y2="629" stroke="#7DD3FC" stroke-opacity="0.22" stroke-width="1" stroke-dasharray="4 8"/>
  </g>

  <!-- Main right-side character + RGB chromatic glitch + cone-clipped scanlines & sheen mask -->
  <g class="char-main" opacity="0.9">
    <use class="rgb-r" href="#night-hero" x="1080" y="32" filter="url(#tint-r)"/>
    <use class="rgb-c" href="#night-hero" x="1080" y="32" filter="url(#tint-c)"/>
    <use href="#night-hero" x="1080" y="32"/>
  </g>
  <g clip-path="url(#holo-zone)">
    <rect x="1085" y="42" width="700" height="615" fill="url(#holo-scan)"/>
    <rect x="1085" y="42" width="700" height="615" fill="#7DD3FC" fill-opacity="0.16" mask="url(#holo-sheen-mask)"/>
    <rect class="scan-sweep" x="1085" y="42" width="700" height="24" fill="url(#sweep-grad)"/>
  </g>

  <!-- SMIL Orbital Micro-Satellites (disabled cleanly under reduced-motion) -->
  <g class="smil-live">
    <g>
      <path d="M0 -8 Q0 0 8 0 Q0 0 0 8 Q0 0 -8 0 Q0 0 0 -8 Z" fill="#7DD3FC"/>
      <animateMotion dur="11s" repeatCount="indefinite"><mpath href="#holo-sat-orb-1"/></animateMotion>
    </g>
    <g>
      <path d="M0 -7 Q0 0 7 0 Q0 0 0 7 Q0 0 -7 0 Q0 0 0 -7 Z" fill="#FF66A8"/>
      <animateMotion dur="14s" repeatCount="indefinite"><mpath href="#holo-sat-orb-2"/></animateMotion>
    </g>
  </g>
  <g class="smil-static">
    <path d="M1135 322 Q1135 330 1143 330 Q1135 330 1135 338 Q1135 330 1127 330 Q1135 330 1135 322 Z" fill="#7DD3FC"/>
    <path d="M1535 162 Q1535 169 1542 169 Q1535 169 1535 176 Q1535 169 1528 169 Q1535 169 1535 162 Z" fill="#FF66A8"/>
  </g>

  <!-- Upper-left & upper-right flowing sci-fi HUD energy traces -->
  <g fill="none" stroke-linecap="round">
    <path d="M52 165 L52 54 L260 54" stroke="#8294FF" stroke-opacity="0.32" stroke-width="1.6"/>
    <path class="hud-pulse" d="M52 165 L52 54 L260 54" stroke="#7DD3FC" stroke-opacity="0.88" stroke-width="2.4"/>
    <path d="M1868 165 L1868 54 L1660 54" stroke="#8294FF" stroke-opacity="0.32" stroke-width="1.6"/>
    <path class="hud-pulse-slow" d="M1868 165 L1868 54 L1660 54" stroke="#FF66A8" stroke-opacity="0.85" stroke-width="2.4"/>
  </g>
  <g transform="translate(116, 148)"><use href="#star4" class="tw1" fill="#7DD3FC"/></g>
  <g transform="translate(1058, 172) scale(0.8)"><use href="#star4" class="tw2" fill="#FF66A8"/></g>
  <g transform="translate(1822, 175) scale(0.9)"><use href="#star4" class="tw1" fill="#F2C96B"/></g>

  <!-- Left 9-bar equalizer with crisp HUD bracket (inside active top-60% Home visibility zone) -->
  <g transform="translate(56, 488)">
    <path d="M-8 94 L-8 104 L126 104" fill="none" stroke="#8294FF" stroke-opacity="0.48" stroke-width="1.4"/>
    <g opacity="0.82">
      <rect class="eq eq1" x="0" y="24" width="6" height="62" rx="3" fill="#7DD3FC"/>
      <rect class="eq eq2" x="13" y="8" width="6" height="78" rx="3" fill="#8294FF"/>
      <rect class="eq eq3" x="26" y="34" width="6" height="52" rx="3" fill="#FF66A8"/>
      <rect class="eq eq4" x="39" y="0" width="6" height="86" rx="3" fill="#C49BFF"/>
      <rect class="eq eq5" x="52" y="20" width="6" height="66" rx="3" fill="#F2C96B"/>
      <rect class="eq eq6" x="65" y="10" width="6" height="76" rx="3" fill="#8294FF"/>
      <rect class="eq eq7" x="78" y="30" width="6" height="56" rx="3" fill="#5CE1B8"/>
      <rect class="eq eq8" x="91" y="16" width="6" height="70" rx="3" fill="#FF66A8"/>
      <rect class="eq eq9" x="104" y="38" width="6" height="48" rx="3" fill="#7DD3FC"/>
    </g>
  </g>
</svg>
"""


def make_01_hologram_chat(b64_bust: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1000" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
  <defs>
    <style>
      @keyframes chat-cw {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes chat-ccw {{ from {{ transform: rotate(360deg); }} to {{ transform: rotate(0deg); }} }}
      @keyframes chat-dash {{ from {{ stroke-dashoffset: 240; }} to {{ stroke-dashoffset: 0; }} }}
      @keyframes comms-dot {{ 0%, 100% {{ opacity: 0.4; transform: scale(0.85); }} 50% {{ opacity: 1; transform: scale(1.2); }} }}
      .bezel-cw {{ animation: chat-cw 34s linear infinite; transform-origin: 1360px 790px; }}
      .bezel-ccw {{ animation: chat-ccw 22s linear infinite; transform-origin: 1360px 790px; }}
      .chat-sonar {{ animation: chat-cw 8s linear infinite; transform-origin: 1360px 790px; }}
      .bezel-flow {{ stroke-dasharray: 42 198; animation: chat-dash 4s linear infinite; }}
      .comms-live {{ animation: comms-dot 2.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      @media (prefers-reduced-motion: reduce) {{
        .bezel-cw, .bezel-ccw, .chat-sonar, .bezel-flow, .comms-live {{ animation: none !important; }}
        .comms-live {{ opacity: 0.9; }}
      }}
    </style>
    <clipPath id="comms-clip">
      <circle cx="1360" cy="790" r="108"/>
    </clipPath>
    <radialGradient id="comms-glow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#5561E0" stop-opacity="0.58"/>
      <stop offset="75%" stop-color="#1A203A" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#0B0E1A" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="chat-sonar-g" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#7DD3FC" stop-opacity="0.4"/>
      <stop offset="100%" stop-color="#7DD3FC" stop-opacity="0"/>
    </linearGradient>
    <pattern id="chat-scan" width="6" height="4" patternUnits="userSpaceOnUse">
      <rect width="6" height="1" fill="#7DD3FC" fill-opacity="0.16"/>
    </pattern>
    <image id="night-bust" width="216" height="216" href="data:image/webp;base64,{b64_bust}"/>
  </defs>

  <!-- Central reading column (x=340..1240) kept 100% clean -->
  <g opacity="0.18">
    <circle cx="1360" cy="790" r="112" fill="url(#comms-glow)"/>
    <g clip-path="url(#comms-clip)">
      <use href="#night-bust" x="1252" y="684"/>
      <path class="chat-sonar" d="M1360 790 L1360 682 A108 108 0 0 1 1454 736 Z" fill="url(#chat-sonar-g)"/>
      <rect x="1252" y="682" width="216" height="216" fill="url(#chat-scan)"/>
    </g>
    <circle cx="1360" cy="790" r="108" fill="none" stroke="#7DD3FC" stroke-width="1.6"/>
    <circle class="bezel-flow" cx="1360" cy="790" r="114" fill="none" stroke="#7DD3FC" stroke-width="2" stroke-linecap="round"/>
    <g class="bezel-cw" fill="none" stroke="#8294FF">
      <circle cx="1360" cy="790" r="121" stroke-width="1.2" stroke-dasharray="16 8 4 8"/>
    </g>
    <g class="bezel-ccw" fill="none" stroke="#FF66A8">
      <circle cx="1360" cy="790" r="131" stroke-width="1" stroke-dasharray="6 10"/>
    </g>
    <circle class="comms-live" cx="1444" cy="706" r="5" fill="#5CE1B8"/>
  </g>
</svg>
"""


def make_02_twin_theater_home(b64_strip: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
  <defs>
    <style>
      @keyframes px-rise {{
        0% {{ transform: translateY(0px); opacity: 0; }}
        18% {{ opacity: 0.85; }}
        82% {{ opacity: 0.85; }}
        100% {{ transform: translateY(-360px); opacity: 0; }}
      }}
      @keyframes pcb-flow {{ from {{ stroke-dashoffset: 360; }} to {{ stroke-dashoffset: 0; }} }}
      @keyframes stage-flow {{ from {{ stroke-dashoffset: 240; }} to {{ stroke-dashoffset: 0; }} }}
      @keyframes twin-a-frames {{
        0% {{ transform: translateX(0px); animation-timing-function: steps(1, end); }}
        25% {{ transform: translateX(-588px); animation-timing-function: steps(1, end); }}
        50% {{ transform: translateX(-392px); animation-timing-function: steps(1, end); }}
        75% {{ transform: translateX(-588px); animation-timing-function: steps(1, end); }}
        92% {{ transform: translateX(0px); animation-timing-function: steps(1, end); }}
        100% {{ transform: translateX(0px); }}
      }}
      @keyframes twin-a-motion {{
        0% {{ transform: translate(0px, 0px); opacity: 1; }}
        10% {{ transform: translate(-8px, 0px); opacity: 1; }}
        16% {{ transform: translate(10px, -6px); opacity: 1; }}
        25% {{ transform: translate(0px, 0px); opacity: 1; }}
        35% {{ transform: translate(0px, -12px); opacity: 1; }}
        44% {{ transform: translate(0px, 0px); opacity: 1; }}
        50% {{ transform: translate(0px, 0px); opacity: 1; }}
        56% {{ transform: translate(46px, -10px); opacity: 1; }}
        62% {{ transform: translate(92px, 0px); opacity: 1; }}
        68% {{ transform: translate(138px, -10px); opacity: 1; }}
        75% {{ transform: translate(185px, 0px); opacity: 1; }}
        81% {{ transform: translate(185px, -28px); opacity: 1; }}
        87% {{ transform: translate(185px, 0px); opacity: 1; }}
        92% {{ transform: translate(185px, 0px); opacity: 1; }}
        95% {{ transform: translate(185px, 0px); opacity: 0; }}
        96% {{ transform: translate(0px, 0px); opacity: 0; }}
        100% {{ transform: translate(0px, 0px); opacity: 1; }}
      }}
      @keyframes twin-b-frames {{
        0% {{ transform: translateX(-196px); animation-timing-function: steps(1, end); }}
        62% {{ transform: translateX(-588px); animation-timing-function: steps(1, end); }}
        82% {{ transform: translateX(-196px); animation-timing-function: steps(1, end); }}
        100% {{ transform: translateX(-196px); }}
      }}
      @keyframes twin-b-motion {{
        0%, 10%, 20%, 30%, 40%, 50%, 60% {{ transform: translateY(0px); }}
        5%, 15%, 25%, 35%, 45%, 55% {{ transform: translateY(-3px); }}
        62% {{ transform: translateY(0px); }}
        72% {{ transform: translateY(-26px); }}
        82% {{ transform: translateY(0px); }}
        90% {{ transform: translateY(-3px); }}
        100% {{ transform: translateY(0px); }}
      }}
      @keyframes star-vis {{
        0%, 4% {{ opacity: 0; transform: scale(0.4); }}
        8% {{ opacity: 1; transform: scale(1.1); }}
        25% {{ opacity: 1; transform: scale(0.95); }}
        28%, 100% {{ opacity: 0; transform: scale(0.2); }}
      }}
      @keyframes code-pop {{
        0%, 27% {{ transform: translateY(12px) scale(0.75); opacity: 0; }}
        31% {{ transform: translateY(0px) scale(1); opacity: 1; }}
        55% {{ transform: translateY(-5px) scale(1); opacity: 1; }}
        60%, 100% {{ transform: translateY(-12px) scale(0.8); opacity: 0; }}
      }}
      @keyframes cur-blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0.15; }} }}
      .px1 {{ animation: px-rise 8s linear infinite; }}
      .px2 {{ animation: px-rise 10.5s linear infinite 2s; }}
      .px3 {{ animation: px-rise 9.5s linear infinite 4.5s; }}
      .px4 {{ animation: px-rise 11.5s linear infinite 6.5s; }}
      .pcb-pulse {{ stroke-dasharray: 56 304; animation: pcb-flow 3.8s linear infinite; }}
      .pcb-pulse-2 {{ stroke-dasharray: 42 318; animation: pcb-flow 4.6s linear infinite 1.2s; }}
      .stage-pulse {{ stroke-dasharray: 64 176; animation: stage-flow 2.8s linear infinite; }}
      .ta-frame {{ animation: twin-a-frames 16s linear infinite; }}
      .ta-move {{ animation: twin-a-motion 16s ease-in-out infinite; }}
      .tb-frame {{ animation: twin-b-frames 16s linear infinite; }}
      .tb-move {{ animation: twin-b-motion 16s ease-in-out infinite; }}
      .arc-star-vis {{ animation: star-vis 16s linear infinite; transform-box: fill-box; transform-origin: center; }}
      .code-bubble {{ animation: code-pop 16s ease-out infinite; transform-box: fill-box; transform-origin: center bottom; }}
      .px-cur {{ animation: cur-blink 0.9s steps(1, end) infinite; }}
      .smil-static {{ opacity: 0; }}
      @media (prefers-reduced-motion: reduce) {{
        .px1, .px2, .px3, .px4, .pcb-pulse, .pcb-pulse-2, .stage-pulse,
        .ta-frame, .ta-move, .tb-frame, .tb-move, .arc-star-vis, .code-bubble, .px-cur {{
          animation: none !important;
        }}
        .px1, .px2, .px3, .px4 {{ transform: translateY(-140px); opacity: 0.65; }}
        .ta-frame {{ transform: translateX(0px); }}
        .tb-frame {{ transform: translateX(-196px); }}
        .code-bubble {{ transform: translateY(0px) scale(1); opacity: 1; }}
        .smil-live {{ display: none; }}
        .smil-static {{ opacity: 0.95; }}
      }}
    </style>
    <radialGradient id="theater-vignette" cx="50%" cy="44%" r="65%">
      <stop offset="50%" stop-color="#0B0E1A" stop-opacity="0"/>
      <stop offset="100%" stop-color="#5561E0" stop-opacity="0.24"/>
    </radialGradient>
    <linearGradient id="stage-rail" gradientUnits="userSpaceOnUse" x1="560" y1="0" x2="1360" y2="0">
      <stop offset="0%" stop-color="#8294FF" stop-opacity="0"/>
      <stop offset="18%" stop-color="#8294FF" stop-opacity="0.8"/>
      <stop offset="50%" stop-color="#FF66A8" stop-opacity="0.85"/>
      <stop offset="82%" stop-color="#7DD3FC" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="#7DD3FC" stop-opacity="0"/>
    </linearGradient>
    <path id="toss-arc" d="M 785 322 Q 960 148 1130 335" fill="none"/>
    <image id="chibi-strip" width="784" height="242" preserveAspectRatio="none" href="data:image/webp;base64,{b64_strip}"/>
  </defs>

  <rect width="100%" height="100%" fill="#0B0E1A"/>
  <rect width="100%" height="100%" fill="url(#theater-vignette)"/>

  <!-- Perimeter tech circuit star-orbit borders with flowing electric pulses -->
  <g fill="none" stroke-linecap="round">
    <path d="M38 250 L38 40 L290 40 M58 190 L58 60 L220 60" stroke="#8294FF" stroke-opacity="0.28" stroke-width="1.8"/>
    <path class="pcb-pulse" d="M38 250 L38 40 L290 40" stroke="#7DD3FC" stroke-opacity="0.92" stroke-width="2.4"/>
    <path d="M1882 250 L1882 40 L1630 40 M1862 190 L1862 60 L1700 60" stroke="#8294FF" stroke-opacity="0.28" stroke-width="1.8"/>
    <path class="pcb-pulse-2" d="M1882 250 L1882 40 L1630 40" stroke="#FF66A8" stroke-opacity="0.9" stroke-width="2.4"/>
    <path d="M38 520 L38 660 L230 660" stroke="#8294FF" stroke-opacity="0.28" stroke-width="1.8"/>
    <path class="pcb-pulse-2" d="M38 520 L38 660 L230 660" stroke="#F2C96B" stroke-opacity="0.85" stroke-width="2.2"/>
    <path d="M1882 520 L1882 660 L1690 660" stroke="#8294FF" stroke-opacity="0.28" stroke-width="1.8"/>
    <path class="pcb-pulse" d="M1882 520 L1882 660 L1690 660" stroke="#C49BFF" stroke-opacity="0.85" stroke-width="2.2"/>
    <circle cx="290" cy="40" r="4" fill="#7DD3FC" fill-opacity="0.65"/>
    <circle cx="1630" cy="40" r="4" fill="#FF66A8" fill-opacity="0.65"/>
    <circle cx="230" cy="660" r="4" fill="#F2C96B" fill-opacity="0.65"/>
    <circle cx="1690" cy="660" r="4" fill="#C49BFF" fill-opacity="0.65"/>
  </g>

  <!-- Parallax rising pixel light particles -->
  <rect class="px1" x="115" y="640" width="7" height="7" fill="#7DD3FC"/>
  <rect class="px2" x="195" y="675" width="5" height="5" fill="#FF66A8"/>
  <rect class="px3" x="285" y="625" width="4" height="4" fill="#F2C96B"/>
  <rect class="px4" x="372" y="655" width="6" height="6" fill="#5CE1B8"/>
  <rect class="px2" x="455" y="615" width="5" height="5" fill="#C49BFF"/>
  <rect class="px1" x="1485" y="620" width="5" height="5" fill="#FF66A8"/>
  <rect class="px3" x="1575" y="655" width="6" height="6" fill="#F2C96B"/>
  <rect class="px4" x="1665" y="635" width="7" height="7" fill="#7DD3FC"/>
  <rect class="px1" x="1755" y="665" width="5" height="5" fill="#C49BFF"/>
  <rect class="px2" x="1825" y="610" width="4" height="4" fill="#5CE1B8"/>

  <!-- Glowing stage rail directly above Home center composer (y=432) -->
  <line x1="560" y1="432" x2="1360" y2="432" stroke="url(#stage-rail)" stroke-opacity="0.45" stroke-width="2" stroke-dasharray="10 6"/>
  <line class="stage-pulse" x1="560" y1="432" x2="1360" y2="432" stroke="#7DD3FC" stroke-opacity="0.9" stroke-width="2.4" stroke-linecap="round"/>
  <circle cx="615" cy="432" r="4" fill="#8294FF"/>
  <circle cx="1305" cy="432" r="4" fill="#7DD3FC"/>

  <!-- Enlarged Twin A (196x242): toss -> cheer -> run right -> cheer -> clean reset -->
  <g class="ta-move">
    <svg x="615" y="190" width="196" height="242" viewBox="0 0 196 242" overflow="hidden">
      <g class="ta-frame">
        <use href="#chibi-strip" x="0" y="0"/>
      </g>
    </svg>
  </g>

  <!-- Enlarged Twin B (196x242): sitting typing -> joyful jump cheer -> typing -->
  <g class="tb-move">
    <svg x="1109" y="190" width="196" height="242" viewBox="0 0 196 242" overflow="hidden">
      <g class="tb-frame">
        <use href="#chibi-strip" x="0" y="0"/>
      </g>
    </svg>
  </g>

  <!-- True SMIL Bezier Parabolic Arc for tossed pink four-pointed star + trailing sparks -->
  <g class="smil-live">
    <g>
      <g class="arc-star-vis">
        <path d="M0 -22 Q0 0 22 0 Q0 0 0 22 Q0 0 -22 0 Q0 0 0 -22 Z" fill="#FF66A8" fill-opacity="0.38"/>
        <path d="M0 -14 Q0 0 14 0 Q0 0 0 14 Q0 0 -14 0 Q0 0 0 -14 Z" fill="#FF66A8"/>
        <path d="M0 -6 Q0 0 6 0 Q0 0 0 6 Q0 0 -6 0 Q0 0 0 -6 Z" fill="#FFFFFF"/>
      </g>
      <animateMotion dur="16s" repeatCount="indefinite" rotate="auto" keyTimes="0;0.05;0.27;1" keyPoints="0;0;1;1" calcMode="linear">
        <mpath href="#toss-arc"/>
      </animateMotion>
    </g>
    <g>
      <g class="arc-star-vis">
        <path d="M0 -8 Q0 0 8 0 Q0 0 0 8 Q0 0 -8 0 Q0 0 0 -8 Z" fill="#F2C96B" fill-opacity="0.9"/>
      </g>
      <animateMotion dur="16s" begin="0.16s" repeatCount="indefinite" keyTimes="0;0.05;0.27;1" keyPoints="0;0;1;1" calcMode="linear">
        <mpath href="#toss-arc"/>
      </animateMotion>
    </g>
    <g>
      <g class="arc-star-vis">
        <path d="M0 -6 Q0 0 6 0 Q0 0 0 6 Q0 0 -6 0 Q0 0 0 -6 Z" fill="#7DD3FC" fill-opacity="0.85"/>
      </g>
      <animateMotion dur="16s" begin="0.32s" repeatCount="indefinite" keyTimes="0;0.05;0.27;1" keyPoints="0;0;1;1" calcMode="linear">
        <mpath href="#toss-arc"/>
      </animateMotion>
    </g>
  </g>
  <g class="smil-static" transform="translate(960, 232)">
    <path d="M0 -20 Q0 0 20 0 Q0 0 0 20 Q0 0 -20 0 Q0 0 0 -20 Z" fill="#FF66A8" fill-opacity="0.35"/>
    <path d="M0 -13 Q0 0 13 0 Q0 0 0 13 Q0 0 -13 0 Q0 0 0 -13 Z" fill="#FF66A8"/>
    <path d="M0 -5 Q0 0 5 0 Q0 0 0 5 Q0 0 -5 0 Q0 0 0 -5 Z" fill="#FFFFFF"/>
  </g>

  <!-- Enlarged crisp pixel code bubble above Twin B's head -->
  <g class="code-bubble" transform="translate(1154, 152)">
    <rect x="0" y="0" width="104" height="46" rx="5" fill="#1A203A" stroke="#8294FF" stroke-width="2"/>
    <polygon points="40,46 52,46 46,56" fill="#1A203A" stroke="#8294FF" stroke-width="1.6"/>
    <line x1="41" y1="46" x2="51" y2="46" stroke="#1A203A" stroke-width="2.5"/>
    <rect x="10" y="10" width="24" height="5" fill="#FF66A8"/>
    <rect x="39" y="10" width="38" height="5" fill="#F2C96B"/>
    <rect x="10" y="20" width="16" height="5" fill="#7DD3FC"/>
    <rect x="31" y="20" width="48" height="5" fill="#5CE1B8"/>
    <rect x="10" y="30" width="36" height="5" fill="#C49BFF"/>
    <rect x="52" y="30" width="20" height="5" fill="#7CA2FF"/>
    <rect class="px-cur" x="77" y="30" width="6" height="5" fill="#E8ECF8"/>
  </g>
</svg>
"""


def make_02_twin_theater_chat(b64_typing: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1000" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
  <defs>
    <style>
      @keyframes quiet-bob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-3px); }} }}
      @keyframes spark-up {{ 0%, 100% {{ transform: translateY(0px) scale(0.8); opacity: 0.3; }} 50% {{ transform: translateY(-10px) scale(1.1); opacity: 0.95; }} }}
      @keyframes base-flow {{ from {{ stroke-dashoffset: 180; }} to {{ stroke-dashoffset: 0; }} }}
      .typing-companion {{ animation: quiet-bob 4s ease-in-out infinite; }}
      .mini-spark {{ animation: spark-up 3.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      .mini-flow {{ stroke-dasharray: 48 132; animation: base-flow 3.2s linear infinite; }}
      @media (prefers-reduced-motion: reduce) {{
        .typing-companion, .mini-spark, .mini-flow {{ animation: none !important; }}
      }}
    </style>
    <image id="chibi-type" width="185" height="228" href="data:image/webp;base64,{b64_typing}"/>
  </defs>

  <!-- Faint outer corner circuit ticks only; central reading column completely clear -->
  <g fill="none" stroke="#8294FF" stroke-opacity="0.14" stroke-width="1.4">
    <path d="M28 110 L28 28 L120 28"/>
    <path d="M1572 110 L1572 28 L1480 28"/>
    <path d="M28 890 L28 972 L120 972"/>
  </g>

  <g opacity="0.25">
    <g class="typing-companion">
      <use href="#chibi-type" x="1295" y="730"/>
      <rect class="mini-spark" x="1330" y="736" width="5" height="5" fill="#F2C96B"/>
      <rect class="mini-spark" x="1354" y="722" width="4" height="4" fill="#FF66A8"/>
    </g>
    <line x1="1280" y1="958" x2="1505" y2="958" stroke="#8294FF" stroke-opacity="0.35" stroke-width="1.5" stroke-dasharray="6 4"/>
    <line class="mini-flow" x1="1280" y1="958" x2="1505" y2="958" stroke="#7DD3FC" stroke-width="2" stroke-linecap="round"/>
  </g>
</svg>
"""


def make_03a_day_terrace_home(b64_day: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
  <defs>
    <style>
      @keyframes cloud-a {{ 0%, 100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(74px); }} }}
      @keyframes cloud-b {{ 0%, 100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(-64px); }} }}
      @keyframes cloud-c {{ 0%, 100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(48px); }} }}
      @keyframes cloud-d {{ 0%, 100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(-38px); }} }}
      @keyframes tyndall {{ 0%, 100% {{ opacity: 0.20; }} 50% {{ opacity: 0.36; }} }}
      @keyframes prism-flow {{ from {{ stroke-dashoffset: 640; }} to {{ stroke-dashoffset: 0; }} }}
      @keyframes glint-sweep {{ 0% {{ transform: translateX(-380px); }} 100% {{ transform: translateX(1980px); }} }}
      @keyframes day-float {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-9px); }} }}
      .c1 {{ animation: cloud-a 26s ease-in-out infinite; }}
      .c2 {{ animation: cloud-b 34s ease-in-out infinite; }}
      .c3 {{ animation: cloud-c 30s ease-in-out infinite; }}
      .c4 {{ animation: cloud-d 42s ease-in-out infinite; }}
      .ray {{ animation: tyndall 10s ease-in-out infinite; }}
      .rb-shimmer {{ stroke-dasharray: 220 420; animation: prism-flow 12s linear infinite; }}
      .sun-glint {{ animation: glint-sweep 11s ease-in-out infinite; }}
      .day-char {{ animation: day-float 9s ease-in-out infinite; }}
      .smil-static {{ opacity: 0; }}
      @media (prefers-reduced-motion: reduce) {{
        .c1, .c2, .c3, .c4, .ray, .rb-shimmer, .sun-glint, .day-char {{ animation: none !important; }}
        .sun-glint {{ opacity: 0; }}
        .smil-live {{ display: none; }}
        .smil-static {{ opacity: 0.72; }}
      }}
    </style>
    <linearGradient id="sky-wash" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#E2EEFF" stop-opacity="0.78"/>
      <stop offset="45%" stop-color="#F7F9FE" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#FFF2F8" stop-opacity="0.72"/>
    </linearGradient>
    <radialGradient id="rb-1" cx="14%" cy="14%" r="48%">
      <stop offset="0%" stop-color="#7CA2FF" stop-opacity="0.28"/>
      <stop offset="48%" stop-color="#7DD3FC" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#F7F9FE" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="rb-2" cx="84%" cy="20%" r="46%">
      <stop offset="0%" stop-color="#F2C96B" stop-opacity="0.20"/>
      <stop offset="55%" stop-color="#FF66A8" stop-opacity="0.13"/>
      <stop offset="100%" stop-color="#F7F9FE" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="rb-3" cx="50%" cy="8%" r="44%">
      <stop offset="0%" stop-color="#C49BFF" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#F7F9FE" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="beam-soft" x1="0" y1="0" x2="0.4" y2="1">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.92"/>
      <stop offset="65%" stop-color="#FFFDF5" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="#F7F9FE" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="glint-white" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.88"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <mask id="prism-glint-mask">
      <g transform="rotate(22 960 320)">
        <rect class="sun-glint" x="0" y="-120" width="220" height="1200" fill="url(#glint-white)"/>
      </g>
    </mask>
    <path id="breeze-1" d="M -60 220 Q 320 140 720 230 T 1560 190 T 1980 220" fill="none"/>
    <path id="breeze-2" d="M -60 390 Q 360 310 780 395 T 1620 330 T 1980 370" fill="none"/>
    <path id="breeze-3" d="M -60 130 Q 410 210 860 120 T 1680 185 T 1980 135" fill="none"/>
    <image id="day-hero" width="710" height="947" href="data:image/webp;base64,{b64_day}"/>
  </defs>

  <rect width="100%" height="100%" fill="#F7F9FE"/>
  <rect width="100%" height="100%" fill="url(#sky-wash)"/>
  <rect width="100%" height="100%" fill="url(#rb-1)"/>
  <rect width="100%" height="100%" fill="url(#rb-2)"/>
  <rect width="100%" height="100%" fill="url(#rb-3)"/>

  <!-- Rainbow prism arc with flowing iridescent shimmer & glint mask -->
  <path d="M90 350 Q760 10 1590 325" fill="none" stroke="#7DD3FC" stroke-opacity="0.22" stroke-width="20"/>
  <path d="M108 364 Q760 30 1572 339" fill="none" stroke="#C49BFF" stroke-opacity="0.18" stroke-width="16"/>
  <path d="M126 378 Q760 50 1554 353" fill="none" stroke="#FF66A8" stroke-opacity="0.15" stroke-width="13"/>
  <path class="rb-shimmer" d="M90 350 Q760 10 1590 325" fill="none" stroke="#FFFFFF" stroke-opacity="0.65" stroke-width="8" stroke-linecap="round"/>

  <!-- Diagonal Tyndall sunbeams + swept prism glint -->
  <g class="ray">
    <polygon points="1040,0 1250,0 1650,860 1380,860" fill="url(#beam-soft)"/>
    <polygon points="1360,0 1550,0 1910,820 1720,820" fill="url(#beam-soft)"/>
    <polygon points="780,0 900,0 1240,820 1090,820" fill="url(#beam-soft)"/>
  </g>
  <rect x="0" y="0" width="1920" height="720" fill="#FFFFFF" fill-opacity="0.32" mask="url(#prism-glint-mask)"/>

  <!-- Multi-depth parallax drifting clouds -->
  <g class="c1" fill="#FFFFFF" fill-opacity="0.78">
    <ellipse cx="260" cy="128" rx="145" ry="40"/>
    <ellipse cx="348" cy="115" rx="98" ry="34"/>
    <ellipse cx="182" cy="136" rx="86" ry="28"/>
  </g>
  <g class="c2" fill="#FFFFFF" fill-opacity="0.72">
    <ellipse cx="1580" cy="148" rx="154" ry="42"/>
    <ellipse cx="1675" cy="134" rx="102" ry="34"/>
    <ellipse cx="1490" cy="154" rx="90" ry="26"/>
  </g>
  <g class="c3" fill="#FFFFFF" fill-opacity="0.64">
    <ellipse cx="890" cy="215" rx="120" ry="32"/>
    <ellipse cx="965" cy="206" rx="78" ry="26"/>
  </g>
  <g class="c4" fill="#FFFFFF" fill-opacity="0.52">
    <ellipse cx="560" cy="285" rx="96" ry="26"/>
    <ellipse cx="622" cy="278" rx="64" ry="21"/>
  </g>

  <!-- SMIL floating prism sparkles & sky petals drifting along breeze curves -->
  <g class="smil-live">
    <g><path d="M0 -9 Q0 0 9 0 Q0 0 0 9 Q0 0 -9 0 Q0 0 0 -9 Z" fill="#FFFFFF" fill-opacity="0.88"/><animateMotion dur="15s" repeatCount="indefinite" rotate="auto"><mpath href="#breeze-1"/></animateMotion></g>
    <g><path d="M0 -7 Q0 0 7 0 Q0 0 0 7 Q0 0 -7 0 Q0 0 0 -7 Z" fill="#FF66A8" fill-opacity="0.55"/><animateMotion dur="19s" begin="-6s" repeatCount="indefinite" rotate="auto"><mpath href="#breeze-2"/></animateMotion></g>
    <g><path d="M0 -8 Q0 0 8 0 Q0 0 0 8 Q0 0 -8 0 Q0 0 0 -8 Z" fill="#F2C96B" fill-opacity="0.62"/><animateMotion dur="17s" begin="-11s" repeatCount="indefinite" rotate="auto"><mpath href="#breeze-3"/></animateMotion></g>
    <g><path d="M0 -6 Q0 0 6 0 Q0 0 0 6 Q0 0 -6 0 Q0 0 0 -6 Z" fill="#7CA2FF" fill-opacity="0.58"/><animateMotion dur="21s" begin="-3s" repeatCount="indefinite" rotate="auto"><mpath href="#breeze-1"/></animateMotion></g>
    <g><path d="M0 -7 Q0 0 7 0 Q0 0 0 7 Q0 0 -7 0 Q0 0 0 -7 Z" fill="#C49BFF" fill-opacity="0.55"/><animateMotion dur="16s" begin="-9s" repeatCount="indefinite" rotate="auto"><mpath href="#breeze-2"/></animateMotion></g>
    <g><path d="M0 -6 Q0 0 6 0 Q0 0 0 6 Q0 0 -6 0 Q0 0 0 -6 Z" fill="#FFFFFF" fill-opacity="0.82"/><animateMotion dur="18s" begin="-14s" repeatCount="indefinite" rotate="auto"><mpath href="#breeze-3"/></animateMotion></g>
  </g>
  <g class="smil-static">
    <path d="M420 190 Q420 198 428 198 Q420 198 420 206 Q420 198 412 198 Q420 198 420 190 Z" fill="#FF66A8" fill-opacity="0.55"/>
    <path d="M1020 155 Q1020 163 1028 163 Q1020 163 1020 171 Q1020 163 1012 163 Q1020 163 1020 155 Z" fill="#F2C96B" fill-opacity="0.65"/>
  </g>

  <g class="day-char" opacity="0.93">
    <use href="#day-hero" x="1080" y="32"/>
  </g>
</svg>
"""


def make_03a_day_terrace_chat(b64_day: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1000" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
  <defs>
    <style>
      @keyframes chat-cloud {{ 0%, 100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(30px); }} }}
      @keyframes corner-tw {{ 0%, 100% {{ opacity: 0.35; transform: scale(0.8); }} 50% {{ opacity: 0.95; transform: scale(1.15); }} }}
      .ur-cloud {{ animation: chat-cloud 34s ease-in-out infinite; }}
      .day-tw {{ animation: corner-tw 6s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      @media (prefers-reduced-motion: reduce) {{
        .ur-cloud, .day-tw {{ animation: none !important; }}
      }}
    </style>
    <radialGradient id="corner-sky" cx="92%" cy="8%" r="20%">
      <stop offset="0%" stop-color="#7CA2FF" stop-opacity="0.16"/>
      <stop offset="55%" stop-color="#C49BFF" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#F7F9FE" stop-opacity="0"/>
    </radialGradient>
    <image id="day-corner" width="320" height="427" href="data:image/webp;base64,{b64_day}"/>
  </defs>

  <rect width="100%" height="100%" fill="url(#corner-sky)"/>
  <g class="ur-cloud" fill="#FFFFFF" fill-opacity="0.16">
    <ellipse cx="1395" cy="92" rx="110" ry="28"/>
    <ellipse cx="1465" cy="84" rx="72" ry="22"/>
  </g>
  <g opacity="0.24">
    <path class="day-tw" d="M1505 560 Q1505 570 1515 570 Q1505 570 1505 580 Q1505 570 1495 570 Q1505 570 1505 560 Z" fill="#C2186A"/>
    <path class="day-tw" d="M1248 640 Q1248 648 1256 648 Q1248 648 1248 656 Q1248 648 1240 648 Q1248 648 1248 640 Z" fill="#2855C7"/>
  </g>
  <use href="#day-corner" x="1220" y="545" opacity="0.16"/>
</svg>
"""


def make_03b_night_observatory_home(b64_night: str) -> str:
    stars = [
        (115, 130, 1.05, "#7DD3FC", "tw-a"),
        (210, 290, 0.78, "#FF66A8", "tw-b"),
        (92, 470, 0.88, "#F2C96B", "tw-c"),
        (330, 180, 0.72, "#7DD3FC", "tw-d"),
        (465, 95, 0.82, "#FF66A8", "tw-b"),
        (560, 240, 0.68, "#F2C96B", "tw-a"),
        (720, 145, 0.75, "#7DD3FC", "tw-c"),
        (970, 120, 0.74, "#F2C96B", "tw-a"),
        (1130, 200, 0.84, "#FF66A8", "tw-c"),
        (1785, 135, 1.08, "#F2C96B", "tw-d"),
        (1845, 315, 0.85, "#FF66A8", "tw-a"),
        (1790, 560, 0.8, "#7DD3FC", "tw-b"),
        (275, 595, 0.82, "#FF66A8", "tw-c"),
        (1660, 88, 0.72, "#7DD3FC", "tw-d"),
        (145, 385, 0.64, "#F2C96B", "tw-d"),
        (860, 275, 0.62, "#FF66A8", "tw-b"),
        (1045, 360, 0.66, "#7DD3FC", "tw-a"),
        (1865, 455, 0.7, "#F2C96B", "tw-c"),
    ]
    star_elems = "\n  ".join(
        f'<g transform="translate({x}, {y}) scale({s})"><use href="#obs-star" class="{cls}" fill="{color}"/></g>'
        for x, y, s, color, cls in stars
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
  <defs>
    <style>
      @keyframes star-tw {{
        0%, 100% {{ opacity: 0.28; transform: scale(0.75); }}
        50% {{ opacity: 1; transform: scale(1.22); }}
      }}
      @keyframes dome-rot {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes obs-3d-ring {{
        from {{ transform: perspective(900px) rotateX(70deg) rotateZ(0deg); }}
        to {{ transform: perspective(900px) rotateX(70deg) rotateZ(360deg); }}
      }}
      @keyframes constell-draw {{
        0%, 100% {{ stroke-dashoffset: 680; opacity: 0.25; }}
        45%, 65% {{ stroke-dashoffset: 0; opacity: 0.68; }}
      }}
      @keyframes meteor-vis {{
        0% {{ opacity: 0; }}
        1.5% {{ opacity: 1; }}
        8% {{ opacity: 0.9; }}
        11%, 100% {{ opacity: 0; }}
      }}
      @keyframes night-float {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-9px); }} }}
      .tw-a {{ animation: star-tw 5.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      .tw-b {{ animation: star-tw 6.8s ease-in-out infinite 1.4s; transform-box: fill-box; transform-origin: center; }}
      .tw-c {{ animation: star-tw 8.1s ease-in-out infinite 2.7s; transform-box: fill-box; transform-origin: center; }}
      .tw-d {{ animation: star-tw 9.4s ease-in-out infinite 0.7s; transform-box: fill-box; transform-origin: center; }}
      .dome-arc {{ animation: dome-rot 95s linear infinite; transform-origin: 960px 680px; }}
      .obs-ring-3d {{ animation: obs-3d-ring 28s linear infinite; transform-origin: 1435px 460px; }}
      .constell-line {{ stroke-dasharray: 680; animation: constell-draw 14s ease-in-out infinite; }}
      .meteor-op {{ animation: meteor-vis 18s linear infinite; }}
      .meteor-op-2 {{ animation: meteor-vis 18s linear infinite 9s; }}
      .night-char {{ animation: night-float 10s ease-in-out infinite; }}
      .smil-static {{ opacity: 0; }}
      @media (prefers-reduced-motion: reduce) {{
        .tw-a, .tw-b, .tw-c, .tw-d, .dome-arc, .obs-ring-3d, .constell-line,
        .meteor-op, .meteor-op-2, .night-char {{ animation: none !important; }}
        .tw-a, .tw-b, .tw-c, .tw-d {{ opacity: 0.88; }}
        .obs-ring-3d {{ transform: perspective(900px) rotateX(70deg); }}
        .constell-line {{ stroke-dashoffset: 0; opacity: 0.45; }}
        .smil-live {{ display: none; }}
        .smil-static {{ opacity: 0.55; }}
      }}
    </style>
    <radialGradient id="neb-tl" cx="16%" cy="18%" r="48%">
      <stop offset="0%" stop-color="#5561E0" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="#0B0E1A" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="neb-br" cx="80%" cy="56%" r="48%">
      <stop offset="0%" stop-color="#C49BFF" stop-opacity="0.28"/>
      <stop offset="50%" stop-color="#FF66A8" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#0B0E1A" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="meteor-tail" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="-160" y2="0">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.98"/>
      <stop offset="35%" stop-color="#7DD3FC" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="#0B0E1A" stop-opacity="0"/>
    </linearGradient>
    <path id="meteor-curve-1" d="M 1680 32 Q 1340 120 1020 275" fill="none"/>
    <path id="meteor-curve-2" d="M 760 22 Q 520 96 290 220" fill="none"/>
    <g id="obs-star">
      <path d="M0 -14 Q0 0 14 0 Q0 0 0 14 Q0 0 -14 0 Q0 0 0 -14 Z"/>
    </g>
    <image id="night-obs-hero" width="710" height="947" href="data:image/webp;base64,{b64_night}"/>
  </defs>

  <rect width="100%" height="100%" fill="#0B0E1A"/>
  <rect width="100%" height="100%" fill="url(#neb-tl)"/>
  <rect width="100%" height="100%" fill="url(#neb-br)"/>

  <!-- Slowly rotating astronomical dome coordinate rings -->
  <g class="dome-arc" fill="none" stroke="#8294FF" stroke-opacity="0.18" stroke-width="1.2">
    <circle cx="960" cy="680" r="620" stroke-dasharray="10 12"/>
    <circle cx="960" cy="680" r="500" stroke-dasharray="4 10"/>
  </g>

  <!-- Constellation line-drawing connecting Gemini stars -->
  <g fill="none" stroke-linecap="round" stroke-linejoin="round">
    <path class="constell-line" d="M 115 130 L 330 180 L 465 95 L 560 240 L 210 290 L 92 470 L 275 595" stroke="#8294FF" stroke-width="1.3"/>
    <path class="constell-line" d="M 720 145 L 970 120 L 1130 200 L 1045 360" stroke="#C49BFF" stroke-width="1.2"/>
  </g>

  <!-- Subtle 3D tilted starlight ring behind character -->
  <g class="obs-ring-3d" fill="none">
    <circle cx="1435" cy="460" r="320" stroke="#F2C96B" stroke-opacity="0.34" stroke-width="1.8" stroke-dasharray="28 14 8 14"/>
    <circle cx="1435" cy="460" r="275" stroke="#7DD3FC" stroke-opacity="0.26" stroke-width="1.2"/>
  </g>

  <!-- SMIL Curved Diagonal Shooting Stars (18s primary + 9s offset secondary) -->
  <g class="smil-live">
    <g>
      <g class="meteor-op">
        <line x1="-160" y1="0" x2="0" y2="0" stroke="url(#meteor-tail)" stroke-width="2.2" stroke-linecap="round"/>
        <circle cx="0" cy="0" r="2.8" fill="#FFFFFF"/>
      </g>
      <animateMotion dur="18s" repeatCount="indefinite" rotate="auto" keyTimes="0;0.11;1" keyPoints="0;1;1" calcMode="linear">
        <mpath href="#meteor-curve-1"/>
      </animateMotion>
    </g>
    <g>
      <g class="meteor-op-2">
        <line x1="-120" y1="0" x2="0" y2="0" stroke="url(#meteor-tail)" stroke-width="1.7" stroke-linecap="round"/>
        <circle cx="0" cy="0" r="2.2" fill="#7DD3FC"/>
      </g>
      <animateMotion dur="18s" begin="9s" repeatCount="indefinite" rotate="auto" keyTimes="0;0.11;1" keyPoints="0;1;1" calcMode="linear">
        <mpath href="#meteor-curve-2"/>
      </animateMotion>
    </g>
  </g>
  <g class="smil-static" transform="translate(1260, 158) rotate(157.7)">
    <line x1="0" y1="0" x2="-160" y2="0" stroke="url(#meteor-tail)" stroke-width="2" stroke-linecap="round"/>
    <circle cx="0" cy="0" r="2.4" fill="#FFFFFF"/>
  </g>

  {star_elems}

  <g class="night-char" opacity="0.93">
    <use href="#night-obs-hero" x="1080" y="32"/>
  </g>
</svg>
"""


def make_03b_night_observatory_chat(b64_night: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1000" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
  <defs>
    <style>
      @keyframes chat-tw {{ 0%, 100% {{ opacity: 0.35; transform: scale(0.8); }} 50% {{ opacity: 0.95; transform: scale(1.15); }} }}
      @keyframes cmeteor-vis {{ 0% {{ opacity: 0; }} 2% {{ opacity: 0.85; }} 10% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
      .ctw1 {{ animation: chat-tw 6.5s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      .ctw2 {{ animation: chat-tw 8.5s ease-in-out infinite 2s; transform-box: fill-box; transform-origin: center; }}
      .cm-op {{ animation: cmeteor-vis 18s linear infinite; }}
      .smil-static {{ opacity: 0; }}
      @media (prefers-reduced-motion: reduce) {{
        .ctw1, .ctw2, .cm-op {{ animation: none !important; }}
        .smil-live {{ display: none; }}
        .smil-static {{ opacity: 0.4; }}
      }}
    </style>
    <linearGradient id="cmeteor-grad" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="-110" y2="0">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.9"/>
      <stop offset="45%" stop-color="#7DD3FC" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="#0B0E1A" stop-opacity="0"/>
    </linearGradient>
    <path id="cmeteor-arc" d="M 1570 36 Q 1410 92 1265 178" fill="none"/>
    <g id="cstar"><path d="M0 -10 Q0 0 10 0 Q0 0 0 10 Q0 0 -10 0 Q0 0 0 -10 Z"/></g>
    <image id="night-corner" width="320" height="427" href="data:image/webp;base64,{b64_night}"/>
  </defs>

  <!-- Central reading column (x=340..1240) completely clean -->
  <g opacity="0.18">
    <g transform="translate(88, 160)"><use href="#cstar" class="ctw1" fill="#7DD3FC"/></g>
    <g transform="translate(1510, 140)"><use href="#cstar" class="ctw2" fill="#F2C96B"/></g>
    <g transform="translate(110, 820) scale(0.85)"><use href="#cstar" class="ctw2" fill="#FF66A8"/></g>
    <g class="smil-live">
      <g>
        <g class="cm-op">
          <line x1="-110" y1="0" x2="0" y2="0" stroke="url(#cmeteor-grad)" stroke-width="1.6" stroke-linecap="round"/>
          <circle cx="0" cy="0" r="2" fill="#FFFFFF"/>
        </g>
        <animateMotion dur="18s" repeatCount="indefinite" rotate="auto" keyTimes="0;0.10;1" keyPoints="0;1;1" calcMode="linear">
          <mpath href="#cmeteor-arc"/>
        </animateMotion>
      </g>
    </g>
    <g class="smil-static" transform="translate(1380, 110) rotate(155.4)">
      <line x1="0" y1="0" x2="-110" y2="0" stroke="url(#cmeteor-grad)" stroke-width="1.5" stroke-linecap="round"/>
    </g>
  </g>
  <use href="#night-corner" x="1220" y="545" opacity="0.15"/>
</svg>
"""


def make_04_overclock_home(b64_pair: str) -> str:
    sparks_cfg = [
        (835, 410, "#FF66A8", 2.2, 0.0, 0.92),
        (860, 404, "#F2C96B", 2.7, 0.35, 1.05),
        (886, 412, "#7DD3FC", 2.4, 0.85, 0.84),
        (912, 398, "#FF66A8", 3.0, 0.15, 1.1),
        (938, 408, "#F2C96B", 2.1, 1.05, 0.98),
        (960, 400, "#FF66A8", 2.8, 0.55, 0.92),
        (986, 409, "#F2C96B", 2.3, 1.35, 1.02),
        (1012, 402, "#7DD3FC", 3.2, 0.75, 0.84),
        (1038, 410, "#FF66A8", 2.5, 1.65, 0.96),
        (1066, 405, "#F2C96B", 2.9, 1.2, 0.88),
        (850, 415, "#C49BFF", 3.4, 1.85, 0.78),
        (898, 414, "#F2C96B", 3.3, 2.0, 0.82),
        (946, 405, "#F2C96B", 2.6, 2.35, 0.90),
        (995, 414, "#FF66A8", 3.5, 2.15, 0.84),
        (1048, 415, "#7DD3FC", 3.1, 1.5, 0.80),
        (1084, 410, "#FF66A8", 2.7, 0.95, 0.85),
    ]
    sparks_svg = []
    spark_classes = []
    for idx, (sx, sy, col, dur, delay, sc) in enumerate(sparks_cfg):
        cls = f"sp{idx}"
        spark_classes.append(
            f".{cls} {{ animation: spark-rise {dur}s ease-out infinite {delay}s; transform-box: fill-box; transform-origin: center; }}"
        )
        sparks_svg.append(
            f'<g transform="translate({sx}, {sy}) scale({sc})"><use href="#mini-spark" class="{cls}" fill="{col}"/></g>'
        )
    spark_css = "\n      ".join(spark_classes)
    spark_nodes = "\n  ".join(sparks_svg)
    spark_reduce = ", ".join(f".sp{i}" for i in range(len(sparks_cfg)))

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
  <defs>
    <style>
      @keyframes ring-cw {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes ring-ccw {{ from {{ transform: rotate(360deg); }} to {{ transform: rotate(0deg); }} }}
      @keyframes gyro-a {{
        from {{ transform: perspective(850px) rotateX(66deg) rotateY(18deg) rotateZ(0deg); }}
        to {{ transform: perspective(850px) rotateX(66deg) rotateY(18deg) rotateZ(360deg); }}
      }}
      @keyframes gyro-b {{
        from {{ transform: perspective(850px) rotateX(66deg) rotateY(-18deg) rotateZ(360deg); }}
        to {{ transform: perspective(850px) rotateX(66deg) rotateY(-18deg) rotateZ(0deg); }}
      }}
      @keyframes charge-surge {{ from {{ stroke-dashoffset: 380; }} to {{ stroke-dashoffset: 0; }} }}
      @keyframes ring-pulse {{ 0%, 100% {{ opacity: 0.56; }} 50% {{ opacity: 1; }} }}
      @keyframes overclock-frames {{
        from {{ transform: translateX(0px); }}
        to {{ transform: translateX(-392px); }}
      }}
      @keyframes overclock-hop {{
        0%, 49% {{ transform: translateY(0px); }}
        55% {{ transform: translateY(-16px); }}
        75% {{ transform: translateY(-22px); }}
        99%, 100% {{ transform: translateY(0px); }}
      }}
      @keyframes spark-rise {{
        0% {{ transform: translateY(0px) scale(0.4) rotate(0deg); opacity: 0; }}
        18% {{ opacity: 0.98; }}
        100% {{ transform: translateY(-185px) scale(1.1) rotate(90deg); opacity: 0; }}
      }}
      @keyframes firework-burst {{
        0%, 84% {{ transform: scale(0.15); opacity: 0; }}
        90% {{ transform: scale(1.15); opacity: 1; }}
        96% {{ transform: scale(1.55); opacity: 0.6; }}
        100% {{ transform: scale(1.85); opacity: 0; }}
      }}
      @keyframes disc-spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes disc-sheen {{ 0% {{ transform: translateX(-180px); }} 100% {{ transform: translateX(180px); }} }}
      @keyframes wave-breath {{
        0% {{ transform: scale(1); opacity: 0.58; }}
        100% {{ transform: scale(1.65); opacity: 0; }}
      }}
      @keyframes beat-tick {{ 0%, 100% {{ transform: scaleY(0.35); }} 50% {{ transform: scaleY(1); }} }}
      .c-ring1 {{ animation: ring-cw 26s linear infinite; transform-origin: 960px 445px; }}
      .c-ring2 {{ animation: ring-ccw 18s linear infinite; transform-origin: 960px 445px; }}
      .c-ring3 {{ animation: ring-cw 13s linear infinite; transform-origin: 960px 445px; }}
      .gyro-a {{ animation: gyro-a 16s linear infinite; transform-origin: 960px 445px; }}
      .gyro-b {{ animation: gyro-b 21s linear infinite; transform-origin: 960px 445px; }}
      .surge-arc {{ stroke-dasharray: 90 290; animation: charge-surge 2.8s linear infinite; }}
      .c-wrap {{ animation: ring-pulse 4s ease-in-out infinite; }}
      .oc-frames {{ animation: overclock-frames 1.6s steps(2, end) infinite; }}
      .oc-hop {{ animation: overclock-hop 1.6s ease-out infinite; }}
      {spark_css}
      .fw-main {{ animation: firework-burst 12s ease-out infinite; transform-box: fill-box; transform-origin: center; }}
      .fw-left {{ animation: firework-burst 12s ease-out infinite 0.16s; transform-box: fill-box; transform-origin: center; }}
      .fw-right {{ animation: firework-burst 12s ease-out infinite 0.32s; transform-box: fill-box; transform-origin: center; }}
      .disc {{ animation: disc-spin 12s linear infinite; transform-box: fill-box; transform-origin: center; }}
      .dsheen {{ animation: disc-sheen 4.5s ease-in-out infinite; }}
      .ripple1 {{ animation: wave-breath 3.6s ease-out infinite; transform-box: fill-box; transform-origin: center; }}
      .ripple2 {{ animation: wave-breath 3.6s ease-out infinite 1.2s; transform-box: fill-box; transform-origin: center; }}
      .ripple3 {{ animation: wave-breath 3.6s ease-out infinite 2.4s; transform-box: fill-box; transform-origin: center; }}
      .bt {{ transform-box: fill-box; transform-origin: 50% 100%; }}
      .bt1 {{ animation: beat-tick 0.9s ease-in-out infinite; }}
      .bt2 {{ animation: beat-tick 1.2s ease-in-out infinite 0.25s; }}
      .bt3 {{ animation: beat-tick 0.8s ease-in-out infinite 0.45s; }}
      .smil-static {{ opacity: 0; }}
      @media (prefers-reduced-motion: reduce) {{
        .c-ring1, .c-ring2, .c-ring3, .gyro-a, .gyro-b, .surge-arc, .c-wrap, .oc-frames, .oc-hop,
        .fw-main, .fw-left, .fw-right, .disc, .dsheen, .ripple1, .ripple2, .ripple3, .bt1, .bt2, .bt3,
        {spark_reduce} {{ animation: none !important; }}
        .gyro-a {{ transform: perspective(850px) rotateX(66deg) rotateY(18deg); }}
        .gyro-b {{ transform: perspective(850px) rotateX(66deg) rotateY(-18deg); }}
        .c-wrap {{ opacity: 0.78; }}
        .fw-main, .fw-left, .fw-right {{ transform: scale(1); opacity: 0.8; }}
        .ripple1 {{ transform: scale(1.2); opacity: 0.4; }}
        .ripple2 {{ transform: scale(1.38); opacity: 0.24; }}
        .ripple3 {{ transform: scale(1.56); opacity: 0.12; }}
        .smil-live {{ display: none; }}
        .smil-static {{ opacity: 0.9; }}
      }}
    </style>
    <radialGradient id="overclock-core" cx="50%" cy="41%" r="46%">
      <stop offset="0%" stop-color="#5561E0" stop-opacity="0.42"/>
      <stop offset="46%" stop-color="#C49BFF" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#0B0E1A" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="disc-vinyl" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#1A203A"/>
      <stop offset="65%" stop-color="#121629"/>
      <stop offset="100%" stop-color="#252E4D"/>
    </radialGradient>
    <linearGradient id="dsheen-grad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <mask id="disc-sheen-mask">
      <g transform="rotate(-32 0 0)">
        <rect class="dsheen" x="-90" y="-95" width="46" height="190" fill="url(#dsheen-grad)"/>
      </g>
    </mask>
    <path id="oc-orb-cw" d="M 960 135 A 310 310 0 1 1 959.9 135" fill="none"/>
    <path id="oc-orb-ccw" d="M 960 195 A 250 250 0 1 0 960.1 195" fill="none"/>
    <g id="mini-spark">
      <path d="M0 -10 Q0 0 10 0 Q0 0 0 10 Q0 0 -10 0 Q0 0 0 -10 Z"/>
    </g>
    <g id="starburst">
      <line x1="0" y1="-34" x2="0" y2="-14" stroke="#FF66A8" stroke-width="2.8" stroke-linecap="round"/>
      <line x1="0" y1="14" x2="0" y2="34" stroke="#F2C96B" stroke-width="2.8" stroke-linecap="round"/>
      <line x1="-34" y1="0" x2="-14" y2="0" stroke="#7DD3FC" stroke-width="2.8" stroke-linecap="round"/>
      <line x1="14" y1="0" x2="34" y2="0" stroke="#C49BFF" stroke-width="2.8" stroke-linecap="round"/>
      <line x1="-24" y1="-24" x2="-10" y2="-10" stroke="#F2C96B" stroke-width="2.2" stroke-linecap="round"/>
      <line x1="10" y1="10" x2="24" y2="24" stroke="#FF66A8" stroke-width="2.2" stroke-linecap="round"/>
      <line x1="24" y1="-24" x2="10" y2="-10" stroke="#7DD3FC" stroke-width="2.2" stroke-linecap="round"/>
      <line x1="-10" y1="10" x2="-24" y2="24" stroke="#C49BFF" stroke-width="2.2" stroke-linecap="round"/>
      <path d="M0 -10 Q0 0 10 0 Q0 0 0 10 Q0 0 -10 0 Q0 0 0 -10 Z" fill="#FFFFFF"/>
    </g>
    <image id="chibi-pair" width="392" height="242" preserveAspectRatio="none" href="data:image/webp;base64,{b64_pair}"/>
  </defs>

  <rect width="100%" height="100%" fill="#0B0E1A"/>
  <rect width="100%" height="100%" fill="url(#overclock-core)"/>

  <!-- Multi-layer 2D + CSS 3D gyroscopic charging orbit rings -->
  <g class="c-wrap" fill="none">
    <g class="c-ring1">
      <circle cx="960" cy="445" r="395" stroke="#8294FF" stroke-opacity="0.48" stroke-width="2.2" stroke-dasharray="32 14 8 14"/>
      <circle cx="960" cy="445" r="416" stroke="#7DD3FC" stroke-opacity="0.24" stroke-width="1.2"/>
    </g>
    <g class="gyro-a">
      <circle cx="960" cy="445" r="358" stroke="#7DD3FC" stroke-opacity="0.62" stroke-width="2.4" stroke-dasharray="60 22 14 22"/>
    </g>
    <g class="gyro-b">
      <circle cx="960" cy="445" r="340" stroke="#FF66A8" stroke-opacity="0.54" stroke-width="2" stroke-dasharray="42 26"/>
    </g>
    <g class="c-ring2">
      <circle cx="960" cy="445" r="310" stroke="#C49BFF" stroke-opacity="0.48" stroke-width="1.8" stroke-dasharray="14 14"/>
      <circle class="surge-arc" cx="960" cy="445" r="310" stroke="#7DD3FC" stroke-width="3.2" stroke-linecap="round"/>
    </g>
    <g class="c-ring3">
      <circle cx="960" cy="445" r="250" stroke="#FF66A8" stroke-opacity="0.50" stroke-width="1.8" stroke-dasharray="22 12 6 12"/>
    </g>
  </g>

  <!-- SMIL Energy Orbs cruising the outer & inner charge rings -->
  <g class="smil-live">
    <g>
      <circle r="6" fill="#7DD3FC"/>
      <path d="M0 -11 Q0 0 11 0 Q0 0 0 11 Q0 0 -11 0 Q0 0 0 -11 Z" fill="#FFFFFF"/>
      <animateMotion dur="7s" repeatCount="indefinite"><mpath href="#oc-orb-cw"/></animateMotion>
    </g>
    <g>
      <circle r="5" fill="#FF66A8"/>
      <path d="M0 -9 Q0 0 9 0 Q0 0 0 9 Q0 0 -9 0 Q0 0 0 -9 Z" fill="#F2C96B"/>
      <animateMotion dur="5.5s" repeatCount="indefinite"><mpath href="#oc-orb-ccw"/></animateMotion>
    </g>
  </g>
  <g class="smil-static">
    <circle cx="960" cy="135" r="5.5" fill="#7DD3FC"/>
    <circle cx="960" cy="195" r="4.5" fill="#FF66A8"/>
  </g>

  <!-- Upward bursting pink/gold/cyan sparks -->
  {spark_nodes}

  <!-- 12s triple-stage celebratory mini starburst fireworks -->
  <g transform="translate(960, 148)"><use href="#starburst" class="fw-main"/></g>
  <g transform="translate(815, 198) scale(0.8)"><use href="#starburst" class="fw-left"/></g>
  <g transform="translate(1105, 198) scale(0.8)"><use href="#starburst" class="fw-right"/></g>

  <!-- Enlarged central chibi (196x242) directly above Home composer: Frame 2 <-> Frame 4 -->
  <line x1="790" y1="432" x2="1130" y2="432" stroke="#8294FF" stroke-opacity="0.6" stroke-width="2" stroke-dasharray="10 6"/>
  <line class="surge-arc" x1="790" y1="432" x2="1130" y2="432" stroke="#FF66A8" stroke-width="2.6" stroke-linecap="round"/>
  <g class="oc-hop">
    <svg x="862" y="190" width="196" height="242" viewBox="0 0 196 242" overflow="hidden">
      <g class="oc-frames">
        <use href="#chibi-pair" x="0" y="0"/>
      </g>
    </svg>
  </g>

  <!-- Right-edge four-pointed-star record disc badge with specular sheen & soundwave ripples -->
  <g transform="translate(1705, 345)">
    <circle class="ripple1" cx="0" cy="0" r="90" fill="none" stroke="#FF66A8" stroke-width="2"/>
    <circle class="ripple2" cx="0" cy="0" r="90" fill="none" stroke="#8294FF" stroke-width="1.6"/>
    <circle class="ripple3" cx="0" cy="0" r="90" fill="none" stroke="#7DD3FC" stroke-width="1.4"/>
    <g class="disc">
      <circle cx="0" cy="0" r="84" fill="url(#disc-vinyl)" stroke="#8294FF" stroke-opacity="0.85" stroke-width="2.2"/>
      <circle cx="0" cy="0" r="68" fill="none" stroke="#7DD3FC" stroke-opacity="0.28" stroke-width="1.1" stroke-dasharray="22 8"/>
      <circle cx="0" cy="0" r="54" fill="none" stroke="#C49BFF" stroke-opacity="0.28" stroke-width="1.1"/>
      <circle cx="0" cy="0" r="42" fill="none" stroke="#FF66A8" stroke-opacity="0.32" stroke-width="1.1" stroke-dasharray="12 6"/>
      <circle cx="0" cy="0" r="28" fill="#5561E0" stroke="#F2C96B" stroke-width="1.8"/>
      <path d="M0 -20 Q0 0 20 0 Q0 0 0 20 Q0 0 -20 0 Q0 0 0 -20 Z" fill="#F2C96B"/>
      <circle cx="0" cy="0" r="4.5" fill="#0B0E1A"/>
    </g>
    <circle cx="0" cy="0" r="84" fill="#FFFFFF" fill-opacity="0.22" mask="url(#disc-sheen-mask)"/>
    <!-- Mini flanking rhythm ticks -->
    <g transform="translate(-118, 10)" opacity="0.72">
      <rect class="bt bt1" x="0" y="-26" width="4" height="26" rx="2" fill="#7DD3FC"/>
      <rect class="bt bt2" x="8" y="-36" width="4" height="36" rx="2" fill="#FF66A8"/>
      <rect class="bt bt3" x="16" y="-20" width="4" height="20" rx="2" fill="#F2C96B"/>
    </g>
  </g>
</svg>
"""


def make_04_overclock_chat(b64_typing: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1000" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
  <defs>
    <style>
      @keyframes mini-disc {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes mini-wave {{ 0% {{ transform: scale(1); opacity: 0.72; }} 100% {{ transform: scale(1.52); opacity: 0; }} }}
      @keyframes mini-bob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-2.5px); }} }}
      @keyframes arc-flow {{ from {{ stroke-dashoffset: 320; }} to {{ stroke-dashoffset: 0; }} }}
      .mdisc {{ animation: mini-disc 16s linear infinite; transform-box: fill-box; transform-origin: center; }}
      .mwave {{ animation: mini-wave 3.6s ease-out infinite; transform-box: fill-box; transform-origin: center; }}
      .mbob {{ animation: mini-bob 3.8s ease-in-out infinite; }}
      .outer-arc-flow {{ stroke-dasharray: 64 256; animation: arc-flow 4.5s linear infinite; }}
      @media (prefers-reduced-motion: reduce) {{
        .mdisc, .mwave, .mbob, .outer-arc-flow {{ animation: none !important; }}
        .mwave {{ transform: scale(1.22); opacity: 0.4; }}
      }}
    </style>
    <image id="oc-chat-chibi" width="165" height="204" href="data:image/webp;base64,{b64_typing}"/>
  </defs>

  <!-- Faint outer charging arcs placed strictly outside central x=340..1240 reading column -->
  <g fill="none">
    <path d="M120 120 A 520 520 0 0 0 120 880" stroke="#8294FF" stroke-opacity="0.14" stroke-width="1.3" stroke-dasharray="18 12"/>
    <path class="outer-arc-flow" d="M120 120 A 520 520 0 0 0 120 880" stroke="#7DD3FC" stroke-opacity="0.35" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M1480 120 A 520 520 0 0 1 1480 880" stroke="#8294FF" stroke-opacity="0.14" stroke-width="1.3" stroke-dasharray="18 12"/>
    <path class="outer-arc-flow" d="M1480 120 A 520 520 0 0 1 1480 880" stroke="#FF66A8" stroke-opacity="0.35" stroke-width="1.8" stroke-linecap="round"/>
  </g>

  <g opacity="0.18">
    <g class="mbob">
      <use href="#oc-chat-chibi" x="1270" y="735"/>
    </g>
    <g transform="translate(1445, 775)">
      <circle class="mwave" cx="0" cy="0" r="46" fill="none" stroke="#FF66A8" stroke-width="1.5"/>
      <g class="mdisc">
        <circle cx="0" cy="0" r="42" fill="#121629" stroke="#8294FF" stroke-width="1.6"/>
        <circle cx="0" cy="0" r="30" fill="none" stroke="#7DD3FC" stroke-opacity="0.5" stroke-width="1" stroke-dasharray="10 6"/>
        <circle cx="0" cy="0" r="15" fill="#5561E0"/>
        <path d="M0 -11 Q0 0 11 0 Q0 0 0 11 Q0 0 -11 0 Q0 0 0 -11 Z" fill="#F2C96B"/>
        <circle cx="0" cy="0" r="2.8" fill="#0B0E1A"/>
      </g>
    </g>
  </g>
</svg>
"""


def make_01_hologram_column() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <defs>
    <style>
      @keyframes col-flow { from { stroke-dashoffset: 280; } to { stroke-dashoffset: 0; } }
      @keyframes col-pulse { 0%, 100% { opacity: 0.45; } 50% { opacity: 0.95; } }
      .holo-stream { stroke-dasharray: 44 236; animation: col-flow 4.2s linear infinite; }
      .holo-stream-rev { stroke-dasharray: 36 244; animation: col-flow 5.6s linear infinite reverse; }
      .holo-node { animation: col-pulse 3.2s ease-in-out infinite; }
      .smil-static { opacity: 0; }
      @media (prefers-reduced-motion: reduce) {
        .holo-stream, .holo-stream-rev, .holo-node { animation: none !important; }
        .smil-live { display: none; }
        .smil-static { opacity: 0.85; }
      }
    </style>
    <path id="scan-rail-l" d="M 14 70 L 14 930" fill="none"/>
    <path id="scan-rail-r" d="M 34 930 L 34 70" fill="none"/>
  </defs>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMinYMid meet">
    <g opacity="0.38">
      <path d="M 14 40 L 14 960" fill="none" stroke="#252E4D" stroke-width="1.5"/>
      <path d="M 38 36 L 14 36 L 14 96" fill="none" stroke="#7DD3FC" stroke-width="2"/>
      <path d="M 38 964 L 14 964 L 14 904" fill="none" stroke="#8294FF" stroke-width="2"/>
      <path class="holo-stream" d="M 14 60 L 14 940" fill="none" stroke="#7DD3FC" stroke-width="2.4" stroke-linecap="round"/>
      <line x1="8" y1="260" x2="20" y2="260" stroke="#8294FF" stroke-width="1.2"/>
      <line x1="8" y1="500" x2="22" y2="500" stroke="#7DD3FC" stroke-width="1.4"/>
      <line x1="8" y1="740" x2="20" y2="740" stroke="#8294FF" stroke-width="1.2"/>
      <circle class="holo-node" cx="14" cy="500" r="3.5" fill="#7DD3FC"/>
      <g class="smil-live">
        <circle r="3.2" fill="#5CE1B8"><animateMotion dur="7s" repeatCount="indefinite"><mpath href="#scan-rail-l"/></animateMotion></circle>
      </g>
      <circle class="smil-static" cx="14" cy="300" r="3" fill="#5CE1B8"/>
    </g>
  </svg>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMaxYMid meet">
    <g opacity="0.38">
      <path d="M 34 40 L 34 960" fill="none" stroke="#252E4D" stroke-width="1.5"/>
      <path d="M 10 36 L 34 36 L 34 96" fill="none" stroke="#FF66A8" stroke-width="2"/>
      <path d="M 10 964 L 34 964 L 34 904" fill="none" stroke="#8294FF" stroke-width="2"/>
      <path class="holo-stream-rev" d="M 34 60 L 34 940" fill="none" stroke="#FF66A8" stroke-width="2.4" stroke-linecap="round"/>
      <line x1="28" y1="260" x2="40" y2="260" stroke="#8294FF" stroke-width="1.2"/>
      <line x1="26" y1="500" x2="40" y2="500" stroke="#FF66A8" stroke-width="1.4"/>
      <line x1="28" y1="740" x2="40" y2="740" stroke="#8294FF" stroke-width="1.2"/>
      <circle class="holo-node" cx="34" cy="500" r="3.5" fill="#FF66A8"/>
      <g class="smil-live">
        <circle r="3.2" fill="#7DD3FC"><animateMotion dur="7s" repeatCount="indefinite"><mpath href="#scan-rail-r"/></animateMotion></circle>
      </g>
      <circle class="smil-static" cx="34" cy="700" r="3" fill="#7DD3FC"/>
    </g>
  </svg>
</svg>
"""


def make_02_twin_theater_column() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <defs>
    <style>
      @keyframes pkt-flow { from { stroke-dashoffset: 300; } to { stroke-dashoffset: 0; } }
      @keyframes px-blink { 0%, 100% { opacity: 0.35; } 50% { opacity: 1; } }
      .pcb-l { stroke-dasharray: 28 272; animation: pkt-flow 3.5s linear infinite; }
      .pcb-r { stroke-dasharray: 28 272; animation: pkt-flow 3.5s linear infinite 1.7s; }
      .px-n { animation: px-blink 2.8s ease-in-out infinite; }
      @media (prefers-reduced-motion: reduce) {
        .pcb-l, .pcb-r, .px-n { animation: none !important; }
      }
    </style>
  </defs>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMinYMid meet">
    <g opacity="0.38">
      <path d="M 30 34 L 12 34 L 12 220 L 20 232 L 20 760 L 12 772 L 12 966 L 30 966" fill="none" stroke="#8294FF" stroke-opacity="0.45" stroke-width="1.5"/>
      <path class="pcb-l" d="M 30 34 L 12 34 L 12 220 L 20 232 L 20 760 L 12 772 L 12 966 L 30 966" fill="none" stroke="#FF66A8" stroke-width="2.4" stroke-linecap="square"/>
      <rect class="px-n" x="9" y="180" width="6" height="6" fill="#7DD3FC"/>
      <rect class="px-n" x="17" y="497" width="6" height="6" fill="#F2C96B"/>
      <rect class="px-n" x="9" y="820" width="6" height="6" fill="#5CE1B8"/>
    </g>
  </svg>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMaxYMid meet">
    <g opacity="0.38">
      <path d="M 18 34 L 36 34 L 36 220 L 28 232 L 28 760 L 36 772 L 36 966 L 18 966" fill="none" stroke="#8294FF" stroke-opacity="0.45" stroke-width="1.5"/>
      <path class="pcb-r" d="M 18 34 L 36 34 L 36 220 L 28 232 L 28 760 L 36 772 L 36 966 L 18 966" fill="none" stroke="#7DD3FC" stroke-width="2.4" stroke-linecap="square"/>
      <rect class="px-n" x="33" y="180" width="6" height="6" fill="#FF66A8"/>
      <rect class="px-n" x="25" y="497" width="6" height="6" fill="#C49BFF"/>
      <rect class="px-n" x="33" y="820" width="6" height="6" fill="#F2C96B"/>
    </g>
  </svg>
</svg>
"""


def make_03a_day_terrace_column() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <defs>
    <style>
      @keyframes prism-col { from { stroke-dashoffset: 320; } to { stroke-dashoffset: 0; } }
      @keyframes glint-y { 0%, 100% { transform: translateY(0px); opacity: 0.45; } 50% { transform: translateY(-18px); opacity: 0.95; } }
      .prism-rail { stroke-dasharray: 85 235; animation: prism-col 7s linear infinite; }
      .sky-glint { animation: glint-y 5.5s ease-in-out infinite; }
      @media (prefers-reduced-motion: reduce) {
        .prism-rail, .sky-glint { animation: none !important; }
      }
    </style>
    <linearGradient id="prism-v" gradientUnits="userSpaceOnUse" x1="0" y1="45" x2="0" y2="955">
      <stop offset="0%" stop-color="#4353D6"/>
      <stop offset="35%" stop-color="#7338C2"/>
      <stop offset="70%" stop-color="#C2186A"/>
      <stop offset="100%" stop-color="#B84414"/>
    </linearGradient>
  </defs>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMinYMid meet">
    <g opacity="0.46">
      <line x1="16" y1="45" x2="16" y2="955" stroke="url(#prism-v)" stroke-opacity="0.35" stroke-width="1.5"/>
      <line class="prism-rail" x1="16" y1="45" x2="16" y2="955" stroke="url(#prism-v)" stroke-width="2.4" stroke-linecap="round"/>
      <path class="sky-glint" d="M 16 240 Q 16 248 24 248 Q 16 248 16 256 Q 16 248 8 248 Q 16 248 16 240 Z" fill="#2855C7"/>
      <path class="sky-glint" d="M 16 740 Q 16 748 24 748 Q 16 748 16 756 Q 16 748 8 748 Q 16 748 16 740 Z" fill="#C2186A"/>
    </g>
  </svg>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMaxYMid meet">
    <g opacity="0.46">
      <line x1="32" y1="45" x2="32" y2="955" stroke="url(#prism-v)" stroke-opacity="0.35" stroke-width="1.5"/>
      <line class="prism-rail" x1="32" y1="45" x2="32" y2="955" stroke="url(#prism-v)" stroke-width="2.4" stroke-linecap="round"/>
      <path class="sky-glint" d="M 32 320 Q 32 328 40 328 Q 32 328 32 336 Q 32 328 24 328 Q 32 328 32 320 Z" fill="#7338C2"/>
      <path class="sky-glint" d="M 32 660 Q 32 668 40 668 Q 32 668 32 676 Q 32 668 24 668 Q 32 668 32 660 Z" fill="#006B8F"/>
    </g>
  </svg>
</svg>
"""


def make_03b_night_observatory_column() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <defs>
    <style>
      @keyframes star-stream { from { stroke-dashoffset: 320; } to { stroke-dashoffset: 0; } }
      @keyframes col-tw { 0%, 100% { opacity: 0.35; transform: scale(0.8); } 50% { opacity: 1; transform: scale(1.2); } }
      .meridian-pulse { stroke-dasharray: 48 272; animation: star-stream 6s linear infinite; }
      .col-st1 { animation: col-tw 5s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
      .col-st2 { animation: col-tw 6.8s ease-in-out infinite 2s; transform-box: fill-box; transform-origin: center; }
      @media (prefers-reduced-motion: reduce) {
        .meridian-pulse, .col-st1, .col-st2 { animation: none !important; }
      }
    </style>
  </defs>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMinYMid meet">
    <g opacity="0.38">
      <line x1="16" y1="50" x2="16" y2="950" stroke="#8294FF" stroke-opacity="0.3" stroke-width="1.2" stroke-dasharray="4 8"/>
      <line class="meridian-pulse" x1="16" y1="50" x2="16" y2="950" stroke="#7DD3FC" stroke-width="2" stroke-linecap="round"/>
      <line x1="10" y1="300" x2="22" y2="300" stroke="#8294FF" stroke-width="1"/>
      <line x1="10" y1="700" x2="22" y2="700" stroke="#8294FF" stroke-width="1"/>
      <path class="col-st1" d="M 16 140 Q 16 148 24 148 Q 16 148 16 156 Q 16 148 8 148 Q 16 148 16 140 Z" fill="#7DD3FC"/>
      <path class="col-st2" d="M 16 492 Q 16 500 24 500 Q 16 500 16 508 Q 16 500 8 500 Q 16 500 16 492 Z" fill="#FF66A8"/>
      <path class="col-st1" d="M 16 840 Q 16 848 24 848 Q 16 848 16 856 Q 16 848 8 848 Q 16 848 16 840 Z" fill="#F2C96B"/>
    </g>
  </svg>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMaxYMid meet">
    <g opacity="0.38">
      <line x1="32" y1="50" x2="32" y2="950" stroke="#C49BFF" stroke-opacity="0.3" stroke-width="1.2" stroke-dasharray="4 8"/>
      <line class="meridian-pulse" x1="32" y1="950" x2="32" y2="50" stroke="#F2C96B" stroke-width="2" stroke-linecap="round"/>
      <line x1="26" y1="300" x2="38" y2="300" stroke="#C49BFF" stroke-width="1"/>
      <line x1="26" y1="700" x2="38" y2="700" stroke="#C49BFF" stroke-width="1"/>
      <path class="col-st2" d="M 32 140 Q 32 148 40 148 Q 32 148 32 156 Q 32 148 24 148 Q 32 148 32 140 Z" fill="#F2C96B"/>
      <path class="col-st1" d="M 32 492 Q 32 500 40 500 Q 32 500 32 508 Q 32 500 24 500 Q 32 500 32 492 Z" fill="#7DD3FC"/>
      <path class="col-st2" d="M 32 840 Q 32 848 40 848 Q 32 848 32 856 Q 32 848 24 848 Q 32 848 32 840 Z" fill="#FF66A8"/>
    </g>
  </svg>
</svg>
"""


def make_04_overclock_column() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <defs>
    <style>
      @keyframes oc-surge { from { stroke-dashoffset: 240; } to { stroke-dashoffset: 0; } }
      @keyframes tick-beat { 0%, 100% { transform: scaleX(0.45); opacity: 0.45; } 50% { transform: scaleX(1.15); opacity: 1; } }
      .conduit-a { stroke-dasharray: 56 184; animation: oc-surge 2.4s linear infinite; }
      .conduit-b { stroke-dasharray: 56 184; animation: oc-surge 2.4s linear infinite 1.2s; }
      .rtick { animation: tick-beat 1.1s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
      @media (prefers-reduced-motion: reduce) {
        .conduit-a, .conduit-b, .rtick { animation: none !important; }
      }
    </style>
  </defs>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMinYMid meet">
    <g opacity="0.40">
      <line x1="16" y1="45" x2="16" y2="955" stroke="#5561E0" stroke-opacity="0.38" stroke-width="1.6"/>
      <line class="conduit-a" x1="16" y1="955" x2="16" y2="45" stroke="#FF66A8" stroke-width="2.6" stroke-linecap="round"/>
      <rect class="rtick" x="6" y="340" width="10" height="3" rx="1.5" fill="#7DD3FC"/>
      <rect class="rtick" x="4" y="498" width="14" height="4" rx="2" fill="#FF66A8"/>
      <rect class="rtick" x="6" y="660" width="10" height="3" rx="1.5" fill="#F2C96B"/>
    </g>
  </svg>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMaxYMid meet">
    <g opacity="0.40">
      <line x1="32" y1="45" x2="32" y2="955" stroke="#5561E0" stroke-opacity="0.38" stroke-width="1.6"/>
      <line class="conduit-b" x1="32" y1="955" x2="32" y2="45" stroke="#7DD3FC" stroke-width="2.6" stroke-linecap="round"/>
      <rect class="rtick" x="32" y="340" width="10" height="3" rx="1.5" fill="#FF66A8"/>
      <rect class="rtick" x="30" y="498" width="14" height="4" rx="2" fill="#7DD3FC"/>
      <rect class="rtick" x="32" y="660" width="10" height="3" rx="1.5" fill="#F2C96B"/>
    </g>
  </svg>
</svg>
"""


def make_05_rainy_cafe_column() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <defs>
    <style>
      @keyframes cafe-rain { from { stroke-dashoffset: 340; } to { stroke-dashoffset: 0; } }
      @keyframes cafe-glow { 0%, 100% { opacity: 0.32; transform: scale(0.85); } 50% { opacity: 0.92; transform: scale(1.18); } }
      .cafe-streak { stroke-dasharray: 52 288; animation: cafe-rain 6.5s linear infinite; }
      .cafe-b1 { animation: cafe-glow 5.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
      .cafe-b2 { animation: cafe-glow 6.6s ease-in-out infinite 2.1s; transform-box: fill-box; transform-origin: center; }
      @media (prefers-reduced-motion: reduce) {
        .cafe-streak, .cafe-b1, .cafe-b2 { animation: none !important; }
      }
    </style>
  </defs>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMinYMid meet">
    <g opacity="0.38">
      <line x1="16" y1="50" x2="16" y2="950" stroke="#F2A872" stroke-opacity="0.28" stroke-width="1.3"/>
      <line class="cafe-streak" x1="16" y1="50" x2="16" y2="950" stroke="#F7CA88" stroke-width="2.1" stroke-linecap="round"/>
      <circle class="cafe-b1" cx="16" cy="210" r="4.5" fill="#F7CA88"/>
      <circle class="cafe-b2" cx="16" cy="540" r="3.8" fill="#FF8FA3"/>
      <circle class="cafe-b1" cx="16" cy="820" r="4.2" fill="#F2A872"/>
    </g>
  </svg>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMaxYMid meet">
    <g opacity="0.38">
      <line x1="32" y1="50" x2="32" y2="950" stroke="#F7CA88" stroke-opacity="0.28" stroke-width="1.3"/>
      <line class="cafe-streak" x1="32" y1="50" x2="32" y2="950" stroke="#F2A872" stroke-width="2.1" stroke-linecap="round"/>
      <circle class="cafe-b2" cx="32" cy="260" r="4.2" fill="#F2A872"/>
      <circle class="cafe-b1" cx="32" cy="590" r="4.5" fill="#F7CA88"/>
      <circle class="cafe-b2" cx="32" cy="800" r="3.6" fill="#FF8FA3"/>
    </g>
  </svg>
</svg>
"""


def make_06_sunset_train_column() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <defs>
    <style>
      @keyframes dusk-rail { from { stroke-dashoffset: 320; } to { stroke-dashoffset: 0; } }
      @keyframes dusk-glint { 0%, 100% { opacity: 0.36; transform: translateY(0px); } 50% { opacity: 0.95; transform: translateY(-14px); } }
      .train-pulse { stroke-dasharray: 64 256; animation: dusk-rail 5.8s linear infinite; }
      .train-g1 { animation: dusk-glint 4.8s ease-in-out infinite; }
      .train-g2 { animation: dusk-glint 6.0s ease-in-out infinite 1.8s; }
      @media (prefers-reduced-motion: reduce) {
        .train-pulse, .train-g1, .train-g2 { animation: none !important; }
      }
    </style>
    <linearGradient id="dusk-v" gradientUnits="userSpaceOnUse" x1="0" y1="45" x2="0" y2="955">
      <stop offset="0%" stop-color="#FFD07B"/>
      <stop offset="45%" stop-color="#FF9D7E"/>
      <stop offset="100%" stop-color="#D3A4FF"/>
    </linearGradient>
  </defs>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMinYMid meet">
    <g opacity="0.40">
      <line x1="16" y1="45" x2="16" y2="955" stroke="url(#dusk-v)" stroke-opacity="0.32" stroke-width="1.4"/>
      <line class="train-pulse" x1="16" y1="45" x2="16" y2="955" stroke="url(#dusk-v)" stroke-width="2.2" stroke-linecap="round"/>
      <path class="train-g1" d="M 16 280 Q 16 288 23 288 Q 16 288 16 296 Q 16 288 9 288 Q 16 288 16 280 Z" fill="#FFD07B"/>
      <path class="train-g2" d="M 16 690 Q 16 698 23 698 Q 16 698 16 706 Q 16 698 9 698 Q 16 698 16 690 Z" fill="#FF82A9"/>
    </g>
  </svg>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMaxYMid meet">
    <g opacity="0.40">
      <line x1="32" y1="45" x2="32" y2="955" stroke="url(#dusk-v)" stroke-opacity="0.32" stroke-width="1.4"/>
      <line class="train-pulse" x1="32" y1="955" x2="32" y2="45" stroke="url(#dusk-v)" stroke-width="2.2" stroke-linecap="round"/>
      <path class="train-g2" d="M 32 320 Q 32 328 39 328 Q 32 328 32 336 Q 32 328 25 328 Q 32 328 32 320 Z" fill="#FF9D7E"/>
      <path class="train-g1" d="M 32 720 Q 32 728 39 728 Q 32 728 32 736 Q 32 728 25 728 Q 32 728 32 720 Z" fill="#D3A4FF"/>
    </g>
  </svg>
</svg>
"""


def make_07_sakura_study_column() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <defs>
    <style>
      @keyframes shoji-flow { from { stroke-dashoffset: 320; } to { stroke-dashoffset: 0; } }
      @keyframes petal-drift { 0%, 100% { opacity: 0.35; transform: translate(0px, 0px) rotate(0deg); } 50% { opacity: 0.90; transform: translate(3px, 14px) rotate(22deg); } }
      .shoji-rail { stroke-dasharray: 72 248; animation: shoji-flow 8s linear infinite; }
      .sakura-d1 { animation: petal-drift 6.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
      .sakura-d2 { animation: petal-drift 7.6s ease-in-out infinite 2.4s; transform-box: fill-box; transform-origin: center; }
      @media (prefers-reduced-motion: reduce) {
        .shoji-rail, .sakura-d1, .sakura-d2 { animation: none !important; }
      }
    </style>
    <linearGradient id="sakura-v" gradientUnits="userSpaceOnUse" x1="0" y1="45" x2="0" y2="955">
      <stop offset="0%" stop-color="#B83760"/>
      <stop offset="50%" stop-color="#F472B6"/>
      <stop offset="100%" stop-color="#245499"/>
    </linearGradient>
  </defs>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMinYMid meet">
    <g opacity="0.44">
      <line x1="16" y1="45" x2="16" y2="955" stroke="#C4B0A8" stroke-opacity="0.48" stroke-width="1.4"/>
      <line class="shoji-rail" x1="16" y1="45" x2="16" y2="955" stroke="url(#sakura-v)" stroke-width="2.2" stroke-linecap="round"/>
      <ellipse class="sakura-d1" cx="16" cy="240" rx="5.5" ry="3.0" fill="#F472B6"/>
      <ellipse class="sakura-d2" cx="16" cy="640" rx="5.0" ry="2.8" fill="#B83760"/>
    </g>
  </svg>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMaxYMid meet">
    <g opacity="0.44">
      <line x1="32" y1="45" x2="32" y2="955" stroke="#C4B0A8" stroke-opacity="0.48" stroke-width="1.4"/>
      <line class="shoji-rail" x1="32" y1="45" x2="32" y2="955" stroke="url(#sakura-v)" stroke-width="2.2" stroke-linecap="round"/>
      <ellipse class="sakura-d2" cx="32" cy="310" rx="5.0" ry="2.8" fill="#FB7185"/>
      <ellipse class="sakura-d1" cx="32" cy="710" rx="5.5" ry="3.0" fill="#F472B6"/>
    </g>
  </svg>
</svg>
"""


def make_08_cyber_rain_column() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <defs>
    <style>
      @keyframes cyber-drop { from { stroke-dashoffset: 320; } to { stroke-dashoffset: 0; } }
      @keyframes cyber-ping { 0%, 100% { opacity: 0.34; transform: scale(0.8); } 50% { opacity: 0.96; transform: scale(1.22); } }
      .cyber-rail { stroke-dasharray: 56 264; animation: cyber-drop 4.8s linear infinite; }
      .cyber-n1 { animation: cyber-ping 4.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
      .cyber-n2 { animation: cyber-ping 5.6s ease-in-out infinite 1.7s; transform-box: fill-box; transform-origin: center; }
      @media (prefers-reduced-motion: reduce) {
        .cyber-rail, .cyber-n1, .cyber-n2 { animation: none !important; }
      }
    </style>
    <linearGradient id="cyber-v" gradientUnits="userSpaceOnUse" x1="0" y1="45" x2="0" y2="955">
      <stop offset="0%" stop-color="#5CE4FF"/>
      <stop offset="55%" stop-color="#72F2E0"/>
      <stop offset="100%" stop-color="#FF6EB4"/>
    </linearGradient>
  </defs>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMinYMid meet">
    <g opacity="0.40">
      <line x1="16" y1="45" x2="16" y2="955" stroke="#5CE4FF" stroke-opacity="0.28" stroke-width="1.3" stroke-dasharray="6 10"/>
      <line class="cyber-rail" x1="16" y1="45" x2="16" y2="955" stroke="url(#cyber-v)" stroke-width="2.2" stroke-linecap="round"/>
      <path class="cyber-n1" d="M 16 192 Q 16 200 23 200 Q 16 200 16 208 Q 16 200 9 200 Q 16 200 16 192 Z" fill="#5CE4FF"/>
      <path class="cyber-n2" d="M 16 592 Q 16 600 23 600 Q 16 600 16 608 Q 16 600 9 600 Q 16 600 16 592 Z" fill="#FF6EB4"/>
    </g>
  </svg>
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 48 1000" preserveAspectRatio="xMaxYMid meet">
    <g opacity="0.40">
      <line x1="32" y1="45" x2="32" y2="955" stroke="#FF6EB4" stroke-opacity="0.28" stroke-width="1.3" stroke-dasharray="6 10"/>
      <line class="cyber-rail" x1="32" y1="955" x2="32" y2="45" stroke="url(#cyber-v)" stroke-width="2.2" stroke-linecap="round"/>
      <path class="cyber-n2" d="M 32 232 Q 32 240 39 240 Q 32 240 32 248 Q 32 240 25 240 Q 32 240 32 232 Z" fill="#72F2E0"/>
      <path class="cyber-n1" d="M 32 672 Q 32 680 39 680 Q 32 680 32 688 Q 32 680 25 680 Q 32 680 32 672 Z" fill="#5CE4FF"/>
    </g>
  </svg>
</svg>
"""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(c1: str, c2: str) -> float:
    l1, l2 = luminance(c1), luminance(c2)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def extract_keyframes_blocks(css: str) -> list[tuple[str, str]]:
    blocks = []
    for m in re.finditer(r"@keyframes\s+([A-Za-z0-9_-]+)\s*\{", css):
        name = m.group(1)
        idx = m.end()
        depth = 1
        start = idx
        while idx < len(css) and depth > 0:
            if css[idx] == "{":
                depth += 1
            elif css[idx] == "}":
                depth -= 1
            idx += 1
        blocks.append((name, css[start : idx - 1]))
    return blocks


def validate_svg(svg_path: Path, expect_animated: bool = True) -> int:
    raw = svg_path.read_bytes()
    size = len(raw)
    assert size <= MAX_SVG_BYTES, f"{svg_path.name} exceeds 512 KiB: {size} bytes"
    text = raw.decode("utf-8")
    assert "<!DOCTYPE" not in text.upper(), f"{svg_path.name} contains DOCTYPE"
    assert "fegaussianblur" not in text.lower(), f"{svg_path.name} contains feGaussianBlur"
    assert "xlink:" not in text, f"{svg_path.name} contains xlink:"

    root = ET.fromstring(raw)
    assert root.tag == "{http://www.w3.org/2000/svg}svg", f"{svg_path.name} root tag invalid: {root.tag}"

    for el in root.iter():
        for k, v in el.attrib.items():
            if k.endswith("href") and not (v.startswith("#") or v.startswith("data:image/webp;base64,")):
                raise AssertionError(f"{svg_path.name} external/unexpected href={v}")

    if expect_animated:
        style_els = [el.text or "" for el in root.iter("{http://www.w3.org/2000/svg}style")]
        css = "\n".join(style_els)
        assert "@media (prefers-reduced-motion: reduce)" in css, f"{svg_path.name} missing prefers-reduced-motion"
        kf_blocks = extract_keyframes_blocks(css)
        assert kf_blocks, f"{svg_path.name} has no @keyframes"
        for kf_name, body in kf_blocks:
            for step_body in re.findall(r"\{([^{}]+)\}", body):
                for decl in step_body.split(";"):
                    decl = decl.strip()
                    if not decl:
                        continue
                    prop = decl.split(":", 1)[0].strip().lower()
                    if prop == "animation-timing-function":
                        continue
                    assert prop in {"transform", "opacity", "stroke-dashoffset"}, (
                        f"{svg_path.name} @keyframes {kf_name} animates disallowed prop '{prop}'"
                    )
        if "<animateMotion" in text:
            assert 'class="smil-live"' in text, f"{svg_path.name} uses <animateMotion> without .smil-live wrapper"
            reduce_part = css.split("@media (prefers-reduced-motion: reduce)", 1)[1]
            assert ".smil-live" in reduce_part and "display: none" in reduce_part, (
                f"{svg_path.name} must hide .smil-live under prefers-reduced-motion"
            )
    return size


def validate_themes(themes_spec: list[dict]) -> None:
    for spec in themes_spec:
        tpath = THEMES_DIR / f"{spec['id']}.json"
        raw = tpath.read_bytes()
        assert len(raw) <= MAX_THEME_JSON_BYTES, f"{tpath.name} exceeds 64 KiB"
        data = json.loads(raw.decode("utf-8"))
        assert set(data.keys()) == ALLOWED_THEME_TOP_KEYS, f"{tpath.name} unexpected keys: {set(data.keys())}"
        s = data["seeds"]
        for bg_key in ("background", "sidebar", "card"):
            assert contrast_ratio(s["foreground"], s[bg_key]) >= 4.5, f"{tpath.name} fg/{bg_key} < 4.5"
        assert contrast_ratio(s["primaryForeground"], s["primary"]) >= 4.5, f"{tpath.name} btn contrast < 4.5"
        for tok in ("link", "success", "warning", "error", "codeForeground"):
            for bg_key in ("background", "sidebar", "card"):
                assert contrast_ratio(s[tok], s[bg_key]) >= 4.5, f"{tpath.name} {tok}/{bg_key} < 4.5"
        assert contrast_ratio(data["syntax"]["comment"], s["sidebar"]) >= 4.5, f"{tpath.name} comment/sidebar < 4.5"
        for surf, entry in data["wallpapers"].items():
            assert surf in {"home", "chat", "chatColumn"}, f"{tpath.name} unknown wallpaper surface {surf}"
            rel = entry["src"]
            asset_p = ROOT / rel
            assert asset_p.is_file(), f"{tpath.name} missing {rel}"
            if rel.endswith(".webp"):
                assert asset_p.stat().st_size <= 4 * 1024 * 1024, f"{rel} exceeds 4 MiB"
            elif rel.endswith(".svg"):
                assert asset_p.stat().st_size <= MAX_SVG_BYTES, f"{rel} exceeds 512 KiB"


def build_static_home_webps() -> list[tuple[str, int]]:
    webpmux = require_bin("webpmux")
    results = []
    for src_name, dst_name, frame_idx in STATIC_HOME_PAIRS:
        src = ASSETS_DIR / src_name
        dst = ASSETS_DIR / dst_name
        assert src.is_file(), f"Missing animated WebP source: {src}"
        run([webpmux, "-get", "frame", str(frame_idx), str(src), "-o", str(dst)])
        sz = dst.stat().st_size
        assert 0 < sz <= 4 * 1024 * 1024, f"{dst_name} invalid size: {sz}"
        results.append((dst_name, sz))
    return results


def main() -> None:
    assert (ROOT / "plugin.json").is_file(), "plugin.json missing (maintained by hand)"
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    CHIBI_FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    THEMES_DIR.mkdir(parents=True, exist_ok=True)

    for old_json in THEMES_DIR.glob("*.json"):
        old_json.unlink()
    for old_svg in ASSETS_DIR.glob("*.svg"):
        if not old_svg.name.endswith("-column-pet.svg"):
            old_svg.unlink()

    # Verify original source PNGs are present in assets/
    source_hashes = {}
    for fname in PNG_FILES_ROOT:
        dst = ASSETS_DIR / fname
        assert dst.is_file(), f"Missing source PNG: {dst}"
        source_hashes[fname] = (dst.stat().st_size, sha256_file(dst)[:12])

    for fname in PNG_FILES_CHIBI:
        dst = CHIBI_FRAMES_DIR / fname
        assert dst.is_file(), f"Missing source PNG: {dst}"
        source_hashes[f"chibi-frames/{fname}"] = (dst.stat().st_size, sha256_file(dst)[:12])

    # Build WebP blobs inside a temporary dir
    with tempfile.TemporaryDirectory() as tmp:
        b64 = build_webp_assets(Path(tmp))

    # Extract single-frame static WebPs for power-saving / reduced-motion presets
    static_webps = build_static_home_webps()

    # Write logo + active SVG wallpapers (03a/03b/04 Home use Animated WebP assets built by build_video_wallpapers.py)
    svg_outputs = {
        "logo.svg": (make_logo_svg(), False),
        "01-hologram-home.svg": (make_01_hologram_home(b64["night_home"]), True),
        "01-hologram-chat.svg": (make_01_hologram_chat(b64["night_bust"]), True),
        "01-hologram-column.svg": (make_01_hologram_column(), True),
        "02-twin-theater-home.svg": (make_02_twin_theater_home(b64["chibi_strip_4"]), True),
        "02-twin-theater-chat.svg": (make_02_twin_theater_chat(b64["chibi_typing_chat"]), True),
        "02-twin-theater-column.svg": (make_02_twin_theater_column(), True),
        "03a-day-terrace-chat.svg": (make_03a_day_terrace_chat(b64["day_chat"]), True),
        "03a-day-terrace-column.svg": (make_03a_day_terrace_column(), True),
        "03b-night-observatory-chat.svg": (make_03b_night_observatory_chat(b64["night_chat"]), True),
        "03b-night-observatory-column.svg": (make_03b_night_observatory_column(), True),
        "04-overclock-chat.svg": (make_04_overclock_chat(b64["chibi_typing_chat"]), True),
        "04-overclock-column.svg": (make_04_overclock_column(), True),
        "05-rainy-cafe-column.svg": (make_05_rainy_cafe_column(), True),
        "06-sunset-train-column.svg": (make_06_sunset_train_column(), True),
        "07-sakura-study-column.svg": (make_07_sakura_study_column(), True),
        "08-cyber-rain-column.svg": (make_08_cyber_rain_column(), True),
    }

    svg_sizes = {}
    for fname, (content, animated) in svg_outputs.items():
        path = ASSETS_DIR / fname
        path.write_text(content, encoding="utf-8")
        svg_sizes[fname] = validate_svg(path, expect_animated=animated)

    themes_spec = [
        {
            "id": "01-gemini-hologram-dark",
            "label": "Gemini娘 · 全息星穹指挥舱 (Dark)",
            "mode": "dark",
            "seeds": {**DARK_SEEDS_BASE, "homeGlow": "#5561E033"},
            "syntax": DARK_SYNTAX,
            "wallpapers": {
                "home": {"src": "assets/01-hologram-home.svg", "rendering": "auto", "opacity": 1},
                "chatColumn": {"src": "assets/01-hologram-column-pet.svg", "rendering": "auto", "opacity": 1},
            },
        },
        {
            "id": "02-gemini-twin-theater-dark",
            "label": "Gemini娘 · 双子剧场微缩生态 (Dark)",
            "mode": "dark",
            "seeds": {**DARK_SEEDS_BASE, "homeGlow": "#8294FF2E"},
            "syntax": DARK_SYNTAX,
            "wallpapers": {
                "home": {"src": "assets/02-twin-theater-home.svg", "rendering": "auto", "opacity": 1},
                "chatColumn": {"src": "assets/02-twin-theater-column-pet.svg", "rendering": "auto", "opacity": 1},
            },
        },
        {
            "id": "03a-gemini-day-terrace-light",
            "label": "Gemini娘 · 彩虹晴空露台 (Light)",
            "mode": "light",
            "seeds": LIGHT_SEEDS,
            "syntax": LIGHT_SYNTAX,
            "wallpapers": {
                "home": {"src": "assets/03a-day-terrace-home.webp", "rendering": "auto", "opacity": 1},
                "chat": {"src": "assets/03a-day-terrace-home.webp", "rendering": "auto", "opacity": 0.3},
                "chatColumn": {"src": "assets/03a-day-terrace-column-pet.svg", "rendering": "auto", "opacity": 1},
            },
        },
        {
            "id": "03b-gemini-night-observatory-dark",
            "label": "Gemini娘 · 星穹观测站 (Dark)",
            "mode": "dark",
            "seeds": {**DARK_SEEDS_BASE, "homeGlow": "#C49BFF2E"},
            "syntax": DARK_SYNTAX,
            "wallpapers": {
                "home": {"src": "assets/03b-night-observatory-home.webp", "rendering": "auto", "opacity": 1},
                "chat": {"src": "assets/03b-night-observatory-home.webp", "rendering": "auto", "opacity": 0.3},
                "chatColumn": {"src": "assets/03b-night-observatory-column-pet.svg", "rendering": "auto", "opacity": 1},
            },
        },
        {
            "id": "04-gemini-overclock-dark",
            "label": "Gemini娘 · 超频律动舱 (Dark)",
            "mode": "dark",
            "seeds": {**DARK_SEEDS_BASE, "homeGlow": "#FF66A82E"},
            "syntax": DARK_SYNTAX,
            "wallpapers": {
                "home": {"src": "assets/04-overclock-home.webp", "rendering": "auto", "opacity": 1},
                "chat": {"src": "assets/04-overclock-home.webp", "rendering": "auto", "opacity": 0.22},
                "chatColumn": {"src": "assets/04-overclock-column-pet.svg", "rendering": "auto", "opacity": 1},
            },
        },
        {
            "id": "03a-gemini-day-terrace-light-static",
            "label": "Gemini娘 · 彩虹晴空露台 · 静态省电 (Light)",
            "mode": "light",
            "seeds": LIGHT_SEEDS,
            "syntax": LIGHT_SYNTAX,
            "wallpapers": {
                "home": {"src": "assets/03a-day-terrace-home-static.webp", "rendering": "auto", "opacity": 1},
                "chat": {"src": "assets/03a-day-terrace-chat.svg", "rendering": "auto", "opacity": 1},
                "chatColumn": {"src": "assets/03a-day-terrace-column.svg", "rendering": "auto", "opacity": 1},
            },
        },
        {
            "id": "03b-gemini-night-observatory-dark-static",
            "label": "Gemini娘 · 星穹观测站 · 静态省电 (Dark)",
            "mode": "dark",
            "seeds": {**DARK_SEEDS_BASE, "homeGlow": "#C49BFF2E"},
            "syntax": DARK_SYNTAX,
            "wallpapers": {
                "home": {"src": "assets/03b-night-observatory-home-static.webp", "rendering": "auto", "opacity": 1},
                "chat": {"src": "assets/03b-night-observatory-chat.svg", "rendering": "auto", "opacity": 1},
                "chatColumn": {"src": "assets/03b-night-observatory-column.svg", "rendering": "auto", "opacity": 1},
            },
        },
        {
            "id": "04-gemini-overclock-dark-static",
            "label": "Gemini娘 · 超频律动舱 · 静态省电 (Dark)",
            "mode": "dark",
            "seeds": {**DARK_SEEDS_BASE, "homeGlow": "#FF66A82E"},
            "syntax": DARK_SYNTAX,
            "wallpapers": {
                "home": {"src": "assets/04-overclock-home-static.webp", "rendering": "auto", "opacity": 1},
                "chat": {"src": "assets/04-overclock-chat.svg", "rendering": "auto", "opacity": 1},
                "chatColumn": {"src": "assets/04-overclock-column.svg", "rendering": "auto", "opacity": 1},
            },
        },
        {
            "id": "05-gemini-rainy-cafe-dark",
            "label": "Gemini娘 · 暮色雨窗咖啡馆 (Warm Dark)",
            "mode": "dark",
            "seeds": RAINY_CAFE_SEEDS,
            "syntax": RAINY_CAFE_SYNTAX,
            "wallpapers": {
                "home": {"src": "assets/05-rainy-cafe-home.webp", "rendering": "auto", "opacity": 1},
                "chat": {"src": "assets/05-rainy-cafe-home.webp", "rendering": "auto", "opacity": 0.28},
                "chatColumn": {"src": "assets/05-rainy-cafe-column-pet.svg", "rendering": "auto", "opacity": 1},
            },
        },
        {
            "id": "05-gemini-rainy-cafe-dark-static",
            "label": "Gemini娘 · 暮色雨窗咖啡馆 · 静态省电 (Warm Dark)",
            "mode": "dark",
            "seeds": RAINY_CAFE_SEEDS,
            "syntax": RAINY_CAFE_SYNTAX,
            "wallpapers": {
                "home": {"src": "assets/05-rainy-cafe-home-static.webp", "rendering": "auto", "opacity": 1},
                "chat": {"src": "assets/05-rainy-cafe-home-static.webp", "rendering": "auto", "opacity": 0.18},
                "chatColumn": {"src": "assets/05-rainy-cafe-column.svg", "rendering": "auto", "opacity": 1},
            },
        },
        {
            "id": "06-gemini-sunset-train-dark",
            "label": "Gemini娘 · 落日海滨电车 (Dusk Dark)",
            "mode": "dark",
            "seeds": SUNSET_TRAIN_SEEDS,
            "syntax": SUNSET_TRAIN_SYNTAX,
            "wallpapers": {
                "home": {"src": "assets/06-sunset-train-home.webp", "rendering": "auto", "opacity": 1},
                "chat": {"src": "assets/06-sunset-train-home.webp", "rendering": "auto", "opacity": 0.24},
                "chatColumn": {"src": "assets/06-sunset-train-column-pet.svg", "rendering": "auto", "opacity": 1},
            },
        },
        {
            "id": "06-gemini-sunset-train-dark-static",
            "label": "Gemini娘 · 落日海滨电车 · 静态省电 (Dusk Dark)",
            "mode": "dark",
            "seeds": SUNSET_TRAIN_SEEDS,
            "syntax": SUNSET_TRAIN_SYNTAX,
            "wallpapers": {
                "home": {"src": "assets/06-sunset-train-home-static.webp", "rendering": "auto", "opacity": 1},
                "chat": {"src": "assets/06-sunset-train-home-static.webp", "rendering": "auto", "opacity": 0.16},
                "chatColumn": {"src": "assets/06-sunset-train-column.svg", "rendering": "auto", "opacity": 1},
            },
        },
        {
            "id": "07-gemini-sakura-study-light",
            "label": "Gemini娘 · 樱吹雪和风书斋 (Warm Light)",
            "mode": "light",
            "seeds": SAKURA_STUDY_SEEDS,
            "syntax": SAKURA_STUDY_SYNTAX,
            "wallpapers": {
                "home": {"src": "assets/07-sakura-study-home.webp", "rendering": "auto", "opacity": 1},
                "chat": {"src": "assets/07-sakura-study-home.webp", "rendering": "auto", "opacity": 0.26},
                "chatColumn": {"src": "assets/07-sakura-study-column-pet.svg", "rendering": "auto", "opacity": 1},
            },
        },
        {
            "id": "07-gemini-sakura-study-light-static",
            "label": "Gemini娘 · 樱吹雪和风书斋 · 静态省电 (Warm Light)",
            "mode": "light",
            "seeds": SAKURA_STUDY_SEEDS,
            "syntax": SAKURA_STUDY_SYNTAX,
            "wallpapers": {
                "home": {"src": "assets/07-sakura-study-home-static.webp", "rendering": "auto", "opacity": 1},
                "chat": {"src": "assets/07-sakura-study-home-static.webp", "rendering": "auto", "opacity": 0.16},
                "chatColumn": {"src": "assets/07-sakura-study-column.svg", "rendering": "auto", "opacity": 1},
            },
        },
        {
            "id": "08-gemini-cyber-rain-dark",
            "label": "Gemini娘 · 赛博霓虹雨夜天台 (Cyber Dark)",
            "mode": "dark",
            "seeds": CYBER_RAIN_SEEDS,
            "syntax": CYBER_RAIN_SYNTAX,
            "wallpapers": {
                "home": {"src": "assets/08-cyber-rain-home.webp", "rendering": "auto", "opacity": 1},
                "chat": {"src": "assets/08-cyber-rain-home.webp", "rendering": "auto", "opacity": 0.26},
                "chatColumn": {"src": "assets/08-cyber-rain-column-pet.svg", "rendering": "auto", "opacity": 1},
            },
        },
        {
            "id": "08-gemini-cyber-rain-dark-static",
            "label": "Gemini娘 · 赛博霓虹雨夜天台 · 静态省电 (Cyber Dark)",
            "mode": "dark",
            "seeds": CYBER_RAIN_SEEDS,
            "syntax": CYBER_RAIN_SYNTAX,
            "wallpapers": {
                "home": {"src": "assets/08-cyber-rain-home-static.webp", "rendering": "auto", "opacity": 1},
                "chat": {"src": "assets/08-cyber-rain-home-static.webp", "rendering": "auto", "opacity": 0.16},
                "chatColumn": {"src": "assets/08-cyber-rain-column.svg", "rendering": "auto", "opacity": 1},
            },
        },
    ]

    for spec in themes_spec:
        (THEMES_DIR / f"{spec['id']}.json").write_text(
            json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    validate_themes(themes_spec)

    print("BUILD & VALIDATION PASSED")
    print("Source PNGs verified:")
    for name, (sz, digest) in source_hashes.items():
        print(f"  assets/{name}: {sz} bytes (sha256:{digest}...)")
    print("Static WebPs extracted:")
    for name, sz in static_webps:
        print(f"  assets/{name}: {sz} bytes ({sz / 1024:.1f} KiB)")
    print("SVGs generated & validated (limit 512 KiB = 524288 bytes):")
    for name, sz in svg_sizes.items():
        print(f"  assets/{name}: {sz} bytes ({sz / 1024:.1f} KiB)")
    print(f"Themes registered: {len(themes_spec)}")
    for spec in themes_spec:
        print(f"  {spec['id']}.json -> {spec['label']} [{spec['mode']}]")


if __name__ == "__main__":
    main()
