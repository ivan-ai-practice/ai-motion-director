/* ==========================================================================
   AI Motion Director · HyperFrames-Native MotionKit (GSAP 3.15+)
   Seek-safe, deterministic, zero-CDN craft primitives for pro YouTube motion.
   ========================================================================== */
(function (global) {
  "use strict";

  const hasCustomEase = typeof global.CustomEase !== "undefined";
  const hasDrawSVG = typeof global.DrawSVGPlugin !== "undefined";
  const hasSplitText = typeof global.SplitText !== "undefined";

  if (typeof global.gsap !== "undefined") {
    const plugins = [];
    if (hasCustomEase) plugins.push(global.CustomEase);
    if (hasDrawSVG) plugins.push(global.DrawSVGPlugin);
    if (hasSplitText) plugins.push(global.SplitText);
    if (plugins.length) global.gsap.registerPlugin(...plugins);
  }

  function makeEase(name, path, fallback) {
    if (hasCustomEase) {
      try {
        global.CustomEase.create(name, path);
        return name;
      } catch (_) {}
    }
    return fallback;
  }

  // Named pro curves (90/10 Productive vs Expressive discipline + AE-grade curves)
  const EASE = {
    snap: makeEase("hfSnap", "M0,0 C0.10,0.62 0.22,0.96 0.42,0.995 0.60,1 0.80,1 1,1", "expo.out"),
    hit: makeEase("hfHit", "M0,0 C0.06,0.78 0.16,0.98 0.36,1 0.60,1 0.80,1 1,1", "power4.out"),
    whip: makeEase("hfWhip", "M0,0 C0.76,0 0.24,1 1,1", "expo.inOut"),
    spring: makeEase("hfSpring", "M0,0 C0.16,1.10 0.34,1.03 0.62,1 0.84,1 1,1 1,1", "back.out(1.25)"),
    cam: makeEase("hfCam", "M0,0 C0.22,0.04 0.26,0.96 0.62,1 0.84,1 1,1 1,1", "power2.inOut"),
    silk: makeEase("hfSilk", "M0,0 C0.18,0.88 0.28,1 1,1", "power3.out"),
    // Asymmetric exits accelerate cleanly off-screen (40-50% shorter than entrances)
    exit: "power3.in",
    // IBM Carbon Productive (90% of UI moves)
    prodIn: "power2.out",
    prodOut: "power2.in",
    prodMove: "power2.inOut",
  };

  // Duration tokens (seconds)
  const DUR = {
    micro: 0.07,
    fast: 0.13,
    ui: 0.24,
    panel: 0.42,
    scene: 0.65,
  };

  // Seeded PRNG (deterministic across every frame seek — never use raw Math.random())
  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0;
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // Mixed-FPS stepped easing for tactile collage / hand-drawn overlays (8-12 fps)
  function stepped(duration, fps) {
    const f = fps || 10;
    const steps = Math.max(2, Math.round(Math.max(0.05, duration) * Math.max(4, f)));
    return `steps(${steps})`;
  }

  // 100% seek-safe numeric counter using a JS setter proxy (works under suppressEvents = true!)
  function countUp(tl, el, from, to, at, opts) {
    const node = typeof el === "string" ? document.querySelector(el) : el;
    if (!node) return;
    const o = Object.assign({ dur: 0.9, ease: EASE.hit, suffix: "", prefix: "", decimals: 0 }, opts);
    let current = from;
    const proxy = {
      get v() {
        return current;
      },
      set v(val) {
        current = val;
        const formatted = o.decimals > 0 ? val.toFixed(o.decimals) : String(Math.round(val));
        node.textContent = `${o.prefix}${formatted}${o.suffix}`;
      },
    };
    proxy.v = from;
    tl.fromTo(proxy, { v: from }, { v: to, duration: o.dur, ease: o.ease, immediateRender: false }, at);
  }

  // Editorial vertical odometer drum (zero half-digit ghosting, 100% seek-safe)
  function odometer(tl, el, from, to, at, opts) {
    const node = typeof el === "string" ? document.querySelector(el) : el;
    if (!node) return;
    const o = Object.assign({ dur: 0.85, ease: EASE.hit, suffix: "", prefix: "" }, opts);
    const sFrom = String(Math.round(from));
    const sTo = String(Math.round(to));
    const len = Math.max(sFrom.length, sTo.length);
    const padFrom = sFrom.padStart(len, "0");
    const padTo = sTo.padStart(len, "0");

    node.innerHTML = "";
    node.classList.add("mk-odo");
    if (o.prefix) {
      const pre = document.createElement("span");
      pre.textContent = o.prefix;
      node.appendChild(pre);
    }

    const strips = [];
    for (let i = 0; i < len; i++) {
      const slot = document.createElement("span");
      slot.className = "mk-odo-slot";
      slot.setAttribute("data-layout-allow-overflow", "");
      slot.setAttribute("data-layout-ignore", "");
      const strip = document.createElement("span");
      strip.className = "mk-odo-strip";
      strip.setAttribute("data-layout-ignore", "");
      for (let d = 0; d <= 9; d++) {
        const dig = document.createElement("span");
        dig.textContent = String(d);
        dig.setAttribute("data-layout-ignore", "");
        strip.appendChild(dig);
      }
      slot.appendChild(strip);
      node.appendChild(slot);
      strips.push({ strip, fromDigit: Number(padFrom[i]), toDigit: Number(padTo[i]) });
    }

    if (o.suffix) {
      const suf = document.createElement("span");
      suf.textContent = o.suffix;
      node.appendChild(suf);
    }

    strips.forEach((item, idx) => {
      const startY = -item.fromDigit * 10;
      const endY = -item.toDigit * 10;
      tl.fromTo(
        item.strip,
        { yPercent: startY },
        { yPercent: endY, duration: o.dur - idx * 0.06, ease: o.ease, immediateRender: false },
        at + idx * 0.05
      );
      tl.fromTo(
        item.strip,
        { scaleY: 1 },
        { scaleY: 0.88, duration: 0.14, yoyo: true, repeat: 1, ease: "power2.inOut", immediateRender: false },
        at + idx * 0.05 + 0.06
      );
    });
  }

  // HyperFrames varied title entrance (lands DEAD STILL — zero float/pulse!)
  function kineticTitle(tl, el, at, opts) {
    const node = typeof el === "string" ? document.querySelector(el) : el;
    if (!node) return;
    const o = Object.assign({ mode: "blurWords", stagger: 0.067, dur: 0.22, ease: EASE.snap }, opts);

    // Split into word spans cleanly without breaking nested elements
    let targets = Array.from(node.querySelectorAll(".mk-word"));
    if (!targets.length) {
      const words = node.textContent.trim().split(/\s+/);
      node.innerHTML = words
        .map((w) => `<span class="mk-word-mask" style="display:inline-block;overflow:hidden;vertical-align:top;"><span class="mk-word" style="display:inline-block;">${w}</span></span>`)
        .join(" ");
      targets = Array.from(node.querySelectorAll(".mk-word"));
    }

    if (o.mode === "blurWords") {
      tl.fromTo(
        targets,
        { opacity: 0, filter: "blur(7px)" },
        { opacity: 1, filter: "blur(0px)", duration: o.dur, stagger: o.stagger, ease: EASE.hit },
        at
      );
    } else if (o.mode === "maskTilt") {
      tl.fromTo(
        targets,
        { yPercent: 108, rotation: 5.5, opacity: 0.01 },
        { yPercent: 0, rotation: 0, opacity: 1, duration: Math.max(0.32, o.dur), stagger: o.stagger, ease: o.ease },
        at
      );
    } else if (o.mode === "inkSweep") {
      tl.fromTo(
        targets,
        { opacity: 0.16 },
        { opacity: 1, duration: o.dur, stagger: o.stagger, ease: EASE.prodIn },
        at
      );
    }
  }

  // SVG stroke reveal (uses DrawSVGPlugin when loaded, else exact path length)
  function drawAccent(tl, el, at, opts) {
    const path = typeof el === "string" ? document.querySelector(el) : el;
    if (!path) return;
    const o = Object.assign({ dur: 0.42, ease: EASE.snap }, opts);
    if (hasDrawSVG) {
      tl.fromTo(path, { drawSVG: "0%" }, { drawSVG: "100%", duration: o.dur, ease: o.ease }, at);
      return;
    }
    const len = typeof path.getTotalLength === "function" ? Math.ceil(path.getTotalLength()) : 400;
    tl.fromTo(
      path,
      { strokeDasharray: len, strokeDashoffset: len },
      { strokeDashoffset: 0, duration: o.dur, ease: o.ease },
      at
    );
  }

  // Physical container recoil on child hit (gives mass and weight without cartoonish bounce)
  function impactRecoil(tl, el, at, opts) {
    const target = typeof el === "string" ? document.querySelector(el) : el;
    if (!target) return;
    const o = Object.assign({ y: 7, scale: 0.99, downDur: 0.07, upDur: 0.22 }, opts);
    tl.to(target, { y: `+=${o.y}`, scale: o.scale, duration: o.downDur, ease: "power2.out" }, at);
    tl.to(target, { y: `-=${o.y}`, scale: 1, duration: o.upDur, ease: EASE.silk }, at + o.downDur);
  }

  // Diagonal specular light sweep across a card (.fx-sheen-sweep inside .fx-sheen-host)
  function sheen(tl, el, at, opts) {
    const sweep = typeof el === "string" ? document.querySelector(el) : el;
    if (!sweep) return;
    const o = Object.assign({ dur: 0.62, peakOpacity: 0.9 }, opts);
    let p = 0;
    const proxy = {
      get v() {
        return p;
      },
      set v(val) {
        p = val;
        const x = -75 + val * 155;
        const bell = Math.pow(Math.sin(Math.PI * val), 2);
        sweep.style.transform = `translate3d(${x}%, 0, 0)`;
        sweep.style.opacity = String(bell * o.peakOpacity);
      },
    };
    proxy.v = 0;
    tl.fromTo(proxy, { v: 0 }, { v: 1, duration: o.dur, ease: EASE.cam, immediateRender: false }, at);
  }

  // Deterministic 24fps 35mm grain tile shift (seek-safe, zero CSS infinite keyframes)
  function initGrain(tl, tileEl, totalDuration, fps) {
    const node = typeof tileEl === "string" ? document.querySelector(tileEl) : tileEl;
    if (!node) return;
    const rate = fps || 24;
    const totalFrames = Math.max(1, Math.round(totalDuration * rate));
    let cur = 0;
    const proxy = {
      get f() {
        return cur;
      },
      set f(val) {
        cur = val;
        const frame = Math.floor(val + 1e-6);
        const x = (frame * 37) % 96;
        const y = (frame * 17 + Math.floor(frame / 96) * 13) % 96;
        node.style.backgroundPosition = `${x}px ${y}px`;
      },
    };
    proxy.f = 0;
    tl.fromTo(proxy, { f: 0 }, { f: totalFrames, duration: totalDuration, ease: "none" }, 0);
  }

  global.MotionKit = {
    EASE,
    DUR,
    mulberry32,
    stepped,
    countUp,
    odometer,
    kineticTitle,
    drawAccent,
    impactRecoil,
    sheen,
    initGrain,
  };
})(window);
