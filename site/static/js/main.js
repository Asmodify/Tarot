/* Tarot site behaviour: smooth scroll, scroll scenes, reading, language. */
(function () {
  "use strict";

  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  const ROOT = window.SITE_ROOT || "";
  const I18N = JSON.parse($("#i18n").textContent);
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduced) document.documentElement.classList.add("reduced");

  const store = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } },
  };

  /* ---------- Language ---------- */
  let lang = store.get("tarot-lang") === "mn" ? "mn" : "en";
  let namesMn = window.CARD_NAMES_MN || null;

  function loadNames() {
    if (namesMn) return Promise.resolve(namesMn);
    return new Promise((resolve) => {
      const s = document.createElement("script");
      s.src = ROOT + "assets/js/names-mn.js";
      s.onload = () => { namesMn = window.CARD_NAMES_MN || {}; resolve(namesMn); };
      s.onerror = () => resolve({});
      document.head.appendChild(s);
    });
  }

  const englishNames = {};
  function cardName(id, fallback) {
    if (lang === "mn" && namesMn && namesMn[id]) return namesMn[id];
    return englishNames[id] || fallback;
  }

  function applyLang() {
    document.documentElement.lang = lang;
    const dict = I18N[lang];
    $$("[data-i18n]").forEach((el) => {
      const v = dict[el.dataset.i18n];
      if (v === undefined) return;
      el.textContent = v.replace(/\*/g, "");
    });
    $$("[data-i18n-placeholder]").forEach((el) => { el.placeholder = dict[el.dataset.i18nPlaceholder]; });
    $$("[data-card]").forEach((el) => {
      const id = el.dataset.card;
      if (!(id in englishNames)) englishNames[id] = el.textContent;
      el.textContent = cardName(id, el.textContent);
    });
    $$("[data-card-alt]").forEach((el) => {
      const id = el.dataset.cardAlt;
      el.textContent = lang === "mn" ? englishNames[id] || el.textContent : (namesMn && namesMn[id]) || el.textContent;
    });
    const manifesto = $("[data-manifesto]");
    if (manifesto) buildManifesto(manifesto);
    $$("[data-lang-toggle]").forEach((b) => { b.textContent = lang === "mn" ? "EN" : "MN"; });
    document.dispatchEvent(new CustomEvent("langchange"));
  }

  function setLang(next) {
    lang = next;
    store.set("tarot-lang", lang);
    (lang === "mn" ? loadNames() : Promise.resolve()).then(applyLang);
  }

  $$("[data-lang-toggle]").forEach((b) => b.addEventListener("click", () => setLang(lang === "mn" ? "en" : "mn")));

  /* ---------- Manifesto words ---------- */
  function buildManifesto(el) {
    const text = I18N[lang].manifesto;
    el.innerHTML = "";
    text.split(/(\*[^*]+\*)/).forEach((part) => {
      const red = part.startsWith("*");
      part.replace(/\*/g, "").split(/\s+/).filter(Boolean).forEach((w) => {
        const span = document.createElement("span");
        span.className = "w" + (red ? " red" : "");
        span.textContent = w;
        el.appendChild(span);
        el.appendChild(document.createTextNode(" "));
      });
    });
    if (window.ScrollTrigger && !reduced) {
      if (el._tween) { el._tween.scrollTrigger && el._tween.scrollTrigger.kill(); el._tween.kill(); }
      el._tween = gsap.to($$(".w", el), {
        opacity: 1,
        stagger: 0.12,
        ease: "none",
        scrollTrigger: { trigger: el, start: "top 75%", end: "bottom 45%", scrub: true },
      });
    } else {
      $$(".w", el).forEach((w) => { w.style.opacity = 1; });
    }
  }

  /* ---------- Smooth scroll + GSAP ---------- */
  const hasGsap = !!(window.gsap && window.ScrollTrigger);
  if (hasGsap) gsap.registerPlugin(ScrollTrigger);

  if (hasGsap && !reduced && window.Lenis) {
    const lenis = new Lenis({ lerp: 0.09, smoothWheel: true });
    lenis.on("scroll", ScrollTrigger.update);
    gsap.ticker.add((time) => lenis.raf(time * 1000));
    gsap.ticker.lagSmoothing(0);
    $$('a[href^="#"], a[href*="index.html#"]').forEach((a) => {
      a.addEventListener("click", (e) => {
        const hash = a.getAttribute("href").split("#")[1];
        const target = hash && document.getElementById(hash);
        if (target) { e.preventDefault(); lenis.scrollTo(target, { offset: 0 }); }
      });
    });
  }

  function reveals() {
    if (!hasGsap || reduced) return;
    $$(".reveal").forEach((el) => {
      gsap.fromTo(el, { opacity: 0, y: 30 }, {
        opacity: 1, y: 0, duration: 1, ease: "power3.out",
        scrollTrigger: { trigger: el, start: "top 92%", once: true },
      });
    });
  }

  /* ---------- Home: hero ---------- */
  function hero() {
    const sec = $("#hero");
    if (!sec) return;
    const pupil = $("#pupil", sec);
    window.addEventListener("pointermove", (e) => {
      if (!pupil) return;
      const x = (e.clientX / window.innerWidth - 0.5) * 2;
      const y = (e.clientY / window.innerHeight - 0.5) * 2;
      pupil.setAttribute("transform", `translate(${(x * 40).toFixed(1)} ${(y * 14).toFixed(1)})`);
    });
    if (!hasGsap || reduced) return;
    const tl = gsap.timeline({
      scrollTrigger: { trigger: sec, start: "top top", end: "+=140%", scrub: 1, pin: true },
    });
    tl.to("#colsL", { x: -520, ease: "power2.in" }, 0)
      .to("#colsR", { x: 520, ease: "power2.in" }, 0)
      .to("#arch", { y: -420, ease: "power2.in" }, 0)
      .to("#floor", { y: 220, opacity: 0, ease: "power1.in" }, 0)
      .to("#rays", { rotation: 40, svgOrigin: "800 520", opacity: 0.6 }, 0)
      .to("#sun", { scale: 2.6, svgOrigin: "800 520", ease: "power2.in" }, 0)
      .to("#figure", { scale: 3.2, svgOrigin: "800 880", opacity: 0, ease: "power2.in" }, 0.1)
      .to(".hero-title", { scale: 0.7, opacity: 0, ease: "power1.in" }, 0)
      .to(".scroll-cue", { opacity: 0, duration: 0.1 }, 0);
  }

  /* ---------- Home: deck rises and fans ---------- */
  function deckScene() {
    const sec = $("#deck");
    if (!sec) return;
    const cards = $$("[data-deck] .card", sec);
    const n = cards.length;
    if (!hasGsap || reduced) {
      cards.forEach((c, i) => { c.style.transform = `rotate(${(i - (n - 1) / 2) * 7}deg)`; });
      return;
    }
    gsap.set(cards, { y: "140%", rotation: 0 });
    gsap.set(".deck-caption", { opacity: 0, y: 40 });
    const tl = gsap.timeline({
      scrollTrigger: { trigger: sec, start: "top top", end: "+=180%", scrub: 1, pin: true },
    });
    tl.to(cards, { y: 0, stagger: 0.04, ease: "power3.out", duration: 1 })
      .to(cards, {
        rotation: (i) => (i - (n - 1) / 2) * 8.5,
        x: (i) => (i - (n - 1) / 2) * 6,
        ease: "power2.inOut", duration: 1.2,
      })
      .to(".deck-caption", { opacity: 1, y: 0, duration: 0.6 }, "-=0.6")
      .to(cards, { rotation: (i) => (i - (n - 1) / 2) * 12, duration: 0.8, ease: "none" });
  }

  /* ---------- Home: the reading ---------- */
  function shuffle(list) {
    const a = list.slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  function cardEl(card, faceUp) {
    const el = document.createElement("div");
    el.className = "card" + (faceUp ? " flipped" : "");
    el.innerHTML =
      '<div class="card-inner">' +
      '<div class="face back"><svg><use href="#card-back"/></svg></div>' +
      `<div class="face front">${card ? `<img src="${ROOT}cards/img/${card.img}" alt="">` : ""}</div>` +
      "</div>";
    return el;
  }

  function reading() {
    const fanEl = $("[data-fan]");
    if (!fanEl) return;
    const deck = JSON.parse($("#deck-data").textContent);
    deck.forEach((c) => { englishNames[c.id] = c.name; });
    const countEl = $("[data-count]");
    let picks = [];
    let pool = [];

    function layoutFan() {
      const cards = $$(".card", fanEl);
      const n = cards.length;
      const spread = Math.min(80, 44 + window.innerWidth / 28);
      cards.forEach((c, i) => {
        const angle = (i / (n - 1) - 0.5) * spread;
        c.dataset.angle = angle;
        if (hasGsap) gsap.set(c, { rotation: angle, y: 0 });
        else c.style.transform = `rotate(${angle}deg)`;
      });
    }

    function textFor(i) {
      const box = $(`[data-text="${i}"]`);
      const c = picks[i];
      if (!c) { box.classList.remove("on"); box.innerHTML = ""; return; }
      const name = lang === "mn" && namesMn && namesMn[c.id] ? namesMn[c.id] : c.name;
      box.innerHTML =
        `<h3>${name}</h3><div class="kw">${c.kw.join(" · ")}</div>` +
        `<p>${c.up[0] || ""}</p><a href="${ROOT}cards/${c.slug}.html">${I18N[lang].open} →</a>`;
    }

    function deal() {
      picks = [];
      pool = shuffle(deck);
      countEl.textContent = "0";
      $$("[data-slot]").forEach((s) => { s.innerHTML = ""; });
      [0, 1, 2].forEach((i) => textFor(i));
      fanEl.innerHTML = "";
      const shown = window.innerWidth < 640 ? 13 : 21;
      for (let i = 0; i < shown; i++) {
        const el = cardEl(null, false);
        el.setAttribute("role", "button");
        el.setAttribute("tabindex", "0");
        el.setAttribute("aria-label", "Card " + (i + 1));
        el.addEventListener("click", () => pick(el));
        el.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(el); } });
        if (hasGsap) {
          el.addEventListener("mouseenter", () => { if (!el.classList.contains("taken")) gsap.to(el, { y: -26, duration: 0.25, overwrite: "auto" }); });
          el.addEventListener("mouseleave", () => { if (!el.classList.contains("taken")) gsap.to(el, { y: 0, duration: 0.25, overwrite: "auto" }); });
        }
        fanEl.appendChild(el);
      }
      layoutFan();
      if (hasGsap && !reduced) {
        gsap.fromTo($$(".card", fanEl), { y: 160, opacity: 0 }, { y: 0, opacity: 1, stagger: 0.03, duration: 0.7, ease: "power3.out" });
      }
    }

    function pick(fanCard) {
      if (picks.length >= 3 || fanCard.classList.contains("taken")) return;
      const i = picks.length;
      const card = pool[i];
      picks.push(card);
      countEl.textContent = String(picks.length);
      const slot = $(`[data-slot="${i}"]`);
      const placed = cardEl(card, false);
      slot.appendChild(placed);
      const from = fanCard.getBoundingClientRect();
      const to = slot.getBoundingClientRect();
      fanCard.classList.add("taken");
      if (hasGsap) gsap.to(fanCard, { opacity: 0, y: -40, duration: 0.3, overwrite: true });
      const done = () => {
        placed.classList.add("flipped");
        setTimeout(() => { textFor(i); $(`[data-text="${i}"]`).classList.add("on"); }, 500);
      };
      if (hasGsap && !reduced) {
        gsap.from(placed, {
          x: from.left + from.width / 2 - (to.left + to.width / 2),
          y: from.top + from.height / 2 - (to.top + to.height / 2),
          scale: from.width / to.width,
          rotation: parseFloat(fanCard.dataset.angle) || 0,
          duration: 0.8,
          ease: "power3.inOut",
          onComplete: done,
        });
      } else {
        done();
      }
    }

    $("[data-shuffle]").addEventListener("click", deal);
    document.addEventListener("langchange", () => [0, 1, 2].forEach((i) => picks[i] && textFor(i)));
    window.addEventListener("resize", layoutFan);
    deal();
  }

  /* ---------- Home: card of the day ---------- */
  function daily() {
    const img = $("[data-daily-img]");
    if (!img) return;
    const deck = JSON.parse($("#deck-data").textContent);
    const d = new Date();
    const key = d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate();
    let h = key;
    h = ((h >>> 16) ^ h) * 0x45d9f3b; h = ((h >>> 16) ^ h) * 0x45d9f3b; h = (h >>> 16) ^ h;
    const card = deck[Math.abs(h) % deck.length];
    img.src = ROOT + "cards/img/" + card.img;
    img.alt = card.name;
    $$("[data-daily-link]").forEach((a) => { a.href = ROOT + "cards/" + card.slug + ".html"; });
    const render = () => {
      $("[data-daily-name]").textContent = lang === "mn" && namesMn && namesMn[card.id] ? namesMn[card.id] : card.name;
      $("[data-daily-fortune]").textContent = card.ft[0] ? "“" + card.ft[0] + "”" : "";
      $("[data-daily-date]").textContent = d.toLocaleDateString(lang === "mn" ? "mn-MN" : "en-GB", { day: "numeric", month: "long" });
    };
    render();
    document.addEventListener("langchange", render);
    const tilt = $("[data-tilt]");
    if (tilt && !reduced) {
      const box = tilt.parentElement;
      box.addEventListener("pointermove", (e) => {
        const r = box.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width - 0.5;
        const y = (e.clientY - r.top) / r.height - 0.5;
        tilt.style.transform = `rotateY(${x * 18}deg) rotateX(${-y * 18}deg)`;
      });
      box.addEventListener("pointerleave", () => { tilt.style.transform = ""; });
    }
  }

  /* ---------- Home: horizontal Major Arcana strip ---------- */
  function strip() {
    const wrap = $("#major");
    const track = $("[data-strip]");
    if (!wrap || !track || !hasGsap || reduced) {
      if (track) { track.style.width = "auto"; track.style.overflowX = "auto"; track.parentElement.style.overflow = "auto"; }
      return;
    }
    gsap.to(track, {
      x: () => -(track.scrollWidth - window.innerWidth),
      ease: "none",
      scrollTrigger: {
        trigger: wrap, start: "top top",
        end: () => "+=" + (track.scrollWidth - window.innerWidth),
        scrub: 1, pin: true, invalidateOnRefresh: true,
      },
    });
  }

  /* ---------- Library ---------- */
  function library() {
    const grid = $("[data-grid]");
    if (!grid) return;
    let filter = "all";
    const input = $("[data-search-input]");
    const apply = () => {
      const q = (input.value || "").trim().toLowerCase();
      $$("a", grid).forEach((a) => {
        const okF = filter === "all" || a.dataset.suit === filter;
        const okQ = !q || a.dataset.search.includes(q) || a.textContent.toLowerCase().includes(q);
        a.hidden = !(okF && okQ);
      });
      if (window.ScrollTrigger) ScrollTrigger.refresh();
    };
    $$("[data-filter]").forEach((b) => b.addEventListener("click", () => {
      filter = b.dataset.filter;
      $$("[data-filter]").forEach((x) => x.classList.toggle("on", x === b));
      apply();
    }));
    input.addEventListener("input", apply);
    if (hasGsap && !reduced) {
      gsap.from($$("a", grid).slice(0, 18), { y: 40, opacity: 0, stagger: 0.03, duration: 0.7, ease: "power3.out" });
    }
  }

  /* ---------- Card page ---------- */
  function cardPage() {
    const fig = $("[data-figure]");
    if (!fig) return;
    const btn = $("[data-flip]");
    const label = () => { btn.textContent = I18N[lang][fig.classList.contains("reversed") ? "show_up" : "show_rev"]; };
    btn.addEventListener("click", () => { fig.classList.toggle("reversed"); label(); });
    const artBtn = $("[data-art-toggle]");
    const img = $("[data-art-img]");
    let classic = false;
    const artLabel = () => { if (artBtn) artBtn.textContent = I18N[lang][classic ? "art_cp" : "art_classic"]; };
    if (artBtn) artBtn.addEventListener("click", () => {
      classic = !classic;
      img.src = classic ? img.dataset.classic : img.dataset.cp;
      artLabel();
    });
    document.addEventListener("langchange", () => { label(); artLabel(); });
  }

  hero();
  deckScene();
  reading();
  daily();
  strip();
  library();
  cardPage();
  reveals();
  if (lang === "mn") setLang("mn");
  else {
    $$("[data-card]").forEach((el) => { englishNames[el.dataset.card] = el.textContent; });
    const manifesto = $("[data-manifesto]");
    if (manifesto) buildManifesto(manifesto);
  }
  const header = $(".site-header");
  if (header) {
    const onScroll = () => header.classList.toggle("scrolled", window.scrollY > 40);
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }
  const refresh = () => window.ScrollTrigger && ScrollTrigger.refresh();
  window.addEventListener("load", refresh);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(refresh);
})();
