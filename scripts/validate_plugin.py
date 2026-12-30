#!/usr/bin/env python3
"""Portable validator for Antigravity UI theme plugins (zero third-party dependencies)."""

import json
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THEMES_DIR = ROOT / "themes"
ASSETS_DIR = ROOT / "assets"

MAX_SVG_BYTES = 512 * 1024
MAX_WEBP_BYTES = 4 * 1024 * 1024
MAX_THEME_JSON_BYTES = 64 * 1024

ALLOWED_PLUGIN_KEYS = {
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
ALLOWED_THEME_KEYS = {"id", "label", "mode", "seeds", "syntax", "wallpapers"}
ALLOWED_KEYFRAME_PROPS = {"transform", "opacity", "stroke-dashoffset", "animation-timing-function"}


def luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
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


def resolve_contained(rel_path: str) -> Path:
    target = (ROOT / rel_path).resolve()
    try:
        target.relative_to(ROOT.resolve())
    except ValueError as exc:
        raise AssertionError(f"Path escapes plugin root: {rel_path}") from exc
    if not target.is_file():
        raise AssertionError(f"Referenced asset missing: {rel_path}")
    return target


def validate_manifest() -> dict:
    manifest_path = ROOT / "plugin.json"
    assert manifest_path.is_file(), "plugin.json is missing"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    extra = set(data.keys()) - ALLOWED_PLUGIN_KEYS
    assert not extra, f"Unexpected top-level keys in plugin.json: {sorted(extra)}"
    assert data.get("name"), "plugin.json missing required 'name'"
    if "logo" in data:
        resolve_contained(data["logo"])
    print(f"OK plugin.json: {data['name']} v{data.get('version', 'unversioned')}")
    return data


def validate_svg(path: Path) -> None:
    raw = path.read_bytes()
    size = len(raw)
    assert size <= MAX_SVG_BYTES, f"{path.name} exceeds 512 KiB ({size} bytes)"
    text = raw.decode("utf-8")
    assert "<!DOCTYPE" not in text.upper(), f"{path.name} contains DOCTYPE"
    assert "fegaussianblur" not in text.lower(), f"{path.name} contains feGaussianBlur"
    assert "xlink:" not in text, f"{path.name} contains xlink: attribute"

    root = ET.fromstring(raw)
    assert root.tag == "{http://www.w3.org/2000/svg}svg", f"{path.name} invalid root tag {root.tag}"
    for el in root.iter():
        for k, v in el.attrib.items():
            if k.endswith("href") and not (v.startswith("#") or v.startswith("data:image/webp;base64,")):
                raise AssertionError(f"{path.name} disallowed href: {v}")

    if path.name != "logo.svg":
        styles = [el.text or "" for el in root.iter("{http://www.w3.org/2000/svg}style")]
        css = "\n".join(styles)
        assert "@media (prefers-reduced-motion: reduce)" in css, (
            f"{path.name} missing prefers-reduced-motion media query"
        )
        blocks = extract_keyframes_blocks(css)
        assert blocks, f"{path.name} missing @keyframes rules"
        for kf_name, body in blocks:
            for step_body in re.findall(r"\{([^{}]+)\}", body):
                for decl in step_body.split(";"):
                    decl = decl.strip()
                    if not decl:
                        continue
                    prop = decl.split(":", 1)[0].strip().lower()
                    assert prop in ALLOWED_KEYFRAME_PROPS, (
                        f"{path.name} @keyframes {kf_name} animates disallowed property '{prop}'"
                    )
        if "<animateMotion" in text:
            assert 'class="smil-live"' in text, f"{path.name} uses <animateMotion> without .smil-live wrapper"
            reduced = css.split("@media (prefers-reduced-motion: reduce)", 1)[1]
            assert ".smil-live" in reduced and "display: none" in reduced, (
                f"{path.name} must hide .smil-live under prefers-reduced-motion"
            )
    print(f"OK SVG {path.name}: {size / 1024:.1f} KiB")


def validate_webp(path: Path, webpmux: str | None) -> None:
    raw = path.read_bytes()
    size = len(raw)
    assert size <= MAX_WEBP_BYTES, f"{path.name} exceeds 4 MiB ({size} bytes)"
    assert raw[:4] == b"RIFF" and raw[8:12] == b"WEBP", f"{path.name} is not a valid WebP RIFF file"
    extra = ""
    if webpmux:
        info = subprocess.run([webpmux, "-info", str(path)], check=True, stdout=subprocess.PIPE, text=True).stdout
        m_frames = re.search(r"Number of frames:\s*(\d+)", info, re.IGNORECASE)
        m_loop = re.search(r"Loop Count\s*:\s*(\d+)", info, re.IGNORECASE)
        if m_frames and m_loop:
            assert int(m_loop.group(1)) == 0, f"{path.name} loop count is not 0"
            extra = f", frames={m_frames.group(1)}, loop={m_loop.group(1)}"
    print(f"OK WebP {path.name}: {size / 1024 / 1024:.2f} MiB{extra}")


def validate_themes(manifest: dict) -> set[str]:
    referenced: set[str] = set()
    if manifest.get("logo"):
        referenced.add(manifest["logo"])
    theme_files = sorted(THEMES_DIR.glob("*.json"))
    assert theme_files, "No theme JSON files found in themes/"
    assert len(theme_files) <= 32, f"Plugin has {len(theme_files)} themes (max 32)"
    seen_ids: set[str] = set()
    label_modes: dict[str, set[str]] = {}
    for path in theme_files:
        raw = path.read_bytes()
        assert len(raw) <= MAX_THEME_JSON_BYTES, f"{path.name} exceeds 64 KiB"
        data = json.loads(raw.decode("utf-8"))
        extra = set(data.keys()) - ALLOWED_THEME_KEYS
        assert not extra, f"{path.name} has unexpected keys: {sorted(extra)}"
        tid = data.get("id") or path.stem
        assert tid not in seen_ids, f"Duplicate theme id: {tid}"
        seen_ids.add(tid)

        mode = str(data.get("mode", "")).lower()
        assert mode in {"light", "dark"}, f"{path.name} invalid mode: {mode}"
        label = data["label"]
        modes = label_modes.setdefault(label, set())
        assert mode not in modes, f"Duplicate (label, mode) pair: ({label}, {mode})"
        modes.add(mode)

        s = data["seeds"]
        for bg_key in ("background", "sidebar", "card"):
            cr = contrast_ratio(s["foreground"], s[bg_key])
            assert cr >= 4.5, f"{path.name} foreground/{bg_key} contrast {cr:.2f} < 4.5"
        btn_cr = contrast_ratio(s["primaryForeground"], s["primary"])
        assert btn_cr >= 4.5, f"{path.name} button contrast {btn_cr:.2f} < 4.5"
        for tok in ("link", "success", "warning", "error", "codeForeground"):
            for bg_key in ("background", "sidebar", "card"):
                cr = contrast_ratio(s[tok], s[bg_key])
                assert cr >= 4.5, f"{path.name} {tok}/{bg_key} contrast {cr:.2f} < 4.5"
        if "comment" in data.get("syntax", {}):
            cr = contrast_ratio(data["syntax"]["comment"], s["sidebar"])
            assert cr >= 4.5, f"{path.name} syntax.comment/sidebar contrast {cr:.2f} < 4.5"

        wallpapers = data.get("wallpapers", {})
        for surf, entry in wallpapers.items():
            assert surf in {"home", "chat", "chatColumn"}, f"{path.name} unknown wallpaper surface {surf}"
            resolve_contained(entry["src"])
            referenced.add(entry["src"])
        print(f"OK theme {path.name}: {data['label']} [{data['mode']}] ({', '.join(wallpapers.keys())})")
    for label, modes in label_modes.items():
        if modes == {"light", "dark"}:
            print(f"OK auto-pair '{label}': light + dark")
    return referenced


def main() -> int:
    manifest = validate_manifest()
    referenced = validate_themes(manifest)
    unreferenced = [
        p.name
        for p in sorted(ASSETS_DIR.glob("*.svg")) + sorted(ASSETS_DIR.glob("*.webp"))
        if f"assets/{p.name}" not in referenced
    ]
    assert not unreferenced, f"Unreferenced runtime assets in assets/: {unreferenced}"
    print(f"OK referenced runtime assets: {len(referenced)} (0 orphaned SVG/WebP)")
    for svg_path in sorted(ASSETS_DIR.glob("*.svg")):
        validate_svg(svg_path)
    webpmux = shutil.which("webpmux")
    for webp_path in sorted(ASSETS_DIR.glob("*.webp")):
        validate_webp(webp_path, webpmux)
    print("ALL VALIDATIONS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
