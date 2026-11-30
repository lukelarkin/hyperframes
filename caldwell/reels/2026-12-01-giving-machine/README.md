# 2026-12-01 giving-machine

The edit for the Giving Machine opening reel, Indian Creek Plaza. 2 cuts, 12.5 s each, 1080x1920.

This reel was cut before the first template was ready, so it is an ffmpeg edit with a rendered type layer, and has no `index.html` composition. The brief is `../../briefs/2026-12-01-giving-machine.md`. The facts are `../../facts/giving-machine-2026.md`.

| Path                   | Holds                                                        |
| ---------------------- | ------------------------------------------------------------ |
| `build.sh`             | Rebuilds both cuts from the 4 private clips                  |
| `overlay/overlay.html` | The type layer: caps, outline, pill, pop-in timing           |
| `overlay/render.cjs`   | Renders the type layer to transparent frames with Playwright |
| `overlay/cut-a.json`   | Words, sizes and frame timings for Cut A (Crowd)             |
| `overlay/cut-b.json`   | The same for Cut B (No Faces)                                |
| `audio/build_audio.py` | Lays the natural-sound bed from pieces of the clips          |
| `audio/cut-a.json`     | Which pieces, where, how loud, for Cut A                     |
| `audio/cut-b.json`     | The same for Cut B                                           |

## Rebuild

Clips and masters are private and stay out of git. Point the script at the private footage folder and at work and output folders outside the repo.

```bash
caldwell/reels/2026-12-01-giving-machine/build.sh <footage dir> <work dir> <output dir>
```

Needs FFmpeg with `zscale` and `minterpolate`, Node with Playwright, Python 3 with NumPy, and the Inter Display font. The 2 slow-motion pieces take a few minutes the first time and are reused after that.

Checked Nov 30, 2026: this script rebuilt both cuts at 12.5 s from the 4 clips' working copies.

## Change the words

Edit the `text`, `size` and `at` (frame number, 30 a second) values in `overlay/cut-a.json`, then run `build.sh` again. On-screen facts come only from `facts/`.

## Next

Port the type layer to a HyperFrames template (the-reveal) so the next reveal reel starts from `templates/`.
