# nye-first-morning

ICP New Year's reel template, 15 s at 120 BPM, built Dec 28, 2026. Plug and play: raw clips in, the picker fills 15 slots, the song lines itself up, 1 render.

Story: dinner downtown, the ice, the crowd, 3-2-1, the hug at midnight on the song's drop, 4 loud cuts, then the song stops dead on the empty rink at sunrise ("THE FIRST MORNING OF 2027. START IT ON THE ICE."), logo end card. Night clips are graded `afterdark` (crushed blacks, glowing lights), the sunrise `hallmark`. Type is Inter Display Black caps, white with an ICP-blue block shadow (the look approved Dec 21), rising out of masks from the motion kit.

## The 4 commands

```bash
python3 scripts/pick.py scan ~/Downloads/nye-2026/raw pick   # score every half second, sort by the clock, fill the slots
python3 scripts/pick.py set pick 4=57 10=88@12.5              # swap picks by moment number (optional @in-point)
python3 scripts/load.py pick                                  # cut, crop, grade every pick into assets/
python3 scripts/build.py && npx hyperframes render -o renders/nye.mp4
```

`build.py --natural` writes the natural-sound master (no song) for music added in the app.

## Files

| File | Holds |
|---|---|
| `pack.json` | Every word (3 hooks, 3-2-1, midnight line, turn, end card), the 15 slots in beats, the song file. Edit this, not index.html |
| `scripts/pick.py` | The picker: clock sort (night, countdown, midnight, plate), scores (sharp, light, faces, steady, loud, color), boards |
| `scripts/load.py` | Picks into slots: 1080x1920, 30 fps, face-centered crop for landscape, PQ HDR tone-map (HLG passes through), half-strength white balance when a clip has a strong cast, look.sh grade, natural sound, tagged bt709 |
| `scripts/build.py` | Beat grid from the song (BPM + drop), song trimmed to stop dead on the sunrise, writes index.html from `scripts/page.html` |
| `scripts/make-placeholders.py` | Labeled cards for empty slots |
| `scripts/look.sh` | Grade (copy of caldwell/tools/look.sh, plus SATK and HALK overrides) |
| `scripts/yunet.onnx` | The YuNet face model. Not in git (this repo sends .onnx to LFS): copy it from caldwell-reels/tools or opencv_zoo |
| `motion-kit.*`, `motion-blur.js`, `gsap.min.js`, `fonts/` | From templates/motion-kit, plus Inter Display Black (OFL, subset to Latin as woff2) |
| Run sheet and Suno prompt | Kept with the team's private files, not in this repo |

Video stays out of git: `assets/`, `pick/` and `renders/` are ignored.

## Picker rules
- Clock time comes from each file's own tag (`com.apple.quicktime.creationdate`, else `creation_time`), read as Mountain time. Before 11:58:30 PM = night, to midnight = countdown, 12:00 to 12:20 AM = midnight, 6 AM to 3 PM = the sunrise plate. No tag = judged by picture only.
- The hug is the loudest face moment in the first minute after midnight. The hook is the best face of the night. The countdown runs in clock order.
- 1 clip per slot first; then a 2nd moment 3 s away in the same clip; whips and swings (steady under 0.35) are skipped unless nothing else is left.
- The first 0.5 s and last 1 s of each clip are skipped (the thumb on the button, the phone coming down).

## Built and tested (Dec 28, 2026)
- Placeholder render and a stand-in render from 25 old event clips with fake clock tags: `hyperframes lint` 0 errors, `hyperframes check` 0 errors.
- Real iPhone night footage (7 plaza clips) on a 2-core Mac VM: scan 22 s, load 14 slots about 105 s (run it in 2 halves when each call has a 3-minute cap), cloud render 1 m 54 s.
- Grade: `afterdark` came out yellow and hazy on warm plaza light, so `pack.gradeKnobs.afterdark` softens it (GLOW 0.25, SATK 1.05 saturation, HALK 1:1:1.04 neutral halation, GRAIN 4). `look.sh` reads SATK and HALK as overrides.
- Song: a synthetic 124 BPM test track read as 124.00 BPM, drop found within 0.03 s.
- Any slot tagged HDR pushes the whole render into the slow HDR pipeline, so every cut is tagged bt709.
