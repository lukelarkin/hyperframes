#!/usr/bin/env python3
"""Make labeled placeholder clips for every couple slot of the date-night-skate template.

Each placeholder is a slow push across a winter-blue card that names the slot, the shot it wants
and how long it runs, so a preview render reads as a slot map. Silent AAC track included, so the
template's data-has-audio slots render the same way real clips will.

Usage: python3 scripts/make-placeholders.py [assets_dir]   (default: ./assets)
Skips any slot file that already exists, so real clips are never overwritten.
Needs Pillow and ffmpeg.
"""

import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

# slot file, big label, shot, seconds on screen, seconds to shoot
SLOTS = [
    ("slot-1-icp-profile.mp4", "SLOT 1", "THE PLAZA AT NIGHT", "ICP profile photo + match screen", 3.0, 4),
    ("slot-2-holding-hands.mp4", "SLOT 2", "HOLDING HANDS, SKATING", "blurred behind the texts, then the focus pull", 3.9, 5),
    ("slot-3-shaky-legs.mp4", "SLOT 3", "SHAKY LEGS", "wobbly first steps, skates in frame", 0.6, 2),
    ("slot-4-laughing.mp4", "SLOT 4", "LAUGHING", "faces, close, real laugh", 0.6, 2),
    ("slot-5-cocoa.mp4", "SLOT 5", "COCOA", "2 cups, steam, mittens", 0.6, 2),
    ("slot-6-hands-hero.mp4", "SLOT 6", "HANDS (HERO)", "laced fingers, gloves, close", 1.2, 3),
    ("slot-7-chalet-kiss.mp4", "SLOT 7", "THE KISS", "inside the Winter Chalet, lights behind", 1.2, 3),
]

W, H = 1080, 1920
PAD = 120  # extra canvas the push travels across
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def card(label, shot, note, secs, shoot):
    cw, ch = W + PAD, H + PAD
    # night navy (top) to ICP blue 005F86 (bottom)
    ramp = Image.linear_gradient("L").resize((cw, ch))
    img = Image.composite(Image.new("RGB", (cw, ch), (0, 95, 134)), Image.new("RGB", (cw, ch), (10, 32, 62)), ramp)
    # soft string-light bokeh, fixed positions so every run is identical
    glow = Image.new("RGB", (cw, ch), (0, 0, 0))
    g = ImageDraw.Draw(glow)
    for i in range(26):
        x = (i * 397) % cw
        y = (i * 613) % (ch // 2) + 80
        r = 18 + (i * 7) % 30
        g.ellipse([x - r, y - r, x + r, y + r], fill=(255, 214, 150))
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    img = Image.blend(img, Image.composite(glow, img, glow.convert("L")), 0.55)
    d = ImageDraw.Draw(img)
    f_big = ImageFont.truetype(FONT_BOLD, 150)
    f_shot = ImageFont.truetype(FONT_BOLD, 74)
    f_note = ImageFont.truetype(FONT_REG, 44)
    cx = cw // 2

    def centered(y, text, font, fill):
        w = d.textlength(text, font=font)
        d.text((cx - w / 2, y), text, font=font, fill=fill)

    centered(700, label, f_big, (255, 255, 255))
    centered(890, shot, f_shot, (255, 255, 255))
    centered(1000, note, f_note, (220, 235, 245))
    centered(1080, f"on screen {secs:g} s · shoot {shoot:g} s+", f_note, (220, 235, 245))
    return img


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "assets"
    os.makedirs(out_dir, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for name, label, shot, note, secs, shoot in SLOTS:
            dst = os.path.join(out_dir, name)
            if os.path.exists(dst):
                print("keep", dst)
                continue
            png = os.path.join(tmp, name + ".png")
            card(label, shot, note, secs, shoot).save(png)
            dur = max(secs + 1.0, 2.0)
            # slow diagonal push across the padded card: never a dead hold
            crop = f"crop={W}:{H}:x='{PAD}*t/{dur}':y='{PAD}*t/{dur}'"
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-y",
                    "-loop", "1", "-framerate", "30", "-t", str(dur), "-i", png,
                    "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo",
                    "-vf", crop + ",format=yuv420p",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-g", "30",
                    "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart",
                    dst,
                ],
                check=True,
            )
            print("made", dst)


if __name__ == "__main__":
    main()
