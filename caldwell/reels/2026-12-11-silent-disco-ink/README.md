# Silent Disco ink demo (2026-12-11)

A demo of the 3 new tools and the storybook-ink template, on the 2026 Silent Disco recap footage. 11.6 s, 24 beats at 124 BPM, temp music.

- Shot 1: drone over the lit town, `ramp.py whoosh-land` so the move lands slow on the drop.
- Shots 2 to 4: trimmed on the beat. Ink circle and label on the headphones, tracked. Ink label and arrow on the DJ booth, tracked. Big words with an ink underline.
- Shot 5: neon ribbon wall, `ramp.py slam` into the end card.
- Every shot: `look.sh afterdark`.
- End card: the winter two-tone blue ICP logo card, the date in an ink circle in brand blue.

Rebuild: `./prep.sh "/path/to/Silent Disco Recap.mp4"`, put the logo card at `assets/icp-endcard.png`, then `npx hyperframes@0.10.2 render --output renders/ink-demo.mp4`.

Open: the time line on the end card (5 to 9:30 PM) is from the 2027 plan, and the live event page still showed 2026 on Dec 8. Confirm before any version of this posts. The render in project files used the event's kit tagline on shot 4; this public copy uses a placeholder line.
