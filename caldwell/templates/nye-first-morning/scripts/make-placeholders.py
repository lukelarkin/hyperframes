#!/usr/bin/env python3
"""Labeled placeholder clips for every empty slot of the NYE reel (read from pack.json).

Each placeholder names its slot, the shot it wants and how long it runs, so a preview render
reads as a slot map. Night slots are a dark navy card with warm bokeh, the sunrise slot a pale
dawn card. Silent AAC track included, so data-has-audio slots render the same way real clips will.

  python3 scripts/make-placeholders.py          # fills only missing slots, never overwrites a real clip
  python3 scripts/make-placeholders.py --force  # remake every placeholder (real clips too: careful)

Needs Pillow and ffmpeg. Run from the template folder.
"""
import json
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent.parent
W, H, PAD = 1080, 1920, 120
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
for mac_bold, mac_reg in [("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf")]:
    if not Path(BOLD).exists() and Path(mac_bold).exists():
        BOLD, REG = mac_bold, mac_reg


def card(slot, secs):
    cw, ch = W + PAD, H + PAD
    dawn = slot["section"] == "plate"
    top, bottom = ((176, 196, 214), (238, 214, 190)) if dawn else ((6, 14, 34), (0, 60, 92))
    ramp = Image.linear_gradient("L").resize((cw, ch))
    img = Image.composite(Image.new("RGB", (cw, ch), bottom), Image.new("RGB", (cw, ch), top), ramp)
    if not dawn:  # warm string-light bokeh, fixed positions so every run is identical
        glow = Image.new("RGB", (cw, ch), (0, 0, 0))
        g = ImageDraw.Draw(glow)
        for i in range(30):
            x, y, r = (i * 397) % cw, (i * 613) % (ch // 2) + 80, 16 + (i * 7) % 30
            g.ellipse([x - r, y - r, x + r, y + r], fill=(255, 206, 140))
        glow = glow.filter(ImageFilter.GaussianBlur(14))
        img = Image.blend(img, Image.composite(glow, img, glow.convert("L")), 0.55)
    d = ImageDraw.Draw(img)
    ink, soft = ((10, 40, 70), (40, 70, 100)) if dawn else ((255, 255, 255), (215, 230, 245))
    f_big, f_shot, f_note = ImageFont.truetype(BOLD, 150), ImageFont.truetype(BOLD, 64), ImageFont.truetype(REG, 42)
    cx = cw // 2

    def centered(y, text, font, fill):
        d.text((cx - d.textlength(text, font=font) / 2, y), text, font=font, fill=fill)

    centered(1150, f"SLOT {slot['id']}", f_big, ink)
    centered(1330, slot["name"].replace("-", " ").upper(), f_shot, ink)
    y = 1420
    for line in textwrap.wrap(slot["want"], 38)[:3]:
        centered(y, line, f_note, soft)
        y += 54
    centered(y + 10, f"on screen {secs:.2f} s", f_note, soft)
    return img


def main():
    pack = json.loads((HERE / "pack.json").read_text())
    build = HERE / "build.json"
    durs = {s["id"]: s["dur"] for s in json.loads(build.read_text())["slots"]} if build.exists() else {}
    beat = 60 / float(pack.get("bpm", 120))
    force = "--force" in sys.argv
    (HERE / "assets").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for s in pack["slots"]:
            dst = HERE / "assets" / f"slot-{s['id']:02d}-{s['name']}.mp4"
            if dst.exists() and not force:
                print("keep", dst.name)
                continue
            secs = durs.get(s["id"]) or (s["beats"] * beat if "beats" in s else pack["sunriseSecs"] + pack["endSecs"])
            png = Path(tmp) / f"{s['id']}.png"
            card(s, secs).save(png)
            dur = round(secs + 1.0, 2)
            crop = f"crop={W}:{H}:x='{PAD}*t/{dur}':y='{PAD}*t/{dur}'"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-t", str(dur), "-i", str(png),
                            "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo",
                            "-vf", crop + ",format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                            "-g", "30", "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart", str(dst)],
                           check=True)
            print("made", dst.name)


if __name__ == "__main__":
    main()
