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
