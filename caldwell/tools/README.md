# tools: the After Effects finishing moves, as scripts

Each tool does one job a motion editor would do in After Effects, runs from the command line, and gives the same frames every time. Video stays out of git: run these on clips in a reel's `assets/` folder.

| Tool                        | AE equivalent                                         | What it does                                                                                                                                                                                                                                                                                                                                                 |
| --------------------------- | ----------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `look.sh IN OUT PRESET`     | Lumetri + Deep Glow + Halation + Add Grain + Vignette | One pass: grade, bloom on the lights (tight core and wide haze), warm halation, film grain, vignette. Presets: `hallmark` (ICP default: bright, warm, glowing string lights), `afterdark` (Silent Disco, Beer Fest, Reindeer Games at night: deep blacks, lights that glow), `clean` (daytime shops and food). Knobs: `GLOW`, `GAIN`, `GRAIN`, `VIG`, `CRF`. |
| `ramp.py SRC OUT ...`       | Time Remap + Frame Blending                           | Speed ramp that fits a source window into an exact length, so the hit lands on a beat. Shapes: `whoosh-land`, `slam`, `punch`, `linear`, `custom`. Fast parts get shutter blur, slow parts blend frames. `--vertical` crops 16:9 to 9:16.                                                                                                                    |
| `track.py CLIP OUT.js ...`  | Track Motion + attach to a null                       | Follows one point (headphones, a face, a sign) through a clip with optical flow and writes the path for the ink layer (`follow:` in `ink.js`).                                                                                                                                                                                                               |
| `temp_music.py OUT.wav ...` | (scratch track)                                       | Synthesized temp music on a beat grid, so a draft can be felt before the real song is in. Placeholder only.                                                                                                                                                                                                                                                  |

## Order of work

1. Trim selects to the beat grid (`ffmpeg -ss ... -t ...`), or squeeze them with `ramp.py`.
2. `look.sh` on every select. Grade clips, never the finished render (that would tint the type and the logo).
3. `track.py` on any shot that gets an ink mark stuck to a person.
4. Build the composition from a template, `npx hyperframes@0.10.2 check`, render.

## Needs

ffmpeg, Python 3 with numpy, and opencv-python-headless for `track.py`. Run Python tools with `python3 -I` when the clips came from elsewhere.

## Speed

On 4 cloud CPUs: `look.sh` about 5x real time for 1080x1920, `ramp.py` about 3x, `track.py` about 1 s a clip. An Apple silicon Mac is faster.
