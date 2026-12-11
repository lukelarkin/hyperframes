/* ink.js: a hand-drawn ink layer for real footage (the After Effects "doodle over video" look).
 *
 * Every mark draws itself on like a pen, then "boils": it re-poses between 3 slightly different
 * hand-drawn versions 12 times a second, the way frame-by-frame cel animation does. Everything is a
 * pure function of timeline time through a seeded generator, so any frame renders the same on every pass.
 *
 * Use (inside a composition, after GSAP):
 *   const ink = Ink.create(document.getElementById("ink"), { color: "#fff", width: 9, glow: "#7df9ff" });
 *   ink.circle(tl, { cx: 540, cy: 860, rx: 170, ry: 130, at: 3.0, dur: 0.45, until: 4.8 });
 *   ink.arrow(tl, { x1: 300, y1: 1120, x2: 520, y2: 930, at: 3.2, until: 4.8 });
 *   ink.label(tl, document.getElementById("lbl"), { at: 3.3, dur: 0.4, until: 4.8 });
 *   ink.attach(tl);            // once, after every mark is added: wires the boil to the timeline
 * Marks: circle, arrow, underline, sparkle, squiggle, snowflake, label (an HTML element written on).
 * Tracking: add follow: { track: INK_TRACKS.s2, clipStart: 2.903 } to any mark or label and it rides
 * the point that tools/track.py followed through that clip (AE "track and attach to null").
 */
(function () {
  "use strict";
  const NS = "http://www.w3.org/2000/svg";

  function rng(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6d2b79f5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // Catmull-Rom through points -> smooth cubic path (hand-drawn lines are curves, not polylines).
  function smooth(pts) {
    let d = `M ${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)}`;
    for (let i = 0; i < pts.length - 1; i++) {
      const p0 = pts[Math.max(i - 1, 0)],
        p1 = pts[i],
        p2 = pts[i + 1],
        p3 = pts[Math.min(i + 2, pts.length - 1)];
      const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
      const c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
      d += ` C ${c1[0].toFixed(1)} ${c1[1].toFixed(1)}, ${c2[0].toFixed(1)} ${c2[1].toFixed(1)}, ${p2[0].toFixed(1)} ${p2[1].toFixed(1)}`;
    }
    return d;
  }

  // Wobble each point a little: the difference between a vector shape and a hand.
  function wobble(pts, r, amt) {
    return pts.map(([x, y]) => [x + (r() - 0.5) * amt, y + (r() - 0.5) * amt]);
  }

  const SHAPES = {
    circle(o, r) {
      const turns = o.turns ?? 1.12,
        n = 40,
        start = o.start ?? -2.2;
      const pts = [];
      for (let i = 0; i <= n; i++) {
        const k = i / n,
          th = start + k * turns * Math.PI * 2;
        const grow = 1 + 0.07 * k + 0.03 * Math.sin(k * 9 + r() * 6);
        pts.push([o.cx + Math.cos(th) * o.rx * grow, o.cy + Math.sin(th) * o.ry * grow]);
      }
      return [smooth(wobble(pts, r, 5))];
    },
    arrow(o, r) {
      const { x1, y1, x2, y2 } = o,
        bend = o.bend ?? 0.22;
      const mx = (x1 + x2) / 2,
        my = (y1 + y2) / 2,
        dx = x2 - x1,
        dy = y2 - y1;
      const cx = mx - dy * bend,
        cy = my + dx * bend;
      const pts = [];
      for (let i = 0; i <= 14; i++) {
        const t = i / 14;
        pts.push([
          (1 - t) ** 2 * x1 + 2 * (1 - t) * t * cx + t * t * x2,
          (1 - t) ** 2 * y1 + 2 * (1 - t) * t * cy + t * t * y2,
        ]);
      }
      const ang = Math.atan2(y2 - cy, x2 - cx),
        head = o.head ?? 54;
      const h = (s) => {
        const a = ang + Math.PI + s * 0.5;
        return `M ${x2} ${y2} L ${(x2 + Math.cos(a) * head).toFixed(1)} ${(y2 + Math.sin(a) * head).toFixed(1)}`;
      };
      return [smooth(wobble(pts, r, 4)), h(1), h(-1)];
    },
    underline(o, r) {
      const pts = [];
      for (let i = 0; i <= 10; i++) {
        const t = i / 10;
        pts.push([o.x + o.w * t, o.y - Math.sin(t * Math.PI) * (o.lift ?? 10) + t * t * 6]);
      }
      pts.push([o.x + o.w - 40, o.y + 20]); // the flick back under, like a marker signature
      return [smooth(wobble(pts, r, 3))];
    },
    sparkle(o, r) {
      const { x, y } = o,
        s = o.size ?? 40,
        w = s * 0.18;
      const j = () => (r() - 0.5) * s * 0.08;
      return [
        `M ${x + j()} ${y - s} Q ${x + w} ${y - w} ${x + s} ${y + j()} Q ${x + w} ${y + w} ${x + j()} ${y + s} Q ${x - w} ${y + w} ${x - s} ${y + j()} Q ${x - w} ${y - w} ${x} ${y - s}`,
      ];
    },
    squiggle(o, r) {
      const pts = [],
        n = o.waves ?? 3;
      for (let i = 0; i <= n * 6; i++) {
        const t = i / (n * 6);
        pts.push([o.x + o.w * t, o.y + Math.sin(t * n * Math.PI * 2) * (o.amp ?? 18)]);
      }
      return [smooth(wobble(pts, r, 3))];
    },
    snowflake(o, r) {
      const { x, y } = o,
        s = o.size ?? 34,
        out = [];
      for (let k = 0; k < 3; k++) {
        const a = (k * Math.PI) / 3 + 0.2 + (r() - 0.5) * 0.1;
        out.push(
          `M ${x - Math.cos(a) * s} ${y - Math.sin(a) * s} L ${x + Math.cos(a) * s} ${y + Math.sin(a) * s}`,
        );
      }
      return out;
    },
  };

  function create(svg, opts) {
    const o = Object.assign(
      { color: "#ffffff", width: 9, glow: null, boilFps: 12, poses: 3, seed: 7 },
      opts || {},
    );
    svg.setAttribute("viewBox", "0 0 1080 1920");
    if (o.glow) svg.style.filter = `drop-shadow(0 0 6px ${o.glow}) drop-shadow(0 0 18px ${o.glow})`;
    const marks = [];
    const labels = [];
    let seed = o.seed;

    function add(kind, tl, spec) {
      const wrap = document.createElementNS(NS, "g"); // follow (tracking) offset lives here
      const g = document.createElementNS(NS, "g"); // opacity and pop scale live here
      g.setAttribute("opacity", "0");
      wrap.appendChild(g);
      svg.appendChild(wrap);
      const poses = [];
      for (let p = 0; p < o.poses; p++) {
        const r = rng(++seed * 7919 + p);
        const pg = document.createElementNS(NS, "g");
        const paths = SHAPES[kind](spec, r).map((d) => {
          const el = document.createElementNS(NS, "path");
          el.setAttribute("d", d);
          el.setAttribute("fill", "none");
          el.setAttribute("stroke", spec.color || o.color);
          el.setAttribute("stroke-width", spec.width || o.width);
          el.setAttribute("stroke-linecap", "round");
          el.setAttribute("stroke-linejoin", "round");
          pg.appendChild(el);
          return el;
        });
        g.appendChild(pg);
        poses.push({ g: pg, paths });
      }
      // Pen order: strokes draw one after another, total length shared out by length.
      const lens = poses[0].paths.map((p) => p.getTotalLength());
      const total = lens.reduce((a, b) => a + b, 0);
      const m = { g, wrap, poses, lens, total, p: { v: 0 }, follow: spec.follow };
      marks.push(m);
      const at = spec.at ?? 0,
        dur = spec.dur ?? (kind === "sparkle" || kind === "snowflake" ? 0.22 : 0.42);
      tl.set(g, { attr: { opacity: 1 } }, at);
      tl.fromTo(
        m.p,
        { v: 0 },
        { v: 1, duration: dur, ease: spec.ease || "power2.inOut", immediateRender: false },
        at,
      );
      if (kind === "sparkle" || kind === "snowflake") {
        const s = spec.x + " " + spec.y;
        tl.fromTo(
          g,
          { scale: 0.4, svgOrigin: s },
          {
            scale: 1,
            svgOrigin: s,
            duration: dur + 0.1,
            ease: "back.out(3)",
            immediateRender: false,
          },
          at,
        );
      }
      if (spec.until != null) tl.set(g, { attr: { opacity: 0 } }, spec.until);
      return m;
    }

    function label(tl, el, spec) {
      const at = spec.at ?? 0,
        dur = spec.dur ?? 0.4;
      tl.set(el, { opacity: 1 }, at);
      tl.fromTo(
        el,
        { clipPath: "inset(-20% 100% -20% 0%)" },
        {
          clipPath: "inset(-20% -5% -20% 0%)",
          duration: dur,
          ease: "power1.inOut",
          immediateRender: false,
        },
        at,
      );
      if (spec.until != null) tl.set(el, { opacity: 0 }, spec.until);
      labels.push({ el, rot: spec.rotate ?? -3, i: labels.length, follow: spec.follow });
    }

    // Offset of a tracked point from where the mark was placed, at composition time t.
    function offset(f, t) {
      if (!f || !f.track) return [0, 0];
      const tr = f.track,
        n = tr.points.length;
      const k = Math.max(0, Math.min(n - 1, Math.round((t - f.clipStart) * tr.fps)));
      return [tr.points[k][0] - tr.x0, tr.points[k][1] - tr.y0];
    }

    function render(t) {
      const step = Math.floor(t * o.boilFps);
      for (const m of marks) {
        const [fx, fy] = offset(m.follow, t);
        m.wrap.setAttribute("transform", `translate(${fx.toFixed(1)} ${fy.toFixed(1)})`);
        const k = step % m.poses.length;
        let left = m.p.v * m.total;
        m.poses.forEach((pose, pi) => {
          pose.g.setAttribute("visibility", pi === k ? "visible" : "hidden");
        });
        const pose = m.poses[k];
        pose.paths.forEach((path, i) => {
          const L = m.lens[i];
          const shown = Math.max(0, Math.min(L, left));
          left -= L;
          path.setAttribute("stroke-dasharray", `${L + 2} ${L + 2}`);
          path.setAttribute("stroke-dashoffset", String(L + 2 - shown));
        });
      }
      for (const l of labels) {
        const r = rng(step * 31 + l.i * 977);
        const [fx, fy] = offset(l.follow, t);
        const dx = fx + (r() - 0.5) * 3,
          dy = fy + (r() - 0.5) * 3,
          rot = l.rot + (r() - 0.5) * 1.2;
        l.el.style.transform = `translate(${dx.toFixed(2)}px, ${dy.toFixed(2)}px) rotate(${rot.toFixed(2)}deg)`;
      }
    }

    return {
      circle: (tl, s) => add("circle", tl, s),
      arrow: (tl, s) => add("arrow", tl, s),
      underline: (tl, s) => add("underline", tl, s),
      sparkle: (tl, s) => add("sparkle", tl, s),
      squiggle: (tl, s) => add("squiggle", tl, s),
      snowflake: (tl, s) => add("snowflake", tl, s),
      label,
      render,
      // One onUpdate per timeline: pass `also` if the composition needs its own.
      attach(tl, also) {
        tl.eventCallback("onUpdate", () => {
          render(tl.time());
          if (also) also(tl.time());
        });
        render(tl.time());
      },
    };
  }

  window.Ink = { create };
})();
