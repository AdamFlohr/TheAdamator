#!/usr/bin/env bash
# Usage: bash render.sh file.cpp output.mp4 [seconds] [draft|hd|4k] [first_frame] [color|depth] [near far]
set -euo pipefail
assets="$(cd "$(dirname "$0")/../assets" && pwd)"
src=${1:?Specify the scene .cpp file}
out=${2:?Specify an output .mp4 path}
seconds=${3:-8}
first=${5:-0}
mode=${6:-color}
export ADAMATOR_DETAIL=${ADAMATOR_DETAIL:-${PREVIS_DETAIL:-medium}}
case $ADAMATOR_DETAIL in
 medium|low) ;;
 *) echo 'ADAMATOR_DETAIL must be medium or low.' >&2; exit 2 ;;
esac
range=()
case $mode in
 color) format=rgb24; crf=16; [[ $# -le 6 ]] || exit 2 ;;
 depth)
  format=gray; crf=11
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
frames=$(python3 -c 'import sys; print(round(24*float(sys.argv[1])))' "$seconds")
[[ "$first" =~ ^(0|[1-9][0-9]*)$ && $frames -gt 0 && "$out" = *.mp4 ]] || exit 2
[[ ! -e "$out" ]] || { echo 'Choose a new filename to keep the previous take.' >&2; exit 2; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
"${CXX:-c++}" -std=c++17 -O3 -I"$assets" "$src" -o "$tmp/preview"
"$tmp/preview" "$w" "$first" "$((first+frames))" "$mode" "${range[@]}" |
 ffmpeg -v error -f rawvideo -s "${w}x$((w*9/16))" -pix_fmt "$format" -r 24 -i - \
 -vf "scale=$width:$((width*9/16)):flags=lanczos,format=yuv420p" \
 -an -c:v libx264 -crf "$crf" -threads 6 -preset veryfast -movflags +faststart "$tmp/take.mp4"
got=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$tmp/take.mp4")
[[ $got -eq $frames ]]
mv -n "$tmp/take.mp4" "$out"
ffprobe -v error -show_entries stream=width,height,r_frame_rate,duration,nb_frames "$out"
