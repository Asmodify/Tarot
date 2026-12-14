/* Home page motion: hero deal, Major Arcana wheel, card of the day, card rows. */
(function () {
  "use strict";

  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  const root = document.documentElement;
  const ROOT = window.SITE_ROOT || "";
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const live = !!(window.gsap && window.ScrollTrigger) && !reduced;
  const I18N = (() => { try { return JSON.parse($("#i18n").textContent); } catch (e) { return { en: {}, mn: {} }; } })();
  const lang = () => (root.lang === "mn" ? "mn" : "en");
  const tr = (k) => (I18N[lang()] && I18N[lang()][k]) || I18N.en[k] || "";

  if (!$(".h-hero")) return;
  if (live) gsap.registerPlugin(ScrollTrigger);

  /* ---------- Hero ---------- */
  function hero() {
    const fan = $("[data-hero-fan]");
    const cards = $$(".hc-in", fan);
    const words = $$(".h-hero .h-in");
    root.classList.add("h-ready");
    if (!live) return;

    const intro = gsap.timeline({ defaults: { ease: "expo.out" } });
    intro
      .from(cards, {
        y: () => window.innerHeight * 0.7,
        rotation: (i) => (i - 2) * -12,
        opacity: 0,
        duration: 1.6,
        stagger: { each: 0.09, from: "center" },
      }, 0.1)
      .from(words, { y: 46, opacity: 0, duration: 1.2, stagger: 0.09, ease: "power3.out" }, 0.25);

    // Pointer parallax: the fan tilts towards the pointer.
    if (window.matchMedia("(pointer: fine)").matches) {
      const rx = gsap.quickTo(fan, "rotationX", { duration: 0.9, ease: "power3.out" });
      const ry = gsap.quickTo(fan, "rotationY", { duration: 0.9, ease: "power3.out" });
      window.addEventListener("pointermove", (e) => {
        if (window.scrollY > window.innerHeight) return;
        ry((e.clientX / window.innerWidth - 0.5) * 12);
        rx((e.clientY / window.innerHeight - 0.5) * -8);
      }, { passive: true });
    }

    // Scrolling away: the fan rises and fades, the copy drifts up.
    gsap.to(fan, {
      yPercent: -14, scale: 0.9, opacity: 0.25, ease: "none",
      scrollTrigger: { trigger: ".h-hero", start: "top top", end: "bottom top", scrub: true },
    });
    gsap.to(".h-hero-copy", {
      y: -80, opacity: 0, ease: "none",
      scrollTrigger: { trigger: ".h-hero", start: "35% top", end: "bottom top", scrub: true },
    });
  }

  /* ---------- Major Arcana: deck -> flip -> wheel ---------- */
  function showcase() {
    const sec = $(".sc");
    const stage = $("[data-sc-stage]");
    if (!sec || !stage || !live) return;
    sec.classList.add("live");

    const cards = $$(".sc-card", stage);
    const inners = cards.map((c) => $(".sc-inner", c));
    const caps = $$(".sc-cap", sec);
    const count = $("[data-sc-count]");
    const bar = $("[data-sc-bar]");
    const n = cards.length;
    const ring = n - 1; // the last card stays in the middle
    const SMALL = 0.34;
    const geo = { w: 800, h: 800, ch: 400, rx: 300, ry: 300 };

    function measure() {
      const r = stage.getBoundingClientRect();
      const narrow = window.innerWidth <= 860;
      geo.w = r.width;
      geo.h = r.height;
      geo.ch = Math.max(160, Math.min(r.height * (narrow ? 0.62 : 0.6), (r.width * 0.42) / 0.493));
      stage.style.setProperty("--ch", geo.ch.toFixed(1) + "px");
      const half = (geo.ch * SMALL) / 2;
      geo.ry = Math.max(40, r.height / 2 - half - 4);
      geo.rx = Math.min(Math.max(40, r.width / 2 - half - 4), geo.ry * 1.45);
    }
    measure();

    const angle = (i) => -90 + (i * 360) / ring;
    const ringX = (i) => geo.rx * Math.cos((angle(i) * Math.PI) / 180);
    const ringY = (i) => geo.ry * Math.sin((angle(i) * Math.PI) / 180);

    gsap.set(cards, {
      x: 0,
      y: (i) => (n - i) * -1.2 + geo.ch * 0.05,
      scale: 0.5,
      rotation: (i) => (((i * 37) % 7) - 3) * 1.1,
      zIndex: (i) => 100 - i,
    });
    gsap.set(inners, { rotationY: 180 });

    const START = 0.35;
    const tl = gsap.timeline({ defaults: { ease: "power2.inOut" } });
    cards.forEach((card, i) => {
      const t = START + i;
      tl.set(card, { zIndex: 200 }, t);
      tl.to(card, { x: 0, y: 0, scale: 1, rotation: 0, duration: 0.55, ease: "power3.out" }, t);
      tl.to(inners[i], { rotationY: 0, duration: 0.55 }, t);
      if (i < ring) {
        tl.set(card, { zIndex: 10 + i }, t + 0.8);
        tl.to(card, {
          x: () => ringX(i), y: () => ringY(i),
          scale: SMALL, rotation: angle(i) + 90,
          duration: 0.6,
        }, t + 0.8);
      }
    });
    tl.to({}, { duration: 0.6 });

    let current = -2;
    function setActive(idx) {
      if (idx === current) return;
      current = idx;
      caps.forEach((c, i) => {
        const on = i === idx;
        c.classList.toggle("on", on);
        c.setAttribute("aria-hidden", on ? "false" : "true");
        const link = $(".sc-link", c);
        if (link) link.tabIndex = on ? 0 : -1;
      });
      cards.forEach((c, i) => c.classList.toggle("is-active", i === idx));
      if (count) count.textContent = String(Math.max(0, idx)).padStart(2, "0");
    }
    setActive(-1);

    ScrollTrigger.create({
      animation: tl,
      trigger: sec,
      pin: ".sc-pin",
      start: "top top",
      end: () => "+=" + Math.round(window.innerHeight * 0.5 * n),
      scrub: 0.8,
      invalidateOnRefresh: true,
      onUpdate: () => {
        const time = tl.time();
        const idx = time < START + 0.2 ? -1 : Math.min(n - 1, Math.floor(time - START + 0.2));
        setActive(idx);
        if (bar) bar.style.transform = "scaleX(" + tl.progress().toFixed(4) + ")";
      },
    });
    ScrollTrigger.addEventListener("refreshInit", measure);
  }

  /* ---------- Card of the day ---------- */
  function today() {
    const sec = $(".day");
    let deck = [];
    try { deck = JSON.parse($("#home-deck").textContent); } catch (e) { return; }
    if (!sec || !deck.length) return;

    const d = new Date();
    const key = d.getFullYear() + "-" + (d.getMonth() + 1) + "-" + d.getDate();
    let h = 2166136261;
    for (let i = 0; i < key.length; i++) { h ^= key.charCodeAt(i); h = Math.imul(h, 16777619); }
    const card = deck[(h >>> 0) % deck.length];
    const src = ROOT + "cards/img/" + card.img;

    $("[data-day-img]").src = src;
    $("[data-day-glow]").src = src;
    $$("[data-day-link]").forEach((a) => { a.href = ROOT + "cards/" + card.slug + ".html"; });
    $("[data-day-quote]").textContent = card.ft[0] ? "“" + card.ft[0] + "”" : "";
    const kw = $("[data-day-kw]");
    kw.replaceChildren();
    card.kw.forEach((k) => { const li = document.createElement("li"); li.textContent = k; kw.appendChild(li); });
    const up = $("[data-day-up]");
    up.replaceChildren();
    card.up.forEach((k) => { const li = document.createElement("li"); li.textContent = k; up.appendChild(li); });

    const render = () => {
      const mn = lang() === "mn";
      const name = mn ? card.mn : card.name;
      $("[data-day-name]").textContent = name;
      $("[data-day-img]").alt = name;
      $("[data-day-date]").textContent = d.toLocaleDateString(mn ? "mn-MN" : "en-GB", { day: "numeric", month: "long" });
      $("[data-day-label]").textContent = card.arcana === "major"
        ? card.roman + " · " + tr("major")
        : tr("minor") + " · " + tr("f_" + card.suit);
    };
    render();
    document.addEventListener("langchange", render);

    if (!live) return;
    const inner = $("[data-day-inner]");
    const flip = $(".day-flip");
    gsap.set(inner, { rotationY: 180 });
    gsap.timeline({ scrollTrigger: { trigger: ".day-card", start: "top 78%", once: true } })
      .from(".day-glow", { opacity: 0, scale: 0.6, duration: 1.6, ease: "power2.out" }, 0)
      .to(inner, { rotationY: 0, duration: 1.5, ease: "expo.inOut" }, 0.1);

    if (window.matchMedia("(pointer: fine)").matches) {
      const rx = gsap.quickTo(flip, "rotationX", { duration: 0.6, ease: "power3.out" });
      const ry = gsap.quickTo(flip, "rotationY", { duration: 0.6, ease: "power3.out" });
      flip.addEventListener("pointermove", (e) => {
        const r = flip.getBoundingClientRect();
        ry(((e.clientX - r.left) / r.width - 0.5) * 16);
        rx(((e.clientY - r.top) / r.height - 0.5) * -16);
      });
      flip.addEventListener("pointerleave", () => { rx(0); ry(0); });
    }
  }

  /* ---------- Section copy rising in ---------- */
  function rise() {
    if (!live) return;
    const groups = [
      ".day-copy > *", ".how-head > *", ".step", ".how-cta",
      ".browse-head h2, .browse-head .eyebrow, .browse-side > *", ".browse-cta",
      ".get-copy > *", ".get-phone",
    ];
    groups.forEach((sel) => {
      const els = $$(sel);
      if (!els.length) return;
      gsap.set(els, { opacity: 0, y: 40 });
      ScrollTrigger.batch(els, {
        start: "top 90%",
        once: true,
        onEnter: (batch) => gsap.to(batch, { opacity: 1, y: 0, duration: 1.1, stagger: 0.08, ease: "power3.out", overwrite: true }),
      });
    });
  }

  /* ---------- Browse rows slide with the scroll ---------- */
  function rows() {
    if (!live) return;
    $$(".row").forEach((row) => {
      const dir = Number(row.dataset.row) || 1;
      gsap.fromTo(row, { xPercent: dir < 0 ? 0 : -18 }, {
        xPercent: dir < 0 ? -18 : 0,
        ease: "none",
        scrollTrigger: { trigger: ".rows", start: "top bottom", end: "bottom top", scrub: 0.6 },
      });
    });
  }

  hero();
  showcase();
  today();
  rise();
  rows();
  if (live) {
    window.addEventListener("load", () => ScrollTrigger.refresh());
  }
})();
