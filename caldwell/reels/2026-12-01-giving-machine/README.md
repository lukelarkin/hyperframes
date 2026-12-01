# 2026-12-01 giving-machine

The edit for the Giving Machine opening reel, Indian Creek Plaza. 4 cuts, 1080x1920. Cut Skate (16.0 s) is the version to post, built with the music track and without it. Cut Sax (14.0 s), Cut A and Cut B (12.5 s each) are earlier versions.

This reel was cut before the first template was ready, so it is an ffmpeg edit with a rendered type layer, and has no `index.html` composition. The brief is `../../briefs/2026-12-01-giving-machine.md`. The facts are `../../facts/giving-machine-2026.md`.

| Path                         | Holds                                                                                                 |
| ---------------------------- | ----------------------------------------------------------------------------------------------------- |
| `build.sh`                   | Rebuilds every cut from the private clips, photo and music track                                      |
| `overlay/overlay.html`       | The type layer: caps, outline, pill, pop-in timing                                                    |
| `overlay/render.cjs`         | Renders the type layer to transparent frames with Playwright                                          |
| `overlay/cut-skate.json`     | Words, sizes and frame timings for Cut Skate                                                          |
| `overlay/cut-sax.json`       | The same for Cut Sax                                                                                  |
| `overlay/cut-a.json`         | The same for Cut A (Crowd)                                                                            |
| `overlay/cut-b.json`         | The same for Cut B (No Faces)                                                                         |
| `audio/build_audio.py`       | Lays the sound bed: pieces of the clips, synthesized effects, and the music track retimed to the cuts |
| `audio/cut-skate-music.json` | Which pieces, effects and music, where, how loud, for Cut Skate with music                            |
| `audio/cut-skate.json`       | The same without the music                                                                            |
| `audio/cut-sax.json`         | The same for Cut Sax                                                                                  |
| `audio/cut-a.json`           | The same for Cut A                                                                                    |
| `audio/cut-b.json`           | The same for Cut B                                                                                    |

## Rebuild

Clips and masters are private and stay out of git. Point the script at the private footage folder and at work and output folders outside the repo.

```bash
caldwell/reels/2026-12-01-giving-machine/build.sh <footage dir> <work dir> <output dir>
```

The footage folder holds the 5 clips, `ice-ribbon-skaters-photo.jpg` and `hometown-holiday-suno.wav`.

Needs FFmpeg with `zscale` and `minterpolate`, Node with Playwright, Python 3 with NumPy, and the Inter Display font. The 2 slow-motion pieces take a few minutes the first time and are reused after that.

Checked Nov 30, 2026: this script rebuilt every cut from the private footage folder.

## Change the words

Edit the `text`, `size` and `at` (frame number, 30 a second) values in `overlay/cut-skate.json`, then run `build.sh` again. A pop or chime in `audio/cut-skate.json` and `audio/cut-skate-music.json` shares its `at` time with the line it lands on, so move both together. On-screen facts come only from `facts/`.

## Next

Port the type layer to a HyperFrames template (the-reveal) so the next reveal reel starts from `templates/`.
