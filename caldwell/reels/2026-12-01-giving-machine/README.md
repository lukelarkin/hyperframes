# 2026-12-01 giving-machine

The edit for the Giving Machine opening reel, Indian Creek Plaza. 3 cuts, 1080x1920. Cut Sax (14.0 s) is the version to post. Cut A and Cut B (12.5 s each) are earlier versions.

This reel was cut before the first template was ready, so it is an ffmpeg edit with a rendered type layer, and has no `index.html` composition. The brief is `../../briefs/2026-12-01-giving-machine.md`. The facts are `../../facts/giving-machine-2026.md`.

| Path                   | Holds                                                            |
| ---------------------- | ---------------------------------------------------------------- |
| `build.sh`             | Rebuilds all 3 cuts from the 4 private clips                     |
| `overlay/overlay.html` | The type layer: caps, outline, pill, pop-in timing               |
| `overlay/render.cjs`   | Renders the type layer to transparent frames with Playwright     |
| `overlay/cut-sax.json` | Words, sizes and frame timings for Cut Sax                       |
| `overlay/cut-a.json`   | The same for Cut A (Crowd)                                       |
| `overlay/cut-b.json`   | The same for Cut B (No Faces)                                    |
| `audio/build_audio.py` | Lays the sound bed: pieces of the clips plus synthesized effects |
| `audio/cut-sax.json`   | Which pieces and effects, where, how loud, for Cut Sax           |
| `audio/cut-a.json`     | The same for Cut A                                               |
| `audio/cut-b.json`     | The same for Cut B                                               |

## Rebuild

Clips and masters are private and stay out of git. Point the script at the private footage folder and at work and output folders outside the repo.

```bash
caldwell/reels/2026-12-01-giving-machine/build.sh <footage dir> <work dir> <output dir>
```

Needs FFmpeg with `zscale` and `minterpolate`, Node with Playwright, Python 3 with NumPy, and the Inter Display font. The 2 slow-motion pieces take a few minutes the first time and are reused after that.

Checked Nov 30, 2026: this script rebuilt all 3 cuts from the 4 clips' working copies.

## Change the words

Edit the `text`, `size` and `at` (frame number, 30 a second) values in `overlay/cut-sax.json`, then run `build.sh` again. A pop or chime in `audio/cut-sax.json` shares its `at` time with the line it lands on, so move both together. On-screen facts come only from `facts/`.

## Next

Port the type layer to a HyperFrames template (the-reveal) so the next reveal reel starts from `templates/`.
