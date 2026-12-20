#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLUGIN_NAME="antigravity-gemini-chan-universe"
TARGET_DIR="${HOME}/.gemini/config/plugins/${PLUGIN_NAME}"

mkdir -p "${TARGET_DIR}"
rm -rf "${TARGET_DIR}/assets" "${TARGET_DIR}/themes"

cp "${SCRIPT_DIR}/plugin.json" "${TARGET_DIR}/plugin.json"
cp -R "${SCRIPT_DIR}/assets" "${TARGET_DIR}/assets"
cp -R "${SCRIPT_DIR}/themes" "${TARGET_DIR}/themes"

if [ -f "${SCRIPT_DIR}/README.md" ]; then
  cp "${SCRIPT_DIR}/README.md" "${TARGET_DIR}/README.md"
fi
if [ -f "${SCRIPT_DIR}/LICENSE" ]; then
  cp "${SCRIPT_DIR}/LICENSE" "${TARGET_DIR}/LICENSE"
fi

echo "Installed ${PLUGIN_NAME} to ${TARGET_DIR}"
echo "Next steps in Antigravity:"
echo "  1. Open Customizations / Plugins -> Gemini-Chan Universe -> Themes."
echo "  2. Click Apply on any of the 5 presets."
echo "  3. Open New chat or a conversation to preview Home, Chat, and chatColumn wallpapers."
echo "  4. Switch presets or revert to Default anytime under Settings > Appearance > Preset."
echo "  5. If the UI cache has not surfaced the plugin yet, refresh or restart Antigravity."
