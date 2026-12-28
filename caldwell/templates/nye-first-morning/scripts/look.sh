#!/usr/bin/env bash
# look.sh: the After Effects "finishing stack" as one ffmpeg pass.
# Grade + bloom on the lights + halation + film grain + vignette, applied to a CLIP
# before it goes into a composition (never to a finished render: it would grade the type and logo too).
#
# Usage: look.sh IN OUT PRESET
#   PRESET hallmark   ICP default. Bright, warm, soft glow on string lights, fine grain. "Slow down and enjoy."
#   PRESET afterdark  Silent Disco, Beer Fest, Reindeer Games at night. Crushed blacks, lights that glow, saturated.
#   PRESET clean      Bright lift and saturation only. Daytime shop and food footage.
# Knobs (env, optional): GLOW=0..1 (bloom mix), GAIN=1..5 (haze brightness, default 3), GRAIN=0..20 (grain strength), WARM=-0.1..0.1, VIG=1 or 0, CRF=16
#
# AE equivalents: Lumetri (curves, sat, balance) + Glow/Deep Glow (bloom) + Halation + Add Grain + Vignette.
# Deterministic: same input, same output. Run time is about 1x real time for 1080x1920 on 4 CPUs.
set -euo pipefail
IN=${1:?IN}; OUT=${2:?OUT}; P=${3:-hallmark}
case "$P" in
  hallmark)
    CURVE="0/0.04 0.15/0.25 0.5/0.67 0.85/0.94 1/1"; SAT=1.14
    BAL="rs=0.02:gs=0.0:bs=-0.03:rh=0.04:gh=0.02:bh=-0.05"
    THR=0.55; DGLOW=0.6; HAL="1:0.62:0.4"; DGRAIN=7; DVIG="PI/5" ;;
  afterdark)
    CURVE="0/0 0.12/0.05 0.45/0.47 0.8/0.9 1/1"; SAT=1.32
    BAL="rs=0.0:gs=-0.01:bs=0.03:rh=0.02:gh=0.0:bh=0.0"
    THR=0.5; DGLOW=0.75; HAL="1:0.92:1"; DGRAIN=6; DVIG="PI/4" ;;
  clean)
    CURVE="0/0.02 0.2/0.24 0.5/0.6 0.85/0.92 1/1"; SAT=1.1
    BAL="rs=0:gs=0:bs=0:rh=0.02:gh=0.01:bh=-0.02"
    THR=0.8; DGLOW=0.12; HAL="1:1:1"; DGRAIN=3; DVIG="PI/6" ;;
  *) echo "unknown preset: $P (hallmark | afterdark | clean)" >&2; exit 2 ;;
esac
SAT=${SATK:-$SAT}; HAL=${HALK:-$HAL}
GLOW=${GLOW:-$DGLOW}; GAIN=${GAIN:-3}; GRAIN=${GRAIN:-$DGRAIN}; VIG=${VIG:-1}; CRF=${CRF:-16}
W=$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 "$IN")
H=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 "$IN")
HW=$(( (W/4)*2 )); HH=$(( (H/4)*2 ))
IFS=: read -r HR HG HB <<<"$HAL"
GK=$(awk -v g="$GAIN" 'BEGIN{printf "%.3f", 1/g}')  # curve that multiplies the haze by GAIN
# Bloom: keep only what is brighter than THR, tint it (halation), blur it twice at half size
# (a tight core and a wide haze, like Deep Glow), screen it back on.
VF="[0:v]format=gbrp,curves=master='${CURVE}',eq=saturation=${SAT},colorbalance=${BAL},split[base][hi];"
VF+="[hi]scale=${HW}:${HH},curves=all='0/0 ${THR}/0 1/1',split[h1][h2];"
VF+="[h1]gblur=sigma=5:steps=2[core];[h2]gblur=sigma=30:steps=3,"
VF+="colorchannelmixer=rr=${HR}:gg=${HG}:bb=${HB},curves=all='0/0 ${GK}/1 1/1'[haze];"
VF+="[core][haze]blend=all_mode=screen,scale=${W}:${H}[bloom];"
VF+="[base][bloom]blend=all_mode=screen:all_opacity=${GLOW},format=yuv420p"
[ "$VIG" = "1" ] && VF+=",vignette=angle=${DVIG}:mode=forward"
VF+=",noise=c0s=${GRAIN}:c0f=t+u:c1s=0:c2s=0[v]"
ffmpeg -nostdin -y -v error -i "$IN" -filter_complex "$VF" -map "[v]" -map 0:a? -c:v libx264 -crf "$CRF" \
  -preset medium -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT"
echo "look.sh: $P -> $OUT"
