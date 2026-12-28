#!/usr/bin/env python3
"""pick.py: scan a folder of raw New Year's Eve clips, score every half second, sort the moments
by the clock, auto-fill the 15 slots, and draw 1 board per section for a fast human check.

  python3 scripts/pick.py scan RAW_DIR [WORK_DIR]   # default WORK_DIR = ./pick
  python3 scripts/pick.py set WORK_DIR 3=41 10=88   # swap slot 3 to moment #41, slot 10 to #88
  python3 scripts/pick.py board WORK_DIR            # redraw the boards after a swap

How it sorts the night (clock time is read from the phone's own metadata, Mountain time):
  night      before 11:58:30 PM      slots 1 to 6   (hook face, dinner, street, ribbon, breath, laughs)
  countdown  11:58:30 to 11:59:59    slots 7 to 9   (the 3-2-1)
  midnight   12:00:00 to 12:20 AM    slots 10 to 14 (the hug, then the cheers)
  plate      daylight, no people     slot 15        (the empty rink at sunrise, shot ahead)
A clip with no clock tag is judged by its picture only and goes in the night pool.

Scores (0 to 100): sharp 25, light 15, faces 20, steady 20, loud 10, color 10. Steady is the camera's
own movement between frames (phase correlation): a whip or a swing loses, a slow push is fine.
Each clip feeds 1 slot when there are enough clips; the hug prefers the loudest face moment
in the first 30 s after midnight. Output: WORK_DIR/moments.csv, picks.json, board-*.jpg.
Needs ffmpeg, numpy, opencv-python-headless, pillow.
"""
import csv
import json
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
TPL = HERE.parent
VIDEO = {".mp4", ".mov", ".m4v"}
MT = timezone(timedelta(hours=-7))  # Mountain Standard Time, Dec 31 / Jan 1
STEP = 0.5
FIELDS = ["n", "clip", "path", "t", "clock", "section", "score", "sharp", "light", "faces", "face_x", "steady",
          "loud", "color", "w", "h", "dur"]


def probe(p):
    # plain -show_format -show_streams: works on old ffprobe builds too (Ubuntu's 4.4 rejects side-data selectors)
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(p)],
                                  capture_output=True, text=True).stdout or "{}")
    fmt = j.get("format", {})
    tags = {k.lower(): v for k, v in (fmt.get("tags") or {}).items()}
    v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), {})
    w, h = v.get("width", 0), v.get("height", 0)
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        rot = int(float(sd.get("rotation", 0) or 0))
    rot = rot or int((v.get("tags") or {}).get("rotate", 0) or 0)
    if abs(rot) in (90, 270):
        w, h = h, w
    start = None
    apple = tags.get("com.apple.quicktime.creationdate")  # local time with offset, e.g. 2026-12-31T23:59:12-0700
    if apple:
        try:
            start = datetime.strptime(apple.replace("Z", "+0000"), "%Y-%m-%dT%H:%M:%S%z")
        except ValueError:
            start = None
    if start is None and tags.get("creation_time"):
        try:
            start = datetime.fromisoformat(tags["creation_time"].replace("Z", "+00:00"))
        except ValueError:
            start = None
    has_audio = any(s.get("codec_type") == "audio" for s in j.get("streams", []))
    return {"dur": float(fmt.get("duration", 0) or 0), "w": w, "h": h, "start": start.astimezone(MT) if start else None,
            "audio": has_audio}


def frames(p, tmp):
    """2 frames a second at 360 px wide (light on CPU)."""
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-an", "-vf", f"fps={1 / STEP},scale=360:-2",
                    "-q:v", "4", f"{tmp}/f%05d.jpg"], check=True)
    out = []
    for i, f in enumerate(sorted(Path(tmp).glob("f*.jpg"))):
        img = cv2.imread(str(f))
        if img is not None:
            out.append((round(i * STEP, 2), img))
        f.unlink()
    return out


def loudness(p, dur):
    """RMS in dBFS per half second."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vn", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    n = int(8000 * STEP)
    vals = []
    for i in range(int(np.ceil(dur / STEP))):
        seg = x[i * n:(i + 1) * n]
        vals.append(float(20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-6)) if len(seg) else -90.0)
    return vals


def section_of(clock, bright):
    if clock is None:
        return "plate" if bright > 115 else "night"
    hm = clock.hour * 3600 + clock.minute * 60 + clock.second
    if 6 * 3600 <= hm < 15 * 3600:  # shot in daylight hours: the sunrise plate, whatever the light
        return "plate"
    if clock.hour == 23 and hm >= 23 * 3600 + 58 * 60 + 30:
        return "countdown"
    if clock.hour == 0 and hm < 20 * 60:
        return "midnight"
    return "night"


def scan(raw, work):
    work.mkdir(parents=True, exist_ok=True)
    (work / "thumbs").mkdir(exist_ok=True)
    model = HERE / "yunet.onnx"
    if not model.exists():  # .onnx files go to Git LFS in this repo, so the model is not committed
        sys.exit(f"missing {model}: copy yunet.onnx from caldwell-reels/tools, or get "
                 "face_detection_yunet_2023mar.onnx from github.com/opencv/opencv_zoo (models/face_detection_yunet)")
    det = cv2.FaceDetectorYN.create(str(model), "", (360, 640))
    clips = sorted(p for p in Path(raw).rglob("*") if p.suffix.lower() in VIDEO and not p.name.startswith("."))
    print(f"{len(clips)} clips in {raw}")
    rows, n = [], 0
    for ci, p in enumerate(clips, 1):
        info = probe(p)
        print(f"[{ci}/{len(clips)}] {p.name}  {info['dur']:.1f} s  {info['w']}x{info['h']}  "
              f"{info['start'].strftime('%I:%M:%S %p') if info['start'] else 'no clock'}", flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            fr = frames(p, tmp)
        loud = loudness(p, info["dur"]) if info["audio"] else []
        prev = None
        clip_rows = []
        for i, (t, img) in enumerate(fr):
            g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            sharp = float(cv2.Laplacian(g, cv2.CV_64F).var())
            bright = float(g.mean())
            b, gr, r = [c.astype(np.float32) for c in cv2.split(img)]
            color = float(np.hypot((r - gr).std(), (0.5 * (r + gr) - b).std()))
            small = cv2.resize(g, (96, int(96 * g.shape[0] / g.shape[1]))).astype(np.float32)
            shift = 0.0
            if prev is not None and prev.shape == small.shape:
                (dx, dy), resp = cv2.phaseCorrelate(prev, small)
                if resp > 0.12:  # a confident match: real camera movement, in % of frame width per half second
                    shift = float(np.hypot(dx, dy)) / 96 * 100
                else:  # no confident match (busy crowd, dark frame): judge by how much the picture changed
                    shift = float(np.abs(small - prev).mean()) / 255 * 100 * 0.6
            prev = small
            det.setInputSize((img.shape[1], img.shape[0]))
            _, f = det.detect(img)
            good = [] if f is None else [x for x in f if x[-1] > 0.75]
            faces = len(good)
            face_x = float(np.mean([(x[0] + x[2] / 2) / img.shape[1] for x in good])) if good else 0.5
            face_big = max([x[2] / img.shape[1] for x in good], default=0)
            clock = info["start"] + timedelta(seconds=t) if info["start"] else None
            clip_rows.append({"clip": p.name, "path": str(p), "t": t, "clock": clock, "sharp": sharp, "bright": bright,
                              "color": color, "shift": shift, "faces": faces, "face_x": face_x, "face_big": face_big,
                              "loud": loud[i] if i < len(loud) else -90.0, "w": info["w"], "h": info["h"],
                              "dur": info["dur"]})
        if len(clip_rows) > 1:
            clip_rows[0]["shift"] = clip_rows[1]["shift"]
        # skip the first and last half second: the thumb on the button and the phone coming down
        for r in clip_rows:
            if r["t"] < 0.5 or r["t"] > r["dur"] - 1.0:
                continue
            light = 1 - min(abs(r["bright"] - (95 if (r["clock"] and r["clock"].hour in (23, 0, 18, 19, 20, 21, 22)) else 120)) / 100, 1)
            steady = max(0.0, 1 - r["shift"] / 20)  # 20% of the frame in half a second = a whip
            face = min(1.0, 0.5 * min(r["faces"], 3) / 3 + 0.5 * min(r["face_big"] / 0.25, 1))
            loudn = min(1.0, max(0.0, (r["loud"] + 45) / 35))
            r["score"] = round(100 * (0.25 * min(np.log1p(r["sharp"]) / 7.5, 1) + 0.15 * light + 0.20 * face
                                      + 0.20 * steady + 0.10 * loudn + 0.10 * min(r["color"] / 40, 1)), 1)
            r["section"] = section_of(r["clock"], r["bright"])
            r["steady"] = round(steady, 2)
            n += 1
            r["n"] = n
            cv2.imwrite(str(work / "thumbs" / f"{n}.jpg"), fr[int(r["t"] / STEP)][1])
            rows.append(r)
    with open(work / "moments.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({**r, "clock": r["clock"].strftime("%Y-%m-%d %H:%M:%S") if r["clock"] else "",
                        "sharp": round(r["sharp"]), "light": round(r["bright"]), "loud": round(r["loud"], 1),
                        "color": round(r["color"], 1), "face_x": round(r["face_x"], 2)})
    picks = autopick(load_rows(work))
    (work / "picks.json").write_text(json.dumps(picks, indent=1))
    boards(work)
    print(f"{len(rows)} moments, picks in {work / 'picks.json'}, boards in {work}")


def load_rows(work):
    rows = list(csv.DictReader(open(work / "moments.csv")))
    for r in rows:
        for k in ("t", "score", "steady", "loud", "face_x", "dur"):
            r[k] = float(r[k])
        for k in ("faces", "w", "h", "n"):
            r[k] = int(float(r[k]))
    return rows


def autopick(rows):
    pack = json.loads((TPL / "pack.json").read_text())
    used_clips, used_n, picks = {}, set(), {}
    pools = {s: [r for r in rows if r["section"] == s] for s in ("night", "countdown", "midnight", "plate")}
    # fallbacks: no clock tags means everything sits in night; borrow from it
    # a thin pool borrows its neighbour: the countdown from the last minutes of the night, the cheers from the countdown
    tail = sorted(pools["night"], key=lambda r: r["clock"])[-40:]
    if len(pools["countdown"]) < 12:
        pools["countdown"] = pools["countdown"] + tail
    if len(pools["midnight"]) < 20:
        pools["midnight"] = pools["midnight"] + pools["countdown"]

    def ok(r, gap_clip, min_steady):
        if r["n"] in used_n:
            return False
        if r["steady"] < min_steady:
            return False
        times = used_clips.get(r["path"], [])
        return all(abs(r["t"] - t) >= gap_clip for t in times)

    def take(slot, pool, key):
        # 1 clip per slot and steady first; then a 2nd moment 3 s away in the same clip; then anything unused
        for gap, min_steady in ((1e9, 0.35), (3.0, 0.35), (1.0, 0.15)):
            for r in sorted(pool, key=key):
                if ok(r, gap, min_steady):
                    used_n.add(r["n"])
                    used_clips.setdefault(r["path"], []).append(r["t"])
                    picks[str(slot["id"])] = {"n": r["n"], "clip": r["clip"], "path": r["path"], "in": max(0.0, r["t"] - 0.25),
                                              "clock": r["clock"], "score": r["score"], "face_x": r["face_x"],
                                              "w": r["w"], "h": r["h"], "auto": True}
                    return
        picks[str(slot["id"])] = None

    order = sorted(pack["slots"], key=lambda s: (0 if s.get("drop") else 1 if s["id"] == 1 else 2 if s.get("stop") else 3, s["id"]))
    for s in order:
        if s.get("drop"):  # the hug: loudest face moment in the first 30 s after midnight
            first = [r for r in pools["midnight"] if r["clock"][11:16] == "00:00"] or pools["midnight"]
            take(s, first, lambda r: -(r["score"] + 25 * min(r["faces"], 2) / 2 + 15 * max(0, (r["loud"] + 30) / 30)))
        elif s["id"] == 1:  # the hook: the best face of the night
            take(s, pools["night"], lambda r: -(r["score"] + 20 * min(r["faces"], 2) / 2))
        elif s.get("stop"):  # the plate: steady, empty, bright
            take(s, pools["plate"], lambda r: -(100 * r["steady"] - 30 * r["faces"] + r["score"] / 4))
        elif s["section"] == "countdown":  # in clock order, so 3-2-1 runs forward
            take(s, pools["countdown"], lambda r: (-(r["score"] > 40), r["clock"], -r["score"]))
        else:
            take(s, pools[s["section"]], lambda r: -r["score"])
    return picks


def boards(work):
    rows = {r["n"]: r for r in load_rows(work)}
    picks = json.loads((work / "picks.json").read_text())
    chosen = {v["n"]: k for k, v in picks.items() if v}
    font = None
    for f in ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if Path(f).exists():
            font = ImageFont.truetype(f, 16)
            break
    font = font or ImageFont.load_default()
    for old in work.glob("board-*.jpg"):
        old.unlink()
    TW, TH = 200, 356 + 40
    for sec in ("night", "countdown", "midnight", "plate"):
        pool = [r for r in rows.values() if r["section"] == sec]
        if not pool:
            continue
        # the picks first, then the best of the rest, then clock order inside each group
        top, per_clip = [], {}
        for r in sorted(pool, key=lambda r: (r["n"] not in chosen, -r["score"])):
            if r["n"] not in chosen and per_clip.get(r["clip"], 0) >= 2:  # alternates: 2 a clip at most, so the board shows variety
                continue
            per_clip[r["clip"]] = per_clip.get(r["clip"], 0) + 1
            top.append(r)
            if len(top) == 24:
                break
        top.sort(key=lambda r: (r["n"] not in chosen, int(chosen.get(r["n"], 99)), r["clock"], r["t"]))
        cols = 6
        sheet = Image.new("RGB", (TW * cols, TH * ((len(top) + cols - 1) // cols)), (12, 12, 12))
        d = ImageDraw.Draw(sheet)
        for i, r in enumerate(top):
            x, y = (i % cols) * TW, (i // cols) * TH
            im = Image.open(work / "thumbs" / f"{r['n']}.jpg")
            if im.width / im.height > 9 / 16 + 0.01:  # show what the slot will see: a 9:16 crop around the faces
                cw = int(im.height * 9 / 16)
                x0 = int(max(0, min(im.width - cw, im.width * r["face_x"] - cw / 2)))
                im = im.crop((x0, 0, x0 + cw, im.height))
            im.thumbnail((TW - 6, TH - 46))
            sheet.paste(im, (x + (TW - im.width) // 2, y + 3))
            slot = chosen.get(r["n"])
            if slot:
                d.rectangle([x + 1, y + 1, x + TW - 2, y + TH - 44], outline=(255, 200, 0), width=4)
                d.text((x + 8, y + 8), f"SLOT {slot}", fill=(255, 200, 0), font=font)
            clock = r["clock"][11:19] if r["clock"] else "--:--:--"
            d.text((x + 6, y + TH - 40), f"#{r['n']}  {clock}  {r['score']:.0f}", fill="white", font=font)
            d.text((x + 6, y + TH - 20), f"{r['clip'][-16:]} @{r['t']:.1f}s", fill=(170, 170, 170), font=font)
        sheet.save(work / f"board-{sec}.jpg", quality=82)
    lines = []
    pack = json.loads((TPL / "pack.json").read_text())
    for s in pack["slots"]:
        p = picks.get(str(s["id"]))
        lines.append(f"slot {s['id']:2d} {s['name']:14s} " + (f"#{p['n']:<5d} {p['clip']} @{p['in']:.2f}s  {p['clock'] or ''}  score {p['score']}"
                                                            if p else "EMPTY (no moment fits; keep the placeholder or shoot it)"))
    (work / "picks.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def set_slots(work, pairs):
    rows = {r["n"]: r for r in load_rows(work)}
    picks = json.loads((work / "picks.json").read_text())
    for pair in pairs:
        slot, _, rest = pair.partition("=")
        num, _, at = rest.lstrip("#").partition("@")  # 3=41 or 3=41@2.5 (start 2.5 s into that clip)
        r = rows[int(num)]
        picks[slot] = {"n": r["n"], "clip": r["clip"], "path": r["path"], "in": float(at) if at else max(0.0, r["t"] - 0.25),
                       "clock": r["clock"], "score": r["score"], "face_x": r["face_x"], "w": r["w"], "h": r["h"], "auto": False}
    (work / "picks.json").write_text(json.dumps(picks, indent=1))
    boards(work)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "scan":
        scan(Path(sys.argv[2]), Path(sys.argv[3] if len(sys.argv) > 3 else TPL / "pick"))
    elif cmd == "set":
        set_slots(Path(sys.argv[2]), sys.argv[3:])
    elif cmd == "board":
        boards(Path(sys.argv[2]))
    else:
        sys.exit(__doc__)
