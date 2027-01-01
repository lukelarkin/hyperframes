# motion-kit

The After Effects polish layer for Caldwell reels. Built Dec 17, 2026 as R&D, packaged Dec 21, 2026 so every reel can use it.

The tell that makes an edit look like Canva is the motion: stock fades and scales, no motion blur, graphics that don't sit in the shot. This kit fixes the motion. The film look (grade, glow, grain) comes from `caldwell/tools/look.sh`, applied to clips before they come in.

## The 4 moves

| #   | Move                        | Call                                                   | What it does                                                                                                                                                |
| --- | --------------------------- | ------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Spring motion + motion blur | `MK.ease.pop / settle / gentle`, `data-hf-motion-blur` | Damped-spring eases (1 overshoot, then settle) and AE-style shutter blur on anything that moves                                                             |
| 2   | Masked kinetic type         | `MK.maskType(tl, lines, opts)`                         | Each line rises out of its own mask (an AE track matte), settles from 112% scale, the block drifts, lines leave upward                                      |
| 3   | Velocity-matched seam       | `MK.seam(tl, outSel, inSel, at, opts)`                 | Outgoing shot zooms and pulls focus, the incoming shot mirrors it, the cut lands at peak blur                                                               |
| 4   | Real message thread         | `MK.chat(tl, layer, opts)`                             | Measured bubbles with tails, frosted received bubble, typing dots, time stamp, Delivered, a tapback. Newest message sits at the anchor, older ones slide up |

## Two feels

| Feel       | Use for                                 | Type spring                           | Seam                                                 |
| ---------- | --------------------------------------- | ------------------------------------- | ---------------------------------------------------- |
| `hallmark` | ICP default, "slow down and enjoy"      | `gentle`, about 0.5% overshoot, 0.9 s | slow focus dissolve, 0.3 s out, 0.5 s in, 14 px blur |
| `night`    | Silent Disco, Beer Fest, Reindeer Games | `settle`, about 2%, 0.66 s            | fast zoom-blur, 0.16 s out, 0.34 s in, 22 px blur    |

`pop` (about 7%) is for chat bubbles, stickers and badges only.

## Use it in a reel

1. Copy this folder to `reels/<YYYY-MM-DD>-<slug>/` (or copy `motion-kit.js`, `motion-kit.css`, `motion-blur.js`, `gsap.min.js` and `fonts/` next to an existing reel's `index.html`).
2. Grade the selects first: `caldwell/tools/look.sh IN OUT hallmark|afterdark|clean`. Put them in `assets/` (git ignores it).
3. Set `FEEL` in the script. The glow class follows it.
4. Load order: `gsap.min.js`, `motion-kit.js`, your timeline script, `motion-blur.js` last.
5. `npx hyperframes lint`, `npx hyperframes check`, look at stills, then render once.

The example `index.html` is 5 s: `assets/shotA.mp4` (title over people), seam at 2.4 s, `assets/shotB.mp4` (message thread). With no footage yet, run `caldwell/scripts/make-test-clips.sh <this folder>` and copy 2 of the test clips to those names.

### Calls

```js
MK.maskType(tl, ["#t1", "#t2"], { at: 0.12, feel: FEEL, holdUntil: 2.4, box: "#title" });
MK.seam(tl, "#shot1", "#shot2", 2.4, { feel: FEEL });
MK.chat(tl, document.getElementById("chat"), {
  anchor: 1170, // y of the newest bubble's bottom; keep words above 1248
  stamp: "Today 6:42 PM", // "" for none
  messages: [
    { side: "recv", text: "wait what’s a silent disco", at: 3.5, dots: 0.84 },
    { side: "sent", text: "you skate in glowing headphones", at: 3.98 },
  ],
  tapback: { at: 4.42, on: 1 }, // index of the message it lands on
});
```

Type markup: `.mk-type` block, 1 `.mk-mask` per line, a `.mk-line` inside it with `data-hf-motion-blur='{"samplesPerFrame": 24}'`.

## Rules

- 1 seam per reel, on the strongest cut. Hard cuts on the beat everywhere else (house rule 10: 1 transition family, 1 type style).
- Chat is 1 format among several, for story reels. Not every reel.
- Words stay in the Instagram safe band: below 288 px and above 1248 px down. Text never touches the subject; check across the whole move.
- Night frames: white type with the night glow. Bright or snowy frames: ICP blue type with a white halo.
- No boxes, drop-shadow cards, icons or ink overlays on top. Let the footage carry the frame.
- No whip pans or swinging shots under a seam.
- For an After Effects handoff: render `--format mov` (ProRes 4444 with alpha) or `--format png-sequence`.

## Build notes (each one cost a render to learn)

- `.mk-mask` must stay `position: relative`. Motion blur copies are absolutely positioned; without it they escape the mask and the title shows before it rises.
- Glow is a `filter: drop-shadow` on the type block, outside the masks. A `text-shadow` on the line gets clipped by the mask into a visible box while it moves.
- On a motion-blurred element animate transforms only (x, y, scale, rotation). The blur copies are clones made at attach, so a letter-spacing or color tween won't match them.
- No motion blur on `backdrop-filter` bubbles. The chat uses springs only.
- `maskType` uses `fromTo` with `immediateRender` so the hidden state holds on the sub-frame seeks motion blur makes near frame 0.
- `hyperframes lint` warns `timer_in_composition` on `motion-blur.js`. That is its load-time poll for the timeline; it finishes before the render seeks.

## Files

| File             | Holds                                                                                      |
| ---------------- | ------------------------------------------------------------------------------------------ |
| `motion-kit.js`  | `window.MK`: springs, feels, `maskType`, `seam`, `chat`, `bubblePath`                      |
| `motion-kit.css` | Fonts, type, glow, chat bubbles, stamp, tapback                                            |
| `motion-blur.js` | HyperFrames registry `motion-blur` component (shutter sampling)                            |
| `gsap.min.js`    | GSAP 3, local so renders need no network                                                   |
| `fonts/`         | Jost 700 (stand-in for Futura/Nexa), Inter 400/500/600 (stand-in for SF Pro), OFL licenses |
| `index.html`     | 5 s example                                                                                |

Inter stands in for SF Pro: Apple's SF Pro license reads as mock-ups only (INFERRED, not legal advice).

## Ice look (`motion-kit-ice.js`)

Added Dec 31, 2026 from the designer's skate lessons video. The marketing manager wants it as the ice skating look; summer and fall get their own colors. Load `motion-kit-ice.js` after `motion-kit.js` and link `motion-kit-ice.css`. Put `class="ice-look" data-season="winter"` on `#root` (`summer` and `fall` hold placeholder colors until the designer's event kits set them). Working example: `templates/ice-look/`.

| Call                           | What it does                                                                                                                                                               |
| ------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `MK.ice.nameTag(tl, el, opts)` | Newscast pop-out. Outline traces, accent fill wipes in behind a white cursor block, then wipes off to leave ink type on a soft white halo. `{ at, out, speed, maxWidth }`  |
| `MK.ice.signUp(tl, el, opts)`  | Logo badge, heavy caps headline, search-style URL pill. Slides in sideways; add `data-hf-motion-blur` for the smear. `{ at, out }`                                         |
| `MK.ice.verdict(tl, el, opts)` | Full-frame green or red tint with a see-through check or X disc. `.ice-verdict.yes` or `.no`. `{ at, dur, x, y }`                                                          |
| `MK.ice.card(tl, el, opts)`    | Frosted info card: accent header, ink day pills, date dots that pop 1 by 1, price pill, URL pill. `{ at, out }`                                                            |
| `MK.ice.behind(tl, el, opts)`  | Headline behind the skater. Layer order: plate video, `.ice-head`, then `.ice-fg` holding the cut-out of the same clip. `{ at, out }`                                      |
| `MK.ice.pair(tl, el, opts)`    | Caps + script title. Logo fades up, caps land word by word from a blur, the script wipes on, slow push, zoom-through exit. `{ at, out, exit: "zoom" or "fade", maxWidth }` |
| `MK.ice.addSearchIcons()`      | Puts the magnifier in every `.ice-url` pill                                                                                                                                |

Timing of the name tag is read frame by frame off the designer's After Effects card: in 1.5 s (outline 0.42, fill 0.75, wipe-off 0.33), out 1.65 s. `speed: 1.3` fits 10 to 15 s reels.

Make the cut-out for `.ice-behind` with `npx hyperframes remove-background plate.mp4 -o plate_fg.webm --quality best`. Cut the plate first and run it on that exact file, so both have the same frames. Place the words so the skater covers part of 1 letter, never a whole word.

Fonts: the designer works in Proxima Nova (licensed). Montserrat (OFL) stands in, and Playfair Display Black Italic stands in for his italic numerals, so every machine renders the same frames. Colors (sampled from his files): accent `#58D8F4`, ink `#191919`, white.

His own placement puts the name tag and sign-up bar 1350 to 1580 px down, under the Instagram and TikTok caption. The kit's example keeps the same look inside the safe band in `DESIGN.md`.

### Caps + script pair (`MK.ice.pair`)

Added Jan 1, 2027 from the designer's Who's Who on the Ice opener and its landscape cover. Working example: `templates/ice-pair/` (6 s proof, plus `cover.html` for still covers).

- Words: caps name the thing in 1 or 2 words (`WHO'S WHO`, `SKATE NIGHTS`). The script is a short lowercase phrase under it (`on the ice`). Never a whole sentence in script, never script above the caps.
- Build: heavy condensed white caps fading to cool grey at the feet, soft dark drop shadow. Thin sky-blue italic (`--ice-script`, `#00B4FA` sampled) set about as wide as the caps, starting a little in from the left, laid IN FRONT across the caps' feet so only its tall letters and i dots cross into them. Logo (optional) sits just above and tucks under the caps.
- Timing read off his title at 60 fps: logo up, caps words 0.13 s apart from a blur, script wiped on left to right in about 0.35 s, the lockup creeps forward through the hold, then zooms past the camera into the cut (about 0.4 s). Aim the exit so it lands on the cut.
- Cover: `.ice-pair.tilt` climbs the pair in perspective, like his landscape cover. Stills only (GSAP would overwrite the 3D transform). Render: `node render-covers.cjs` in the template folder.
- Fonts: his caps read as Impact-like, his script as a Garamond or Minion-like italic (both INFERRED from frames, no font data in the files). Anton and EB Garamond Medium Italic (OFL) stand in.
- Placement: his title sits mid-frame and wider (about 870 of 1080 px). Ours is 730 px wide inside the safe band, so the push still clears the TikTok rail.
- Contrast: sky blue on bright ice measures 1.4 to 2:1 in `check`, and "ice" measures against the white caps it overlaps. His title reads the same. A navy glow helps it read; put the pair over the darker part of the shot.
