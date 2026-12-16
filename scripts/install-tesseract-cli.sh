#!/bin/bash
# Install the Tesseract CLI (tsrct) pinned by the installed skills, verifying the
# release checksum. Linux x86_64 only (glibc 2.35+, Vulkan; lavapipe works headless).
set -euo pipefail
repo_root=$(cd -- "$(dirname -- "$0")/.." && pwd)
version=$(tr -d '[:space:]' < "$repo_root/.claude/skills/tesseract-video/references/cli-version.txt")
# SHA256 of tesseract-0.8.0-linux-x86_64.zip, checked on 2026-12-07 against the release .sha256.
pinned_0_8_0=ec64c9b4b6eebda8e685697b16f62f8c85283d99062d50af6000fd7bfc32a311
tsrct="${XDG_DATA_HOME:-$HOME/.local/share}/Tesseract/bin/tsrct"
if [ -x "$tsrct" ] && "$tsrct" --version | grep -q "tsrct $version "; then
  echo "tsrct $version already installed: $tsrct"; exit 0
fi
archive="tesseract-$version-linux-x86_64.zip"
base="https://github.com/mirage-hq/tesseract/releases/download/v$version"
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
cd "$work"
curl -fsSL --retry 3 -o "$archive" "$base/$archive"
curl -fsSL --retry 3 -o "$archive.sha256" "$base/$archive.sha256"
sha256sum -c "$archive.sha256"
if [ "$version" = 0.8.0 ]; then echo "$pinned_0_8_0  $archive" | sha256sum -c -; fi
unzip -q "$archive" -d extracted
bash "extracted/tesseract-$version-linux-x86_64/install.sh"
"$tsrct" --version
