# REVIEW: storybook-ink, Silent Disco demo (2026-12-11)

## Measured

- `npx hyperframes@0.10.2 check`: passed. Lint has 3 warnings (title, words and end card are nested in timeline elements; same as the Santa template). Layout, motion, contrast (7 of 7), craft and audio clean after fixes.
- Render: 1080x1920, 30 fps, 11.6 s, 1 min 24 s on 4 CPUs, no GPU.
- Tracking: the headphones track held across the shot's 151 px of camera move; checked on a frame sheet every 8 frames.

## Fixed during review

- First pass: the circle stayed put while the camera panned, so it landed on a different person by the end of the shot. Added `track.py` and `follow:`.
- The end card circle crossed through the time line and read as a strike-through. Flattened the circle and moved the time down.
- The last line was on screen 1.4 s. Now on from 9.4 s, over 2 s.

## Looked at, not measured

- Nobody has listened to the temp track at full volume; levels were checked by RMS only.
- The neon wall shot at `afterdark` glows hard. Lower `GLOW` if it reads muddy on a phone.
