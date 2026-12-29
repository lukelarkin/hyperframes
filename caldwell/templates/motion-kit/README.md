# motion-kit

The After Effects polish layer for Caldwell reels. Built Dec 17, 2026 as R&D, packaged Dec 21, 2026 so every reel can use it.

The tell that makes an edit look like Canva is the motion: stock fades and scales, no motion blur, graphics that don't sit in the shot. This kit fixes the motion. The film look (grade, glow, grain) comes from `caldwell/tools/look.sh`, applied to clips before they come in.

## The 4 moves

Plus the lyric moves below, for captions that act out the words.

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

## Lyric moves (`motion-kit-lyric.js`)

Added Dec 29, 2026 from a music-video reference: captions that act out the words instead of sitting on top of the shot. Load `motion-kit-lyric.js` after `motion-kit.js` and link `motion-kit-lyric.css`.

The 4 lessons it encodes:

1. **Words land when they're sung or on the beat**, 1 word at a time, never as a block.
2. **Each line gets its own move, and the move acts out the line.** The same move on every line is what reads as "AI edited it".
3. **The type belongs to the shot.** It takes the scene's light and color, and it reacts when the scene reacts: lights pulse, lights go out, the camera pushes through.
4. **Plain lines stay plain**, so the hero word can be loud. 1 hero word per line.

| Call                                    | What it does                                                                | Fits a line like                        |
| --------------------------------------- | --------------------------------------------------------------------------- | --------------------------------------- |
| `MK.lyric.split(el)`                    | Wraps words in `.mk-w` and letters in `.mk-l`; returns `{ words, letters }` | (setup)                                 |
| `MK.lyric.slice(tl, els, at)`           | The word draws itself in scanline slices, top to bottom                     | plain lines, word by word               |
| `MK.lyric.sliceOut(tl, els, at)`        | Slices thin out, the word squashes and lifts away                           | plain exits                             |
| `MK.lyric.bulbs(tl, letters, at, opts)` | Letters switch on like bulbs, each in a color read off the shot             | LIGHTS, GLOW, TONIGHT, ribbon nights    |
| `MK.lyric.pulse(tl, letters, at)`       | A chase dip across lit letters on a beat                                    | the beats after a bulb word             |
| `MK.lyric.lightsOut(tl, letters, at)`   | A chase off to unlit glass                                                  | a music dropout, "the night's over"     |
| `MK.lyric.slam(tl, el, at)`             | Big and soft to sharp, with a small spring                                  | 1 word on the drop                      |
| `MK.lyric.nod(tl, els, times)`          | Words drop in from above and settle                                         | "we know", "of course", "yep"           |
| `MK.lyric.escape(tl, letters, at)`      | Letters jump out of line, then fly up off frame                             | the last line before the end card       |
| `MK.lyric.columns(tl, letters, at)`     | A stacked column of letters drops in, top first                             | a name framing the hero on 1 or 2 sides |

Markup: `.mk-slice` on any element `slice` draws; `.mk-bulb` on each letter `bulbs` lights. Bulb colors come from the shot, not the brand palette: sample 3 to 5 light colors off the frame.

Lyric rules:

- At most 1 loud move per line, and never the same loud move twice in a reel.
- Keep to the reel's 1 typeface. Weight and size do the shouting.
- A move that doesn't act out its words is decoration. Use `slice` or `maskType` instead.
- Timing: use the song's beat map (`caldwell/tools/beatmap.py` in project files) or, when the track has vocals, word times from a transcript.
- The scene reacts with the type: pulse the shot's brightness on a bulb chase, dim it on `lightsOut`, push the camera on `escape`.
- Hold rules still apply: about 0.5 s plus 0.3 s a word before a line leaves.

### Lyric build notes

- A bulb's halo color fades with `--mk-on`. A 0 px text-shadow paints a solid colored copy of the letter, so an "off" bulb looked lit until the halo faded too.
- GSAP reads `filter: none` as all zeros: a tween from it to `brightness(2)` starts black. Set the full filter list at 0 first (`filter: "blur(0px) brightness(1)"`) and keep the same function order in every tween.
- Don't put `data-hf-motion-blur` on a block whose letters `escape` or `split` moves: the blur copies are cloned at attach and won't follow the letters. Escape fakes its blur with `scaleY` and a filter blur.
- Centered rows: add about 56 px of right padding so wide words clear the TikTok right rail.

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

| File                           | Holds                                                                                                                                                                   |
| ------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `motion-kit.js`                | `window.MK`: springs, feels, `maskType`, `seam`, `chat`, `bubblePath`                                                                                                   |
| `motion-kit.css`               | Fonts, type, glow, chat bubbles, stamp, tapback                                                                                                                         |
| `motion-kit-lyric.js` / `.css` | `MK.lyric`: split, slice, bulbs, pulse, lightsOut, slam, nod, escape, columns                                                                                           |
| `motion-blur.js`               | HyperFrames registry `motion-blur` component (shutter sampling)                                                                                                         |
| `gsap.min.js`                  | GSAP 3, local so renders need no network                                                                                                                                |
| `fonts/`                       | Jost 700 (stand-in for Futura/Nexa), Inter 400/500/600 (stand-in for SF Pro), Playfair Display 700/900/500 italic and Courier Prime 700 (DC article look), OFL licenses |
| `index.html`                   | 5 s example                                                                                                                                                             |

Inter stands in for SF Pro: Apple's SF Pro license reads as mock-ups only (INFERRED, not legal advice).
