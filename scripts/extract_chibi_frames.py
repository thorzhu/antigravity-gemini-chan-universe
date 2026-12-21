#!/usr/bin/env python3
"""Extract 8 transparent chibi animation frames from two 2x2 chroma-green sprite sheets."""

import argparse
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
CHIBI_DIR = ROOT / "assets" / "chibi-frames"

RUN_NAMES = [
    "chibi-run-1.png",
    "chibi-run-2.png",
    "chibi-run-3.png",
    "chibi-run-4.png",
]

ACTION_NAMES = [
    "chibi-type-2.png",
    "chibi-idle-1.png",
    "chibi-idle-2.png",
    "chibi-crouch.png",
]

ELEVEN_CELLS = [
    ("idle-1", "chibi-idle-1.png", 124.0),
    ("idle-2", "chibi-idle-2.png", 124.0),
    ("run-1", "chibi-run-1.png", 124.0),
    ("run-2", "chibi-run-2.png", 122.0),
    ("run-3", "chibi-run-3.png", 124.0),
    ("run-4", "chibi-run-4.png", 124.0),
    ("crouch", "chibi-crouch.png", 118.0),
    ("cheer", "chibi-4-cheer.png", 122.0),
    ("type-1", "chibi-2-typing.png", 106.0),
    ("type-2", "chibi-type-2.png", 108.0),
    ("toss", "chibi-1-toss.png", 124.0),
]


def split_quadrants(img: Image.Image) -> list[Image.Image]:
    """Find lowest foreground density cross inside [0.42..0.58] and split into TL, TR, BL, BR."""
    arr = np.asarray(img.convert("RGB"), dtype=np.int16)
    h, w, _ = arr.shape
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    fg = ~((g > 90) & (g > r + 20) & (g > b + 20))

    x_lo, x_hi = int(w * 0.42), int(w * 0.58)
    y_lo, y_hi = int(h * 0.42), int(h * 0.58)

    col_density = fg.sum(axis=0)[x_lo:x_hi]
    row_density = fg.sum(axis=1)[y_lo:y_hi]

    best_cols = np.where(col_density == col_density.min())[0]
    best_rows = np.where(row_density == row_density.min())[0]
    sx = x_lo + int(best_cols[len(best_cols) // 2])
    sy = y_lo + int(best_rows[len(best_rows) // 2])

    return [
        img.crop((0, 0, sx, sy)),
        img.crop((sx, 0, w, sy)),
        img.crop((0, sy, sx, h)),
        img.crop((sx, sy, w, h)),
    ]


def dilate_mask(mask: np.ndarray, iters: int = 1) -> np.ndarray:
    m = mask
    h, w = m.shape
    for _ in range(iters):
        out = m.copy()
        out[1:, :] |= m[:-1, :]
        out[:-1, :] |= m[1:, :]
        out[:, 1:] |= m[:, :-1]
        out[:, :-1] |= m[:, 1:]
        m = out
    return m


def drop_tiny_islands(fg: np.ndarray, min_area: int = 25) -> np.ndarray:
    h, w = fg.shape
    visited = np.zeros((h, w), dtype=np.uint8)
    keep = fg.copy()
    ys, xs = np.where(fg)
    for sy, sx in zip(ys.tolist(), xs.tolist()):
        if visited[sy, sx]:
            continue
        q = deque([(sy, sx)])
        visited[sy, sx] = 1
        comp = [(sy, sx)]
        while q:
            cy, cx = q.popleft()
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < h and 0 <= nx < w and fg[ny, nx] and not visited[ny, nx]:
                    visited[ny, nx] = 1
                    q.append((ny, nx))
                    comp.append((ny, nx))
        if len(comp) < min_area:
            for py, px in comp:
                keep[py, px] = False
    return keep


def chroma_key_quadrant(quad: Image.Image) -> Image.Image:
    """Chroma key outer + trapped interior green pockets with edge feathering and despill."""
    rgb = np.asarray(quad.convert("RGB"), dtype=np.int16)
    h, w, _ = rgb.shape
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]

    seed_ok = (g > 95) & (g > r + 24) & (g > b + 24)
    # Catch interior green pockets enclosed by hair/arms/laptop/ribbons
    interior_green = (g > 92) & (g > r + 22) & (g > b + 22)
    flood_ok = (g > 80) & (g > np.maximum(r, b) + 14)

    bg = interior_green.copy()
    q = deque()

    ys_s, xs_s = np.where(bg)
    for sy, sx in zip(ys_s.tolist(), xs_s.tolist()):
        q.append((sy, sx))

    def try_seed(y: int, x: int) -> None:
        if not bg[y, x] and seed_ok[y, x]:
            bg[y, x] = True
            q.append((y, x))

    for x in range(w):
        try_seed(0, x)
        try_seed(h - 1, x)
    for y in range(1, h - 1):
        try_seed(y, 0)
        try_seed(y, w - 1)

    while q:
        cy, cx = q.popleft()
        if cy > 0 and not bg[cy - 1, cx] and flood_ok[cy - 1, cx]:
            bg[cy - 1, cx] = True
            q.append((cy - 1, cx))
        if cy + 1 < h and not bg[cy + 1, cx] and flood_ok[cy + 1, cx]:
            bg[cy + 1, cx] = True
            q.append((cy + 1, cx))
        if cx > 0 and not bg[cy, cx - 1] and flood_ok[cy, cx - 1]:
            bg[cy, cx - 1] = True
            q.append((cy, cx - 1))
        if cx + 1 < w and not bg[cy, cx + 1] and flood_ok[cy, cx + 1]:
            bg[cy, cx + 1] = True
            q.append((cy, cx + 1))

    fg = drop_tiny_islands(~bg, min_area=25)
    bg = ~fg

    alpha = np.where(fg, 255.0, 0.0)
    edge_band = dilate_mask(bg, iters=2) & fg
    excess = np.maximum(0, g - np.maximum(r, b)).astype(np.float32)

    # Smooth anti-aliased fade on residual green transition halo
    fade = np.clip(1.0 - (excess - 6.0) / 36.0, 0.0, 1.0)
    alpha = np.where(edge_band & (excess > 6.0), alpha * fade, alpha)
    alpha[alpha < 10.0] = 0.0

    # Despill green fringe on outer 2px border and semi-transparent AA pixels
    out_rgb = rgb.astype(np.float32).copy()
    despill = (alpha > 0) & ((alpha < 252.0) | edge_band)
    cap = np.maximum(out_rgb[:, :, 0], out_rgb[:, :, 2])
    over = despill & (out_rgb[:, :, 1] > cap)
    out_rgb[:, :, 1] = np.where(over, cap, out_rgb[:, :, 1])
    # Slightly darken very soft fringe pixels so light background never shows yellow-gray halo
    soft_over = over & (alpha < 180.0)
    for c in range(3):
        out_rgb[:, :, c] = np.where(soft_over, out_rgb[:, :, c] * 0.85, out_rgb[:, :, c])

    rgba = np.dstack([np.clip(out_rgb, 0, 255).astype(np.uint8), np.clip(alpha, 0, 255).astype(np.uint8)])
    return Image.fromarray(rgba, mode="RGBA")


def build_verify_11f(out_path: Path) -> None:
    cw, ch = 116, 145
    pad_b = 4
    margin = 10
    total_w = cw * len(ELEVEN_CELLS)
    sheet = Image.new("RGB", (total_w, ch * 2 + 26), (18, 22, 34))
    draw = ImageDraw.Draw(sheet)

    draw.rectangle([0, 24, total_w, 24 + ch], fill=(11, 14, 26))
    draw.rectangle([0, 24 + ch, total_w, 24 + ch * 2], fill=(245, 247, 252))

    # Measure original head scale baseline against chibi-3-run.png
    for idx, (label, fname, target_h) in enumerate(ELEVEN_CELLS):
        im = Image.open(CHIBI_DIR / fname).convert("RGBA")
        arr = np.asarray(im)
        arr = arr.copy()
        arr[arr[:, :, 3] < 10] = 0
        ys, xs = np.where(arr[:, :, 3] >= 10)
        crop = Image.fromarray(arr[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1], mode="RGBA")
        scale = target_h / float(crop.height)
        nw = max(1, int(round(crop.width * scale)))
        nh = max(1, int(round(crop.height * scale)))
        if nw > cw - 8:
            shrink = (cw - 8) / float(nw)
            nw = cw - 8
            nh = max(1, int(round(nh * shrink)))
        rs = crop.resize((nw, nh), Image.Resampling.LANCZOS)

        # Align horizontally by upper-55% weighted torso/head centroid
        r_a = np.asarray(rs)[:, :, 3].astype(np.float32)
        upper_h = max(1, int(nh * 0.55))
        mass = r_a[:upper_h, :]
        xs_grid = np.arange(nw, dtype=np.float32)[None, :]
        cx_local = float((mass * xs_grid).sum() / max(1.0, mass.sum()))
        px = int(round(cw / 2.0 - cx_local))
        px = max(4, min(cw - 4 - nw, px))
        py = ch - pad_b - nh

        x0 = idx * cw
        sheet_rgba = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        sheet_rgba.alpha_composite(rs, (px, py))

        for row_y in (24, 24 + ch):
            bg_col = (11, 14, 26, 255) if row_y == 24 else (245, 247, 252, 255)
            tile = Image.new("RGBA", (cw, ch), bg_col)
            tile.alpha_composite(sheet_rgba)
            sheet.paste(tile.convert("RGB"), (x0, row_y))
            draw.line([(x0, row_y), (x0, row_y + ch)], fill=(65, 75, 105), width=1)
        draw.text((x0 + 8, 5), f"{idx}:{label}", fill=(235, 240, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"Saved 11-frame inspection sheet: {out_path} ({sheet.size[0]}x{sheet.size[1]})")


def main() -> int:
    p = argparse.ArgumentParser(description="Extract 8 chibi frames from 2x2 chroma-green sheets.")
    p.add_argument("--run-sheet", required=True, type=Path)
    p.add_argument("--action-sheet", required=True, type=Path)
    p.add_argument("--verify-out", type=Path, default=None)
    args = p.parse_args()

    CHIBI_DIR.mkdir(parents=True, exist_ok=True)
    for sheet_path, names in [(args.run_sheet, RUN_NAMES), (args.action_sheet, ACTION_NAMES)]:
        im = Image.open(sheet_path)
        quads = split_quadrants(im)
        for q_img, fname in zip(quads, names):
            out = chroma_key_quadrant(q_img)
            out.save(CHIBI_DIR / fname, format="PNG")
            ys, xs = np.where(np.asarray(out)[:, :, 3] >= 10)
            print(f"Extracted {fname}: {out.size} fg_bbox=({xs.min()},{ys.min()})..({xs.max()},{ys.max()})")

    if args.verify_out:
        build_verify_11f(args.verify_out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
