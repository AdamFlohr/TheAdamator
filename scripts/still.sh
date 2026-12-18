#!/usr/bin/env bash
# still.sh scene.cpp new.png FRAME [FRAME ...]   up to three real scene frames
set -euo pipefail
assets="$(cd "$(dirname "$0")/../assets" && pwd)"
src=${1:?Specify a .cpp scene}
out=${2:?Specify a new .png}
shift 2
[[ "$out" == *.png && ! -e "$out" && $# -ge 1 && $# -le 3 ]] || { echo "Use a new PNG and one to three frame numbers." >&2; exit 2; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
"${CXX:-c++}" -std=c++17 -O3 -I"$assets" "$src" -o "$tmp/scene"
w=1600
if [[ $# == 1 ]]; then w=1920; fi
h=$((w*9/16))
for f in "$@"; do
 [[ "$f" =~ ^[0-9]{1,8}$ ]] || exit 2
 f=$((10#$f))
 "$tmp/scene" "$w" "$f" "$((f+1))" color >> "$tmp/raw"
done
ffmpeg -v error -f rawvideo -pixel_format rgb24 -video_size "${w}x${h}" -i "$tmp/raw" -vf "tile=1x$#:padding=6:color=0x101418" -frames:v 1 "$tmp/check.png"
mv -n "$tmp/check.png" "$out"
