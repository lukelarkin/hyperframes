/*
  motion-kit.js: the After Effects polish layer for Caldwell reels.

  4 moves, all driven by the composition's GSAP timeline, all deterministic:
    1. MK.ease.*      damped-spring eases (1 overshoot, then settle). Use them for every move.
    2. MK.maskType    lines rise out of their own masks (an AE track matte), then drift.
    3. MK.seam        a velocity-matched cut: zoom + focus pull out, the mirror in.
    4. MK.chat        a true-to-life message thread: measured bubbles with tails, frosted glass,
                      typing dots, a Delivered receipt and a tapback.
  Motion blur comes from motion-blur.js (put data-hf-motion-blur on the element that moves).

  Feels:
    "hallmark" ICP default, "slow down and enjoy": soft spring (about 1% overshoot), slow focus dissolve.
    "night"    Silent Disco, Beer Fest, Reindeer Games: livelier spring (about 7%), fast zoom-blur seam.

  Load order in a composition: gsap.min.js, motion-kit.js, your timeline script, motion-blur.js last.
*/
(function () {
  // Damped spring as a GSAP ease. zeta < 1 overshoots once, omega sets how fast it settles.
  // At p = 1 it returns exactly 1, so every move lands on its value.
  function spring(zeta, omega) {
    const wd = omega * Math.sqrt(1 - zeta * zeta);
    const k = (zeta * omega) / wd;
    return function (p) {
      if (p >= 1) return 1;
      if (p <= 0) return 0;
      return 1 - Math.exp(-zeta * omega * p) * (Math.cos(wd * p) + k * Math.sin(wd * p));
    };
  }

  const ease = {
    pop: spring(0.62, 13), // about 7% overshoot: chat bubbles, stickers, badges
    settle: spring(0.78, 11), // about 2%: type and slides on night reels
    gentle: spring(0.88, 10), // about 0.5%: ICP Hallmark default
  };

  const FEELS = {
    hallmark: {
      type: ease.gentle,
      typeDur: 0.9,
      typeStagger: 0.16,
      drift: 0.025,
      seamOut: 0.3,
      seamIn: 0.5,
      seamScale: 1.06,
      seamBlur: 14,
      seamLift: 1.12,
    },
    night: {
      type: ease.settle,
      typeDur: 0.66,
      typeStagger: 0.12,
      drift: 0.035,
      seamOut: 0.16,
      seamIn: 0.34,
      seamScale: 1.16,
      seamBlur: 22,
      seamLift: 1.25,
    },
  };

  function feelOf(name) {
    return FEELS[name] || FEELS.hallmark;
  }

  // 2. Masked kinetic type. lines: selectors of .mk-line elements, each inside a .mk-mask.
  // opts: { at, feel, holdUntil, exit: true|false, box } box = the wrapper that drifts.
  function maskType(tl, lines, opts) {
    const f = feelOf(opts.feel);
    const at = opts.at || 0;
    lines.forEach(function (sel, i) {
      const t = at + i * f.typeStagger;
      // fromTo, not set + to: the from state must hold on every frame before t, including the
      // sub-frame seeks motion-blur.js makes around frame 0.
      tl.fromTo(
        sel,
        { yPercent: 115 },
        { yPercent: 0, duration: f.typeDur, ease: f.type, immediateRender: true },
        t,
      );
      tl.fromTo(
        sel,
        { scale: 1.12 },
        { scale: 1, duration: f.typeDur + 0.3, ease: "expo.out", immediateRender: true },
        t,
      );
    });
    const end = opts.holdUntil;
    if (opts.box && end) {
      tl.set(opts.box, { scale: 1, transformOrigin: "50% 50%" }, 0);
      tl.to(opts.box, { scale: 1 + f.drift, duration: end - at, ease: "none" }, at);
    }
    if (opts.exit !== false && end) {
      lines.forEach(function (sel, i) {
        tl.to(sel, { yPercent: -120, duration: 0.2, ease: "power3.in" }, end - 0.24 + i * 0.04);
      });
    }
    // Gone means gone: hide the lines once they leave, so nothing parked in a mask
    // reads as text under the next layer.
    if (end) tl.set(lines, { autoAlpha: 0 }, end + 0.02);
  }

  // 3. Velocity-matched seam between 2 shot wrappers. at = the cut frame (second).
  function seam(tl, outSel, inSel, at, opts) {
    const f = feelOf(opts && opts.feel);
    const rest = "blur(0px) brightness(1)";
    const peak = "blur(" + f.seamBlur + "px) brightness(" + f.seamLift + ")";
    tl.set(outSel, { scale: 1, filter: rest }, 0);
    tl.to(
      outSel,
      { scale: f.seamScale, filter: peak, duration: f.seamOut, ease: "power3.in" },
      at - f.seamOut,
    );
    tl.set(inSel, { scale: f.seamScale, filter: peak }, 0);
    tl.to(inSel, { scale: 1, filter: rest, duration: f.seamIn, ease: "power3.out" }, at);
  }

  // iMessage bubble outline with its tail. w,h = body size, side = "sent" | "recv".
  const TAIL = 16;
  function bubblePath(w, h, side) {
    const r = Math.min(46, h / 2);
    const e = TAIL;
    const X = function (x) {
      return side === "sent" ? x : w + e - x;
    };
    const sw = side === "sent" ? 1 : 0;
    return [
      "M",
      X(r),
      0,
      "H",
      X(w - r),
      "A",
      r,
      r,
      0,
      0,
      sw,
      X(w),
      r,
      "V",
      h - 20,
      "C",
      X(w),
      h - 7,
      X(w + 5),
      h - 1,
      X(w + e),
      h,
      "C",
      X(w + e - 11),
      h + 1.5,
      X(w - 6),
      h - 1,
      X(w - 13),
      h - 5,
      "C",
      X(w - 22),
      h - 0.5,
      X(w - 32),
      h,
      X(w - r),
      h,
      "H",
      X(r),
      "A",
      r,
      r,
      0,
      0,
      sw,
      X(0),
      h - r,
      "V",
      r,
      "A",
      r,
      r,
      0,
      0,
      sw,
      X(r),
      0,
      "Z",
    ].join(" ");
  }

  function el(tag, cls, parent) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (parent) parent.appendChild(n);
    return n;
  }

  function bubble(layer, side, text) {
    const b = el("div", "mk-bub " + side, layer);
    const fill = el("div", "mk-fill", b);
    const txt = el("div", "mk-txt", b);
    txt.textContent = text;
    const w = Math.ceil(txt.offsetWidth);
    const h = Math.ceil(txt.offsetHeight);
    b.style.width = w + TAIL + "px";
    b.style.height = h + 2 + "px";
    txt.style.left = (side === "sent" ? 0 : TAIL) + "px";
    fill.style.clipPath = "path('" + bubblePath(w, h, side) + "')";
    return { node: b, w: w + TAIL, h: h, side: side };
  }

  function dotsBubble(layer) {
    const b = el("div", "mk-bub recv", layer);
    const fill = el("div", "mk-fill", b);
    const w = 152;
    const h = 100;
    b.style.width = w + TAIL + "px";
    b.style.height = h + 2 + "px";
    fill.style.clipPath = "path('" + bubblePath(w, h, "recv") + "')";
    const dots = [0, 1, 2].map(function (i) {
      const d = el("div", "mk-dot", b);
      d.style.left = TAIL + 38 + i * 32 + "px";
      return d;
    });
    return { node: b, dots: dots, w: w + TAIL, h: h, side: "recv" };
  }

  const HEART =
    '<svg width="48" height="44" viewBox="0 0 24 22"><path fill="#ff2d55" d="M12 21.4 10.6 20C5.4 15.4 2 12.3 2 8.5 2 5.4 4.4 3 7.5 3c1.7 0 3.4.8 4.5 2.1C13.1 3.8 14.8 3 16.5 3 19.6 3 22 5.4 22 8.5c0 3.8-3.4 6.9-8.6 11.5L12 21.4z"/></svg>';

  /*
    4. Message thread. layer = an empty absolutely positioned div over the footage.
    opts = {
      messages: [{ side: "recv"|"sent", text, at, dots: seconds of typing before it (recv only) }],
      anchor: y of the newest bubble's bottom (keep words above 1248 for the Instagram safe band),
      margin: px from each side (58), stamp: "Today 6:42 PM" or "" , delivered: true,
      tapback: { at, on: index of the message it lands on }
    }
    Newest message sits at the anchor; older ones slide up on the same spring, iOS style.
  */
  function chat(tl, layer, opts) {
    const L = opts.margin || 58;
    const R = 1080 - L;
    const anchor = opts.anchor || 1170;
    const GAP_SAME = 8;
    const GAP_SWITCH = 22;
    const TAP_ROOM = 40;
    const msgs = opts.messages.map(function (m) {
      const b = bubble(layer, m.side, m.text);
      b.at = m.at;
      b.dots = m.dots || 0;
      b.x = m.side === "sent" ? R - b.w : L;
      return b;
    });
    const all = msgs.map(function (m) {
      return m.node;
    });
    tl.set(all, { autoAlpha: 0 }, 0);

    // stack heights after message k arrives: y of each bubble top
    const extra = msgs.map(function () {
      return 0;
    });
    function layout(k) {
      const ys = [];
      let bottom = anchor;
      for (let i = k; i >= 0; i--) {
        ys[i] = bottom - msgs[i].h;
        const prev = msgs[i - 1];
        if (prev) bottom = ys[i] - (prev.side === msgs[i].side ? GAP_SAME : GAP_SWITCH) - extra[i];
      }
      return ys;
    }

    let stamp = null;
    if (opts.stamp) {
      stamp = el("div", "mk-meta", layer);
      stamp.innerHTML = opts.stamp.replace(/^(\S+)/, "<b>$1</b>");
      tl.set(stamp, { autoAlpha: 0, x: 540 - 110 }, 0);
    }
    let deliv = null;

    msgs.forEach(function (m, k) {
      const ys = layout(k);
      if (m.dots > 0 && m.side === "recv") {
        const d = dotsBubble(layer);
        const start = m.at - m.dots;
        tl.set(
          d.node,
          { autoAlpha: 0, x: L, y: anchor - d.h, scale: 0.4, transformOrigin: "0% 100%" },
          0,
        );
        tl.to(d.node, { autoAlpha: 1, duration: 0.06 }, start);
        tl.to(d.node, { scale: 1, duration: 0.5, ease: ease.pop }, start);
        for (let i = 0; i < k; i++) {
          tl.to(msgs[i].node, { y: ys[i] + (m.h - d.h), duration: 0.5, ease: ease.settle }, start);
        }
        d.dots.forEach(function (dot, i) {
          tl.set(dot, { opacity: 0.35, scale: 0.86 }, 0);
          for (let t = start + 0.06 + i * 0.13; t < m.at - 0.3; t += 0.42) {
            tl.to(dot, { opacity: 1, scale: 1, y: -5, duration: 0.15, ease: "sine.inOut" }, t);
            tl.to(
              dot,
              { opacity: 0.35, scale: 0.86, y: 0, duration: 0.2, ease: "sine.inOut" },
              t + 0.15,
            );
          }
        });
        tl.to(
          d.node,
          { autoAlpha: 0, scale: 0.85, duration: 0.08, ease: "power2.in" },
          m.at - 0.02,
        );
      }
      tl.set(
        m.node,
        {
          x: m.x,
          y: ys[k],
          scale: 0.55,
          transformOrigin: m.side === "sent" ? "100% 100%" : "0% 100%",
        },
        0,
      );
      tl.to(m.node, { autoAlpha: 1, duration: 0.05 }, m.at);
      tl.to(m.node, { scale: 1, duration: 0.55, ease: ease.pop }, m.at);
      for (let i = 0; i < k; i++) {
        tl.to(msgs[i].node, { y: ys[i], duration: 0.5, ease: ease.settle }, m.at);
      }
      if (stamp) {
        if (k === 0) {
          tl.set(stamp, { y: ys[0] - 64 }, 0);
          tl.to(stamp, { autoAlpha: 1, duration: 0.25 }, m.at + 0.02);
        } else {
          tl.to(stamp, { y: ys[0] - 64, duration: 0.5, ease: ease.settle }, m.at);
        }
      }
      if (m.side === "sent" && k === msgs.length - 1 && opts.delivered !== false) {
        if (!deliv) {
          deliv = el("div", "mk-meta", layer);
          deliv.textContent = "Delivered";
          tl.set(deliv, { autoAlpha: 0, x: R - 140, y: anchor + 10 }, 0);
        }
        tl.set(deliv, { autoAlpha: 0 }, m.at);
        tl.to(deliv, { autoAlpha: 1, duration: 0.2 }, m.at + 0.24);
      }
    });

    if (opts.tapback) {
      const target = msgs[opts.tapback.on];
      const at = opts.tapback.at;
      const tap = el("div", "mk-tap", layer);
      tap.innerHTML = '<div class="c"></div><div class="t1"></div><div class="t2"></div>' + HEART;
      extra[opts.tapback.on] = TAP_ROOM;
      const ys = layout(msgs.length - 1);
      const tx = target.side === "sent" ? target.x - 30 : target.x + target.w - 62;
      tl.set(
        tap,
        {
          autoAlpha: 0,
          x: tx,
          y: ys[opts.tapback.on] - 58,
          scale: 0,
          rotation: -18,
          transformOrigin: "70% 80%",
        },
        0,
      );
      tl.to(tap, { autoAlpha: 1, duration: 0.04 }, at);
      tl.to(tap, { scale: 1, rotation: 0, duration: 0.5, ease: ease.pop }, at);
      for (let i = 0; i < opts.tapback.on; i++) {
        tl.to(msgs[i].node, { y: ys[i], duration: 0.45, ease: ease.settle }, at - 0.04);
      }
      if (stamp) tl.to(stamp, { y: ys[0] - 64, duration: 0.45, ease: ease.settle }, at - 0.04);
    }
    return msgs;
  }

  window.MK = {
    spring: spring,
    ease: ease,
    feels: FEELS,
    maskType: maskType,
    seam: seam,
    chat: chat,
    bubblePath: bubblePath,
  };
})();
