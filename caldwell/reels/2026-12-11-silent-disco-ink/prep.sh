#!/usr/bin/env bash
# Prep the selects for the Silent Disco ink demo: ramp, trim, then the afterdark look.
# Source: the approved 2026 Silent Disco recap (private, never in git). Pass its path as $1.
# 124 BPM temp track, 1 beat = 0.483871 s. 24 beats = 11.613 s.
set -euo pipefail
SRC=${1:?path to Silent Disco Recap.mp4}
HERE=$(cd "$(dirname "$0")" && pwd); T="$HERE/../../tools"; A="$HERE/assets"; mkdir -p "$A"; TMP=$(mktemp -d)
trim() { ffmpeg -nostdin -v error -y -ss "$2" -t "$3" -i "$SRC" -an -r 30 -c:v libx264 -crf 14 "$TMP/$1.mp4"; }
# 1 opener: drone over the lit town, whoosh that lands slow on the drop (6 beats)
python3 -I "$T/ramp.py" "$SRC" "$TMP/s1.mp4" --start 6.5 --src-dur 2.85 --out-dur 2.903 --shape whoosh-land --land 0.55
trim s2 34.30 1.9355   # 2 crowd, fists up (4 beats)
trim s3 30.75 1.4516   # 3 DJ booth, green (3 beats)
trim s4 40.60 1.4516   # 4 skater under blue light (3 beats)
# 5 neon ribbon wall: slow build, snaps fast into the end card (2 beats)
python3 -I "$T/ramp.py" "$SRC" "$TMP/s5.mp4" --start 27.55 --src-dur 2.9 --out-dur 0.968 --shape slam --land 0.45
for s in s1 s2 s3 s4 s5; do "$T/look.sh" "$TMP/$s.mp4" "$A/$s.mp4" afterdark; done
python3 -I "$T/temp_music.py" "$A/temp.wav" --bpm 124 --secs 11.613 --drop 2.903
rm -rf "$TMP"
