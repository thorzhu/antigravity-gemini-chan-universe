#!/usr/bin/env python3
"""Build a deterministic runtime-only release ZIP for Antigravity Gemini-Chan Universe."""

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXED_DATE_TIME = (1980, 1, 1, 0, 0, 0)


def collect_runtime_files() -> list[tuple[str, Path]]:
    manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    rel_paths: set[str] = {
        "plugin.json",
        "README.md",
        "LICENSE",
        "ASSETS-LICENSE.md",
    }
    if "logo" in manifest:
        rel_paths.add(manifest["logo"])

    theme_files = sorted((ROOT / "themes").glob("*.json"))
    assert theme_files, "No theme JSON files found in themes/"
    for tf in theme_files:
        rel_paths.add(tf.relative_to(ROOT).as_posix())
        data = json.loads(tf.read_text(encoding="utf-8"))
        for entry in data.get("wallpapers", {}).values():
            rel_paths.add(entry["src"])

    items: list[tuple[str, Path]] = []
    for rel in sorted(rel_paths):
        full = (ROOT / rel).resolve()
        full.relative_to(ROOT.resolve())
        assert full.is_file(), f"Missing runtime file: {rel}"
        items.append((rel, full))
    return items


def build_zip(out_dir: Path, write_sha_file: bool) -> tuple[Path, str, int]:
    manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    name = manifest["name"]
    version = manifest["version"]
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / f"{name}-v{version}.zip"

    items = collect_runtime_files()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_STORED) as zf:
        for arcname, full_path in items:
            zi = zipfile.ZipInfo(filename=arcname, date_time=FIXED_DATE_TIME)
            zi.compress_type = zipfile.ZIP_STORED
            zi.create_system = 3
            zi.external_attr = 0o644 << 16
            zf.writestr(zi, full_path.read_bytes())

    digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    if write_sha_file:
        sha_path = zip_path.with_suffix(".zip.sha256")
        sha_path.write_text(f"{digest}  {zip_path.name}\n", encoding="utf-8")
    return zip_path, digest, len(items)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build deterministic runtime release ZIP.")
    parser.add_argument("--out-dir", default=ROOT / "dist", type=Path, help="Output directory (default: dist/).")
    parser.add_argument("--sha-only", action="store_true", help="Print only the SHA-256 hex digest.")
    parser.add_argument("--write-sha-file", action="store_true", help="Write <zip>.sha256 alongside the ZIP.")
    args = parser.parse_args()

    zip_path, digest, count = build_zip(args.out_dir.expanduser().resolve(), args.write_sha_file)
    if args.sha_only:
        print(digest)
    else:
        size_mb = zip_path.stat().st_size / 1024 / 1024
        print(f"ZIP: {zip_path} ({size_mb:.2f} MiB, {count} files)")
        print(f"SHA256: {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
