#!/usr/bin/env python3
"""Build 11-frame fluid composer-top Q-chibi + ambient particle chatColumn SVGs for dynamic themes."""

import base64
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
CHIBI_DIR = ASSETS_DIR / "chibi-frames"

MAX_SVG_BYTES = 512 * 1024
ALLOWED_KEYFRAME_PROPS = {"transform", "opacity", "stroke-dashoffset", "animation-timing-function"}

CELL_W = 116
CELL_H = 145
BOTTOM_PAD = 4

DISP_W = 76
DISP_H = 95

# 11-pose ordered sprite strip (cell index, filename, target normalized height)
FRAME_SPECS = [
    ("idle-1", "chibi-idle-1.png", 124.0),  # 0:  0px
    ("idle-2", "chibi-idle-2.png", 124.0),  # 1: -76px
    ("run-1",  "chibi-run-1.png",  124.0),  # 2: -152px
    ("run-2",  "chibi-run-2.png",  122.0),  # 3: -228px
    ("run-3",  "chibi-run-3.png",  124.0),  # 4: -304px
    ("run-4",  "chibi-run-4.png",  124.0),  # 5: -380px
    ("crouch", "chibi-crouch.png", 118.0),  # 6: -456px
    ("cheer",  "chibi-4-cheer.png", 122.0), # 7: -532px
    ("type-1", "chibi-2-typing.png", 106.0),# 8: -608px
    ("type-2", "chibi-type-2.png", 101.0),  # 9: -684px
    ("toss",   "chibi-1-toss.png", 124.0),  # 10: -760px
]
FRAME_IDX = {name: i for i, (name, _, _) in enumerate(FRAME_SPECS)}
STRIP_W = DISP_W * len(FRAME_SPECS)  # 836

THEME_CONFIGS = [
    {
        "id": "01-hologram",
        "base_svg": "01-hologram-column.svg",
        "out_svg": "01-hologram-column-pet.svg",
        "rim_mode": "line",
        "rim_colors": ("#7DD3FC", "#8294FF", "#FF66A8"),
        "rim_opacity": "0.34",
        "shadow_color": "#040814",
        "shadow_opacity": "0.42",
        "star_colors": ("#7DD3FC", "#FF66A8", "#FFFFFF"),
        "heart_color": "#FF66A8",
        "code_bg": "#151D36",
        "code_border": "#7DD3FC",
        "code_text": "#7DD3FC",
        "particle_kind": "holo",
        "particle_colors": ["#7DD3FC", "#FF66A8", "#5CE1B8", "#8294FF"],
        "particle_opacity": 0.42,
    },
    {
        "id": "02-twin-theater",
        "base_svg": "02-twin-theater-column.svg",
        "out_svg": "02-twin-theater-column-pet.svg",
        "rim_mode": "line",
        "rim_colors": ("#8294FF", "#FF66A8", "#7DD3FC"),
        "rim_opacity": "0.36",
        "shadow_color": "#050712",
        "shadow_opacity": "0.44",
        "star_colors": ("#F2C96B", "#FF66A8", "#FFFFFF"),
        "heart_color": "#FF66A8",
        "code_bg": "#171D38",
        "code_border": "#8294FF",
        "code_text": "#5CE1B8",
        "particle_kind": "pixel",
        "particle_colors": ["#7DD3FC", "#FF66A8", "#F2C96B", "#C49BFF"],
        "particle_opacity": 0.44,
    },
    {
        "id": "03a-day-terrace",
        "base_svg": "03a-day-terrace-column.svg",
        "out_svg": "03a-day-terrace-column-pet.svg",
        "rim_mode": "line",
        "rim_colors": ("#4353D6", "#C2186A", "#38BDF8"),
        "rim_opacity": "0.28",
        "shadow_color": "#5B6BA0",
        "shadow_opacity": "0.24",
        "star_colors": ("#F59E0B", "#EC4899", "#FFFBEB"),
        "heart_color": "#EC4899",
        "code_bg": "#FFFFFF",
        "code_border": "#60A5FA",
        "code_text": "#2563EB",
        "particle_kind": "sakura",
        "particle_colors": ["#F472B6", "#FB7185", "#38BDF8", "#F59E0B"],
        "particle_opacity": 0.44,
    },
    {
        "id": "03b-night-observatory",
        "base_svg": "03b-night-observatory-column.svg",
        "out_svg": "03b-night-observatory-column-pet.svg",
        "rim_mode": "frost",
        "rim_colors": ("#DCEEFF", "#7DD3FC", "#C49BFF"),
        "rim_opacity": "0.42",
        "shadow_color": "#040610",
        "shadow_opacity": "0.46",
        "star_colors": ("#F2C96B", "#7DD3FC", "#FFFFFF"),
        "heart_color": "#FF66A8",
        "code_bg": "#151B33",
        "code_border": "#C49BFF",
        "code_text": "#7DD3FC",
        "particle_kind": "snow",
        "particle_colors": ["#FFFFFF", "#DCEEFF", "#7DD3FC", "#C49BFF"],
        "particle_opacity": 0.46,
    },
    {
        "id": "04-overclock",
        "base_svg": "04-overclock-column.svg",
        "out_svg": "04-overclock-column-pet.svg",
        "rim_mode": "line",
        "rim_colors": ("#FF66A8", "#7DD3FC", "#F2C96B"),
        "rim_opacity": "0.36",
        "shadow_color": "#050610",
        "shadow_opacity": "0.44",
        "star_colors": ("#FF66A8", "#7DD3FC", "#FFFFFF"),
        "heart_color": "#FF66A8",
        "code_bg": "#181A33",
        "code_border": "#FF66A8",
        "code_text": "#F2C96B",
        "particle_kind": "starlight",
        "particle_colors": ["#7DD3FC", "#FF66A8", "#F2C96B", "#FFFFFF"],
        "particle_opacity": 0.44,
    },
    {
        "id": "05-rainy-cafe",
        "base_svg": "05-rainy-cafe-column.svg",
        "out_svg": "05-rainy-cafe-column-pet.svg",
        "rim_mode": "line",
        "rim_colors": ("#F2A872", "#F7CA88", "#FF8FA3"),
        "rim_opacity": "0.34",
        "shadow_color": "#090608",
        "shadow_opacity": "0.46",
        "star_colors": ("#F7CA88", "#F2A872", "#FFF8EE"),
        "heart_color": "#FF8FA3",
        "code_bg": "#241D26",
        "code_border": "#F2A872",
        "code_text": "#F7CA88",
        "particle_kind": "cafe",
        "particle_colors": ["#F7CA88", "#F2A872", "#FF8FA3", "#F4EDE6"],
        "particle_opacity": 0.42,
    },
    {
        "id": "06-sunset-train",
        "base_svg": "06-sunset-train-column.svg",
        "out_svg": "06-sunset-train-column-pet.svg",
        "rim_mode": "line",
        "rim_colors": ("#FF9D7E", "#FF82A9", "#D3A4FF"),
        "rim_opacity": "0.36",
        "shadow_color": "#0A0714",
        "shadow_opacity": "0.46",
        "star_colors": ("#FFD07B", "#FF9D7E", "#FFF5EB"),
        "heart_color": "#FF82A9",
        "code_bg": "#281F3E",
        "code_border": "#FF9D7E",
        "code_text": "#FFD07B",
        "particle_kind": "starlight",
        "particle_colors": ["#FFD07B", "#FF9D7E", "#FF82A9", "#D3A4FF"],
        "particle_opacity": 0.44,
    },
    {
        "id": "07-sakura-study",
        "base_svg": "07-sakura-study-column.svg",
        "out_svg": "07-sakura-study-column-pet.svg",
        "rim_mode": "line",
        "rim_colors": ("#B83760", "#F472B6", "#245499"),
        "rim_opacity": "0.28",
        "shadow_color": "#8B7479",
        "shadow_opacity": "0.24",
        "star_colors": ("#F59E0B", "#EC4899", "#FFFBEB"),
        "heart_color": "#B83760",
        "code_bg": "#FFFFFF",
        "code_border": "#F472B6",
        "code_text": "#B83760",
        "particle_kind": "sakura",
        "particle_colors": ["#F472B6", "#FB7185", "#FDA4AF", "#F59E0B"],
        "particle_opacity": 0.44,
    },
    {
        "id": "08-cyber-rain",
        "base_svg": "08-cyber-rain-column.svg",
        "out_svg": "08-cyber-rain-column-pet.svg",
        "rim_mode": "line",
        "rim_colors": ("#5CE4FF", "#72F2E0", "#FF6EB4"),
        "rim_opacity": "0.36",
        "shadow_color": "#04080E",
        "shadow_opacity": "0.46",
        "star_colors": ("#5CE4FF", "#FF6EB4", "#F0FDFF"),
        "heart_color": "#FF6EB4",
        "code_bg": "#162233",
        "code_border": "#5CE4FF",
        "code_text": "#72F2E0",
        "particle_kind": "holo",
        "particle_colors": ["#5CE4FF", "#72F2E0", "#FF6EB4", "#C89BFF"],
        "particle_opacity": 0.44,
    },
]

PARTICLE_SPECS = [
    (56, 40, 12.5, -2.1, 1.00, "a"),
    (112, 180, 15.0, -7.4, 0.85, "b"),
    (168, 90, 11.2, -5.0, 1.10, "c"),
    (228, 260, 16.4, -11.8, 0.78, "a"),
    (286, 20, 13.4, -3.6, 0.95, "b"),
    (344, 150, 10.6, -8.2, 1.05, "c"),
    (402, 70, 14.8, -1.5, 0.82, "a"),
    (460, 220, 12.0, -9.7, 1.12, "b"),
    (518, 110, 15.8, -4.3, 0.90, "c"),
    (576, 30, 11.6, -6.9, 1.00, "a"),
    (634, 195, 14.2, -12.4, 0.86, "b"),
    (692, 85, 10.8, -2.8, 1.08, "c"),
    (748, 240, 16.0, -10.1, 0.80, "a"),
    (804, 55, 12.8, -5.5, 0.96, "b"),
    (852, 165, 13.8, -7.9, 0.92, "c"),
    (138, 310, 14.5, -13.2, 0.75, "b"),
    (488, 285, 11.8, -3.2, 0.88, "a"),
    (720, 300, 15.4, -8.8, 0.84, "c"),
]


def build_chibi_strip_b64() -> str:
    """Normalize all 11 chibi poses, head-center horizontally, foot-align vertically, encode WebP."""
    cwebp = shutil.which("cwebp")
    if not cwebp:
        raise RuntimeError("cwebp is required on PATH")

    strip = Image.new("RGBA", (CELL_W * len(FRAME_SPECS), CELL_H), (0, 0, 0, 0))
    for idx, (label, fname, target_h) in enumerate(FRAME_SPECS):
        im = Image.open(CHIBI_DIR / fname).convert("RGBA")
        arr = np.array(im)
        arr[arr[:, :, 3] < 10] = 0
        ys, xs = np.where(arr[:, :, 3] >= 10)
        cropped = Image.fromarray(arr[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1], mode="RGBA")

        cw, ch = cropped.size
        scale = target_h / float(ch)
        nw = max(1, int(round(cw * scale)))
        nh = max(1, int(round(ch * scale)))
        if nw > CELL_W - 8:
            shrink = (CELL_W - 8) / float(nw)
            nw = CELL_W - 8
            nh = max(1, int(round(nh * shrink)))
        resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)

        # Anchor horizontally by upper-48% head/torso alpha centroid to prevent run-cycle head wobble
        r_a = np.asarray(resized)[:, :, 3].astype(np.float32)
        upper_h = max(1, int(nh * 0.48))
        mass = r_a[:upper_h, :]
        xs_grid = np.arange(nw, dtype=np.float32)[None, :]
        head_cx = float((mass * xs_grid).sum() / max(1.0, mass.sum()))
        px = int(round(CELL_W / 2.0 - head_cx))
        px = max(4, min(CELL_W - 4 - nw, px))
        py = CELL_H - BOTTOM_PAD - nh

        strip.alpha_composite(resized, (idx * CELL_W + px, py))
        st_arr = np.asarray(strip)
        left_edge = st_arr[:, idx * CELL_W : idx * CELL_W + 4, 3].max()
        right_edge = st_arr[:, (idx + 1) * CELL_W - 4 : (idx + 1) * CELL_W, 3].max()
        assert left_edge == 0 and right_edge == 0, f"Cell seam bleed in {label} ({fname}): {left_edge},{right_edge}"

    with tempfile.TemporaryDirectory() as tmp:
        png_path = Path(tmp) / "strip_11f.png"
        webp_path = Path(tmp) / "strip_11f.webp"
        strip.save(png_path, format="PNG")
        subprocess.run(
            [cwebp, "-quiet", "-q", "80", "-alpha_q", "88", "-m", "6", str(png_path), "-o", str(webp_path)],
            check=True,
        )
        raw_webp = webp_path.read_bytes()
    b64 = base64.b64encode(raw_webp).decode("ascii")
    print(f"Encoded 11-frame chibi strip: {strip.size[0]}x{strip.size[1]} PNG -> {len(raw_webp)/1024:.1f} KiB WebP")
    return b64


def fmt_kf(name: str, entries: list[tuple[float, str]]) -> str:
    """Format keyframe block cleanly with strictly sorted unique stops."""
    lines = [f"      @keyframes {name} {{"]
    last_p = -1.0
    for p, body in entries:
        p_clamped = max(0.0, min(100.0, round(p, 2)))
        if p_clamped <= last_p:
            continue
        last_p = p_clamped
        p_str = f"{p_clamped:g}%"
        lines.append(f"        {p_str} {{ {body} }}")
    lines.append("      }")
    return "\n".join(lines)


def generate_choreography_keyframes() -> str:
    """Build synchronized 20s choreography across track, flip, body squash/lean, 11 frames, shadow, buddy & FX."""
    track_kfs: list[tuple[float, str]] = []
    body_kfs: list[tuple[float, str]] = []
    frame_kfs: list[tuple[float, str]] = []
    face_kfs: list[tuple[float, str]] = []
    shadow_kfs: list[tuple[float, str]] = []
    buddy_kfs: list[tuple[float, str]] = []

    def push_frame(p: float, key: str) -> None:
        tx = -FRAME_IDX[key] * DISP_W
        frame_kfs.append((p, f"transform: translateX({tx}px); animation-timing-function: steps(1, end);"))

    def push_face(p: float, sx: int) -> None:
        face_kfs.append((p, f"transform: scaleX({sx}); animation-timing-function: steps(1, end);"))

    def push_track(p: float, x: float, y: float) -> None:
        track_kfs.append((p, f"transform: translate({x:.1f}px, {y:.1f}px);"))

    def push_body(p: float, rot: float, sx: float, sy: float) -> None:
        body_kfs.append((p, f"transform: rotate({rot:.1f}deg) scale({sx:.3f}, {sy:.3f});"))

    # Run cycle cadence parameters per pose inside 4-frame stride loop
    run_cycle = [
        ("run-1", 70.0, 4.5, 1.01, 0.99),  # Contact R
        ("run-2", 70.8, 5.5, 1.04, 0.96),  # Passing Down
        ("run-3", 69.2, 5.0, 1.00, 1.00),  # Contact L
        ("run-4", 64.8, 6.2, 0.96, 1.05),  # Airborne Kick
    ]

    def add_run_segment(p0: float, p1: float, x0: float, x1: float, n_steps: int, facing: int) -> None:
        push_face(p0, facing)
        shadow_kfs.append((p0, f"transform: translate({x0:.1f}px, 0px) scale(1); opacity: 0.9;"))
        for k in range(n_steps):
            frac = k / float(n_steps)
            p = p0 + frac * (p1 - p0)
            x = x0 + frac * (x1 - x0)
            key, y, rot, sx, sy = run_cycle[k % 4]
            push_frame(p, key)
            push_track(p, x, y)
            push_body(p, rot, sx, sy)
        shadow_kfs.append((p1, f"transform: translate({x1:.1f}px, 0px) scale(1); opacity: 0.9;"))

    # Phase 1 (0%..10%): Idle wave & natural double blink at x=130
    push_face(0.0, 1)
    push_track(0.0, 130.0, 70.0)
    push_body(0.0, 0.0, 1.00, 1.00)
    push_frame(0.0, "idle-1")
    shadow_kfs.append((0.0, "transform: translate(130px, 0px) scale(1); opacity: 0.9;"))
    buddy_kfs.append((0.0, "transform: translate(98px, 108px);"))

    push_body(2.5, -1.0, 1.015, 0.985)
    push_frame(3.5, "idle-2")
    push_frame(4.5, "idle-1")
    push_body(5.5, 1.0, 1.00, 1.00)
    push_frame(7.5, "idle-2")
    push_frame(8.5, "idle-1")
    push_track(10.0, 130.0, 70.0)
    push_body(10.0, 0.0, 1.00, 1.00)

    # Phase 2 (10%..28%): Fluid 4-frame Run Right x=130 -> 570 (30 steps @ ~8.33 fps)
    buddy_kfs.append((10.0, "transform: translate(98px, 108px);"))
    add_run_segment(10.0, 28.0, 130.0, 570.0, 30, facing=1)
    buddy_kfs.append((28.0, "transform: translate(532px, 108px);"))

    # Phase 3 (28%..38%): Crouch -> Double Cheer Jump -> Cushioned Land at x=570
    push_face(28.0, 1)
    push_frame(28.0, "crouch")
    push_track(28.0, 570.0, 70.0)
    push_body(28.0, 2.0, 1.05, 0.95)
    push_track(29.0, 570.0, 70.0)
    push_body(29.0, -2.0, 1.10, 0.89)
    shadow_kfs.append((29.0, "transform: translate(570px, 0px) scale(1.08); opacity: 0.95;"))

    push_frame(29.8, "cheer")
    push_track(29.8, 570.0, 70.0)
    push_body(29.8, 0.0, 0.93, 1.08)
    push_track(31.5, 570.0, 39.0)
    push_body(31.5, 0.0, 0.97, 1.03)
    shadow_kfs.append((31.5, "transform: translate(570px, 0px) scale(0.68); opacity: 0.42;"))
    buddy_kfs.append((31.5, "transform: translate(634px, 86px);"))

    push_track(33.2, 570.0, 70.0)
    push_body(33.2, 0.0, 1.04, 0.96)
    push_frame(33.2, "crouch")
    push_body(33.8, -1.5, 1.09, 0.90)
    shadow_kfs.append((33.8, "transform: translate(570px, 0px) scale(1.08); opacity: 0.95;"))

    push_frame(34.4, "cheer")
    push_track(34.4, 570.0, 70.0)
    push_body(34.4, 0.0, 0.94, 1.06)
    push_track(35.7, 570.0, 47.0)
    push_body(35.7, 0.0, 0.98, 1.02)
    shadow_kfs.append((35.7, "transform: translate(570px, 0px) scale(0.75); opacity: 0.50;"))

    push_track(37.0, 570.0, 70.0)
    push_frame(37.0, "crouch")
    push_body(37.0, 0.0, 1.08, 0.91)
    shadow_kfs.append((37.4, "transform: translate(570px, 0px) scale(1.06); opacity: 0.94;"))
    push_track(38.0, 570.0, 70.0)
    push_body(38.0, 0.0, 1.00, 1.00)

    # Phase 4 (38%..50%): Fluid 4-frame Run Left x=570 -> 348 (20 steps)
    buddy_kfs.append((38.0, "transform: translate(630px, 98px);"))
    add_run_segment(38.0, 50.0, 570.0, 348.0, 20, facing=-1)
    buddy_kfs.append((50.0, "transform: translate(432px, 112px);"))

    # Phase 5 (50%..68%): Lively 2-frame Laptop Coding at x=348
    push_face(50.0, 1)
    push_track(50.0, 348.0, 70.0)
    push_body(50.0, 0.0, 1.02, 0.98)
    shadow_kfs.append((50.5, "transform: translate(348px, 0px) scale(1.06); opacity: 0.95;"))
    for k in range(12):
        p = 50.0 + k * 1.5
        key = "type-1" if k % 2 == 0 else "type-2"
        push_frame(p, key)
        if k % 2 == 1:
            push_body(p + 0.4, -0.8, 1.02, 0.98)
            push_track(p + 0.4, 348.0, 70.0)
        else:
            push_body(p + 0.4, 0.0, 1.00, 1.00)
            push_track(p + 0.4, 348.0, 69.0)
    push_track(68.0, 348.0, 70.0)
    push_body(68.0, 0.0, 1.00, 1.00)
    shadow_kfs.append((67.5, "transform: translate(348px, 0px) scale(1.06); opacity: 0.95;"))
    buddy_kfs.append((68.0, "transform: translate(432px, 112px);"))

    # Phase 6 (68%..78%): Fluid 4-frame Run Left x=348 -> 165 (16 steps)
    add_run_segment(68.0, 78.0, 348.0, 165.0, 16, facing=-1)
    buddy_kfs.append((78.0, "transform: translate(238px, 108px);"))

    # Phase 7 (78%..89%): Wind-up Crouch -> Star Toss -> Smile at x=165 (facing right)
    push_face(78.0, 1)
    push_frame(78.0, "crouch")
    push_track(78.0, 165.0, 70.0)
    push_body(78.0, 2.0, 1.04, 0.96)
    push_body(79.6, -5.0, 1.08, 0.92)
    shadow_kfs.append((79.6, "transform: translate(165px, 0px) scale(1.06); opacity: 0.94;"))

    push_frame(80.4, "toss")
    push_track(80.4, 165.0, 70.0)
    push_body(80.4, 5.5, 0.96, 1.05)
    push_track(81.8, 165.0, 64.0)
    push_body(82.4, 3.0, 1.00, 1.00)
    push_track(83.2, 165.0, 70.0)
    push_body(84.2, 1.0, 1.03, 0.97)
    buddy_kfs.append((84.0, "transform: translate(122px, 98px);"))

    push_frame(86.4, "idle-1")
    push_body(86.4, 0.0, 1.00, 1.00)
    push_track(89.0, 165.0, 70.0)
    push_body(89.0, 0.0, 1.00, 1.00)

    # Phase 8 (89%..96.2%): Jog Left back to start x=165 -> 130 (12 steps)
    add_run_segment(89.0, 96.2, 165.0, 130.0, 12, facing=-1)
    buddy_kfs.append((96.2, "transform: translate(98px, 108px);"))

    # Phase 9 (96.2%..100%): Turn around + blink + settle seamlessly to 0%
    push_face(96.2, 1)
    push_frame(96.2, "idle-1")
    push_track(96.2, 130.0, 70.0)
    push_body(96.2, 0.0, 1.05, 0.95)
    push_frame(97.8, "idle-2")
    push_body(98.0, 1.0, 0.99, 1.01)
    push_frame(98.8, "idle-1")
    push_track(100.0, 130.0, 70.0)
    push_body(100.0, 0.0, 1.00, 1.00)
    push_frame(100.0, "idle-1")
    push_face(100.0, 1)
    shadow_kfs.append((100.0, "transform: translate(130px, 0px) scale(1); opacity: 0.9;"))
    buddy_kfs.append((100.0, "transform: translate(98px, 108px);"))

    # Overhead Emotes & Star Trajectory (20s loop synchronized exactly to Phases 3, 5, 7)
    cheer_fx_kfs = [
        (0.0, "opacity: 0; transform: translate(620px, 56px) scale(0.5);"),
        (29.8, "opacity: 0; transform: translate(620px, 56px) scale(0.5);"),
        (31.4, "opacity: 1; transform: translate(622px, 38px) scale(1.12);"),
        (35.6, "opacity: 1; transform: translate(622px, 32px) scale(1.0);"),
        (37.6, "opacity: 0; transform: translate(622px, 24px) scale(0.75);"),
        (100.0, "opacity: 0; transform: translate(620px, 56px) scale(0.5);"),
    ]
    code_fx_kfs = [
        (0.0, "opacity: 0; transform: translate(386px, 64px) scale(0.75);"),
        (51.2, "opacity: 0; transform: translate(386px, 64px) scale(0.75);"),
        (53.4, "opacity: 1; transform: translate(386px, 48px) scale(1.0);"),
        (59.0, "opacity: 1; transform: translate(386px, 44px) scale(1.04);"),
        (65.5, "opacity: 1; transform: translate(386px, 47px) scale(1.0);"),
        (67.6, "opacity: 0; transform: translate(386px, 36px) scale(0.8);"),
        (100.0, "opacity: 0; transform: translate(386px, 64px) scale(0.75);"),
    ]
    star_fx_kfs = [
        (0.0, "opacity: 0; transform: translate(226px, 110px) scale(0.4) rotate(0deg);"),
        (80.6, "opacity: 0; transform: translate(226px, 110px) scale(0.4) rotate(0deg);"),
        (81.8, "opacity: 1; transform: translate(258px, 86px) scale(1.12) rotate(45deg);"),
        (84.2, "opacity: 1; transform: translate(346px, 46px) scale(1.0) rotate(145deg);"),
        (86.4, "opacity: 0.92; transform: translate(436px, 94px) scale(0.86) rotate(245deg);"),
        (88.2, "opacity: 0; transform: translate(460px, 114px) scale(0.25) rotate(295deg);"),
        (100.0, "opacity: 0; transform: translate(226px, 110px) scale(0.4) rotate(0deg);"),
    ]

    return "\n".join([
        fmt_kf("pet-track-kf", track_kfs),
        fmt_kf("pet-face-kf", face_kfs),
        fmt_kf("pet-body-kf", body_kfs),
        fmt_kf("pet-frame-kf", frame_kfs),
        fmt_kf("pet-shadow-kf", shadow_kfs),
        fmt_kf("pet-buddy-kf", buddy_kfs),
        fmt_kf("pet-fx-cheer-kf", cheer_fx_kfs),
        fmt_kf("pet-fx-code-kf", code_fx_kfs),
        fmt_kf("pet-fx-star-kf", star_fx_kfs),
    ])


def render_particles(cfg: dict) -> str:
    kind = cfg["particle_kind"]
    colors = cfg["particle_colors"]
    elems = []
    for idx, (x, sy, dur, delay, sc, var) in enumerate(PARTICLE_SPECS):
        col = colors[idx % len(colors)]
        style = f"animation-duration:{dur}s;animation-delay:{delay}s;"
        if kind == "sakura":
            rot = (idx * 37) % 180
            rx = f"{5.0 * sc:.1f}"
            ry = f"{2.7 * sc:.1f}"
            shape = f'<ellipse cx="0" cy="0" rx="{rx}" ry="{ry}" transform="rotate({rot})" fill="{col}"/>'
            if idx % 4 == 2:
                s = 5.2 * sc
                shape = (
                    f'<path d="M0 -{s:.1f} Q0 0 {s:.1f} 0 Q0 0 0 {s:.1f} '
                    f'Q0 0 -{s:.1f} 0 Q0 0 0 -{s:.1f} Z" fill="{col}"/>'
                )
        elif kind == "pixel":
            sz = f"{5.0 * sc:.1f}"
            half = f"{-2.5 * sc:.1f}"
            shape = f'<rect x="{half}" y="{half}" width="{sz}" height="{sz}" fill="{col}"/>'
            if idx % 3 == 1:
                s = 4.6 * sc
                shape = (
                    f'<path d="M0 -{s:.1f} Q0 0 {s:.1f} 0 Q0 0 0 {s:.1f} '
                    f'Q0 0 -{s:.1f} 0 Q0 0 0 -{s:.1f} Z" fill="{col}"/>'
                )
        elif kind == "cafe":
            if idx % 3 == 0:
                s = 4.8 * sc
                shape = (
                    f'<path d="M0 -{s:.1f} Q0 0 {s:.1f} 0 Q0 0 0 {s:.1f} '
                    f'Q0 0 -{s:.1f} 0 Q0 0 0 -{s:.1f} Z" fill="{col}"/>'
                )
            else:
                r = f"{3.4 * sc:.1f}"
                shape = f'<circle cx="0" cy="0" r="{r}" fill="{col}" fill-opacity="0.72"/>'
        elif kind in ("holo", "starlight"):
            if idx % 3 == 0:
                s = 5.4 * sc
                shape = (
                    f'<path d="M0 -{s:.1f} Q0 0 {s:.1f} 0 Q0 0 0 {s:.1f} '
                    f'Q0 0 -{s:.1f} 0 Q0 0 0 -{s:.1f} Z" fill="{col}"/>'
                )
            else:
                r = f"{2.6 * sc:.1f}"
                shape = f'<circle cx="0" cy="0" r="{r}" fill="{col}"/>'
        else:
            if idx % 4 == 0:
                s = 5.2 * sc
                d = 3.7 * sc
                shape = (
                    f'<g stroke="{col}" stroke-width="1.2" stroke-linecap="round">'
                    f'<line x1="-{s:.1f}" y1="0" x2="{s:.1f}" y2="0"/>'
                    f'<line x1="-{d:.1f}" y1="-{d:.1f}" x2="{d:.1f}" y2="{d:.1f}"/>'
                    f'<line x1="-{d:.1f}" y1="{d:.1f}" x2="{d:.1f}" y2="-{d:.1f}"/>'
                    f'</g>'
                )
            else:
                r = f"{2.8 * sc:.1f}"
                shape = f'<circle cx="0" cy="0" r="{r}" fill="{col}"/>'
        elems.append(
            f'    <g transform="translate({x} {sy - 260})">'
            f'<g class="amb-p amb-{var}" style="{style}">{shape}</g></g>'
        )
    return (
        f'  <svg class="amb-layer" x="0" y="0" width="100%" height="100%" '
        f'viewBox="0 0 900 1000" preserveAspectRatio="xMidYMid slice">\n'
        f'    <g opacity="{cfg["particle_opacity"]}">\n'
        + "\n".join(elems)
        + "\n    </g>\n  </svg>"
    )


def build_pet_css() -> str:
    kfs = generate_choreography_keyframes()
    return f"""
      @keyframes amb-fall-a {{
        0% {{ transform: translate(0px, -60px); opacity: 0; }}
        12% {{ opacity: 0.95; }}
        38% {{ transform: translate(18px, 380px); opacity: 0.9; }}
        68% {{ transform: translate(-14px, 820px); opacity: 0.85; }}
        90% {{ opacity: 0.85; }}
        100% {{ transform: translate(10px, 1320px); opacity: 0; }}
      }}
      @keyframes amb-fall-b {{
        0% {{ transform: translate(0px, -60px); opacity: 0; }}
        14% {{ opacity: 0.9; }}
        42% {{ transform: translate(-20px, 410px); opacity: 0.95; }}
        74% {{ transform: translate(15px, 880px); opacity: 0.8; }}
        92% {{ opacity: 0.75; }}
        100% {{ transform: translate(-8px, 1320px); opacity: 0; }}
      }}
      @keyframes amb-fall-c {{
        0% {{ transform: translate(0px, -60px); opacity: 0; }}
        10% {{ opacity: 0.85; }}
        35% {{ transform: translate(12px, 340px); opacity: 0.9; }}
        65% {{ transform: translate(-18px, 760px); opacity: 0.9; }}
        90% {{ opacity: 0.8; }}
        100% {{ transform: translate(14px, 1320px); opacity: 0; }}
      }}
      @keyframes pet-buddy-bob-kf {{
        0%, 100% {{ transform: translateY(0px) rotate(-6deg) scale(0.95); }}
        50% {{ transform: translateY(-7px) rotate(6deg) scale(1.08); }}
      }}
{kfs}
      .amb-p {{ will-change: transform, opacity; }}
      .amb-a {{ animation: amb-fall-a 12s linear infinite; }}
      .amb-b {{ animation: amb-fall-b 14s linear infinite; }}
      .amb-c {{ animation: amb-fall-c 11s linear infinite; }}
      .pet-track {{ animation: pet-track-kf 20s linear infinite; }}
      .pet-face {{ animation: pet-face-kf 20s steps(1, end) infinite; }}
      .pet-body {{ animation: pet-body-kf 20s ease-in-out infinite; }}
      .pet-frame {{ animation: pet-frame-kf 20s steps(1, end) infinite; }}
      .pet-shadow {{ animation: pet-shadow-kf 20s linear infinite; transform-box: fill-box; transform-origin: center; }}
      .pet-buddy {{ animation: pet-buddy-kf 20s ease-in-out infinite; }}
      .pet-buddy-bob {{ animation: pet-buddy-bob-kf 2.4s ease-in-out infinite; }}
      .pet-fx-cheer {{ animation: pet-fx-cheer-kf 20s ease-out infinite; }}
      .pet-fx-code {{ animation: pet-fx-code-kf 20s ease-out infinite; }}
      .pet-fx-star {{ animation: pet-fx-star-kf 20s linear infinite; }}
      @media (prefers-reduced-motion: reduce) {{
        .amb-layer {{ display: none; }}
        .pet-track, .pet-face, .pet-body, .pet-frame, .pet-shadow, .pet-buddy, .pet-buddy-bob,
        .pet-fx-cheer, .pet-fx-code, .pet-fx-star {{ animation: none !important; }}
        .pet-track {{ transform: translate(348px, 70px); }}
        .pet-face {{ transform: scaleX(1); }}
        .pet-body {{ transform: rotate(0deg) scale(1, 1); }}
        .pet-frame {{ transform: translateX(-{FRAME_IDX['type-1'] * DISP_W}px); }}
        .pet-shadow {{ transform: translate(348px, 0px); }}
        .pet-buddy {{ transform: translate(432px, 112px); }}
        .pet-fx-cheer, .pet-fx-code, .pet-fx-star {{ opacity: 0; }}
      }}
"""


def render_runway(cfg: dict) -> str:
    sc0, sc1, sc_core = cfg["star_colors"]
    if cfg["rim_mode"] == "frost":
        ledge = (
            f'    <path d="M 65 164 Q 190 160 310 164 Q 450 161 590 164 Q 665 162 715 164" '
            f'fill="none" stroke="url(#pet-rim-g)" stroke-width="2.6" stroke-linecap="round" opacity="{cfg["rim_opacity"]}"/>'
        )
    else:
        ledge = (
            f'    <line x1="65" y1="164" x2="715" y2="164" '
            f'stroke="url(#pet-rim-g)" stroke-width="2.0" stroke-linecap="round" opacity="{cfg["rim_opacity"]}"/>'
        )

    return f"""  <svg x="4%" y="0" width="92%" height="100%" viewBox="0 0 780 260" preserveAspectRatio="xMidYMax meet">
{ledge}
    <g class="pet-shadow">
      <ellipse cx="38" cy="164" rx="22" ry="4.2" fill="url(#pet-sh-g)"/>
    </g>
    <g class="pet-buddy" opacity="0.92">
      <g class="pet-buddy-bob">
        <path d="M0 -13 Q0 0 13 0 Q0 0 0 13 Q0 0 -13 0 Q0 0 0 -13 Z" fill="{sc1}" fill-opacity="0.34"/>
        <path d="M0 -9 Q0 0 9 0 Q0 0 0 9 Q0 0 -9 0 Q0 0 0 -9 Z" fill="{sc0}"/>
        <path d="M0 -4 Q0 0 4 0 Q0 0 0 4 Q0 0 -4 0 Q0 0 0 -4 Z" fill="{sc_core}"/>
        <circle cx="-11" cy="7" r="1.8" fill="{sc1}" opacity="0.85"/>
        <circle cx="11" cy="-7" r="1.5" fill="{sc0}" opacity="0.85"/>
      </g>
    </g>
    <g class="pet-track" opacity="0.93">
      <g transform="translate(38, 92)">
        <g class="pet-face">
          <g class="pet-body">
            <g transform="translate(-38, -92)" clip-path="url(#pet-cell)">
              <use class="pet-frame" href="#pet-strip" x="0" y="0"/>
            </g>
          </g>
        </g>
      </g>
    </g>
    <g class="pet-fx-cheer" opacity="0">
      <path d="M0 -3 C-3 -9 -12 -8 -12 -1 C-12 5 0 12 0 12 C0 12 12 5 12 -1 C12 -8 3 -9 0 -3 Z" fill="{cfg["heart_color"]}"/>
      <path d="M-22 -4 Q-22 2 -16 2 Q-22 2 -22 8 Q-22 2 -28 2 Q-22 2 -22 -4 Z" fill="{sc0}"/>
      <path d="M22 -6 Q22 -1 27 -1 Q22 -1 22 4 Q22 -1 17 -1 Q22 -1 22 -6 Z" fill="{sc1}"/>
    </g>
    <g class="pet-fx-code" opacity="0">
      <rect x="-24" y="-14" width="48" height="24" rx="7" fill="{cfg["code_bg"]}" fill-opacity="0.9" stroke="{cfg["code_border"]}" stroke-width="1.4"/>
      <polygon points="-5,10 5,10 0,16" fill="{cfg["code_bg"]}" fill-opacity="0.9"/>
      <text x="0" y="2" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" font-weight="700" fill="{cfg["code_text"]}">&lt;/&gt;</text>
    </g>
    <g class="pet-fx-star" opacity="0">
      <path d="M0 -13 Q0 0 13 0 Q0 0 0 13 Q0 0 -13 0 Q0 0 0 -13 Z" fill="{sc0}"/>
      <path d="M0 -6 Q0 0 6 0 Q0 0 0 6 Q0 0 -6 0 Q0 0 0 -6 Z" fill="{sc_core}"/>
    </g>
  </svg>"""


def verify_svg_rules(path: Path) -> None:
    raw = path.read_bytes()
    assert len(raw) <= MAX_SVG_BYTES, f"{path.name} exceeds 512 KiB ({len(raw)})"
    text = raw.decode("utf-8")
    assert "<!DOCTYPE" not in text.upper(), f"{path.name} has DOCTYPE"
    assert "fegaussianblur" not in text.lower(), f"{path.name} contains feGaussianBlur"
    assert "xlink:" not in text, f"{path.name} contains xlink:"
    root = ET.fromstring(raw)
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    css = "\n".join(el.text or "" for el in root.iter("{http://www.w3.org/2000/svg}style"))
    assert "@media (prefers-reduced-motion: reduce)" in css
    for m in re.finditer(r"@keyframes\s+([A-Za-z0-9_-]+)\s*\{", css):
        idx = m.end()
        depth = 1
        start = idx
        while idx < len(css) and depth > 0:
            if css[idx] == "{":
                depth += 1
            elif css[idx] == "}":
                depth -= 1
            idx += 1
        body = css[start : idx - 1]
        for step_body in re.findall(r"\{([^{}]+)\}", body):
            for decl in step_body.split(";"):
                decl = decl.strip()
                if not decl:
                    continue
                prop = decl.split(":", 1)[0].strip().lower()
                assert prop in ALLOWED_KEYFRAME_PROPS, f"{path.name} disallowed prop {prop}"


def build_one_svg(cfg: dict, strip_b64: str) -> Path:
    c0, c1, c2 = cfg["rim_colors"]
    out_text = f"""<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <defs>
    <style>{build_pet_css()}    </style>
    <linearGradient id="pet-rim-g" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{c0}" stop-opacity="0"/>
      <stop offset="18%" stop-color="{c0}" stop-opacity="0.88"/>
      <stop offset="50%" stop-color="{c1}" stop-opacity="0.95"/>
      <stop offset="82%" stop-color="{c2}" stop-opacity="0.88"/>
      <stop offset="100%" stop-color="{c2}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="pet-sh-g" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{cfg["shadow_color"]}" stop-opacity="{cfg["shadow_opacity"]}"/>
      <stop offset="100%" stop-color="{cfg["shadow_color"]}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="pet-cell"><rect x="0" y="0" width="{DISP_W}" height="{DISP_H}"/></clipPath>
    <image id="pet-strip" width="{STRIP_W}" height="{DISP_H}" preserveAspectRatio="none" href="data:image/webp;base64,{strip_b64}"/>
  </defs>
{render_particles(cfg)}
{render_runway(cfg)}
</svg>
"""

    out_path = ASSETS_DIR / cfg["out_svg"]
    out_path.write_text(out_text, encoding="utf-8")
    verify_svg_rules(out_path)
    return out_path


def main() -> int:
    strip_b64 = build_chibi_strip_b64()
    for cfg in THEME_CONFIGS:
        p = build_one_svg(cfg, strip_b64)
        print(f"Wrote {p.name}: {p.stat().st_size / 1024:.1f} KiB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
