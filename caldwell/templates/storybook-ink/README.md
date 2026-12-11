# storybook-ink: a hand-drawn ink layer over real footage

The look: real plaza footage, and on top of it marks that look drawn by hand. A circle around the headphones, an arrow, a word in script, sparkles on the title. Each mark draws itself on like a pen, then "boils" (re-poses between 3 hand-drawn versions 12 times a second, like cel animation). Marks can ride a tracked point, so the circle stays on the person when the camera moves.

Why this one: it is the handmade, human layer that 2026 to 2027 audiences reward as AI-made video fills the feed, it reads with the sound off, and it scales from gentle (cream ink, a few sparkles on a Hallmark shot) to loud (neon ink on Silent Disco). See the research doc in project files for the evidence.

## Files

- `index.html`: the composition. Filled as the Silent Disco demo; swap shots, words and marks.
- `ink.js`: the ink library. `Ink.create(svg, { color, width, glow })`, then `circle`, `arrow`, `underline`, `sparkle`, `squiggle`, `snowflake`, `label`, and `attach(tl)` once at the end.
- `tracks/`: point tracks from `../../tools/track.py` for the demo clips. Make new ones for new footage.
- `fonts/`: Jost 700 (a Futura-style face for titles) and Satisfy (the script face in the ICP brand guide), both SIL Open Font License.

## Rules that keep it fun, not kitschy

1. 3 ink moments per reel at most. Each one points at a person or a feeling, never at nothing.
2. 1 ink color per reel. ICP Hallmark reels: cream or white, no glow. Night events: white with a neon glow.
3. Marks land on the beat and leave on the cut (`until`). Nothing hangs over the next shot.
4. Labels are 2 to 5 words, in the plaza's voice, written on in 0.4 to 0.5 s.
5. Track any mark that sits on a person (`tools/track.py`). An untracked circle drifting off a face reads as a mistake.
6. Words follow the house rules: facts only from `facts/`, inside the safe band, readable on a phone.
7. Honor the brand kit: logo, colors, type. The look itself is built here, in code, not from a template tool. Show a new look as a real render and frame sheet before it ships.
8. Every reel opens or closes on the designer's logo intro. The demo's static logo card is a stand-in until that file is in `assets/`.

## Make one

1. Copy this folder to `reels/<date>-<slug>/`.
2. Prep the selects into `assets/s1.mp4` to `assets/s5.mp4` (see the demo's `prep.sh`): trim or `ramp.py`, then `look.sh`.
3. Track the shots that get marks: `python3 -I ../../tools/track.py assets/s2.mp4 tracks/s2.js --name s2 --x 615 --y 865 --at 1.1` (the point where you place the mark, at that second of the clip).
4. Change the TITLE, SHOT and END CARD blocks in `index.html`. Put the end card PNG in `assets/`.
5. `npx hyperframes@0.10.2 check`, then render.
