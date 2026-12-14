/* Reading page: choose a spread, shuffle, pick from the fan, flip, read. */
(function () {
  "use strict";

  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  const dataEl = $("#rd-data");
  const table = $("[data-rd-table]");
  if (!dataEl || !table) return;

  const ROOT = window.SITE_ROOT || "";
  const DATA = JSON.parse(dataEl.textContent);
  const I18N = JSON.parse($("#i18n").textContent);
  const BY_ID = {};
  DATA.cards.forEach((c) => { BY_ID[c.id] = c; });
  const SPREADS = DATA.spreads;
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const anim = !!window.gsap && !reduced;
  const KEY = "tarot-reading-last";
  const REVERSED_CHANCE = 0.25;

  const form = $("[data-rd-form]");
  const slotsEl = $("[data-rd-slots]");
  const fanEl = $("[data-rd-fan]");
  const statusEl = $("[data-rd-status]");
  const result = $("[data-rd-result]");
  const lastBtn = $("[data-rd-last]");

  const store = {
    get() { try { return JSON.parse(localStorage.getItem(KEY) || "null"); } catch (e) { return null; } },
    set(v) { try { localStorage.setItem(KEY, JSON.stringify(v)); return true; } catch (e) { return false; } },
  };

  /* ---------- Text helpers ---------- */
  const lang = () => (document.documentElement.lang === "mn" ? "mn" : "en");
  function tr(key, vars) {
    let s = (I18N[lang()] && I18N[lang()][key]);
    if (s === undefined || s === "") s = lang() === "en" ? "" : I18N.en[key];
    if (s === undefined) s = key;
    return String(s).replace(/\{(\w+)\}/g, (m, k) => (vars && k in vars ? vars[k] : m));
  }
  function field(card, f) {
    const mn = lang() === "mn" && card.mn && card.mn[f];
    return mn || card.en[f] || (f === "name" ? card.id : []);
  }
  const hasMnText = (card) => !!(card.mn && card.mn.up && card.mn.rev);
  const esc = (s) => String(s).replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
  const posLabel = (pos) => tr("pos_" + pos);
  const posDesc = (pos) => tr("pos_" + pos + "_d");
  const spreadName = (sp) => tr("sp_" + sp);
  const meanings = (pick) => field(pick.card, pick.rev ? "rev" : "up").slice(0, 3);

  /* ---------- State ---------- */
  let run = 0;           // increases on every new reading; stale callbacks check it
  let state = "idle";
  let spread = "ppf";
  let question = "";
  let pool = [];         // shuffled deck: [{card, rev}]
  let picks = [];        // [{card, rev, pos}]
  let fanCards = [];     // buttons in the fan
  let flipsDone = 0;
  let timeline = null;

  function setState(s) {
    state = s;
    table.dataset.state = s;
    renderStatus();
  }

  function shuffled() {
    const a = DATA.cards.map((card) => ({ card, rev: Math.random() < REVERSED_CHANCE }));
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  function scrollToEl(el, offset) {
    const top = el.getBoundingClientRect().top + window.scrollY - (offset || 0);
    window.scrollTo({ top: Math.max(0, top), behavior: reduced ? "auto" : "smooth" });
  }

  /* ---------- Status line ---------- */
  function renderStatus() {
    const n = SPREADS[spread].length;
    if (state === "shuffling") statusEl.textContent = tr("rd_shuffling");
    else if (state === "picking") {
      statusEl.innerHTML = esc(tr(n === 1 ? "rd_pick_1" : "rd_pick_n", { n })) +
        (n > 1 ? `<small>${picks.length} / ${n}</small>` : "");
    } else if (state === "revealing") statusEl.textContent = tr("rd_revealing");
    else if (state === "done") statusEl.textContent = spreadName(spread);
    else statusEl.textContent = "";
  }

  /* ---------- Slots ---------- */
  function buildSlots() {
    slotsEl.dataset.spread = spread;
    table.dataset.spread = spread;
    slotsEl.innerHTML = SPREADS[spread].map((pos, i) =>
      `<div class="rd-slot rd-slot-${pos}" data-slot="${i}">` +
      `<div class="rd-frame" data-n="${i + 1}"></div>` +
      `<div class="rd-slot-label"></div></div>`).join("");
    renderLabels();
  }

  function renderLabels() {
    $$(".rd-slot", slotsEl).forEach((slot) => {
      const i = +slot.dataset.slot;
      const pick = picks[i];
      const label = $(".rd-slot-label", slot);
      label.innerHTML = esc(posLabel(SPREADS[spread][i])) +
        (pick && pick.shown && pick.rev ? `<span class="rd-rev-mark"> · ${esc(tr("reversed"))}</span>` : "");
      const a = $("a", slot);
      if (a && pick) a.setAttribute("aria-label", `${posLabel(pick.pos)}: ${field(pick.card, "name")}${pick.rev ? " (" + tr("reversed") + ")" : ""}`);
    });
    markNext();
  }

  function markNext() {
    $$(".rd-slot", slotsEl).forEach((s, i) => s.classList.toggle("is-next", state === "picking" && i === picks.length));
  }

  function cardEl(pick, faceUp) {
    const el = document.createElement("div");
    el.className = "rd-card" + (pick.rev ? " is-rev" : "") + (faceUp ? " lit" : "");
    el.dataset.suit = pick.card.suit;
    el.innerHTML =
      `<div class="rd-card-inner"${faceUp ? ' style="transform:rotateY(180deg)"' : ""}>` +
      '<div class="rd-face rd-back"><svg><use href="#card-back"/></svg></div>' +
      `<div class="rd-face rd-front"><img src="${ROOT}cards/img/${pick.card.img}" alt="" decoding="async"></div>` +
      "</div><div class=\"rd-flash\"></div>";
    return el;
  }

  function linkCard(el, i) {
    const a = document.createElement("a");
    a.href = "#rd-item-" + i;
    a.addEventListener("click", (e) => {
      const item = document.getElementById("rd-item-" + i);
      if (!item) return;
      e.preventDefault();
      scrollToEl(item, 90);
    });
    el.appendChild(a);
  }

  /* ---------- Fan ---------- */
  function fanCount() {
    const w = window.innerWidth;
    return w < 640 ? 13 : w < 1100 ? 19 : 25;
  }

  function fanLayout() {
    const n = fanCards.length;
    if (!n) return [];
    const W = fanEl.clientWidth;
    const cw = fanCards[0].offsetWidth;
    const fh = fanCards[0].offsetHeight;
    const drop = fh * 0.34;
    let chord = Math.max(80, Math.min(W - cw - 16, 1400));
    let R = 0, half = 0;
    for (let pass = 0; pass < 2; pass++) {
      R = Math.max((chord * chord) / (8 * drop), chord / 2 / Math.sin(36 * Math.PI / 180));
      half = Math.asin(Math.min(1, chord / 2 / R));
      // a rotated card reaches further sideways than its own half width
      const side = (cw / 2) * Math.cos(half) + (fh / 2) * Math.sin(half) - cw / 2;
      chord = Math.max(80, Math.min(W - cw - 2 * side - 16, 1400));
    }
    R = Math.max((chord * chord) / (8 * drop), chord / 2 / Math.sin(36 * Math.PI / 180));
    half = Math.asin(Math.min(1, chord / 2 / R));
    const dropMax = R * (1 - Math.cos(half));
    const corner = Math.max(0, (cw / 2) * Math.sin(half) + (fh / 2) * Math.cos(half) - fh / 2);
    fanEl.style.setProperty("--rd-fan-h", Math.ceil(fh + dropMax + corner + 40) + "px");
    return fanCards.map((_, i) => {
      const a = n === 1 ? 0 : (i / (n - 1) - 0.5) * 2 * half;
      return { x: R * Math.sin(a), y: R * (1 - Math.cos(a)), r: a * 180 / Math.PI };
    });
  }

  function placeFan() {
    const pos = fanLayout();
    fanCards.forEach((b, i) => {
      b.dataset.r = pos[i].r;
      if (window.gsap) gsap.set(b, { x: pos[i].x, y: pos[i].y, rotation: pos[i].r });
      else b.style.transform = `translate(${pos[i].x}px, ${pos[i].y}px) rotate(${pos[i].r}deg)`;
    });
  }

  function buildFan() {
    fanEl.innerHTML = "";
    const n = fanCount();
    fanCards = [];
    for (let i = 0; i < n; i++) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "rd-fc";
      b.dataset.i = i;
      b.tabIndex = i === Math.floor(n / 2) ? 0 : -1;
      b.setAttribute("aria-label", `${tr("rd_card")} ${i + 1} / ${n}`);
      b.innerHTML = '<span class="rd-fc-inner"><svg aria-hidden="true"><use href="#card-back"/></svg></span>';
      b.addEventListener("click", () => pick(b));
      b.addEventListener("keydown", fanKeys);
      fanEl.appendChild(b);
      fanCards.push(b);
    }
  }

  function available() { return fanCards.filter((b) => !b.disabled); }

  function focusCard(b) {
    fanCards.forEach((x) => { x.tabIndex = x === b ? 0 : -1; });
    if (b) b.focus({ preventScroll: true });
  }

  function fanKeys(e) {
    const list = available();
    const i = list.indexOf(e.currentTarget);
    let next = null;
    if (e.key === "ArrowRight" || e.key === "ArrowDown") next = list[(i + 1) % list.length];
    else if (e.key === "ArrowLeft" || e.key === "ArrowUp") next = list[(i - 1 + list.length) % list.length];
    else if (e.key === "Home") next = list[0];
    else if (e.key === "End") next = list[list.length - 1];
    if (next) { e.preventDefault(); focusCard(next); }
  }

  function shuffleAnimation(token) {
    return new Promise((resolve) => {
      const pos = fanLayout();
      fanCards.forEach((b, i) => { b.dataset.r = pos[i].r; });
      if (!anim) { placeFan(); resolve(); return; }
      const cards = fanCards;
      const cw = cards[0].offsetWidth;
      gsap.set(cards, { x: 0, y: 0, rotation: () => gsap.utils.random(-3, 3), opacity: 0 });
      timeline = gsap.timeline({ onComplete: () => { if (token === run) resolve(); } });
      timeline
        .to(cards, { opacity: 1, y: (i) => -i * 0.6, duration: 0.5, stagger: 0.012, ease: "power2.out" })
        .addLabel("riffle");
      for (let r = 0; r < 2; r++) {
        timeline
          .to(cards, {
            x: (i) => (i % 2 ? 1 : -1) * cw * 0.62,
            y: (i) => -i * 0.6 - 10,
            rotation: (i) => (i % 2 ? 7 : -7),
            duration: 0.34, ease: "power2.inOut", stagger: 0.006,
          })
          .to(cards, {
            x: 0, y: (i) => -i * 0.6, rotation: () => gsap.utils.random(-2.5, 2.5),
            duration: 0.34, ease: "power2.inOut", stagger: { each: 0.012, from: "random" },
          });
      }
      timeline.to(cards, {
        x: (i) => pos[i].x, y: (i) => pos[i].y, rotation: (i) => pos[i].r,
        duration: 0.95, ease: "power3.inOut", stagger: { each: 0.018, from: "center" },
      }, "+=0.05");
    });
  }

  /* ---------- Flow ---------- */
  function reset() {
    run++;
    if (timeline) { timeline.kill(); timeline = null; }
    if (window.gsap) gsap.killTweensOf($$(".rd-fc, .rd-card, .rd-card-inner, .rd-flash", table));
    picks = [];
    flipsDone = 0;
    fanCards = [];
    fanEl.innerHTML = "";
    result.hidden = true;
  }

  function readForm() {
    const checked = $('input[name="spread"]:checked', form);
    spread = checked && SPREADS[checked.value] ? checked.value : "ppf";
    question = ($("#rd-q").value || "").trim().slice(0, 160);
  }

  function begin() {
    reset();
    readForm();
    const token = run;
    pool = shuffled();
    setState("shuffling");
    buildSlots();
    buildFan();
    scrollToEl(table, 0);
    shuffleAnimation(token).then(() => {
      if (token !== run) return;
      setState("picking");
      markNext();
      const mid = fanCards[Math.floor(fanCards.length / 2)];
      if (document.activeElement && form.contains(document.activeElement)) focusCard(mid);
      else fanCards.forEach((x) => { x.tabIndex = x === mid ? 0 : -1; });
    });
  }

  function preload(src) {
    const img = new Image();
    img.src = src;
    const ready = img.decode ? img.decode().catch(() => {}) : new Promise((r) => { img.onload = img.onerror = r; });
    return Promise.race([ready, new Promise((r) => setTimeout(r, 1500))]);
  }

  function pick(btn) {
    const n = SPREADS[spread].length;
    if (state !== "picking" || btn.disabled || picks.length >= n) return;
    const token = run;
    const k = picks.length;
    const drawn = pool[+btn.dataset.i];
    const p = { card: drawn.card, rev: drawn.rev, pos: SPREADS[spread][k], shown: false };
    picks.push(p);
    const loaded = preload(`${ROOT}cards/img/${p.card.img}`);

    // keep keyboard focus inside the fan
    const list = available();
    const idx = list.indexOf(btn);
    btn.disabled = true;
    btn.setAttribute("aria-hidden", "true");
    const rest = available();
    if (rest.length && document.activeElement === btn) focusCard(rest[Math.min(idx, rest.length - 1)]);
    else if (rest.length) rest[Math.min(idx, rest.length - 1)].tabIndex = 0;

    if (picks.length === n) setState("revealing"); else renderStatus();
    markNext();

    const slot = $(`[data-slot="${k}"]`, slotsEl);
    const frame = $(".rd-frame", slot);
    const el = cardEl(p, false);
    frame.appendChild(el);
    frame.classList.add("has-card");
    const inner = $(".rd-card-inner", el);

    let flown;
    if (anim) {
      const from = btn.getBoundingClientRect();
      const to = frame.getBoundingClientRect();
      const scale = btn.offsetWidth / frame.offsetWidth;
      gsap.to(btn, { opacity: 0, duration: 0.2, onComplete: () => { btn.style.visibility = "hidden"; } });
      flown = new Promise((resolve) => {
        gsap.fromTo(el, {
          x: from.left + from.width / 2 - (to.left + to.width / 2),
          y: from.top + from.height / 2 - (to.top + to.height / 2),
          rotation: parseFloat(btn.dataset.r) || 0, scale,
        }, { x: 0, y: 0, rotation: 0, scale: 1, duration: 0.8, ease: "power3.inOut", onComplete: resolve });
      });
    } else {
      btn.style.visibility = "hidden";
      flown = Promise.resolve();
    }

    Promise.all([flown, loaded]).then(() => {
      if (token !== run) return;
      const shown = () => {
        if (token !== run) return;
        p.shown = true;
        el.classList.add("lit");
        linkCard(el, k);
        renderLabels();
        flipsDone++;
        if (flipsDone === n) finish(token);
      };
      if (anim) {
        const flash = $(".rd-flash", el);
        gsap.timeline({ onComplete: shown })
          .to(el, { scale: 1.06, duration: 0.45, ease: "power2.out" }, 0)
          .to(inner, { rotateY: 180, duration: 0.95, ease: "power3.inOut" }, 0)
          .to(el, { scale: 1, duration: 0.5, ease: "power2.inOut" }, 0.45)
          .fromTo(flash, { opacity: 0.9, scale: 0.6 }, { opacity: 0, scale: 1.5, duration: 0.9, ease: "power2.out" }, 0.55);
      } else {
        inner.style.transform = "rotateY(180deg)";
        shown();
      }
    });
  }

  function finish(token) {
    setState("done");
    markNext();
    const saved = store.set({
      v: 1, spread, q: question, t: Date.now(),
      cards: picks.map((p) => [p.card.id, p.rev ? 1 : 0]),
    });
    renderResult();
    setNote(saved ? tr("rd_saved") : "");
    showLast();
    if (anim) {
      gsap.to(fanCards, { opacity: 0, y: "+=120", duration: 0.5, stagger: 0.01, ease: "power2.in",
        onComplete: () => { if (token === run) fanEl.innerHTML = ""; } });
      gsap.fromTo($$(".rd-item, .rd-result-head > *, .rd-result-actions", result), { opacity: 0, y: 30 },
        { opacity: 1, y: 0, duration: 0.8, stagger: 0.08, ease: "power3.out", delay: 0.5 });
    } else {
      fanEl.innerHTML = "";
    }
    fanCards = [];
    const read = $("[data-rd-read]");
    if (document.activeElement === document.body || table.contains(document.activeElement)) read.focus({ preventScroll: true });
  }

  /* ---------- Result ---------- */
  function summary() {
    const n = picks.length;
    const kw = (p, j) => {
      // in Mongolian, a card without Mongolian keywords is named instead of mixing in English words
      if (lang() === "mn" && !(p.card.mn && p.card.mn.kw)) return field(p.card, "name");
      const list = field(p.card, "kw");
      return (list[j || 0] || list[0] || field(p.card, "name")).toString();
    };
    let main;
    if (spread === "one") main = tr("sum_one", { a: field(picks[0].card, "name"), k1: kw(picks[0], 0), k2: kw(picks[0], 1) });
    else {
      const v = {};
      "abcde".split("").forEach((ch, i) => { if (picks[i]) v[ch] = kw(picks[i]); });
      main = tr("sum_" + spread, v);
    }
    const extra = [];
    const majors = picks.filter((p) => p.card.suit === "major").length;
    if (majors === 1 && n === 1) extra.push(tr("sum_major_1"));
    else if (majors >= 2) extra.push(tr("sum_major_n", { n: majors }));
    const revs = picks.filter((p) => p.rev).length;
    if (revs === 1) extra.push(tr("sum_rev_1"));
    else if (revs > 1) extra.push(tr("sum_rev_n", { n: revs }));
    if (n >= 3) {
      const counts = {};
      picks.forEach((p) => { if (p.card.suit !== "major") counts[p.card.suit] = (counts[p.card.suit] || 0) + 1; });
      const top = Object.entries(counts).sort((a, b) => b[1] - a[1]);
      if (top.length && top[0][1] >= 2 && (!top[1] || top[1][1] < top[0][1])) extra.push(tr("sum_" + top[0][0]));
    }
    return { main, extra };
  }

  function renderResult() {
    $("[data-rd-spread-name]", result).textContent = spreadName(spread);
    const asked = $("[data-rd-asked]", result);
    asked.hidden = !question;
    $("[data-rd-q]", result).textContent = question;
    const s = summary();
    $("[data-rd-summary]", result).innerHTML = esc(s.main) + (s.extra.length ? `<span>${esc(s.extra.join(" "))}</span>` : "");
    const items = $("[data-rd-items]", result);
    items.dataset.count = picks.length;
    items.innerHTML = picks.map((p, i) => {
      const name = field(p.card, "name");
      const ft = field(p.card, "ft")[0];
      const note = lang() === "mn" && !hasMnText(p.card) ? `<p class="rd-en">${esc(tr("rd_en_note"))}</p>` : "";
      return `<article class="rd-item" id="rd-item-${i}">
        <div class="rd-item-thumb${p.rev ? " is-rev" : ""}"><img src="${ROOT}cards/img/${p.card.img}" alt="${esc(name)}" loading="lazy" width="360" height="666"></div>
        <div class="rd-item-body">
          <p class="rd-item-pos">${i + 1} · ${esc(posLabel(p.pos))}<em>${esc(posDesc(p.pos))}</em></p>
          <h3>${esc(name)}${p.rev ? `<span class="rd-tag">${esc(tr("reversed"))}</span>` : ""}</h3>
          <ul class="rd-kw">${field(p.card, "kw").map((k) => `<li>${esc(k)}</li>`).join("")}</ul>
          ${note}
          <ul class="rd-means">${meanings(p).map((m) => `<li>${esc(m)}</li>`).join("")}</ul>
          ${!p.rev && ft && ft.length <= 90 ? `<p class="rd-ft">“${esc(ft)}”</p>` : ""}
          <a class="rd-more" href="${ROOT}cards/${p.card.slug}.html">${esc(tr("open"))} →</a>
        </div>
      </article>`;
    }).join("");
    result.hidden = false;
    const head = $(".rd-result-head", result);
    head.tabIndex = -1;
  }

  function asText() {
    const lines = [`TAROT · ${spreadName(spread)}`];
    if (question) lines.push(`${tr("rd_asked")}: ${question}`);
    lines.push("");
    picks.forEach((p, i) => {
      lines.push(`${i + 1}. ${posLabel(p.pos)}: ${field(p.card, "name")}${p.rev ? " (" + tr("reversed") + ")" : ""}`);
      lines.push(`   ${field(p.card, "kw").join(", ")}`);
      meanings(p).forEach((m) => lines.push(`   - ${m}`));
      lines.push("");
    });
    const s = summary();
    lines.push([s.main].concat(s.extra).join(" "));
    lines.push("");
    lines.push(location.href.split("#")[0]);
    return lines.join("\n");
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).then(() => true, () => legacyCopy(text));
    }
    return Promise.resolve(legacyCopy(text));
  }
  function legacyCopy(text) {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.cssText = "position:fixed;top:0;left:0;opacity:0;pointer-events:none";
    document.body.appendChild(ta);
    ta.select();
    let ok = false;
    try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
    ta.remove();
    return ok;
  }

  let noteTimer = 0;
  function setNote(text) {
    const note = $("[data-rd-note]", result);
    note.textContent = text;
    clearTimeout(noteTimer);
    if (text) noteTimer = setTimeout(() => { note.textContent = ""; }, 4000);
  }

  /* ---------- Last reading ---------- */
  function savedReading() {
    const s = store.get();
    if (!s || !SPREADS[s.spread] || !Array.isArray(s.cards) || s.cards.length !== SPREADS[s.spread].length) return null;
    if (!s.cards.every((c) => Array.isArray(c) && BY_ID[c[0]])) return null;
    return s;
  }

  function showLast() {
    const s = savedReading();
    lastBtn.hidden = !s;
    if (!s) return;
    const d = new Date(s.t || Date.now());
    const date = d.toLocaleDateString(lang() === "mn" ? "mn-MN" : "en-GB", { day: "numeric", month: "short" });
    const names = s.cards.map((c) => field(BY_ID[c[0]], "name")).join(", ");
    lastBtn.innerHTML = `${esc(tr("rd_last"))} · ${esc(date)} · ${esc(names)} — <b>${esc(tr("rd_view_last"))}</b>`;
  }

  function openLast() {
    const s = savedReading();
    if (!s) return;
    reset();
    spread = s.spread;
    question = typeof s.q === "string" ? s.q.slice(0, 160) : "";
    const radio = $(`input[name="spread"][value="${spread}"]`, form);
    if (radio) radio.checked = true;
    $("#rd-q").value = question;
    picks = s.cards.map((c, i) => ({ card: BY_ID[c[0]], rev: !!c[1], pos: SPREADS[spread][i], shown: true }));
    buildSlots();
    picks.forEach((p, i) => {
      const frame = $(`[data-slot="${i}"] .rd-frame`, slotsEl);
      const el = cardEl(p, true);
      linkCard(el, i);
      frame.appendChild(el);
      frame.classList.add("has-card");
    });
    setState("done");
    renderLabels();
    renderResult();
    setNote("");
    scrollToEl(table, 0);
    if (anim) {
      gsap.from($$(".rd-card", slotsEl), { opacity: 0, y: 40, rotationY: -25, duration: 0.9, stagger: 0.1, ease: "power3.out" });
    }
  }

  /* ---------- Wire up ---------- */
  form.addEventListener("submit", (e) => { e.preventDefault(); begin(); });
  lastBtn.addEventListener("click", openLast);
  $("[data-rd-new]", result).addEventListener("click", begin);
  $("[data-rd-copy]", result).addEventListener("click", () => {
    copyText(asText()).then((ok) => setNote(tr(ok ? "rd_copied" : "rd_copy_fail")));
  });
  $("[data-rd-read]").addEventListener("click", (e) => {
    e.preventDefault();
    e.stopImmediatePropagation();
    const head = $(".rd-result-head", result);
    scrollToEl(head, 90);
    head.focus({ preventScroll: true });
  });
  $("[data-rd-change]", result).addEventListener("click", (e) => {
    e.preventDefault();
    e.stopImmediatePropagation();
    scrollToEl($("#setup"), 0);
    const checked = $('input[name="spread"]:checked', form);
    if (checked) checked.focus({ preventScroll: true });
  });

  document.addEventListener("langchange", () => {
    renderStatus();
    if (slotsEl.children.length) renderLabels();
    if (!result.hidden && picks.length) renderResult();
    fanCards.forEach((b, i) => b.setAttribute("aria-label", `${tr("rd_card")} ${i + 1} / ${fanCards.length}`));
    showLast();
  });

  let resizeTimer = 0;
  window.addEventListener("resize", () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => {
      if (state === "picking") placeFan();
      else if (state === "shuffling" && timeline) { timeline.progress(1); }
    }, 120);
  });

  showLast();

  // hero: intro and a little pointer parallax
  const art = $(".rd-hero-art");
  if (anim) {
    gsap.from(".rd-hero-text > *", { y: 30, opacity: 0, duration: 1, stagger: 0.08, ease: "power3.out" });
    if (art) {
      gsap.from(art, { y: 90, opacity: 0, duration: 1.4, ease: "power3.out", delay: 0.15 });
      gsap.from(".rd-hero-card", { opacity: 0, duration: 1.2, stagger: 0.15, delay: 0.2 });
    }
  }
  if (art && anim && window.matchMedia("(hover: hover)").matches) {
    gsap.set(art, { transformPerspective: 1400 });
    const qx = gsap.quickTo(art, "rotationY", { duration: 0.8, ease: "power3.out" });
    const qy = gsap.quickTo(art, "rotationX", { duration: 0.8, ease: "power3.out" });
    window.addEventListener("pointermove", (e) => {
      if (window.scrollY > window.innerHeight) return;
      qx((e.clientX / window.innerWidth - 0.5) * 10);
      qy(-(e.clientY / window.innerHeight - 0.5) * 8);
    }, { passive: true });
  }
})();
