#!/usr/bin/env bash
# fill-slots.sh: load a real clip into one slot of the date-night-skate template.
#
# Usage: scripts/fill-slots.sh SLOT CLIP [IN_POINT_SECONDS]
#   SLOT      1 to 7 (see SLOTS.md)
#   CLIP      any phone, drone or camera file (.mov, .mp4)
#   IN_POINT  where the good part starts in that file, in seconds (default 0)
#
# Writes assets/slot-N-<name>.mp4 at 1080x1920, 30 fps, H.264, with the clip's own sound
# (a silent track is added if it has none), trimmed from IN_POINT to the slot length + 1 s.
# Optional grade first: LOOK=/path/to/look.sh PRESET=hallmark scripts/fill-slots.sh 6 hands.mov 2.4
# Run from the template folder. Video stays out of git (assets/ is ignored).
set -euo pipefail
SLOT=${1:?slot 1-7}; CLIP=${2:?clip file}; IN=${3:-0}
case "$SLOT" in
  1) NAME=icp-profile;    NEED=3.0 ;;
  2) NAME=holding-hands;  NEED=3.9 ;;
  3) NAME=shaky-legs;     NEED=0.6 ;;
  4) NAME=laughing;       NEED=0.6 ;;
  5) NAME=cocoa;          NEED=0.6 ;;
  6) NAME=hands-hero;     NEED=1.2 ;;
  7) NAME=chalet-kiss;    NEED=1.2 ;;
  *) echo "slot must be 1 to 7" >&2; exit 2 ;;
esac
OUT="assets/slot-${SLOT}-${NAME}.mp4"
DUR=$(awk -v n="$NEED" 'BEGIN{printf "%.2f", n + 1}')
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
mkdir -p assets
# 1. vertical 1080x1920, 30 fps, trimmed (ffmpeg applies phone rotation metadata itself)
if ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$CLIP" | grep -q .; then
  ffmpeg -v error -y -ss "$IN" -t "$DUR" -i "$CLIP" \
    -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p" \
    -c:v libx264 -preset medium -crf 18 -g 30 -c:a aac -b:a 192k -ar 48000 "$TMP/cut.mp4"
else
  ffmpeg -v error -y -ss "$IN" -t "$DUR" -i "$CLIP" -f lavfi -t "$DUR" -i anullsrc=r=48000:cl=stereo \
    -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p" \
    -map 0:v -map 1:a -c:v libx264 -preset medium -crf 18 -g 30 -c:a aac -b:a 192k -shortest "$TMP/cut.mp4"
fi
# 2. optional grade (video only), sound carried over
if [ -n "${LOOK:-}" ]; then
  bash "$LOOK" "$TMP/cut.mp4" "$TMP/graded.mp4" "${PRESET:-hallmark}"
  ffmpeg -v error -y -i "$TMP/graded.mp4" -i "$TMP/cut.mp4" -map 0:v -map 1:a -c copy -shortest "$OUT"
else
  mv "$TMP/cut.mp4" "$OUT"
fi
echo "slot $SLOT <- $CLIP (from ${IN}s, ${NEED}s on screen) -> $OUT"
