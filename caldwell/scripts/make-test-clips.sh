#!/usr/bin/env bash
# Makes 6 placeholder vertical clips (moving gradients, pink-noise sound) so a template renders with zero real footage.
# Usage: scripts/make-test-clips.sh templates/happening-now
set -euo pipefail
out="${1:?template folder}/assets/test-clips"
mkdir -p "$out"
font="$(fc-match -f '%{file}' 'Inter:bold' 2>/dev/null || true)"
gen() {
  local n=$1 c0=$2 c1=$3 c2=$4 type=$5 vol=$6
  ffmpeg -hide_banner -loglevel error -y \
    -f lavfi -i "gradients=s=1080x1920:r=30:c0=$c0:c1=$c1:c2=$c2:nb_colors=3:type=$type:speed=0.035:d=4" \
    -f lavfi -i "anoisesrc=color=pink:amplitude=$vol:d=4:r=48000" \
    -vf "drawtext=fontfile=$font:text='TEST CLIP $n':fontsize=56:fontcolor=white@0.85:x=(w-tw)/2:y=1560,drawtext=fontfile=$font:text='not plaza footage':fontsize=34:fontcolor=white@0.7:x=(w-tw)/2:y=1640,drawtext=fontfile=$font:text='%{pts\:hms}':fontsize=30:fontcolor=white@0.6:x=(w-tw)/2:y=1700" \
    -c:v libx264 -pix_fmt yuv420p -g 30 -crf 23 -c:a aac -b:a 128k -ac 2 -shortest "$out/0$n-test.mp4"
}
gen 1 0x0b1d3a 0x1f6fb5 0x9fd8ff radial 0.05
gen 2 0x3a1408 0xc4571b 0xffc46b linear 0.09
gen 3 0x06281f 0x138a6b 0xb7f5d0 circular 0.07
gen 4 0x2a0b33 0x9a2c8f 0xff9ad1 spiral 0.11
gen 5 0x2b2206 0xc79a12 0xfff0a8 radial 0.13
gen 6 0x05101f 0x12305c 0x2f5f9e linear 0.04
echo "6 test clips written to $out"
