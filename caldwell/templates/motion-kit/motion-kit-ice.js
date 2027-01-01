/*
  motion-kit-ice.js: the ice look, after the designer's skate lessons video (Dec 31, 2026).
  The marketing manager wants it as the ice skating look. Summer and fall get their own colors
  through data-season on the .ice-look root (see motion-kit-ice.css).

  5 pieces, all driven by the composition's GSAP timeline, all deterministic:
    MK.ice.nameTag(tl, el, opts)   newscast pop-out: outline traces, accent fill wipes in with a
                                   white cursor block, then wipes off to leave ink type on a soft
                                   white halo. Timing read frame by frame off his After Effects card.
    MK.ice.signUp(tl, el, opts)    logo badge + headline + search-style URL pill, slides in and out
                                   sideways with motion blur.
    MK.ice.verdict(tl, el, opts)   full-frame green or red tint with a check or X disc (do / don't).
    MK.ice.card(tl, el, opts)      frosted info card: header, rows, date dots pop 1 by 1.
    MK.ice.behind(tl, el, opts)    headline that sits behind the skater (plate, then this, then the
                                   cut-out from `npx hyperframes remove-background` on top).
    MK.ice.pair(tl, el, opts)      caps + script title (his Who's Who opener): logo, caps word by word,
                                  script wiped on left to right, slow push, zoom-through exit.

  Load order: gsap.min.js, motion-kit.js, motion-kit-ice.js, your timeline script, motion-blur.js last.
  Write all words in markup, not from script, so HyperFrames loads the fonts before anything is measured.
*/
(function () {
  if (!window.MK) throw new Error("motion-kit-ice.js needs motion-kit.js loaded first");
  const ease = window.MK.ease;
  const SVGNS = "http://www.w3.org/2000/svg";

  function el(tag, cls, parent) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (parent) parent.appendChild(n);
    return n;
  }

  function node(x) {
    return typeof x === "string" ? document.querySelector(x) : x;
  }

  // clip-path inset strings, right and left edges, in percent
  function inset(right, left) {
    return "inset(0% " + right + "% 0% " + left + "%)";
  }

  // ---------- 1. name tag ----------
  // markup: <div class="ice-tag"><div class="ice-name">NAME</div><div class="ice-role">ROLE</div></div>
  // opts: { at, out (start of the exit), speed (1 = the designer's timing), maxWidth (px, default 660) }
  function nameTag(tl, root, opts) {
    root = node(root);
    const o = opts || {};
    const s = o.speed || 1;
    const at = o.at || 0;
    const maxW = o.maxWidth || 660;
    const name = root.querySelector(".ice-name");
    const role = root.querySelector(".ice-role");

    // fit: shrink the name until the box fits the safe band
    let fs = parseFloat(getComputedStyle(name).fontSize);
    while (name.offsetWidth > maxW && fs > 34) {
      fs -= 2;
      name.style.fontSize = fs + "px";
    }
    const W = Math.ceil(name.offsetWidth);
    const H = Math.ceil(name.offsetHeight);
    root.style.width = W + "px";
    root.style.height = H + "px";

    const halo = el("div", "ice-halo");
    root.insertBefore(halo, root.firstChild);
    const T = 4; // outline weight
    const top = el("div", "ice-edge", root);
    const right = el("div", "ice-edge", root);
    const bottom = el("div", "ice-edge", root);
    const left = el("div", "ice-edge", root);
    gsap.set(top, { left: 0, top: 0, width: W, height: T, transformOrigin: "0% 50%" });
    gsap.set(right, { left: W - T, top: 0, width: T, height: H, transformOrigin: "50% 0%" });
    gsap.set(bottom, { left: 0, top: H - T, width: W, height: T, transformOrigin: "100% 50%" });
    gsap.set(left, { left: 0, top: 0, width: T, height: H, transformOrigin: "50% 100%" });

    const fill = el("div", "ice-fill", root);
    const wName = name.cloneNode(true);
    fill.appendChild(wName);
    const cursor = el("div", "ice-cursor", root);

    let rb = null;
    if (role) {
      role.style.top = H + 10 + "px";
      rb = el("div", "ice-rolebar", root);
      gsap.set(rb, {
        left: 22,
        top: H + 10,
        width: role.offsetWidth + 8,
        height: role.offsetHeight,
        transformOrigin: "0% 50%",
      });
    }

    // in (1.5 s at speed 1)
    const d = function (x) {
      return x / s;
    };
    tl.fromTo(
      halo,
      { opacity: 0 },
      { opacity: 1, duration: d(0.45), ease: "power1.out", immediateRender: true },
      at + d(0.05),
    );
    tl.fromTo(
      top,
      { scaleX: 0 },
      { scaleX: 1, duration: d(0.3), ease: "power2.inOut", immediateRender: true },
      at,
    );
    tl.fromTo(
      right,
      { scaleY: 0 },
      { scaleY: 1, duration: d(0.16), ease: "power1.inOut", immediateRender: true },
      at + d(0.2),
    );
    tl.fromTo(
      bottom,
      { scaleX: 0 },
      { scaleX: 1, duration: d(0.28), ease: "power2.inOut", immediateRender: true },
      at + d(0.08),
    );
    tl.fromTo(
      left,
      { scaleY: 0 },
      { scaleY: 1, duration: d(0.16), ease: "power1.inOut", immediateRender: true },
      at + d(0.28),
    );

    // accent fill wipes in left to right, white cursor block leads it, white name rides inside
    tl.fromTo(
      fill,
      { clipPath: inset(100, 0) },
      { clipPath: inset(0, 0), duration: d(0.77), ease: "power2.inOut", immediateRender: true },
      at + d(0.4),
    );
    tl.fromTo(
      cursor,
      { x: 0, opacity: 1 },
      { x: W - 20, duration: d(0.77), ease: "power2.inOut", immediateRender: true },
      at + d(0.4),
    );
    // then it wipes off left to right and leaves ink type behind
    tl.fromTo(
      name,
      { clipPath: inset(100, 0) },
      { clipPath: inset(0, 0), duration: d(0.33), ease: "power2.inOut", immediateRender: true },
      at + d(1.17),
    );
    tl.to(fill, { clipPath: inset(0, 100), duration: d(0.33), ease: "power2.inOut" }, at + d(1.17));
    tl.fromTo(
      cursor,
      { x: 0 },
      { x: W - 20, duration: d(0.33), ease: "power2.inOut", immediateRender: false },
      at + d(1.17),
    );
    tl.set(cursor, { opacity: 0 }, at + d(1.5));

    if (role) {
      tl.fromTo(
        rb,
        { scaleX: 0 },
        { scaleX: 1, duration: d(0.3), ease: "power2.inOut", immediateRender: true },
        at + d(0.45),
      );
      tl.fromTo(
        role,
        { opacity: 0 },
        { opacity: 1, duration: 0.01, immediateRender: true },
        at + d(0.75),
      );
      tl.to(rb, { transformOrigin: "100% 50%", duration: 0 }, at + d(0.75));
      tl.to(rb, { scaleX: 0, duration: d(0.25), ease: "power2.inOut" }, at + d(0.76));
    }

    // out (1.65 s at speed 1): the mirror
    if (o.out != null) {
      const t = o.out;
      tl.set(cursor, { opacity: 1, x: W - 20 }, t);
      tl.to(fill, { clipPath: inset(0, 0), duration: d(0.33), ease: "power2.inOut" }, t);
      tl.to(cursor, { x: 0, duration: d(0.33), ease: "power2.inOut" }, t);
      tl.set(name, { clipPath: inset(100, 0) }, t + d(0.33));
      tl.to(
        fill,
        { clipPath: inset(100, 0), duration: d(0.75), ease: "power2.inOut" },
        t + d(0.33),
      );
      tl.to(cursor, { x: -20, duration: d(0.75), ease: "power2.inOut" }, t + d(0.33));
      tl.set(cursor, { opacity: 0 }, t + d(1.08));
      if (role) {
        tl.to(rb, { transformOrigin: "0% 50%", duration: 0 }, t + d(0.33));
        tl.to(rb, { scaleX: 1, duration: d(0.25), ease: "power2.inOut" }, t + d(0.33));
        tl.set(role, { opacity: 0 }, t + d(0.58));
        tl.to(rb, { transformOrigin: "100% 50%", duration: 0 }, t + d(0.58));
        tl.to(rb, { scaleX: 0, duration: d(0.25), ease: "power2.inOut" }, t + d(0.6));
      }
      tl.to(
        [left, bottom],
        { scaleX: 0, scaleY: 0, duration: d(0.3), ease: "power2.inOut" },
        t + d(1.08),
      );
      tl.to(
        [top, right],
        { scaleX: 0, scaleY: 0, duration: d(0.3), ease: "power2.inOut" },
        t + d(1.3),
      );
      tl.to(halo, { opacity: 0, duration: d(0.4), ease: "power1.in" }, t + d(1.2));
    }
    return { width: W, height: H };
  }

  // ---------- 2. sign-up bar ----------
  // markup: <div class="ice-signup"><div class="ice-badge"><img src="assets/icp-oval-logo.png"></div>
  //   <div class="ice-bar"><div class="ice-cta">SIGN UP FOR SKATE LESSONS!</div>
  //   <div class="ice-url">{search icon}indiancreekplaza.com</div></div></div>
  // opts: { at, out }  put data-hf-motion-blur on the .ice-signup for the AE shutter smear
  function signUp(tl, root, opts) {
    root = node(root);
    const o = opts || {};
    const at = o.at || 0;
    tl.fromTo(
      root,
      { x: -1150 },
      { x: 0, duration: 0.55, ease: ease.settle, immediateRender: true },
      at,
    );
    if (o.out != null) tl.to(root, { x: 1200, duration: 0.32, ease: "power3.in" }, o.out);
  }

  // search icon for .ice-url pills
  function searchIcon(size) {
    const s = size || 26;
    const svg = document.createElementNS(SVGNS, "svg");
    svg.setAttribute("width", s);
    svg.setAttribute("height", s);
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.innerHTML =
      '<circle cx="10" cy="10" r="6.5" fill="none" stroke="currentColor" stroke-width="2.6"/>' +
      '<path d="M15 15 L21 21" stroke="currentColor" stroke-width="2.8" stroke-linecap="round"/>';
    return svg;
  }

  function addSearchIcons(scope) {
    (scope || document).querySelectorAll(".ice-url").forEach(function (u) {
      if (!u.querySelector("svg")) u.insertBefore(searchIcon(26), u.firstChild);
    });
  }

  // ---------- 3. verdict ----------
  // markup: <div class="ice-verdict yes|no"></div>   opts: { at, dur (default 0.8), x, y (disc center) }
  function verdict(tl, root, opts) {
    root = node(root);
    const o = opts || {};
    const at = o.at || 0;
    const dur = o.dur || 0.8;
    const yes = root.classList.contains("yes");
    const tint = el("div", "ice-tint", root);
    const disc = el("div", "ice-disc", root);
    const cx = o.x != null ? o.x : 540;
    const cy = o.y != null ? o.y : 900;
    gsap.set(disc, { left: cx - 320, top: cy - 320 });
    const svg = document.createElementNS(SVGNS, "svg");
    svg.setAttribute("width", "430");
    svg.setAttribute("height", "430");
    svg.setAttribute("viewBox", "0 0 100 100");
    const p = document.createElementNS(SVGNS, "path");
    p.setAttribute("d", yes ? "M16 54 L39 77 L86 24" : "M24 24 L76 76 M76 24 L24 76");
    p.setAttribute("fill", "none");
    p.setAttribute("stroke", "rgba(255,255,255,0.9)");
    p.setAttribute("stroke-width", "14");
    p.setAttribute("stroke-linecap", "round");
    p.setAttribute("stroke-linejoin", "round");
    svg.appendChild(p);
    disc.appendChild(svg);
    const len = yes ? 104 : 148;
    gsap.set(p, { strokeDasharray: len });

    tl.fromTo(
      tint,
      { opacity: 0 },
      { opacity: 1, duration: 0.1, ease: "none", immediateRender: true },
      at,
    );
    tl.fromTo(
      disc,
      { scale: 0.45, opacity: 0 },
      { scale: 1, opacity: 1, duration: 0.42, ease: ease.pop, immediateRender: true },
      at,
    );
    tl.fromTo(
      p,
      { strokeDashoffset: len },
      { strokeDashoffset: 0, duration: 0.24, ease: "power2.out", immediateRender: true },
      at + 0.08,
    );
    tl.to(disc, { scale: 1.12, opacity: 0, duration: 0.2, ease: "power2.in" }, at + dur);
    tl.to(tint, { opacity: 0, duration: 0.16, ease: "none" }, at + dur + 0.04);
  }

  // ---------- 4. info card ----------
  // markup: see the ice-look template. opts: { at, out }
  function card(tl, root, opts) {
    root = node(root);
    const o = opts || {};
    const at = o.at || 0;
    const kids = Array.prototype.slice.call(root.children);
    const dots = root.querySelectorAll(".ice-dot");
    tl.fromTo(
      root,
      { y: 60, opacity: 0, scale: 0.97 },
      { y: 0, opacity: 1, scale: 1, duration: 0.6, ease: ease.gentle, immediateRender: true },
      at,
    );
    tl.fromTo(
      kids,
      { y: 26, opacity: 0 },
      { y: 0, opacity: 1, duration: 0.45, ease: ease.settle, stagger: 0.07, immediateRender: true },
      at + 0.12,
    );
    if (dots.length) {
      tl.fromTo(
        dots,
        { scale: 0 },
        { scale: 1, duration: 0.36, ease: ease.pop, stagger: 0.06, immediateRender: true },
        at + 0.32,
      );
    }
    if (o.out != null) tl.to(root, { y: -40, opacity: 0, duration: 0.3, ease: "power2.in" }, o.out);
  }

  // ---------- 5. type behind the figure ----------
  // markup: <div class="ice-head"><span class="ice-script">learn to</span>
  //   <span class="mk-mask"><span class="ice-caps mk-line">SKATE</span></span></div>, under an .ice-fg layer
  //   holding the cut-out clip. Place it so the skater covers part of 1 letter, never a whole word.
  // opts: { at, out }
  function behind(tl, root, opts) {
    root = node(root);
    const o = opts || {};
    const at = o.at || 0;
    const caps = root.querySelectorAll(".ice-caps");
    const script = root.querySelectorAll(".ice-script");
    tl.fromTo(
      caps,
      { yPercent: 105 },
      { yPercent: 0, duration: 0.7, ease: ease.settle, stagger: 0.1, immediateRender: true },
      at,
    );
    if (script.length) {
      tl.fromTo(
        script,
        { x: -60, opacity: 0 },
        { x: 0, opacity: 1, duration: 0.6, ease: ease.gentle, immediateRender: true },
        at + 0.32,
      );
    }
    tl.fromTo(
      root,
      { scale: 1 },
      { scale: 1.02, duration: (o.out || at + 3) - at, ease: "none", immediateRender: true },
      at,
    );
    if (o.out != null)
      tl.to(root, { opacity: 0, y: -30, duration: 0.25, ease: "power2.in" }, o.out);
  }

  // ---------- 6. caps + script pair ----------
  // Timing read off his Who's Who title at 60 fps: logo fades up, each caps word lands from a blur
  // about 0.13 s apart, the script wipes on left to right in about 0.35 s, the lockup creeps forward
  // through the hold, then zooms past the camera into the next shot.
  // opts: { at, out (start of the exit), exit: "zoom" (default) or "fade", maxWidth (px, default 730) }
  function pair(tl, root, opts) {
    root = node(root);
    const o = opts || {};
    const at = o.at || 0;
    const maxW = o.maxWidth || 730;
    const logo = root.querySelector(".ice-pair-logo");
    const capsLine = root.querySelector(".ice-pair-caps");
    const scriptLine = root.querySelector(".ice-pair-script");
    const caps = capsLine ? capsLine.querySelectorAll(".ice-w") : [];
    const script = scriptLine ? scriptLine.querySelectorAll(".ice-w") : [];

    // fit: shrink both lines together until the wider one fits
    if (capsLine) {
      let k = 1;
      const wide = function () {
        return Math.max(capsLine.scrollWidth, scriptLine ? scriptLine.scrollWidth : 0);
      };
      const cf = parseFloat(getComputedStyle(capsLine).fontSize);
      const sf = scriptLine ? parseFloat(getComputedStyle(scriptLine).fontSize) : 0;
      const sm = scriptLine ? parseFloat(getComputedStyle(scriptLine).marginTop) : 0;
      while (wide() > maxW && k > 0.5) {
        k -= 0.02;
        capsLine.style.fontSize = cf * k + "px";
        if (scriptLine) {
          scriptLine.style.fontSize = sf * k + "px";
          scriptLine.style.marginTop = sm * k + "px";
        }
      }
    }

    if (logo) {
      tl.fromTo(
        logo,
        { opacity: 0, y: 14 },
        { opacity: 1, y: 0, duration: 0.25, ease: ease.gentle, immediateRender: true },
        at,
      );
    }
    const c0 = at + (logo ? 0.13 : 0);
    if (caps.length) {
      tl.fromTo(
        caps,
        { opacity: 0, scale: 1.08, filter: "blur(16px)" },
        {
          opacity: 1,
          scale: 1,
          filter: "blur(0px)",
          duration: 0.14,
          ease: "power2.out",
          stagger: 0.13,
          immediateRender: true,
        },
        c0,
      );
    }
    const s0 = c0 + 0.13 * Math.max(caps.length - 1, 0) + 0.12;
    if (script.length) {
      // each word fades up from a soft blur as the wipe passes it
      tl.fromTo(
        script,
        { opacity: 0, x: -18, filter: "blur(6px)" },
        {
          opacity: 1,
          x: 0,
          filter: "blur(0px)",
          duration: 0.2,
          ease: "power1.out",
          stagger: 0.35 / script.length,
          immediateRender: true,
        },
        s0,
      );
    }
    const end = o.out != null ? o.out : at + 3.6;
    tl.fromTo(
      root,
      { scale: 1, filter: "blur(0px)" },
      {
        scale: 1.045,
        filter: "blur(0px)",
        duration: Math.max(end - at, 0.1),
        ease: "none",
        immediateRender: true,
      },
      at,
    );
    if (o.out != null) {
      if (o.exit === "fade") {
        tl.to(root, { opacity: 0, duration: 0.25, ease: "power2.in" }, o.out);
      } else {
        tl.to(
          root,
          { scale: 1.9, opacity: 0, filter: "blur(10px)", duration: 0.4, ease: "power3.in" },
          o.out,
        );
      }
    }
  }

  window.MK.ice = {
    nameTag: nameTag,
    signUp: signUp,
    verdict: verdict,
    card: card,
    behind: behind,
    pair: pair,
    addSearchIcons: addSearchIcons,
  };
})();
