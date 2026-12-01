#!/usr/bin/env bash
# Rebuild both cuts of the Giving Machine reel from the private clips.
#
#   build.sh <footage dir> <work dir> <output dir>
#
# The footage dir holds the phone clips and the music track named in the brief's clip list.
# Nothing this script writes belongs in git: point the work and output dirs outside the repo,
# or at this folder's ignored assets/ and renders/.
# Needs: ffmpeg (with zscale and minterpolate), node with playwright, python3 with numpy,
# and the Inter Display font installed.
set -euo pipefail

if [ "$#" -ne 3 ]; then
  echo "usage: build.sh <footage dir> <work dir> <output dir>" >&2
  exit 2
fi

HERE="$(cd "$(dirname "$0")" && pwd)"
FOOTAGE="$1"
WORK="$2"
OUT="$3"
mkdir -p "$WORK" "$OUT"

# 1. Working copies. The phone clips are 10-bit HDR; this maps them to standard video at 30 fps.
TONEMAP="zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
mezz() {
  [ -f "$WORK/$1.mov" ] && return 0
  ffmpeg -v error -y -i "$FOOTAGE/$2" -vf "$TONEMAP,fps=30" \
    -c:v libx264 -crf 12 -preset fast -c:a pcm_s16le -ar 48000 "$WORK/$1.mov"
}
mezz A DJI_20251202_115321_140_video.mov
mezz B DJI_20251202_113017_161_video.MP4
mezz C DJI_20251202_121350_352_video.MP4
mezz D DJI_20251202_115514_820_video.MP4
mezz E DJI_20251202_113359_258_video.MP4
# The skating clip is a standard-range phone video, so it skips the HDR mapping.
[ -f "$WORK/F.mov" ] || ffmpeg -v error -y -i "$FOOTAGE/IMG_0263.mov" -map 0:v:0 -map 0:a:0 \
  -vf "fps=30,scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p" \
  -c:v libx264 -crf 12 -preset fast -c:a pcm_s16le -ar 48000 "$WORK/F.mov"

# 2. Two retimed pieces. Both are slow to compute, so they are kept once built.
MI="minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
# End card background: the opening shot, reversed and slowed, so the last frame meets frame 0.
[ -f "$WORK/end_bg.mov" ] || ffmpeg -v error -y -i "$WORK/A.mov" -an \
  -vf "trim=start_frame=0:end_frame=54,setpts=PTS-STARTPTS,reverse,setpts=PTS*159/54,$MI,trim=end_frame=159,setpts=PTS-STARTPTS" \
  -c:v libx264 -crf 12 -preset fast "$WORK/end_bg.mov"
# Cut B, shot 2: the tail of the opening shot in slow motion.
[ -f "$WORK/A_slow2.mov" ] || ffmpeg -v error -y -i "$WORK/A.mov" -an \
  -vf "trim=start_frame=45:end_frame=74,setpts=(PTS-STARTPTS)*64/29,$MI,trim=end_frame=60,setpts=PTS-STARTPTS" \
  -c:v libx264 -crf 12 -preset fast "$WORK/A_slow2.mov"

# 3. Type layer (transparent frames) for each cut, then the sound beds.
#    cut-skate-music is the same picture as cut-skate with the music track under it.
for cut in cut-skate cut-sax cut-a cut-b; do
  rm -rf "$WORK/png-$cut"
  node "$HERE/overlay/render.cjs" "$HERE/overlay/$cut.json" "$WORK/png-$cut"
done
for bed in cut-skate cut-skate-music cut-sax cut-a cut-b; do
  python3 -I "$HERE/audio/build_audio.py" "$HERE/audio/$bed.json" "$WORK" "$WORK/$bed.wav" "$FOOTAGE"
done

# 4. Assemble. Every cut lands on a beat at 120 BPM (a beat is 15 frames).
BLUR="split[b1][b2];[b2]gblur=sigma=16,format=yuva420p,fade=t=in:st=0:d=0.3:alpha=1,fade=t=out:st=2.7:d=0.5:alpha=1[bl];[b1][bl]overlay=format=auto"
ENC=(-c:v libx264 -preset slow -crf 17 -profile:v high -pix_fmt yuv420p
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -r 30
  -c:a aac -b:a 192k -movflags +faststart -shortest)

# Cut Skate (the version to post). 16.0 s, 32 beats. Built twice: with the music track, and without.
# Shot 2 is the Light the World sign, reframed so the words sit below it.
# The skate shot is cropped in on the skaters, anchored top left so they stay in frame and the words sit above their heads.
skate() {
  ffmpeg -v error -y -i "$WORK/A.mov" -i "$WORK/E.mov" -i "$WORK/D.mov" -i "$WORK/B.mov" -i "$WORK/C.mov" -i "$WORK/end_bg.mov" \
  -i "$WORK/F.mov" \
  -framerate 30 -i "$WORK/png-cut-skate/%04d.png" -i "$1" -filter_complex "
[0:v]trim=start_frame=0:end_frame=60,setpts=PTS-STARTPTS[s1];
[1:v]trim=start_frame=2:end_frame=47,setpts=PTS-STARTPTS,crop=900:1600:95:320,scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p[s2];
[2:v]trim=start_frame=0:end_frame=75,setpts=PTS-STARTPTS[s3];
[3:v]trim=start_frame=8:end_frame=53,setpts=PTS-STARTPTS,scale=2160:3840:flags=lanczos,zoompan=z='1+0.08*on/44':x='(iw-iw/zoom)*0.5':y='(ih-ih/zoom)*0.3':d=1:s=1080x1920:fps=30,setsar=1,format=yuv420p[s4];
[4:v]trim=start_frame=173:end_frame=218,setpts=PTS-STARTPTS[s5];
[5:v]split[e1][e2];
[e1]trim=start_frame=4:end_frame=94,setpts=PTS-STARTPTS,split[b1][b2];[b2]gblur=sigma=16,format=yuva420p,fade=t=in:st=0:d=0.3:alpha=1[bl];[b1][bl]overlay=format=auto,format=yuv420p[s6];
[6:v]trim=start_frame=5:end_frame=65,setpts=PTS-STARTPTS,crop=900:1600:0:0,scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p[s7];
[e2]trim=start_frame=94,setpts=PTS-STARTPTS[s8];
[s1][s2][s3][s4][s5][s6][s7][s8]concat=n=8:v=1:a=0,fps=30[v];
[v][7:v]overlay=0:0:format=auto,format=yuv420p[vo]" \
  -map "[vo]" -map 8:a "${ENC[@]}" "$2"
}
skate "$WORK/cut-skate-music.wav" "$OUT/giving-machine-cut-skate-music.mp4"
skate "$WORK/cut-skate.wav" "$OUT/giving-machine-cut-skate.mp4"

# Cut Sax (earlier version): Cut A plus the sax player at 6.0 s, with sound effects. 14.0 s.
# The sax shot gets a slow push-in. It is scaled up first so the push-in moves smoothly.
ffmpeg -v error -y -i "$WORK/A.mov" -i "$WORK/C.mov" -i "$WORK/D.mov" -i "$WORK/B.mov" -i "$WORK/end_bg.mov" \
  -framerate 30 -i "$WORK/png-cut-sax/%04d.png" -i "$WORK/cut-sax.wav" -filter_complex "
[0:v]trim=start_frame=0:end_frame=60,setpts=PTS-STARTPTS[s1];
[1:v]split[c1][c2];
[c1]trim=start_frame=66:end_frame=111,setpts=PTS-STARTPTS[s2];
[2:v]trim=start_frame=0:end_frame=75,setpts=PTS-STARTPTS[s3];
[3:v]trim=start_frame=8:end_frame=53,setpts=PTS-STARTPTS,scale=2160:3840:flags=lanczos,zoompan=z='1+0.08*on/44':x='(iw-iw/zoom)*0.5':y='(ih-ih/zoom)*0.3':d=1:s=1080x1920:fps=30,format=yuv420p[s4];
[c2]trim=start_frame=173:end_frame=218,setpts=PTS-STARTPTS[s5];
[4:v]trim=start_frame=4,setpts=PTS-STARTPTS,$BLUR,format=yuv420p[s6];
[s1][s2][s3][s4][s5][s6]concat=n=6:v=1:a=0,fps=30[v];
[v][5:v]overlay=0:0:format=auto,format=yuv420p[vo]" \
  -map "[vo]" -map 6:a "${ENC[@]}" "$OUT/giving-machine-cut-sax.mp4"

# Cut A (Crowd). 12.5 s.
ffmpeg -v error -y -i "$WORK/A.mov" -i "$WORK/C.mov" -i "$WORK/D.mov" -i "$WORK/end_bg.mov" \
  -framerate 30 -i "$WORK/png-cut-a/%04d.png" -i "$WORK/cut-a.wav" -filter_complex "
[0:v]trim=start_frame=0:end_frame=60,setpts=PTS-STARTPTS[s1];
[1:v]split[c1][c2];
[c1]trim=start_frame=66:end_frame=111,setpts=PTS-STARTPTS[s2];
[2:v]trim=start_frame=0:end_frame=75,setpts=PTS-STARTPTS[s3];
[c2]trim=start_frame=173:end_frame=218,setpts=PTS-STARTPTS[s4];
[3:v]trim=start_frame=4,setpts=PTS-STARTPTS,$BLUR,format=yuv420p[s5];
[s1][s2][s3][s4][s5]concat=n=5:v=1:a=0,fps=30[v];
[v][4:v]overlay=0:0:format=auto,format=yuv420p[vo]" \
  -map "[vo]" -map 5:a "${ENC[@]}" "$OUT/giving-machine-cut-a-crowd.mp4"

# Cut B (No Faces). 12.5 s.
ffmpeg -v error -y -i "$WORK/A.mov" -i "$WORK/A_slow2.mov" -i "$WORK/D.mov" -i "$WORK/B.mov" -i "$WORK/end_bg.mov" \
  -framerate 30 -i "$WORK/png-cut-b/%04d.png" -i "$WORK/cut-b.wav" -filter_complex "
[0:v]trim=start_frame=0:end_frame=45,setpts=PTS-STARTPTS[s1];
[1:v]setpts=PTS-STARTPTS[s2];
[2:v]trim=start_frame=0:end_frame=75,setpts=PTS-STARTPTS[s3];
[3:v]trim=start_frame=108:end_frame=153,setpts=PTS-STARTPTS[s4];
[4:v]trim=start_frame=4,setpts=PTS-STARTPTS,$BLUR,format=yuv420p[s5];
[s1][s2][s3][s4][s5]concat=n=5:v=1:a=0,fps=30[v];
[v][5:v]overlay=0:0:format=auto,format=yuv420p[vo]" \
  -map "[vo]" -map 6:a "${ENC[@]}" "$OUT/giving-machine-cut-b-no-faces.mp4"

for f in "$OUT"/giving-machine-cut-*.mp4; do
  printf '%s  ' "$f"
  ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"
done
