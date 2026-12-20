#!/usr/bin/env python3
"""Scaffold a new Antigravity theme plugin after clicking 'Use this template'."""

import argparse
import json
import re
import sys
from pathlib import Path

OLD_OWNER = "thorzhu"
OLD_REPO = "antigravity-gemini-chan-universe"
OLD_NAME = "antigravity-gemini-chan-universe"
OLD_SLUG = f"{OLD_OWNER}/{OLD_REPO}"

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,48}$")
OWNER_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$")

TEXT_TARGETS = [
    "install.sh",
    "install.ps1",
    "README.md",
    "README.en.md",
    "LICENSE",
    "ASSETS-LICENSE.md",
    "SECURITY.md",
    "CODE_OF_CONDUCT.md",
    "CONTRIBUTING.md",
    "docs/GUIDE.md",
    "docs/GUIDE.zh-CN.md",
    "site/index.html",
    ".github/ISSUE_TEMPLATE/config.yml",
    ".github/workflows/ci.yml",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Rename this template repository into your own Antigravity theme plugin."
    )
    parser.add_argument("--name", required=True, help="Plugin directory/manifest ID (lowercase, digits, hyphens).")
    parser.add_argument("--display-name", required=True, help="Human-readable plugin display name.")
    parser.add_argument("--author", required=True, help="GitHub username or organization name.")
    parser.add_argument("--repo", default=None, help="GitHub repository name (defaults to --name).")
    parser.add_argument("--version", default="0.1.0", help="Initial version (default: 0.1.0).")
    parser.add_argument(
        "--target",
        default=str(Path(__file__).resolve().parent.parent),
        help="Target repository root directory (default: parent of scripts/).",
    )
    parser.add_argument("--dry-run", action="store_true", help="Print planned changes without writing files.")
    return parser.parse_args()


def validate_inputs(args: argparse.Namespace) -> str:
    if not NAME_RE.match(args.name):
        raise ValueError(f"--name must match {NAME_RE.pattern}: got {args.name!r}")
    if not OWNER_RE.match(args.author):
        raise ValueError(f"--author must match {OWNER_RE.pattern}: got {args.author!r}")
    repo = args.repo or args.name
    if not NAME_RE.match(repo):
        raise ValueError(f"--repo must match {NAME_RE.pattern}: got {repo!r}")
    if not VERSION_RE.match(args.version):
        raise ValueError(f"--version must be semver (e.g. 0.1.0): got {args.version!r}")
    return repo


def replace_common(text: str, author: str, repo: str, name: str, display_name: str, ascii_only: bool = False) -> str:
    new_slug = f"{author}/{repo}"
    out = text.replace(OLD_SLUG, new_slug)
    out = out.replace(f"{OLD_OWNER}.github.io/{OLD_REPO}", f"{author}.github.io/{repo}")
    out = out.replace(f"https://github.com/{OLD_OWNER}", f"https://github.com/{author}")
    out = out.replace(OLD_NAME, name)
    if not ascii_only:
        out = out.replace("Gemini娘 · 全套星穹宇宙 (Gemini-Chan Universe)", display_name)
        out = out.replace("Gemini-Chan Universe by thorzhu", f"{display_name} by {author}")
        out = out.replace("Gemini-Chan Universe", display_name)
    out = re.sub(rf"\b{re.escape(OLD_OWNER)}\b", author, out)
    return out


def rewrite_plugin_json(root: Path, author: str, repo: str, name: str, display_name: str, version: str, dry_run: bool) -> bool:
    path = root / "plugin.json"
    if not path.is_file():
        return False
    data = json.loads(path.read_text(encoding="utf-8"))
    data["name"] = name
    data["displayName"] = display_name
    data["description"] = f"{display_name} — custom animated UI theme plugin for Google Antigravity."
    data["version"] = version
    data["author"] = {"name": author, "url": f"https://github.com/{author}"}
    data["homepage"] = f"https://github.com/{author}/{repo}"
    data["repository"] = {"type": "git", "url": f"https://github.com/{author}/{repo}.git"}
    data["suggestedPrompts"] = [
        f"Preview or customize the {display_name} color palette",
        "List the theme presets provided by this plugin",
    ]
    new_text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if not dry_run:
        path.write_text(new_text, encoding="utf-8")
    return True


def rewrite_marketplace_json(root: Path, author: str, repo: str, name: str, display_name: str, version: str, dry_run: bool) -> bool:
    path = root / "marketplace" / "marketplace.json"
    if not path.is_file():
        return False
    data = json.loads(path.read_text(encoding="utf-8"))
    data["name"] = author
    data["description"] = f"Community Antigravity plugins catalog by {author}."
    if data.get("plugins"):
        p = data["plugins"][0]
        p["name"] = name
        p["displayName"] = display_name
        p["version"] = version
        p["description"] = f"{display_name} — custom animated UI theme plugin for Google Antigravity."
        p["logo"] = f"https://raw.githubusercontent.com/{author}/{repo}/v{version}/assets/logo.svg"
        p["author"] = {"name": author, "url": f"https://github.com/{author}"}
        p["homepage"] = f"https://github.com/{author}/{repo}"
        p["repository"] = {"type": "git", "url": f"https://github.com/{author}/{repo}.git"}
        p["suggestedPrompts"] = [
            f"Preview or customize the {display_name} color palette",
            "List the theme presets provided by this plugin",
        ]
        if "source" in p:
            p["source"]["url"] = f"https://github.com/{author}/{repo}/releases/download/v{version}/{name}-v{version}.zip"
            p["source"]["sha256"] = "0" * 64
    new_text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if not dry_run:
        path.write_text(new_text, encoding="utf-8")
    return True


def main() -> int:
    args = parse_args()
    repo = validate_inputs(args)
    root = Path(args.target).expanduser().resolve()
    assert root.is_dir(), f"Target directory does not exist: {root}"

    updated: list[str] = []
    if rewrite_plugin_json(root, args.author, repo, args.name, args.display_name, args.version, args.dry_run):
        updated.append("plugin.json")
    if rewrite_marketplace_json(root, args.author, repo, args.name, args.display_name, args.version, args.dry_run):
        updated.append("marketplace/marketplace.json")

    for rel in TEXT_TARGETS:
        path = root / rel
        if not path.is_file():
            continue
        is_ps1 = rel.endswith(".ps1")
        original = path.read_text(encoding="utf-8")
        new_text = replace_common(original, args.author, repo, args.name, args.display_name, ascii_only=is_ps1)
        if is_ps1:
            non_ascii = [ch for ch in new_text if ord(ch) > 127]
            assert not non_ascii, f"{rel} must remain pure ASCII; found non-ASCII characters"
        if new_text != original:
            updated.append(rel)
            if not args.dry_run:
                path.write_text(new_text, encoding="utf-8")

    mode = "DRY-RUN would update" if args.dry_run else "Updated"
    print(f"{mode} {len(updated)} file(s) in {root}:")
    for rel in updated:
        print(f"  - {rel}")
    print("\nNext steps:")
    print("  1. Replace artwork under assets/ and update themes/*.json colors/labels as needed.")
    print("  2. Update CHANGELOG.md and ASSETS-LICENSE.md attribution.")
    print("  3. Run: python3 scripts/validate_plugin.py && agy plugin validate --strict .")
    print("  4. Run: python3 scripts/build_release.py --write-sha-file (and update marketplace.json sha256).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
