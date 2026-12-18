#!/usr/bin/env bash
# Usage: bash render.sh file.cpp output.mp4|output.mov [seconds] [draft|hd|4k] [first_frame] [color|depth] [near far]
set -euo pipefail
assets="$(cd "$(dirname "$0")/../assets" && pwd)"
src=${1:?Specify the scene .cpp file}
out=${2:?Specify an output .mov or .mp4 path}
seconds=${3:-8}
first=${5:-0}
mode=${6:-color}
export PYTHONDONTWRITEBYTECODE=1
video="$assets/hall/adamator_video.py"
export ADAMATOR_DETAIL=${ADAMATOR_DETAIL:-${PREVIS_DETAIL:-medium}}
case $ADAMATOR_DETAIL in
 medium|low) ;;
 *) echo 'ADAMATOR_DETAIL must be medium or low.' >&2; exit 2 ;;
esac
range=()
case $mode in
 color) [[ $# -le 6 ]] || exit 2 ;;
 depth)
  if [[ $# -eq 8 ]]; then
   range=("$7" "$8")
  elif [[ $# -gt 6 ]]; then
   echo 'Pass both near and far distances or neither.' >&2; exit 2
  fi ;;
 *) echo 'Choose color or depth' >&2; exit 2 ;;
esac
case ${4:-draft} in
 draft) w=960; width=960 ;;
 hd) w=2560; width=1920 ;;
 4k) w=3840; width=3840 ;;
 *) echo 'Choose draft, hd or 4k' >&2; exit 2 ;;
esac
frames=$(python3 "$video" count "$seconds")
[[ "$first" =~ ^[0-9]+$ && "$frames" -gt 0 ]] || exit 2
first=$((10#$first))
flags=(-std=c++17 -O3)
case "$out" in
 *.mp4) ext=mp4 ;;
 *.mov) [[ "$mode" == color ]] || { echo "Use .mp4 for depth." >&2; exit 2; }
        ext=mov; flags+=(-DADAMATOR_RGB48) ;;
 *) echo "Use .mov for ProRes 422 HQ or .mp4 for H.264." >&2; exit 2 ;;
esac
[[ ! -e "$out" ]] || { echo 'Choose a new filename to keep the previous take.' >&2; exit 2; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
"${CXX:-c++}" "${flags[@]}" -I"$assets" "$src" -o "$tmp/preview"
"$tmp/preview" "$w" "$first" "$((first+frames))" "$mode" ${range[@]+"${range[@]}"} |
 python3 "$video" "$tmp/take.$ext" "$w" "$width" "$mode" "$frames"
mv -n "$tmp/take.$ext" "$out"
ffprobe -v error -show_entries stream=codec_name,profile,pix_fmt,width,height,r_frame_rate,duration,nb_frames,bit_rate "$out"
