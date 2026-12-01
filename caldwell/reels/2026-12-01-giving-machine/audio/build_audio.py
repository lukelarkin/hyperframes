"""Lay the sound bed for one cut.

    build_audio.py <plan.json> <work dir> <out.wav> [footage dir]

The plan lists pieces of the clips' own sound ("src"), synthesized effects ("sfx") and, for a
music version, one track from the private footage folder ("music"), retimed so its beats land on the cuts.
Every effect is generated here from sine waves and noise, so the bed carries no licensed audio.
Effect pitches sit in D major, so they agree with a D major music track.
"""

import json
import subprocess
import sys
import wave

import numpy as np

SR = 48000
PLAN, WORK, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
FOOTAGE = sys.argv[4] if len(sys.argv) > 4 else WORK

_clips = {}


def clip(name):
    if name not in _clips:
        raw = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", f"{WORK}/{name}.mov", "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"],
            capture_output=True,
            check=True,
        ).stdout
        _clips[name] = np.frombuffer(raw, dtype=np.int16).astype(np.float32).reshape(-1, 2) / 32768
    return _clips[name]


def db(x):
    return 10 ** (x / 20)


def fade(x, fade_in, fade_out):
    a, b = int(fade_in * SR), int(fade_out * SR)
    if a:
        x[:a] *= np.linspace(0, 1, a)[:, None]
    if b:
        x[-b:] *= np.linspace(1, 0, b)[:, None]
    return x


def loop_to(x, dur, crossfade=0.15):
    n, k = int(dur * SR), int(crossfade * SR)
    out, pos = np.zeros((n, 2), np.float32), 0
    while pos < n:
        y = fade(x.copy(), crossfade, crossfade)
        j = min(n, pos + len(y))
        out[pos:j] += y[: j - pos]
        pos += len(y) - k
    return out


def stereo(mono, pan_from=0.0, pan_to=0.0):
    """Constant-power pan that can travel across the effect. -1 is left, 1 is right."""
    pan = np.linspace(pan_from, pan_to, len(mono))
    angle = (pan + 1) * np.pi / 4
    return np.stack([mono * np.cos(angle), mono * np.sin(angle)], axis=1).astype(np.float32) * np.sqrt(2)


def pop(freq):
    """A soft blip that starts a little sharp and settles on its note."""
    t = np.arange(int(0.11 * SR)) / SR
    pitch = freq * (1 + 0.6 * np.exp(-t / 0.012))
    phase = 2 * np.pi * np.cumsum(pitch) / SR
    env = np.exp(-t / 0.028) * (1 - np.exp(-t / 0.002))
    return np.sin(phase) * env


def chime(freq):
    """A small bell: a note plus 3 quieter overtones that die away faster."""
    t = np.arange(int(1.1 * SR)) / SR
    out = np.zeros_like(t)
    for ratio, amp, decay in [(1, 1.0, 0.40), (2.0, 0.40, 0.25), (3.01, 0.20, 0.15), (4.2, 0.10, 0.08)]:
        out += amp * np.sin(2 * np.pi * freq * ratio * t) * np.exp(-t / decay)
    return out * (1 - np.exp(-t / 0.003)) / 1.7


def swept_noise(dur, f_from, f_to, env, seed):
    """Noise through a band-pass filter whose centre slides from f_from to f_to."""
    n = int(dur * SR)
    noise = np.random.default_rng(seed).standard_normal(n)
    centre = f_from * (f_to / f_from) ** (np.arange(n) / n)
    g = 2 * np.sin(np.pi * centre / SR)
    damping = 1 / 1.3
    low = band = 0.0
    out = np.empty(n)
    for i in range(n):
        low += g[i] * band
        high = noise[i] - low - damping * band
        band += g[i] * high
        out[i] = band
    out *= env
    return out / np.abs(out).max()


def whoosh(seed):
    """Air moving past: swells, peaks on the cut, falls away."""
    n = int(0.5 * SR)
    x = np.arange(n) / n
    env = np.where(x < 0.6, np.sin(np.pi * x / 1.2) ** 2, np.cos(np.pi * (x - 0.6) / 0.8) ** 2)
    return swept_noise(0.5, 300, 2600, env, seed)


def riser(seed):
    """A swell that climbs into the next shot and stops on the cut."""
    n = int(0.7 * SR)
    x = np.arange(n) / n
    env = x**2.5 * np.where(x > 0.97, (1 - x) / 0.03, 1)
    return swept_noise(0.7, 500, 4200, env, seed)


# When the loud point of each effect falls, in seconds from its first sample.
PEAK_AT = {"pop": 0.0, "chime": 0.0, "whoosh": 0.3, "riser": 0.7}


def effect(item, index):
    kind = item["sfx"]
    if kind == "pop":
        mono = pop(item["freq"])
    elif kind == "chime":
        mono = chime(item["freq"])
    elif kind == "whoosh":
        mono = whoosh(index)
    elif kind == "riser":
        mono = riser(index)
    else:
        raise ValueError(f"unknown effect: {kind}")
    pan = item.get("pan", [0, 0])
    return stereo(mono * db(item.get("gain", -12)), pan[0], pan[1]), item["at"] - PEAK_AT[kind]


def natural(item):
    x = clip(item["src"])[int(item["t0"] * SR) : int(item["t1"] * SR)].copy() * db(item.get("gain", 0))
    if item.get("loop"):
        return fade(loop_to(x, item["dur"]), item.get("fi", 0.05), item.get("fo", 0.05))
    return fade(x, item.get("fi", 0.03), item.get("fo", 0.03))


def music(item, total):
    """Decode the track at the reel's tempo, then take the stretch that starts on its first beat."""
    stretch = item["tempo_to"] / item["tempo_from"]
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", f"{FOOTAGE}/{item['music']}", "-af", f"atempo={stretch:.6f}"]
        + ["-ac", "2", "-ar", str(SR), "-f", "s16le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32).reshape(-1, 2) / 32768
    start = int(item["t0"] * SR)
    x = x[start : start + int((total - item["at"]) * SR)].copy() * db(item.get("gain", 0))
    return fade(x, item.get("fi", 0.01), item.get("fo", 0.4))


def loudness(path):
    report = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True
    ).stderr
    return float(report.rsplit("I:", 1)[1].split("LUFS")[0])


with open(PLAN) as fh:
    plan = json.load(fh)
mix = np.zeros((int(plan["frames"] / 30 * SR), 2), np.float32)
for index, item in enumerate(plan["audio"]):
    if "sfx" in item:
        piece, at = effect(item, index)
    elif "music" in item:
        piece, at = music(item, plan["frames"] / 30), item["at"]
    else:
        piece, at = natural(item), item["at"]
    start = int(at * SR)
    skip = max(0, -start)
    start = max(0, start)
    end = min(len(mix), start + len(piece) - skip)
    mix[start:end] += piece[skip : skip + end - start]

peak = float(np.abs(mix).max())
print("peak", round(peak, 3))
if peak > 0.89:
    mix *= 0.89 / peak
with wave.open(OUT, "wb") as out:
    out.setnchannels(2)
    out.setsampwidth(2)
    out.setframerate(SR)
    out.writeframes((mix * 32767).astype(np.int16).tobytes())

# A music version is brought up to a set loudness, with a limiter to catch the peaks.
if "target_lufs" in plan:
    gain = plan["target_lufs"] - loudness(OUT)
    leveled = OUT + ".leveled.wav"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", OUT]
        + ["-af", f"volume={gain:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=false", leveled],
        check=True,
    )
    subprocess.run(["mv", leveled, OUT], check=True)
    print("leveled by", round(gain, 2), "dB to", loudness(OUT), "LUFS")
