#!/usr/bin/env python3
"""track.py: After Effects point tracking, as a script.

Follows one point (a face, the headphones, a sign) through a clip so ink marks,
labels or stickers stay stuck to it. Tracks forward and backward from the frame
where you placed the mark, using optical flow on the corners inside a box around
the point, and writes the path as a small JS file the composition loads.

Usage:
  track.py CLIP OUT.js --name s2 --x 615 --y 865 [--at 0.1] [--box 140] [--smooth 5]
    --x/--y  the point, in the clip's own pixels (1080x1920 for prepped selects)
    --at     seconds into the clip where that point is right (default 0)
Then in the composition: <script src="tracks/s2.js"></script> and
  ink.circle(tl, { cx: 615, cy: 865, ..., follow: { track: INK_TRACKS.s2, clipStart: 2.903 } })
Needs: opencv-python-headless, numpy.
"""
import argparse
import json

import cv2
import numpy as np


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clip")
    ap.add_argument("out")
    ap.add_argument("--name", required=True)
    ap.add_argument("--x", type=float, required=True)
    ap.add_argument("--y", type=float, required=True)
    ap.add_argument("--at", type=float, default=0.0)
    ap.add_argument("--box", type=int, default=140)
    ap.add_argument("--smooth", type=int, default=5)
    a = ap.parse_args()

    cap = cv2.VideoCapture(a.clip)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY))
    n = len(frames)
    k0 = min(n - 1, max(0, int(round(a.at * fps))))
    lk = dict(winSize=(31, 31), maxLevel=4, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, 0.01))

    def run(order):
        pos = {k0: (a.x, a.y)}
        x, y = a.x, a.y
        prev = frames[k0]
        for k in order:
            b = a.box
            mask = np.zeros_like(prev)
            cv2.rectangle(mask, (int(x - b), int(y - b)), (int(x + b), int(y + b)), 255, -1)
            pts = cv2.goodFeaturesToTrack(prev, maxCorners=80, qualityLevel=0.01, minDistance=6, mask=mask)
            if pts is not None and len(pts) >= 4:
                nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev, frames[k], pts, None, **lk)
                good = st.reshape(-1) == 1
                if good.sum() >= 4:
                    d = (nxt[good] - pts[good]).reshape(-1, 2)
                    x += float(np.median(d[:, 0]))
                    y += float(np.median(d[:, 1]))
            pos[k] = (x, y)
            prev = frames[k]
        return pos

    pos = run(range(k0 + 1, n))
    pos.update(run(range(k0 - 1, -1, -1)))
    path = np.array([pos[k] for k in range(n)])
    if a.smooth > 1 and n > a.smooth:
        ker = np.ones(a.smooth) / a.smooth
        pad = a.smooth // 2
        for c in range(2):
            p = np.pad(path[:, c], pad, mode="edge")
            path[:, c] = np.convolve(p, ker, mode="valid")[:n]
        # keep the placed frame exact
        path += np.array([a.x, a.y]) - path[k0]
    data = {"fps": fps, "x0": a.x, "y0": a.y, "points": [[round(px, 1), round(py, 1)] for px, py in path]}
    with open(a.out, "w") as fh:
        fh.write("window.INK_TRACKS = window.INK_TRACKS || {};\n")
        fh.write(f"window.INK_TRACKS[{json.dumps(a.name)}] = {json.dumps(data)};\n")
    drift = np.abs(path - path[k0]).max(axis=0)
    print(f"track.py: {n} frames, max move {drift[0]:.0f} px across, {drift[1]:.0f} px down -> {a.out}")


if __name__ == "__main__":
    main()
