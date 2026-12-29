/*
  motion-kit-lyric.js: lyric-video moves for Caldwell reels. Adds MK.lyric to motion-kit.js.

  The lesson, from a music-video reference Luke shared (Dec 29, 2026):
    - Words land when they're sung or on the beat, 1 word at a time, never as a block.
    - Each line gets its OWN move, and that move acts out what the line means.
      The same move on every line is what reads as "AI edited it".
    - The type belongs to the shot: it takes the scene's light and color, and it reacts
      when the scene reacts (lights pulse, lights go out, the camera pushes through).
    - Plain lines stay plain so the hero word can be loud.

  6 moves, all on the composition's GSAP timeline, all deterministic (no Math.random):
    MK.lyric.split(el)                     wraps words and letters in spans, returns { words, letters }
    MK.lyric.slice(tl, els, at, opts)      the word draws itself in scanline slices, top to bottom
    MK.lyric.sliceOut(tl, els, at, opts)   the slices thin out and the word squashes away
    MK.lyric.bulbs(tl, letters, at, opts)  letters switch on like bulbs, colored from the shot
    MK.lyric.pulse(tl, letters, at, opts)  a chase dip across lit letters, on a beat
    MK.lyric.lightsOut(tl, letters, at)    a chase off to unlit glass (music dropouts)
    MK.lyric.slam(tl, el, at, opts)        1 word hits on the drop: big to set, focus snaps in
    MK.lyric.nod(tl, els, times, opts)     words drop in from above, like a nod ("we know")
    MK.lyric.escape(tl, letters, at, opts) letters jump out of line, then fly up off frame
    MK.lyric.columns(tl, letters, at, opts) a word stacked as a column of letters drops in, top first

  Needs motion-kit.js (for MK.ease) and motion-kit-lyric.css. Load after motion-kit.js.
*/
(function () {
  const MK = window.MK;
  if (!MK) throw new Error("motion-kit-lyric.js needs motion-kit.js loaded first");
  const FRAME = 1 / 30;

  // Deterministic jitter in [-1, 1] from an index, so every render matches.
  function jit(i, salt) {
    const x = Math.sin((i + 1) * 12.9898 + (salt || 0) * 78.233) * 43758.5453;
    return (x - Math.floor(x)) * 2 - 1;
  }

  function toArray(els) {
    if (typeof els === "string") return Array.from(document.querySelectorAll(els));
    if (els instanceof Element) return [els];
    return Array.from(els);
  }

  // Wraps each word in .mk-w and each letter in .mk-l. Spaces stay real spaces between words.
  // Run it before building the timeline. Returns { words: [...], letters: [...] }.
  function split(el) {
    const text = el.textContent;
    el.textContent = "";
    const words = [];
    const letters = [];
    text.split(/(\s+)/).forEach(function (part) {
      if (!part) return;
      if (/^\s+$/.test(part)) {
        el.appendChild(document.createTextNode(" "));
        return;
      }
      const w = document.createElement("span");
      w.className = "mk-w";
      Array.from(part).forEach(function (ch) {
        const l = document.createElement("span");
        l.className = "mk-l";
        l.textContent = ch;
        w.appendChild(l);
        letters.push(l);
      });
      el.appendChild(w);
      words.push(w);
    });
    return { words: words, letters: letters };
  }

  // The word draws itself in horizontal slices: a top-to-bottom reveal while the slices
  // thicken until they close. Put .mk-slice on each element (it carries the stripe mask).
  // opts: { dur = 0.22, stagger = 0 } stagger offsets each element after the first.
  function slice(tl, els, at, opts) {
    const o = opts || {};
    const dur = o.dur || 0.22;
    toArray(els).forEach(function (el, i) {
      const t = at + i * (o.stagger || 0);
      tl.fromTo(
        el,
        { clipPath: "inset(0% 0% 100% 0%)", "--mk-s": "0px", autoAlpha: 1 },
        {
          clipPath: "inset(0% 0% 0% 0%)",
          duration: dur,
          ease: "power2.out",
          immediateRender: true,
        },
        t,
      );
      tl.to(el, { "--mk-s": "14px", duration: dur * 1.4, ease: "power1.in" }, t);
    });
  }

  // The reverse: slices thin to nothing while the word squashes a little and lifts.
  function sliceOut(tl, els, at, opts) {
    const o = opts || {};
    const dur = o.dur || 0.2;
    toArray(els).forEach(function (el, i) {
      const t = at + i * (o.stagger || 0);
      tl.to(el, { "--mk-s": "0px", scaleY: 0.82, y: -10, duration: dur, ease: "power2.in" }, t);
      tl.set(el, { autoAlpha: 0 }, t + dur);
    });
  }

  // Letters switch on like bulbs: on, a 1-frame stutter, on. Each letter takes a color
  // sampled from the shot (opts.colors, cycled). Put .mk-bulb on each letter.
  // opts: { colors, stagger = 0.045 }
  function bulbs(tl, letters, at, opts) {
    const o = opts || {};
    const colors = o.colors || ["#FFD9A0"];
    const st = o.stagger === undefined ? 0.045 : o.stagger;
    toArray(letters).forEach(function (l, i) {
      l.style.setProperty("--mk-c", colors[i % colors.length]);
      const t = at + i * st;
      tl.fromTo(
        l,
        { autoAlpha: 0, "--mk-on": 0 },
        { autoAlpha: 1, "--mk-on": 1, duration: FRAME, ease: "none", immediateRender: true },
        t,
      );
      tl.set(l, { "--mk-on": 0.15 }, t + 2 * FRAME);
      tl.set(l, { "--mk-on": 1 }, t + 3 * FRAME);
    });
  }

  // A chase dip across lit letters on a beat: each dims and comes back, one after another.
  function pulse(tl, letters, at, opts) {
    const o = opts || {};
    const st = o.stagger === undefined ? 0.035 : o.stagger;
    const low = o.low === undefined ? 0.3 : o.low;
    toArray(letters).forEach(function (l, i) {
      const t = at + i * st;
      tl.to(l, { "--mk-on": low, duration: 0.05, ease: "power1.in" }, t);
      tl.to(l, { "--mk-on": 1, duration: 0.2, ease: "power2.out" }, t + 0.05);
    });
  }

  // Lights out: a fast chase off, each letter flickers once and drops to unlit glass.
  // opts: { stagger = 0.03, hideAt } hideAt removes the unlit letters (usually the next cut).
  function lightsOut(tl, letters, at, opts) {
    const o = opts || {};
    const st = o.stagger === undefined ? 0.03 : o.stagger;
    const ls = toArray(letters);
    ls.forEach(function (l, i) {
      const t = at + i * st;
      tl.set(l, { "--mk-on": 0.25 }, t);
      tl.set(l, { "--mk-on": 0.8 }, t + FRAME);
      tl.set(l, { "--mk-on": 0 }, t + 2 * FRAME);
    });
    if (o.hideAt) tl.set(ls, { autoAlpha: 0 }, o.hideAt);
  }

  // 1 word hits on the drop: starts big and soft, lands sharp with a small spring.
  // Transform-only, so it can carry data-hf-motion-blur.
  function slam(tl, el, at, opts) {
    const o = opts || {};
    const from = o.from || 1.3;
    tl.fromTo(
      el,
      { autoAlpha: 0 },
      { autoAlpha: 1, duration: 2 * FRAME, ease: "none", immediateRender: true },
      at,
    );
    tl.fromTo(
      el,
      { scale: from },
      { scale: 1, duration: o.dur || 0.5, ease: MK.ease.settle, immediateRender: true },
      at,
    );
    tl.fromTo(
      el,
      { filter: "blur(10px)" },
      { filter: "blur(0px)", duration: 0.18, ease: "power2.out", immediateRender: true },
      at,
    );
  }

  // Words drop in from above and settle: a nod. times = 1 time per word (beats or sung syllables).
  function nod(tl, els, times, opts) {
    const o = opts || {};
    const drop = o.drop || 64;
    toArray(els).forEach(function (el, i) {
      const t = times[i];
      tl.fromTo(
        el,
        { autoAlpha: 0 },
        { autoAlpha: 1, duration: 2 * FRAME, ease: "none", immediateRender: true },
        t,
      );
      tl.fromTo(
        el,
        { y: -drop },
        { y: 0, duration: 0.42, ease: MK.ease.settle, immediateRender: true },
        t,
      );
      tl.fromTo(
        el,
        { filter: "blur(8px)" },
        { filter: "blur(0px)", duration: 0.16, ease: "power2.out", immediateRender: true },
        t,
      );
    });
  }

  // Letters jump out of line (each to its own height and tilt), hold a beat, then fly up off
  // frame one after another, stretched and soft like real motion blur.
  // opts: { hold = 0.16, rise = 1300, stagger = 0.022 }
  function escape(tl, letters, at, opts) {
    const o = opts || {};
    const hold = o.hold === undefined ? 0.16 : o.hold;
    const rise = o.rise || 1300;
    const st = o.stagger === undefined ? 0.022 : o.stagger;
    const ls = toArray(letters);
    ls.forEach(function (l, i) {
      tl.to(
        l,
        { y: jit(i, 1) * 34, rotation: jit(i, 2) * 7, duration: 0.18, ease: MK.ease.pop },
        at + i * 0.012,
      );
      const t = at + hold + i * st;
      tl.to(
        l,
        { y: -rise, scaleY: 1.7, filter: "blur(7px)", duration: 0.34, ease: "power3.in" },
        t,
      );
      tl.set(l, { autoAlpha: 0 }, t + 0.34);
    });
  }

  // A word as a column of letters (put the column's letters in a vertical stack), dropping
  // in top first, each with a small bounce. The reference framed its hero object with 2.
  function columns(tl, letters, at, opts) {
    const o = opts || {};
    const st = o.stagger === undefined ? 0.06 : o.stagger;
    toArray(letters).forEach(function (l, i) {
      const t = at + i * st;
      tl.fromTo(
        l,
        { autoAlpha: 0, y: -70 },
        { autoAlpha: 1, y: 0, duration: 0.36, ease: MK.ease.pop, immediateRender: true },
        t,
      );
    });
  }

  MK.lyric = {
    split: split,
    slice: slice,
    sliceOut: sliceOut,
    bulbs: bulbs,
    pulse: pulse,
    lightsOut: lightsOut,
    slam: slam,
    nod: nod,
    escape: escape,
    columns: columns,
  };
})();
