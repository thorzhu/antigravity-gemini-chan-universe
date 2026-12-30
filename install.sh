#!/usr/bin/env bash
set -euo pipefail

REPO_SLUG="thorzhu/antigravity-gemini-chan-universe"
PLUGIN_NAME="antigravity-gemini-chan-universe"
PLUGINS_DIR="${HOME}/.gemini/config/plugins"
TARGET_DIR="${PLUGINS_DIR}/${PLUGIN_NAME}"
REF="${GEMINI_THEME_REF:-main}"
ACTION="install"

usage() {
  cat <<'EOF'
Usage:
  bash install.sh [--ref <branch|tag>]   Install or update from local repo or GitHub
  bash install.sh --uninstall            Remove the installed plugin

Remote one-liner:
  curl -fsSL https://raw.githubusercontent.com/thorzhu/antigravity-gemini-chan-universe/main/install.sh | bash
  curl -fsSL https://raw.githubusercontent.com/thorzhu/antigravity-gemini-chan-universe/main/install.sh | bash -s -- --uninstall
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --uninstall|uninstall)
      ACTION="uninstall"
      shift
      ;;
    --ref)
      if [ "$#" -lt 2 ] || [ -z "$2" ]; then
        echo "Error: --ref requires a branch or tag name." >&2
        exit 1
      fi
      REF="$2"
      shift 2
      ;;
    --help|-h)
      usage
      exit 0
      ;;
    *)
      echo "Error: unknown argument '$1'" >&2
      usage >&2
      exit 1
      ;;
  esac
done

if [ "${ACTION}" = "uninstall" ]; then
  if [ -d "${TARGET_DIR}" ]; then
    rm -rf "${TARGET_DIR}"
    echo "已卸载 ${PLUGIN_NAME}（已删除 ${TARGET_DIR}）。"
  else
    echo "未找到已安装的 ${PLUGIN_NAME}（${TARGET_DIR}）。"
  fi
  echo "如当前仍在使用该主题，请在 Antigravity 的 Settings > Appearance > Preset 中切回 Default。"
  exit 0
fi

is_valid_source() {
  local dir="$1"
  [ -f "${dir}/plugin.json" ] && [ -d "${dir}/assets" ] && [ -d "${dir}/themes" ]
}

SCRIPT_DIR=""
if [ -n "${BASH_SOURCE[0]-}" ] && [ -f "${BASH_SOURCE[0]}" ]; then
  SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fi

TMP_DIR=""
cleanup() {
  if [ -n "${TMP_DIR}" ] && [ -d "${TMP_DIR}" ]; then
    rm -rf "${TMP_DIR}"
  fi
}
trap cleanup EXIT

SRC_DIR=""
if [ -n "${SCRIPT_DIR}" ] && is_valid_source "${SCRIPT_DIR}"; then
  SRC_DIR="${SCRIPT_DIR}"
  echo "检测到本地仓库，准备安装到 ${TARGET_DIR} ..."
else
  TMP_DIR="$(mktemp -d)"
  EXTRACT_DIR="${TMP_DIR}/extract"
  mkdir -p "${EXTRACT_DIR}"

  download_file() {
    local url="$1"
    local out="$2"
    if command -v curl >/dev/null 2>&1; then
      curl -fsSL --retry 3 --retry-delay 2 --connect-timeout 15 "${url}" -o "${out}"
    elif command -v wget >/dev/null 2>&1; then
      wget -q --tries=3 --timeout=15 "${url}" -O "${out}"
    else
      echo "Error: 需要 curl 或 wget 才能在线下载，请改用浏览器下载 ZIP 后手动解压。" >&2
      exit 1
    fi
  }

  if command -v tar >/dev/null 2>&1; then
    ARCHIVE_URL="https://github.com/${REPO_SLUG}/archive/${REF}.tar.gz"
    ARCHIVE_PATH="${TMP_DIR}/theme.tar.gz"
    echo "正在从 GitHub 下载 ${REPO_SLUG} (${REF}) ..."
    download_file "${ARCHIVE_URL}" "${ARCHIVE_PATH}"
    tar -xzf "${ARCHIVE_PATH}" -C "${EXTRACT_DIR}"
  elif command -v unzip >/dev/null 2>&1; then
    ARCHIVE_URL="https://github.com/${REPO_SLUG}/archive/${REF}.zip"
    ARCHIVE_PATH="${TMP_DIR}/theme.zip"
    echo "正在从 GitHub 下载 ${REPO_SLUG} (${REF}) ..."
    download_file "${ARCHIVE_URL}" "${ARCHIVE_PATH}"
    unzip -q "${ARCHIVE_PATH}" -d "${EXTRACT_DIR}"
  else
    echo "Error: 需要 tar 或 unzip 才能解压下载包。" >&2
    exit 1
  fi

  SRC_DIR="$(find "${EXTRACT_DIR}" -mindepth 1 -maxdepth 1 -type d | head -n 1)"
  if [ -z "${SRC_DIR}" ] || ! is_valid_source "${SRC_DIR}"; then
    echo "Error: 下载内容不完整（缺少 plugin.json、assets/ 或 themes/），已中止，未改动现有安装。" >&2
    exit 1
  fi
fi

read_version() {
  local manifest="$1"
  if [ -f "${manifest}" ]; then
    sed -n 's/.*"version"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "${manifest}" | head -n 1
  fi
}

OLD_VERSION="$(read_version "${TARGET_DIR}/plugin.json" || true)"
NEW_VERSION="$(read_version "${SRC_DIR}/plugin.json" || true)"

mkdir -p "${TARGET_DIR}"
rm -rf "${TARGET_DIR}/assets" "${TARGET_DIR}/themes"

cp "${SRC_DIR}/plugin.json" "${TARGET_DIR}/plugin.json"
mkdir -p "${TARGET_DIR}/assets"
cp "${SRC_DIR}/assets/"*.svg "${SRC_DIR}/assets/"*.webp "${TARGET_DIR}/assets/"
cp -R "${SRC_DIR}/themes" "${TARGET_DIR}/themes"

if [ -f "${SRC_DIR}/README.md" ]; then
  cp "${SRC_DIR}/README.md" "${TARGET_DIR}/README.md"
fi
if [ -f "${SRC_DIR}/LICENSE" ]; then
  cp "${SRC_DIR}/LICENSE" "${TARGET_DIR}/LICENSE"
fi
if [ -f "${SRC_DIR}/ASSETS-LICENSE.md" ]; then
  cp "${SRC_DIR}/ASSETS-LICENSE.md" "${TARGET_DIR}/ASSETS-LICENSE.md"
fi

echo ""
if [ -n "${OLD_VERSION}" ] && [ -n "${NEW_VERSION}" ]; then
  echo "已从 v${OLD_VERSION} 更新到 v${NEW_VERSION}：${TARGET_DIR}"
elif [ -n "${NEW_VERSION}" ]; then
  echo "已安装 v${NEW_VERSION}：${TARGET_DIR}"
else
  echo "安装完成：${TARGET_DIR}"
fi
echo "接下来只需 3 步："
echo "  1. 打开 Antigravity 左侧 Customizations / Plugins（插件）-> Gemini娘 · 全套星穹宇宙。"
echo "  2. 打开 Themes，在 19 套纯动态预设中任选一套点击 Apply（应用）。选择「Gemini娘 · 玻璃海景花房」并在 Settings > Appearance > Color mode 设为 System，可随系统浅色/深色自动切换晴海与星夜花房。"
echo "  3. 打开 New chat 预览动态首页；随时可在 Settings > Appearance > Preset 切换或切回 Default。"
echo "提示：如果刚装完列表里还没出现，刷新或重启一次 Antigravity 即可。"
