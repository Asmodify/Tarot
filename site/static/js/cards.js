/* Card library + card pages: filters, search, tilt, art / orientation toggles. */
(function () {
  "use strict";

  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  const hasGsap = !!window.gsap;
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } },
  };

  // Show stored-language text at once; main.js finishes the switch when the MN names arrive.
  if (store.get("tarot-lang") === "mn") document.documentElement.lang = "mn";

  // Sticky elements sit under the fixed header.
  const header = $(".site-header");
  const setHdr = () => { if (header) document.documentElement.style.setProperty("--hdr", header.offsetHeight + "px"); };
  setHdr();
  window.addEventListener("resize", setHdr);

  /* ---------- Accent colour from the art (neon glow) ---------- */
  const glowCache = new Map();
  function glowOf(img) {
    const key = img.currentSrc || img.src;
    if (glowCache.has(key)) return glowCache.get(key);
    let out = null;
    try {
      const w = 24, h = 44;
      const cv = document.createElement("canvas");
      cv.width = w; cv.height = h;
      const ctx = cv.getContext("2d", { willReadFrequently: true });
      ctx.drawImage(img, 0, 0, w, h);
      const d = ctx.getImageData(0, 0, w, h).data;
      let r = 0, g = 0, b = 0, wt = 0;
      for (let i = 0; i < d.length; i += 4) {
        const R = d[i], G = d[i + 1], B = d[i + 2];
        const mx = Math.max(R, G, B), mn = Math.min(R, G, B);
        const sat = mx ? (mx - mn) / mx : 0;
        const k = Math.pow(sat, 3) * (mx / 255);
        r += R * k; g += G * k; b += B * k; wt += k;
      }
      if (wt > 0.5) {
        r /= wt; g /= wt; b /= wt;
        const m = Math.max(r, g, b) || 1;
        const boost = 235 / m; // push towards neon brightness
        out = [r, g, b].map((v) => Math.round(Math.min(255, v * boost))).join(", ");
      }
    } catch (e) { out = null; }
    glowCache.set(key, out);
    return out;
  }
  function whenLoaded(img, fn) {
    if (img.complete && img.naturalWidth) fn();
    else img.addEventListener("load", fn, { once: true });
  }

  /* ---------- Library ---------- */
  function library() {
    const grid = $("[data-lib-grid]");
    if (!grid) return;
    const tiles = $$(".lt", grid);
    const input = $("[data-lib-search]");
    const clear = $("[data-lib-clear]");
    const countEl = $("[data-lib-count]");
    const empty = $("[data-lib-empty]");
    const buttons = $$("[data-filter]");
    let filter = "all";

    // Images fade in once decoded.
    tiles.forEach((t) => {
      const img = $("img", t);
      whenLoaded(img, () => img.classList.add("ld"));
      img.addEventListener("error", () => img.classList.add("ld"), { once: true });
    });

    // Reveal tiles as they scroll in.
    let io = null;
    if (!reduced && "IntersectionObserver" in window) {
      io = new IntersectionObserver((entries) => {
        let k = 0;
        entries.forEach((e) => {
          if (!e.isIntersecting) return;
          e.target.style.transitionDelay = (k++ % 12) * 45 + "ms";
          e.target.classList.add("in");
          io.unobserve(e.target);
        });
      }, { rootMargin: "0px 0px -6% 0px" });
      tiles.forEach((t) => io.observe(t));
    } else {
      tiles.forEach((t) => t.classList.add("in"));
    }

    const norm = (s) => s.toLowerCase().normalize("NFKC").replace(/\s+/g, " ").trim();

    function apply(animate) {
      const terms = norm(input.value).split(" ").filter(Boolean);
      let n = 0;
      tiles.forEach((t) => {
        const okF = filter === "all" || (filter === "cp" ? t.dataset.cp === "1" : t.dataset.group === filter);
        const hay = t.dataset.search + " " + norm(t.textContent);
        const okQ = terms.every((q) => hay.includes(q));
        const show = okF && okQ;
        if (show) n++;
        if (show && t.hidden) {
          t.hidden = false;
          if (io && animate) { t.classList.remove("in"); io.observe(t); }
        } else if (!show) {
          t.hidden = true;
        }
      });
      countEl.textContent = String(n);
      empty.hidden = n !== 0;
      clear.hidden = !input.value;
      buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.filter === filter)));
      if (window.ScrollTrigger) window.ScrollTrigger.refresh();
    }

    buttons.forEach((b) => b.addEventListener("click", () => {
      filter = b.dataset.filter;
      apply(true);
      const hash = filter === "all" ? " " : "#" + filter;
      history.replaceState(null, "", hash === " " ? location.pathname + location.search : hash);
    }));
    input.addEventListener("input", () => apply(true));
    input.addEventListener("keydown", (e) => { if (e.key === "Escape") { input.value = ""; apply(true); } });
    clear.addEventListener("click", () => { input.value = ""; apply(true); input.focus(); });

    // Deep links: cards/index.html#major, #cp, ?q=moon
    const fromHash = location.hash.slice(1);
    if (buttons.some((b) => b.dataset.filter === fromHash)) filter = fromHash;
    const q = new URLSearchParams(location.search).get("q");
    if (q) input.value = q;
    if (filter !== "all" || q) apply(false);

    // Tilt + neon glow per tile.
    if (finePointer && !reduced) {
      tiles.forEach((t) => {
        const frame = $(".lt-frame", t);
        const img = $("img", t);
        t.addEventListener("pointerenter", () => {
          if (!t.dataset.glow) {
            const g = img.complete ? glowOf(img) : null;
            if (g) { t.style.setProperty("--glow", g); t.dataset.glow = "1"; }
          }
        });
        t.addEventListener("pointermove", (e) => {
          const r = frame.getBoundingClientRect();
          const x = (e.clientX - r.left) / r.width - 0.5;
          const y = (e.clientY - r.top) / r.height - 0.5;
          frame.style.setProperty("--ry", (x * 14).toFixed(2) + "deg");
          frame.style.setProperty("--rx", (-y * 12).toFixed(2) + "deg");
          frame.style.setProperty("--gx", ((x + 0.5) * 100).toFixed(1) + "%");
          frame.style.setProperty("--gy", ((y + 0.5) * 100).toFixed(1) + "%");
        });
        t.addEventListener("pointerleave", () => {
          frame.style.setProperty("--ry", "0deg");
          frame.style.setProperty("--rx", "0deg");
        });
      });
    }

    // Entrance.
    if (hasGsap && !reduced) {
      const tl = gsap.timeline({ defaults: { ease: "power4.out" } });
      tl.from(".lib-head-text > *", { y: 50, opacity: 0, duration: 1.1, stagger: 0.09 })
        .from(".lib-fan img", {
          y: 120, opacity: 0, duration: 1.3, stagger: { each: 0.08, from: "center" },
        }, 0.1)
        .from(".lib-bar", { y: 30, opacity: 0, duration: 0.9 }, 0.45);
    }
  }

  /* ---------- Card page ---------- */
  function cardPage() {
    const root = $("[data-cx]");
    if (!root) return;
    const card = $("[data-cx-card]", root);
    const art = $("[data-cx-art]", root);
    const bg = $("[data-cx-bg]", root);
    const tilt = $("[data-cx-tilt]", root);
    const orientBtns = $$(".cx-seg button[data-orient]", root);
    const artBtns = $$(".cx-seg button[data-art]", root);
    const meanings = $(".cx-meaning", root);

    const paintGlow = () => {
      const g = glowOf(art);
      if (g) root.style.setProperty("--glow", g);
    };
    whenLoaded(art, paintGlow);

    /* Orientation */
    let orient = location.hash === "#reversed" ? "reversed" : "upright";
    let busy = false;
    function setOrient(next, animate) {
      if (busy && animate) return;
      orient = next;
      const commit = () => {
        root.dataset.orient = orient;
        orientBtns.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.orient === orient)));
      };
      const url = orient === "reversed" ? "#reversed" : location.pathname + location.search;
      history.replaceState(null, "", url);
      if (!animate || !hasGsap || reduced) { commit(); return; }
      busy = true;
      gsap.timeline({ onComplete: () => { busy = false; } })
        .to(card, { rotationY: 90, scale: 0.96, duration: 0.32, ease: "power2.in" })
        .add(commit)
        .set(card, { rotationY: -90 })
        .to(card, { rotationY: 0, scale: 1, duration: 0.55, ease: "power3.out" })
        .fromTo($$(".cx-m", meanings).concat($$(".cx-m-tag", meanings)),
          { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.6, ease: "power3.out", clearProps: "opacity,transform" }, 0.3);
    }
    orientBtns.forEach((b) => b.addEventListener("click", () => { if (b.dataset.orient !== orient) setOrient(b.dataset.orient, true); }));
    card.addEventListener("click", () => setOrient(orient === "upright" ? "reversed" : "upright", true));
    setOrient(orient, false);

    /* Night City / 1909 art */
    if (artBtns.length) {
      let kind = store.get("tarot-art") === "classic" ? "classic" : "cp";
      const pre = new Image();
      pre.src = art.dataset.classic;
      const commit = () => {
        const src = art.dataset[kind];
        art.src = src;
        art.width = +art.dataset[kind + "W"];
        art.height = +art.dataset[kind + "H"];
        if (bg) bg.src = src;
        tilt.style.setProperty("--ar", (art.width / art.height).toFixed(4));
        artBtns.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.art === kind)));
        whenLoaded(art, paintGlow);
      };
      const setArt = (next, animate) => {
        kind = next;
        store.set("tarot-art", kind);
        if (!animate || !hasGsap || reduced) { commit(); return; }
        gsap.timeline()
          .to(art, { opacity: 0, filter: "blur(10px) brightness(1.6)", duration: 0.28, ease: "power2.in" })
          .add(commit)
          .to(art, { opacity: 1, filter: "blur(0px) brightness(1)", duration: 0.6, ease: "power2.out", clearProps: "filter" });
      };
      artBtns.forEach((b) => b.addEventListener("click", () => { if (b.dataset.art !== kind) setArt(b.dataset.art, true); }));
      if (kind === "classic") setArt("classic", false);
    }

    /* 3D tilt */
    if (finePointer && !reduced && hasGsap) {
      const stage = tilt.parentElement;
      gsap.set(tilt, { transformPerspective: 1400 });
      const rx = gsap.quickTo(tilt, "rotationX", { duration: 0.7, ease: "power3.out" });
      const ry = gsap.quickTo(tilt, "rotationY", { duration: 0.7, ease: "power3.out" });
      stage.addEventListener("pointermove", (e) => {
        const r = tilt.getBoundingClientRect();
        const x = Math.max(-0.6, Math.min(0.6, (e.clientX - r.left) / r.width - 0.5));
        const y = Math.max(-0.6, Math.min(0.6, (e.clientY - r.top) / r.height - 0.5));
        ry(x * 18);
        rx(-y * 14);
        card.style.setProperty("--gx", ((x + 0.5) * 100).toFixed(1) + "%");
        card.style.setProperty("--gy", ((y + 0.5) * 100).toFixed(1) + "%");
      });
      stage.addEventListener("pointerleave", () => { rx(0); ry(0); });
    }

    /* Motion */
    if (hasGsap && !reduced) {
      gsap.timeline({ defaults: { ease: "power4.out" } })
        .from(tilt, { y: 70, rotationY: -28, rotationX: 8, opacity: 0, duration: 1.4, transformPerspective: 1400 })
        .from(".cx-intro > *", { y: 40, opacity: 0, duration: 1, stagger: 0.07, clearProps: "transform,opacity" }, 0.15)
        .from(".cx-hint", { opacity: 0, duration: 0.8 }, 0.9);
      if (window.ScrollTrigger) {
        gsap.registerPlugin(ScrollTrigger);
        $$(".cx-block, .cx-nb, .cx-cta > *", root).forEach((el) => {
          gsap.from(el, {
            y: 40, opacity: 0, duration: 1, ease: "power3.out", clearProps: "transform,opacity",
            scrollTrigger: { trigger: el, start: "top 90%", once: true },
          });
        });
      }
    }
  }

  library();
  cardPage();
})();
