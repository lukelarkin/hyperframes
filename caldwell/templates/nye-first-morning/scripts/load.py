#!/usr/bin/env python3
"""load.py: cut every pick from pick/picks.json into its slot, vertical and graded.

  python3 scripts/load.py [WORK_DIR]          # default WORK_DIR = ./pick
  python3 scripts/load.py pick 10 3           # reload only slots 10 and 3

For each slot: cut from the original file at the pick's in-point, slot length + 1 s, make it
1080x1920 at 30 fps (a landscape clip is cropped around the faces, not the middle), grade it
with the slot's look (afterdark for the night, hallmark for the sunrise), keep its own sound.
Writes assets/slot-NN-<name>.mp4. A slot with no pick keeps its placeholder.
Then run scripts/build.py and render. Needs ffmpeg; look.sh sits next to this script.
"""
import json
import os
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TPL = HERE.parent


HAS_ZSCALE = " zscale " in subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
# iPhone HDR is HLG (arib-std-b67), which reads fine as SDR: tested Dec 28, 2026 on real plaza clips, a hable
# tone-map turned them purple. Only PQ (smpte2084, some Android and camera files) gets a gentle mobius tone-map.
TONEMAP = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,")


def is_hdr(src):
    tr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
                         "-of", "csv=p=0", str(src)], capture_output=True, text=True).stdout.strip()
    return tr == "smpte2084"


def tame_cast(src, t, pre):
    """Half-strength grey-world white balance from 1 frame. Warm plaza lights can turn a clip orange;
    the afterdark glow then makes it look yellow and hazy. Returns a filter, or "" when the colour is fine."""
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(src), "-frames:v", "1",
                          "-vf", pre + "scale=180:-2", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    if not out:
        return ""
    px = np.frombuffer(out, np.uint8).reshape(-1, 3).astype(np.float32)
    luma = px.mean(axis=1)
    px = px[(luma > 30) & (luma < 230)]  # skip black sky and blown bulbs
    if len(px) < 500:
        return ""
    m = px.mean(axis=0)
    if m.max() / max(m.min(), 1) < 1.25:  # close enough to neutral: leave the warmth alone
        return ""
    g = np.clip((m.mean() / m) ** 0.5, 0.85, 1.2)
    return f"colorchannelmixer=rr={g[0]:.3f}:gg={g[1]:.3f}:bb={g[2]:.3f},"


def cut(src, dst, start, dur, face_x, w, h, grade, knobs=None):
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "cut.mp4"
        pre = ""
        if is_hdr(src):
            if HAS_ZSCALE:
                pre = TONEMAP
            else:
                print(f"WARNING: {src.name} is HDR and this ffmpeg has no zscale: it will look flat. Shoot SDR next time.")
        if grade == "afterdark":
            pre += tame_cast(src, start + dur / 2, pre)
        if w and h and w / h > 9 / 16 + 0.01:  # wider than vertical: crop around the faces
            vf = pre + f"scale=-2:1920,crop=1080:1920:'max(0,min(iw-1080,iw*{face_x:.3f}-540))':0,fps=30,format=yuv420p"
        else:
            vf = pre + "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p"
        has_audio = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                                    "-of", "csv=p=0", str(src)], capture_output=True, text=True).stdout.strip()
        args = ["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", str(src)]
        if not has_audio:
            args += ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a"]
        # tag the cut as plain SDR bt709: one HDR-tagged slot would push the whole render into a slow HDR pipeline
        args += ["-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-g", "30",
                 "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                 "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", str(raw)]
        subprocess.run(args, check=True)
        if grade:
            graded = Path(tmp) / "graded.mp4"
            env = {**os.environ, **{k: str(v) for k, v in (knobs or {}).items()}}
            subprocess.run(["bash", str(HERE / "look.sh"), str(raw), str(graded), grade], check=True, env=env)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(graded), "-i", str(raw), "-map", "0:v", "-map", "1:a",
                            "-c", "copy", "-shortest", str(dst)], check=True)
        else:
            raw.replace(dst)


def main():
    work = Path(sys.argv[1]) if len(sys.argv) > 1 else TPL / "pick"
    only = set(sys.argv[2:])
    pack = json.loads((TPL / "pack.json").read_text())
    build = TPL / "build.json"
    if not build.exists():
        subprocess.run([sys.executable, str(HERE / "build.py")], check=True, cwd=TPL)
    durs = {str(s["id"]): s["dur"] for s in json.loads(build.read_text())["slots"]}
    picks = json.loads((work / "picks.json").read_text())
    jobs = []
    for s in pack["slots"]:
        sid = str(s["id"])
        if only and sid not in only:
            continue
        p = picks.get(sid)
        dst = TPL / "assets" / f"slot-{s['id']:02d}-{s['name']}.mp4"
        if not p:
            print(f"slot {sid}: no pick, keeps {dst.name}")
            continue
        jobs.append((s, p, dst, durs[sid] + 1.0))

    def run(job):
        s, p, dst, dur = job
        cut(Path(p["path"]), dst, float(p["in"]), dur, float(p.get("face_x") or 0.5), int(p.get("w") or 0),
            int(p.get("h") or 0), s.get("grade"), pack.get("gradeKnobs", {}).get(s.get("grade") or "", {}))
        return f"slot {s['id']:>2} {s['name']:14s} <- {p['clip']} @{float(p['in']):.2f}s ({s.get('grade')})"

    # 3 at a time: look.sh is the slow part and ffmpeg already uses several threads each
    with ThreadPoolExecutor(max_workers=min(3, os.cpu_count() or 2)) as ex:
        for line in ex.map(run, jobs):
            print(line)


if __name__ == "__main__":
    main()
