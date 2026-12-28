#!/usr/bin/env python3
"""build.py: write index.html for the NYE "first morning of 2027" reel from pack.json.

  python3 scripts/build.py            # with the song if pack.json names one, else natural sound only
  python3 scripts/build.py --natural  # natural-sound master (no song), for music added in the app

What it does
1. Beat grid. With a song: finds its BPM and its drop (numpy only), so every cut lands on a beat
   and the drop lands on the midnight hug. Without a song: pack.json "bpm" (120 = 0.5 s a beat).
2. Song cut. Trims the song so its drop hits the hug, stops it dead on the sunrise cut with a
   30 ms fade (no click), writes assets/song-cut.wav. The hard stop is the turn of the reel.
3. Writes index.html: 15 shot slots, hook, 3-2-1, the midnight line, the turn, the end card.
   Words come from pack.json only. Run from the template folder.

Needs ffmpeg and numpy.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
PACK = json.loads((HERE / "pack.json").read_text())
NATURAL = "--natural" in sys.argv


def analyse(song):
    """BPM, first-beat phase and the biggest low-end jump (the drop), snapped to a beat."""
    sr, hop, n = 22050, 256, 1024
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(song), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    fps = sr / hop
    fr = 1 + (len(x) - n) // hop
    win = np.hanning(n)
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[::hop][:fr] * win
    S = np.abs(np.fft.rfft(frames, axis=1))
    f = np.fft.rfftfreq(n, 1 / sr)
    L = np.log1p(10 * S)
    flux = np.concatenate([[0], np.maximum(0, np.diff(L, axis=0)).sum(1)])
    t = np.arange(fr) / fps
    best = (0, 120.0, 0.0)
    for bpm in np.arange(80, 180, 0.1):
        P = 60 / bpm
        for ph in np.arange(0, P, 0.01):
            idx = (np.arange(ph, t[-1], P) * fps).round().astype(int)
            sc = flux[idx[idx < fr]].mean()
            if sc > best[0]:
                best = (sc, bpm, ph)
    _, bpm, ph = best
    # a slow read is usually half time: fold it up (fast songs stay fast, the reel just gets shorter)
    while bpm < 95:
        bpm *= 2
    P = 60 / bpm
    beats = np.arange(ph, t[-1], P)
    lo = (S[:, f < 150] ** 2).sum(1)
    lod = 10 * np.log10(lo + 1e-9)
    w = int(0.5 * fps)
    jumps = [(lod[i:i + w].mean() - lod[max(0, i - w):i].mean(), t[i]) for i in range(w, fr - w, 4)]
    _, dt = max(jumps)
    drop = float(beats[np.argmin(abs(beats - dt))])
    return float(bpm), float(P), drop, len(x) / sr


# ---------------- 1. the grid ----------------
song_file = PACK.get("song", {}).get("file") or ""
song = (HERE / song_file) if song_file and not NATURAL else None
if song is not None and not song.exists():
    sys.exit(f"song not found: {song}")
if song is not None:
    bpm, beat, song_drop, song_len = analyse(song)
    if PACK["song"].get("dropAt") is not None:
        song_drop = float(PACK["song"]["dropAt"])
    print(f"song: {bpm:.2f} BPM, beat {beat:.4f} s, drop at {song_drop:.2f} s of {song_len:.1f} s")
else:
    bpm = float(PACK.get("bpm", 120))
    beat = 60 / bpm
    song_drop = None

slots = PACK["slots"]
t = 0.0
for s in slots:
    s["start"] = round(t, 3)
    if "beats" in s:
        s["dur"] = round(s["beats"] * beat, 3)
        t += s["beats"] * beat
DROP = next(s["start"] for s in slots if s.get("drop"))
STOP = next(s["start"] for s in slots if s.get("stop"))
SUN = float(PACK["sunriseSecs"])
ENDS = float(PACK["endSecs"])
END = round(STOP + SUN, 3)
TOTAL = round(STOP + SUN + ENDS, 3)
for s in slots:
    if s.get("stop"):
        s["dur"] = round(TOTAL - STOP, 3)
print(f"grid: {bpm:.2f} BPM, drop (hug) at {DROP:.2f} s, hard stop (sunrise) at {STOP:.2f} s, end card {END:.2f} s, total {TOTAL:.2f} s")

# ---------------- 2. the song cut ----------------
audio_tag = ""
if song is not None:
    offset = song_drop - DROP
    if offset < 0:
        print(f"WARNING: the song's drop comes {-offset:.2f} s too early for the reel. Starting the song at 0; "
              "the drop will land early. Set song.dropAt to a later drop, or pick another take.")
        offset = 0.0
    cut = HERE / "assets" / "song-cut.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{offset:.3f}", "-t", f"{STOP:.3f}", "-i", str(song),
                    "-af", f"afade=t=out:st={STOP - 0.03:.3f}:d=0.03", "-ar", "48000", "-ac", "2", str(cut)], check=True)
    print(f"song starts {offset:.3f} s in, stops dead at {STOP:.2f} s -> {cut.relative_to(HERE)}")
    audio_tag = (f'<audio id="song" class="clip" src="assets/song-cut.wav" data-start="0" data-duration="{STOP}" '
                 f'data-track-index="20" data-volume="1"></audio>')


# ---------------- 3. the page ----------------
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


shots = []
for s in slots:
    vol = s["vol"] if song is not None else 1.0  # natural master: every clip at full natural sound
    shots.append(
        f'      <div class="layer shot" id="sh{s["id"]}">\n'
        f'        <video id="s{s["id"]}" class="fill clip" data-start="{s["start"]}" data-duration="{s["dur"]}" '
        f'data-track-index="{s["id"] % 2}" data-media-start="0" src="assets/slot-{s["id"]:02d}-{s["name"]}.mp4" '
        f'playsinline data-has-audio="true" data-volume="{vol}"></video>\n'
        f'      </div>')

ink = PACK.get("turnInk", "auto")
if ink == "auto":  # measure the sunrise clip where the turn line sits: bright frame = ICP blue with a white halo
    plate = next((HERE / "assets" / f"slot-{s['id']:02d}-{s['name']}.mp4" for s in slots if s.get("stop")), None)
    ink = "white"
    if plate and plate.exists():
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "1", "-i", str(plate), "-frames:v", "1",
                              "-vf", "crop=768:520:156:400,scale=96:65,format=gray", "-f", "rawvideo", "-"],
                             capture_output=True).stdout
        if raw and np.frombuffer(raw, dtype=np.uint8).mean() > 150:
            ink = "blue"
    print(f"turn line ink: {ink}")
words = {
    "hook": PACK["hooks"][PACK.get("hook", 0)],
    "countdown": PACK["countdown"],
    "midnight": PACK["midnight"],
    "turn": PACK["turn"],
    "turn2": PACK["turn2"],
    "end": PACK["end"],
}
T = {
    "beat": round(beat, 4),
    "counts": [s["start"] for s in slots if s["section"] == "countdown"],
    "drop": DROP,
    "stop": STOP,
    "end": END,
    "total": TOTAL,
    "shots": [[f'#sh{s["id"]}', s["start"]] for s in slots],
}

html = (HERE / "scripts" / "page.html").read_text()
html = (html.replace("__TOTAL__", str(TOTAL))
        .replace("__SHOTS__", "\n".join(shots))
        .replace("__AUDIO__", audio_tag)
        .replace("__WORDS__", json.dumps(words, ensure_ascii=False))
        .replace("__T__", json.dumps(T))
        .replace("__TURNINK__", "ink-blue" if ink == "blue" else "ink-white")
        .replace("__BPM__", f"{bpm:.2f}"))
(HERE / "index.html").write_text(html)
(HERE / "renders").mkdir(exist_ok=True)
(HERE / "build.json").write_text(json.dumps({"bpm": bpm, "beat": beat, "drop": DROP, "stop": STOP, "end": END,
                                             "total": TOTAL, "song": str(song.name) if song else None,
                                             "slots": [{k: s[k] for k in ("id", "name", "start", "dur")} for s in slots]},
                                            indent=1))
print("wrote index.html")
