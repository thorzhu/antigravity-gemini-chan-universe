#!/usr/bin/env python3
"""Stage GitHub Pages (or a local preview) without installing the plugin."""
import argparse
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKER = '<script type="application/json" id="theme-data">null</script>'


def stage(out: Path) -> None:
    # Single source of truth: the published catalog is generated from the
    # actual presets, not a second checked-in list of colors or screenshots.
    themes = {}
    for path in sorted((ROOT / "themes").glob("*.json")):
        theme = json.loads(path.read_text(encoding="utf-8"))
        if theme["id"] != path.stem:
            raise ValueError(f"Unexpected theme id in {path.name}")
        themes[path.stem] = theme
    catalog = json.dumps(themes, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    page = (ROOT / "site/index.html").read_text(encoding="utf-8")
    if page.count(MARKER) != 1 or not themes:
        raise ValueError("Missing catalog marker or theme data")
    out.mkdir(parents=True, exist_ok=False)
    (out / "index.html").write_text(page.replace(MARKER, MARKER.replace("null", catalog)), encoding="utf-8")
    shutil.copytree(ROOT / "site/companion", out / "companion")
    # Keep the public JSON and asset URLs used by existing links.
    for folder, suffixes in [("themes", {".json"}), ("assets", {".svg", ".webp"})]:
        (out / folder).mkdir()
        for path in (ROOT / folder).iterdir():
            if path.is_file() and path.suffix in suffixes:
                shutil.copyfile(path, out / folder / path.name)
    shutil.copyfile(ROOT / "docs/social-preview.png", out / "social-preview.png")
    (out / ".nojekyll").touch()
    print(f"Staged {len(themes)} themes and the companion preview.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, required=True, help="A new output directory")
    stage(parser.parse_args().out_dir)
