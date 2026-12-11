#!/usr/bin/env python3
"""ramp.py: After Effects Time Remap with frame blending, as a script.

Speed-ramps a source window into an exact output length, so a "whoosh" lands
on a beat. Fast stretches get shutter blur (every source frame the playhead
passes is averaged), slow stretches blend the two nearest frames, so nothing
stutters.

Usage:
  ramp.py SRC OUT --start S --src-dur D --out-dur T [--shape whoosh-land]
          [--land 0.7] [--fps 30] [--vertical] [--crf 16]

Shapes (speed over output time; the curve is rescaled so exactly D seconds of
source fill exactly T seconds of output):
  whoosh-land  fast, then decelerates into slow motion at --land (0..1 of T),
               holds slow to the end. Drone openers that land on the drop.
  slam         slow build, snaps fast at --land. Pre-drop tension.
  punch        normal, fast through the middle, back to normal (classic ramp).
  linear       constant speed (a plain squeeze or stretch, still blended).
  custom       --keys "0:1,0.4:5,0.7:0.3,1:0.3" (output fraction : relative speed),
               eased with smoothstep between keys.

--vertical crops a 16:9 source to a centered 9:16 1080x1920 frame.
Deterministic: same input and flags, same frames. Needs ffmpeg and numpy.
"""
import argparse
import json
import subprocess
import sys

import numpy as np

SHAPES = {
    "whoosh-land": lambda land: [(0, 6.0), (land * 0.55, 5.0), (land, 0.35), (1, 0.3)],
    "slam": lambda land: [(0, 0.4), (land, 0.5), (min(land + 0.12, 1), 6.0), (1, 6.0)],
    "punch": lambda land: [(0, 1.0), (0.3, 1.0), (0.5, 5.0), (land, 1.0), (1, 1.0)],
    "linear": lambda land: [(0, 1.0), (1, 1.0)],
}


def parse_keys(text):
    keys = []
    for pair in text.split(","):
        t, v = pair.split(":")
        keys.append((float(t), float(v)))
    return sorted(keys)


def speed_curve(keys, n):
    """Relative speed sampled at n output frames, smoothstep-eased between keys."""
    u = (np.arange(n) + 0.5) / n
    out = np.empty(n)
    for i, x in enumerate(u):
        for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
            if t0 <= x <= t1:
                a = 0.0 if t1 == t0 else (x - t0) / (t1 - t0)
                a = a * a * (3 - 2 * a)
                out[i] = v0 + (v1 - v0) * a
                break
        else:
            out[i] = keys[0][1] if x < keys[0][0] else keys[-1][1]
    return out


def probe(src):
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height,r_frame_rate", "-of", "json", src]))["streams"][0]
    num, den = info["r_frame_rate"].split("/")
    return info["width"], info["height"], float(num) / float(den)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--src-dur", type=float, required=True)
    ap.add_argument("--out-dur", type=float, required=True)
    ap.add_argument("--shape", default="whoosh-land", choices=[*SHAPES, "custom"])
    ap.add_argument("--land", type=float, default=0.7)
    ap.add_argument("--keys", default="")
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--vertical", action="store_true")
    ap.add_argument("--crf", type=int, default=16)
    a = ap.parse_args()

    keys = parse_keys(a.keys) if a.shape == "custom" else SHAPES[a.shape](a.land)
    n_out = int(round(a.out_dur * a.fps))
    w, h, sfps = probe(a.src)
    vf = []
    if a.vertical:
        vf.append("crop=ih*9/16:ih:(iw-ih*9/16)/2:0,scale=1080:1920:flags=lanczos")
        w, h = 1080, 1920
    n_src = int(round(a.src_dur * sfps))

    # Integrate speed -> source position (in source frames) at each output frame edge.
    sp = speed_curve(keys, n_out)
    edges = np.concatenate([[0.0], np.cumsum(sp)])
    edges *= (n_src - 1) / edges[-1]

    dec = subprocess.Popen(
        ["ffmpeg", "-nostdin", "-v", "error", "-ss", str(a.start), "-t", str(a.src_dur + 1 / sfps), "-i", a.src,
         *(["-vf", ",".join(vf)] if vf else []), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
         "-r", str(a.fps), "-i", "-", "-c:v", "libx264", "-crf", str(a.crf), "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", a.out],
        stdin=subprocess.PIPE)

    size = w * h * 3
    buf = {}
    next_idx = 0

    def frame(i):
        nonlocal next_idx
        i = min(i, n_src - 1)
        while next_idx <= i:
            raw = dec.stdout.read(size)
            if len(raw) < size:
                break
            buf[next_idx] = np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(np.float32)
            next_idx += 1
        return buf[min(i, next_idx - 1)]

    for k in range(n_out):
        s0, s1 = edges[k], edges[k + 1]
        if s1 - s0 < 1.0:  # slow: blend the two frames around the playhead
            c = (s0 + s1) / 2
            i = int(np.floor(c))
            f = c - i
            img = frame(i) * (1 - f) + frame(i + 1) * f
        else:  # fast: shutter blur over every frame the playhead passes
            idx = range(int(np.floor(s0)), int(np.ceil(s1)))
            img = sum(frame(i) for i in idx) / len(idx)
        enc.stdin.write(np.clip(img + 0.5, 0, 255).astype(np.uint8).tobytes())
        for old in [j for j in buf if j < int(np.floor(s1)) - 1]:
            del buf[old]

    enc.stdin.close()
    enc.wait()
    dec.stdout.close()  # the decoder may still be filling the pipe past the window
    dec.kill()          # SIGTERM would make it flush into a closed pipe and hang
    dec.wait()
    print(f"ramp.py: {a.shape} {a.src_dur:.2f}s of source -> {a.out_dur:.2f}s ({n_out} frames) -> {a.out}",
          file=sys.stderr)


if __name__ == "__main__":
    main()
