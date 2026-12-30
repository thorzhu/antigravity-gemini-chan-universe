#!/usr/bin/env bash
# Optional art regeneration only; not needed to run or deploy the playground.
# The animation uses 512-unit coordinates; one cell stores a half-size pose.
set -euo pipefail
cd "$(dirname "$0")/.."
out=site/companion
inputs=()
graph=''
cells=''
i=0
for pose in 2-typing type-2 idle-1 idle-2 run-1 crouch 4-cheer 1-toss; do
  inputs+=(-i "assets/chibi-frames/chibi-$pose.png")
  # The two seated/sheet illustrations need different vertical registration.
  case "$pose" in
    1-toss) fit="crop=356:512:0:136,pad=512:512:78:0:color=black@0" ;;
    2-typing) fit="crop=356:512:0:210,pad=512:512:78:0:color=black@0" ;;
    4-cheer) fit="crop=356:512:0:116,pad=512:512:78:0:color=black@0" ;;
    *) fit="pad=max(iw\,512):max(ih\,512):0:0:color=black@0,crop=512:512:0:0" ;;
  esac
  graph+="[$i:v]format=rgba,$fit,format=gbrap,premultiply=inplace=1,scale=256:256:flags=lanczos+accurate_rnd,format=gbrap,unpremultiply=inplace=1,format=rgba[c$i];"
  cells+="[c$i]"
  i=$((i+1))
done
ffmpeg -v error -nostdin -y "${inputs[@]}" -filter_complex_threads 1 \
  -filter_complex "${graph}${cells}xstack=inputs=8:grid=4x2,format=bgra[poses]" \
  -map '[poses]' -frames:v 1 -c:v libwebp -quality 93 -compression_level 6 "$out/poses.webp"

# Extract the first complete 1280x800 frame of every dynamic home WebP byte-for-byte
# as a lightweight static poster for reduced motion and rapid-switch deferral.
for f in assets/*-home.webp; do
  stem="$(basename "$f" -home.webp)"
  webpmux -get frame 1 "$f" -o "$out/${stem}.webp"
done