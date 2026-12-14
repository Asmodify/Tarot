"""Builds the Tarot website into site/dist from the shared deck in data/.

Usage (Python 3.9+, no packages needed):
    python site/build.py
    python -m http.server 8080 -d site/dist     # then open http://localhost:8080
"""
import html
import json
import re
import shutil
from pathlib import Path

import art

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DIST = SITE / "dist"
REPO_URL = "https://github.com/Asmodify/Tarot"

UI = {
    "en": {
        "nav_reading": "Reading", "nav_cards": "Cards", "nav_app": "App",
        "hero_sub": "Seventy-eight doors. Choose three.", "scroll": "Scroll",
        "manifesto": "Every card is a *mirror.* It does not tell you what will happen. It shows you what you *already know.*",
        "deck_title": "The Deck",
        "deck_text": "22 Major Arcana, 56 Minor. Drawn by Pamela Colman Smith in 1909, still the most read deck in the world.",
        "draw_eyebrow": "Your reading", "draw_title": "Draw three",
        "draw_lede": "Breathe. Hold your question in mind. Then pick three cards from the fan.",
        "past": "Past", "present": "Present", "future": "Future",
        "shuffle": "Shuffle again", "open": "Full meaning", "picked": "chosen",
        "daily_eyebrow": "Card of the day", "daily_cta": "Read this card",
        "strip_eyebrow": "The journey", "strip_title": "Major Arcana",
        "app_eyebrow": "Take it with you", "app_title": "The app",
        "app_text": "Free, offline, no account. A daily reading in your pocket, in English, Mongolian and Vietnamese.",
        "app_source": "Source on GitHub", "soon": "soon",
        "lib_title": "The Cards", "lib_sub": "All seventy-eight, with their upright and reversed meanings.",
        "f_all": "All", "f_major": "Major Arcana", "f_cups": "Cups", "f_pentacles": "Pentacles",
        "f_swords": "Swords", "f_wands": "Wands", "search": "Search a card or keyword",
        "upright": "Upright", "reversed": "Reversed", "fortune": "Fortune", "questions": "Questions to ask",
        "details": "Details", "show_rev": "Show reversed", "show_up": "Show upright",
        "prev": "Previous", "next": "Next", "all_cards": "All cards",
        "major": "Major Arcana", "minor": "Minor Arcana", "en_note": "",
        "credits": "Classic card art by Pamela Colman Smith (1909), public domain. Card texts from flutter_tarot_card, MIT License. For reflection and entertainment.",
        "cdpr": "Night City card art from Cyberpunk 2077 © CD PROJEKT RED. This is an unofficial fan work and is not approved/endorsed by CD PROJEKT RED.",
        "art_classic": "Classic 1909 art", "art_cp": "Night City art",
    },
    "mn": {
        "nav_reading": "Мэргэ", "nav_cards": "Хөзрүүд", "nav_app": "Апп",
        "hero_sub": "Далан найман хаалга. Гурвыг нь сонго.", "scroll": "Гүйлгэ",
        "manifesto": "Хөзөр бүр *толь.* Юу болохыг хэлдэггүй. Чиний *аль хэдийн мэддэг* зүйлийг харуулдаг.",
        "deck_title": "Хөзрийн багц",
        "deck_text": "Их арканы 22, бага арканы 56 хөзөр. 1909 онд Памела Колман Смит зурсан, өнөөг хүртэл дэлхийд хамгийн их уншигддаг багц.",
        "draw_eyebrow": "Таны мэргэ", "draw_title": "Гурвыг сонго",
        "draw_lede": "Амьсгаагаа ав. Асуултаа бод. Тэгээд дэлгэсэн хөзрөөс гурвыг сонго.",
        "past": "Өнгөрсөн", "present": "Одоо", "future": "Ирээдүй",
        "shuffle": "Дахин холих", "open": "Бүрэн утга", "picked": "сонгосон",
        "daily_eyebrow": "Өдрийн хөзөр", "daily_cta": "Энэ хөзрийг унших",
        "strip_eyebrow": "Аялал", "strip_title": "Их аркан",
        "app_eyebrow": "Үргэлж хамт", "app_title": "Апп",
        "app_text": "Үнэгүй, интернэтгүй ажиллана, бүртгэл шаардахгүй. Англи, монгол, вьетнам хэлээр.",
        "app_source": "GitHub дээрх код", "soon": "удахгүй",
        "lib_title": "Хөзрүүд", "lib_sub": "Бүх 78 хөзөр, шулуун ба урвуу утгатай нь.",
        "f_all": "Бүгд", "f_major": "Их аркан", "f_cups": "Цом", "f_pentacles": "Зоос",
        "f_swords": "Илд", "f_wands": "Таяг", "search": "Хөзөр эсвэл түлхүүр үг хайх",
        "upright": "Шулуун", "reversed": "Урвуу", "fortune": "Мэргэ", "questions": "Өөрөөсөө асуух",
        "details": "Дэлгэрэнгүй", "show_rev": "Урвуугаар харах", "show_up": "Шулуунаар харах",
        "prev": "Өмнөх", "next": "Дараах", "all_cards": "Бүх хөзөр",
        "major": "Их аркан", "minor": "Бага аркан", "en_note": "Утгууд одоохондоо англиар байна.",
        "credits": "Сонгодог зургийг Памела Колман Смит (1909) зурсан, нийтийн өмч. Тайлбарууд flutter_tarot_card (MIT). Тусгал, зугаа цэнгэлд зориулав.",
        "cdpr": "Night City хөзрийн зураг Cyberpunk 2077-оос © CD PROJEKT RED. Энэ бол албан бус фэн бүтээл бөгөөд CD PROJEKT RED баталгаажуулаагүй.",
        "art_classic": "Сонгодог 1909 зураг", "art_cp": "Night City зураг",
    },
}

ROMAN = ["0", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII",
         "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX", "XXI"]


def esc(s):
    return html.escape(str(s), quote=True)


def slugify(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def t(key):
    """An element that the language switcher fills in. English is the default text."""
    return f'<span data-i18n="{key}">{esc(UI["en"][key])}</span>'


def load():
    deck = json.loads((ROOT / "data/cards.json").read_text(encoding="utf-8"))["cards"]
    mn = json.loads((ROOT / "data/i18n/mn.json").read_text(encoding="utf-8"))
    for c in deck:
        c["slug"] = slugify(c["name"])
        c["name_mn"] = mn.get("cards", {}).get(c["id"], {}).get("name", c["name"])
        c["classic"] = c["img"]
        c["has_cp"] = (SITE / "img" / "cp" / f'{c["id"]}.jpg').exists()
        if c["has_cp"]:
            c["img"] = f'cp/{c["id"]}.jpg'
    return deck


def page(title, body, rel, description, current="", css=(), js=()):
    """Wraps a page body. rel is the path prefix back to the site root ('' or '../')."""
    def nav(key, href, cls=""):
        cur = ' aria-current="page"' if key == current else ""
        return f'<a class="{cls}" href="{rel}{href}"{cur}>{t("nav_" + key)}</a>'
    return f'''<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="theme-color" content="#120e0e">
<link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{rel}assets/css/fonts.css">
<link rel="stylesheet" href="{rel}assets/vendor/lenis.css">
<link rel="stylesheet" href="{rel}assets/css/site.css">
{"".join(f'<link rel="stylesheet" href="{rel}assets/css/{c}">' for c in css)}
<script>document.documentElement.classList.replace("no-js","js");window.SITE_ROOT={json.dumps(rel)};</script>
</head>
<body>
{art.sprite()}
<div class="grain" aria-hidden="true"></div>
<header class="site-header">
  <a class="logo" href="{rel}index.html">TAROT</a>
  <nav class="nav">
    {nav("reading", "index.html#draw", "hide-sm")}
    {nav("cards", "cards/index.html")}
    {nav("app", "index.html#app", "hide-sm")}
    <button class="lang" type="button" data-lang-toggle aria-label="Language">MN</button>
  </nav>
</header>
<main>
{body}
</main>
<footer class="site-footer">
  <p class="big">TAROT</p>
  <p>{t("credits")}</p>
  <p>{t("cdpr")}</p>
  <p><a href="{REPO_URL}">{REPO_URL.replace("https://", "")}</a></p>
</footer>
<script type="application/json" id="i18n">{json.dumps(UI, ensure_ascii=False)}</script>
<script src="{rel}assets/vendor/gsap.min.js"></script>
<script src="{rel}assets/vendor/ScrollTrigger.min.js"></script>
<script src="{rel}assets/vendor/lenis.min.js"></script>
<script src="{rel}assets/js/main.js"></script>
{"".join(f'<script src="{rel}assets/js/{j}"></script>' for j in js)}
</body>
</html>
'''


def card_label(c):
    if c["arcana"] == "major":
        return f'{ROMAN[int(c["number"])]} · Major Arcana'
    return f'{c["suit"].title()}'


def home(deck):
    majors = [c for c in deck if c["arcana"] == "major"]
    js_deck = [{
        "id": c["id"], "slug": c["slug"], "name": c["name"], "mn": c["name_mn"],
        "img": c["img"], "kw": c["keywords"][:4], "up": c["meanings"]["upright"][:2],
        "ft": c["fortune_telling"][:1],
    } for c in deck]
    manifesto_words = []
    for part in re.split(r"(\*[^*]+\*)", UI["en"]["manifesto"]):
        red = part.startswith("*")
        for w in part.strip("*").split():
            manifesto_words.append(f'<span class="w{" red" if red else ""}">{esc(w)}</span>')
    deck_cards = "".join(
        f'<div class="card"><div class="card-inner"><div class="face back"><svg><use href="#card-back"/></svg></div></div></div>'
        for _ in range(14))
    strip = "".join(
        f'<a href="cards/{c["slug"]}.html"><div class="num">{ROMAN[int(c["number"])]}</div>'
        f'<img class="duo-img" src="cards/img/{c["img"]}" alt="{esc(c["name"])}" loading="lazy" width="350" height="600">'
        f'<div class="name" data-card="{c["id"]}">{esc(c["name"])}</div></a>'
        for c in majors)
    body = f'''
<section class="scene hero" id="hero">
  {art.hero_svg()}
  <div class="hero-title">
    <h1 class="display">TAROT</h1>
    <p>{t("hero_sub")}</p>
  </div>
  <div class="scroll-cue">{t("scroll")}</div>
</section>

<section class="manifesto" id="manifesto">
  <p data-manifesto>{" ".join(manifesto_words)}</p>
</section>

<section class="scene deck-scene" id="deck">
  {art.hatch_bg()}
  <div class="deck" data-deck>{deck_cards}</div>
  <div class="deck-caption">
    <p class="eyebrow">I · II · III</p>
    <h2 class="display">{t("deck_title")}</h2>
    <p>{t("deck_text")}</p>
  </div>
</section>

<section class="draw" id="draw">
  <p class="eyebrow reveal">{t("draw_eyebrow")}</p>
  <h2 class="display reveal">{t("draw_title")}</h2>
  <p class="lede reveal">{t("draw_lede")}</p>
  <div class="fan" data-fan aria-label="Face-down cards"></div>
  <p class="eyebrow" style="color:var(--muted)"><span data-count>0</span>/3 {t("picked")}</p>
  <div class="spread">
    <div class="slot"><div class="slot-label">{t("past")}</div><div class="slot-card" data-slot="0"></div><div class="slot-text" data-text="0"></div></div>
    <div class="slot"><div class="slot-label">{t("present")}</div><div class="slot-card" data-slot="1"></div><div class="slot-text" data-text="1"></div></div>
    <div class="slot"><div class="slot-label">{t("future")}</div><div class="slot-card" data-slot="2"></div><div class="slot-text" data-text="2"></div></div>
  </div>
  <div class="draw-actions"><button class="btn" type="button" data-shuffle>{t("shuffle")}</button></div>
</section>

<section class="daily" id="daily">
  <div class="daily-card"><div class="tilt" data-tilt><a data-daily-link href="cards/index.html"><img data-daily-img src="cards/img/m00.jpg" alt="" width="350" height="600"></a></div></div>
  <div>
    <p class="eyebrow reveal">{t("daily_eyebrow")} · <span data-daily-date></span></p>
    <h2 class="display reveal" data-daily-name>&nbsp;</h2>
    <p class="fortune reveal" data-daily-fortune></p>
    <a class="btn reveal" data-daily-link href="cards/index.html">{t("daily_cta")}</a>
  </div>
</section>

<section class="strip-wrap" id="major">
  <div class="strip-head">
    <p class="eyebrow">{t("strip_eyebrow")}</p>
    <h2 class="display">{t("strip_title")}</h2>
  </div>
  <div class="strip" data-strip>{strip}</div>
</section>

<section class="app" id="app">
  <div>
    <p class="eyebrow reveal">{t("app_eyebrow")}</p>
    <h2 class="display reveal">{t("app_title")}</h2>
    <p class="reveal">{t("app_text")}</p>
    <div class="platforms reveal">
      <span class="tag">Android</span><span class="tag">Windows</span><span class="tag">Linux</span><span class="tag">macOS</span>
      <span class="tag soon">iOS · {t("soon")}</span><span class="tag soon">Telegram · {t("soon")}</span>
    </div>
    <p class="reveal" style="margin-top:28px"><a class="btn" href="{REPO_URL}">{t("app_source")}</a></p>
  </div>
  <div class="phone reveal"><img src="assets/app-screen.png" alt="The Tarot app" width="390" height="844" loading="lazy"></div>
</section>
<script type="application/json" id="deck-data">{json.dumps(js_deck, ensure_ascii=False)}</script>
'''
    return page("Tarot · Seventy-eight doors", body, "",
                "Free tarot readings online: draw three cards, card of the day, and all 78 cards explained.")


# ---------- Card library + card pages (cards/index.html, cards/<slug>.html) ----------

CARDS_UI = {
    "en": {
        "lib_eyebrow": "The deck", "lib_lede": "Seventy-eight cards. Thirty-eight lit in neon by Night City, the rest in Pamela Colman Smith's 1909 ink.",
        "lib_cards": "cards", "lib_empty": "No card answers to that. Try another word.", "lib_clear": "Clear",
        "lib_showing": "Showing", "lib_of": "of",
        "cx_meaning": "Meaning", "cx_orient": "Orientation", "cx_art": "Art", "cx_art_cp": "Night City", "cx_art_classic": "1909",
        "cx_fortune": "Fortune telling", "cx_questions": "Questions to ask yourself", "cx_facts": "Correspondences",
        "cx_archetype": "Archetype", "cx_element": "Element", "cx_numerology": "Numerology", "cx_hebrew": "Hebrew letter",
        "cx_astrology": "Astrology", "cx_myth": "Myth & spirit", "cx_affirmation": "Affirmation", "cx_arcana": "Arcana", "cx_suit": "Suit",
        "cx_cta_eyebrow": "Your turn", "cx_cta_title": "Ask the cards", "cx_cta_text": "Hold a question in mind, shuffle, and draw a spread of your own.",
        "cx_cta": "Draw a reading", "cx_tap_flip": "Tap the card to turn it",
        "el_air": "Air", "el_water": "Water", "el_fire": "Fire", "el_earth": "Earth",
    },
    "mn": {
        "lib_eyebrow": "Хөзрийн багц", "lib_lede": "Далан найман хөзөр. Гучин найм нь Night City-ийн неон гэрэлд, бусад нь Памела Колман Смитийн 1909 оны бэхэн зурагт.",
        "lib_cards": "хөзөр", "lib_empty": "Тохирох хөзөр олдсонгүй. Өөр үгээр хайж үзээрэй.", "lib_clear": "Цэвэрлэх",
        "lib_showing": "Харуулж буй", "lib_of": "/",
        "cx_meaning": "Утга", "cx_orient": "Байрлал", "cx_art": "Зураг", "cx_art_cp": "Night City", "cx_art_classic": "1909",
        "cx_fortune": "Мэргэ төлөг", "cx_questions": "Өөрөөсөө асуух асуултууд", "cx_facts": "Холбогдол",
        "cx_archetype": "Архетип", "cx_element": "Махбод", "cx_numerology": "Нумерологи", "cx_hebrew": "Еврей үсэг",
        "cx_astrology": "Зурхай", "cx_myth": "Домог ба сүнс", "cx_affirmation": "Батламж", "cx_arcana": "Аркан", "cx_suit": "Өнгө",
        "cx_cta_eyebrow": "Таны ээлж", "cx_cta_title": "Хөзрөөс асуу", "cx_cta_text": "Асуултаа бодож, хөзрөө холиод өөрийн мэргэг татаарай.",
        "cx_cta": "Мэргэ татах", "cx_tap_flip": "Эргүүлэхийн тулд хөзөр дээр дар",
        "el_air": "Агаар", "el_water": "Ус", "el_fire": "Гал", "el_earth": "Шороо",
    },
}
for _lang in UI:
    UI[_lang].update(CARDS_UI[_lang])

SUIT_ELEMENT = {"cups": "water", "pentacles": "earth", "swords": "air", "wands": "fire"}
_MN_CARDS = None


def mn_card(cid):
    """Mongolian card text from data/i18n/mn.json (may be partial or empty)."""
    global _MN_CARDS
    if _MN_CARDS is None:
        _MN_CARDS = json.loads((ROOT / "data/i18n/mn.json").read_text(encoding="utf-8")).get("cards", {})
    return _MN_CARDS.get(cid, {}) or {}


def jpeg_size(path):
    """(width, height) of a JPEG without any image library."""
    b = Path(path).read_bytes()
    i = 2
    while i < len(b) - 9:
        if b[i] != 0xFF:
            i += 1
            continue
        marker = b[i + 1]
        length = int.from_bytes(b[i + 2:i + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(b[i + 7:i + 9], "big"), int.from_bytes(b[i + 5:i + 7], "big")
        i += 2 + length
    return 360, 626


def img_size(rel):
    p = SITE / "img" / rel if rel.startswith("cp/") else ROOT / "images" / rel
    return jpeg_size(p)


def bi(en, mn, render, tag="div", cls=""):
    """English and (when present) Mongolian versions; CSS shows the one matching <html lang>."""
    c = f" {cls}" if cls else ""
    if mn:
        return (f'<{tag} class="bi{c}" lang="en">{render(en)}</{tag}>'
                f'<{tag} class="bi{c}" lang="mn">{render(mn)}</{tag}>')
    return f'<{tag} class="{cls}" lang="en">{render(en)}</{tag}>' if cls else render(en)


def num_label(c):
    if c["arcana"] == "major":
        return ROMAN[int(c["number"])]
    n = int(c["number"])
    return ["", "A", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "P", "Kn", "Q", "K"][n] if n < 15 else str(n)


def arcana_label(c):
    return t("major") if c["arcana"] == "major" else t("f_" + c["suit"])


def library(deck):
    counts = {"all": len(deck), "major": sum(c["arcana"] == "major" for c in deck),
              "cp": sum(bool(c["has_cp"]) for c in deck)}
    for s in SUIT_ELEMENT:
        counts[s] = sum(c["arcana"] == "minor" and c["suit"] == s for c in deck)

    tiles = []
    for i, c in enumerate(deck):
        m = mn_card(c["id"])
        words = [c["name"], c["name_mn"], *c["keywords"], *(m.get("keywords") or [])]
        group = "major" if c["arcana"] == "major" else c["suit"]
        w, h = img_size(c["img"])
        kw_en = " · ".join(c["keywords"][:3])
        kw_mn = " · ".join((m.get("keywords") or [])[:3])
        tiles.append(
            f'<a class="lt" href="{c["slug"]}.html" data-group="{group}" data-cp="{1 if c["has_cp"] else 0}" '
            f'data-search="{esc(" ".join(words).lower())}">'
            f'<span class="lt-frame">'
            f'<img src="img/{c["img"]}" alt="{esc(c["name"])}" width="{w}" height="{h}" '
            f'loading="{"eager" if i < 8 else "lazy"}" decoding="async">'
            f'<span class="lt-glare" aria-hidden="true"></span>'
            f'{"<span class=lt-badge aria-hidden=true>NC</span>" if c["has_cp"] else ""}'
            f'</span>'
            f'<span class="lt-meta"><span class="lt-num">{num_label(c)}</span>'
            f'<span class="lt-name" data-card="{c["id"]}">{esc(c["name"])}</span>'
            f'<span class="lt-sub">{arcana_label(c)}</span>'
            f'{bi(kw_en, kw_mn, esc, "span", "lt-kw")}</span>'
            f'</a>')

    filters = "".join(
        f'<button type="button" class="lf" data-filter="{k}" aria-pressed="{"true" if k == "all" else "false"}">'
        f'{t(label)}<span class="lf-n">{counts[k]}</span></button>'
        for k, label in [("all", "f_all"), ("major", "f_major"), ("cups", "f_cups"), ("pentacles", "f_pentacles"),
                         ("swords", "f_swords"), ("wands", "f_wands"), ("cp", "art_cp")])
    hero_ids = ["m00", "m16", "m13", "m18", "m19"]
    by_id = {c["id"]: c for c in deck}
    hero_art = "".join(
        f'<img src="img/{by_id[i]["img"]}" alt="" width="360" height="730" decoding="async">'
        for i in hero_ids if i in by_id)
    body = f'''
<div class="lib">
  <header class="lib-head">
    <div class="lib-head-text">
      <p class="eyebrow">{t("lib_eyebrow")} · 78</p>
      <h1 class="display lib-title">{t("lib_title")}</h1>
      <p class="lib-lede">{t("lib_lede")}</p>
    </div>
    <div class="lib-fan" aria-hidden="true">{hero_art}</div>
  </header>
  <div class="lib-bar" data-lib-bar>
    <div class="lib-filters" role="group" aria-label="Filter">{filters}</div>
    <div class="lib-search">
      <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>
      <input type="search" data-lib-search placeholder="{esc(UI["en"]["search"])}" data-i18n-placeholder="search" aria-label="Search" autocomplete="off" spellcheck="false">
      <button type="button" class="lib-clear" data-lib-clear hidden>{t("lib_clear")}</button>
    </div>
    <p class="lib-status" aria-live="polite">{t("lib_showing")} <b data-lib-count>{len(deck)}</b> {t("lib_of")} 78 {t("lib_cards")}</p>
  </div>
  <div class="lib-grid" data-lib-grid>{"".join(tiles)}</div>
  <p class="lib-empty" data-lib-empty hidden>{t("lib_empty")}</p>
</div>'''
    return page("All 78 tarot cards · Tarot", body, "../",
                "All 78 tarot cards with upright and reversed meanings, in Night City and classic 1909 art.",
                current="cards", css=["cards.css"], js=["cards.js"])


def card_page(c, prev, nxt):
    m = mn_card(c["id"])
    mm = m.get("meanings") or {}

    def ul(items):
        return "<ul class=\"cx-list\">" + "".join(f"<li>{esc(i)}</li>" for i in items) + "</ul>"

    def chips(items):
        return "".join(f'<li>{esc(k)}</li>' for k in items)

    missing = not all([m.get("keywords"), m.get("fortune_telling"), mm.get("upright"), mm.get("reversed"), m.get("questions")])

    # Facts
    facts = []
    if c.get("archetype"):
        facts.append(("cx_archetype", c["archetype"], m.get("archetype")))
    if c.get("elemental"):
        el = c["elemental"].rstrip(".")
        simple = "el_" + el.lower()
        facts.append(("cx_element", el, m.get("elemental") or (UI["mn"][simple] if simple in UI["mn"] else None)))
    elif c["arcana"] == "minor":
        el = SUIT_ELEMENT[c["suit"]]
        facts.append(("cx_element", UI["en"]["el_" + el], UI["mn"]["el_" + el]))
    for key, field in [("cx_numerology", "numerology"), ("cx_hebrew", "hebrew_alphabet"), ("cx_astrology", "astrology")]:
        if c.get(field):
            facts.append((key, c[field], m.get(field)))
    facts_html = "".join(
        f'<div class="cx-fact"><dt>{t(k)}</dt><dd>{bi(v, vm, esc, "span")}</dd></div>' for k, v, vm in facts)
    quotes = ""
    if c.get("affirmation"):
        quotes += (f'<figure class="cx-quote"><figcaption>{t("cx_affirmation")}</figcaption>'
                   f'<blockquote>{bi(c["affirmation"].strip(chr(34)), (m.get("affirmation") or "").strip(chr(34)), esc, "p")}</blockquote></figure>')
    if c.get("mythical_spiritual"):
        quotes += (f'<figure class="cx-quote"><figcaption>{t("cx_myth")}</figcaption>'
                   f'<blockquote>{bi(c["mythical_spiritual"], m.get("mythical_spiritual"), esc, "p")}</blockquote></figure>')

    cw, ch = img_size(c["img"])
    kw, kh = img_size(c["classic"])
    art_switch = ""
    if c["has_cp"]:
        art_switch = (f'<div class="cx-seg cx-artseg" role="group" aria-label="{UI["en"]["cx_art"]}">'
                      f'<span class="cx-seg-label">{t("cx_art")}</span>'
                      f'<button type="button" data-art="cp" aria-pressed="true">{t("cx_art_cp")}</button>'
                      f'<button type="button" data-art="classic" aria-pressed="false">{t("cx_art_classic")}</button></div>')

    def neighbour(n, cls, key):
        w, h = img_size(n["img"])
        return (f'<a class="cx-nb {cls}" href="{n["slug"]}.html" rel="{"prev" if key == "prev" else "next"}">'
                f'<img src="img/{n["img"]}" alt="" width="{w}" height="{h}" loading="lazy" decoding="async">'
                f'<span class="cx-nb-text"><small>{t(key)}</small>'
                f'<span class="cx-nb-num">{num_label(n)}</span>'
                f'<span class="cx-nb-name" data-card="{n["id"]}">{esc(n["name"])}</span></span></a>')

    # A short fortune line as the pull quote under the name; long ones stay in the body.
    lead_en = c["fortune_telling"][0] if c["fortune_telling"] and len(c["fortune_telling"][0]) <= 90 else ""
    lead_mn = (m.get("fortune_telling") or [""])[0]
    eyebrow = (t("major") if c["arcana"] == "major"
               else f'{t("minor")} · {t("f_" + c["suit"])}')
    body = f'''
<div class="cx" data-cx data-orient="upright">
  <div class="cx-bg" aria-hidden="true"><img src="img/{c["img"]}" alt="" width="{cw}" height="{ch}" data-cx-bg></div>
  <section class="cx-hero">
    <div class="cx-stage">
      <div class="cx-tilt" data-cx-tilt style="--ar:{cw / ch:.4f}">
        <button type="button" class="cx-card" data-cx-card aria-label="{esc(c["name"])}: {UI["en"]["upright"]} / {UI["en"]["reversed"]}">
          <img src="img/{c["img"]}" alt="{esc(c["name"])}" width="{cw}" height="{ch}" data-cx-art
               data-cp="img/{c["img"]}" data-cp-w="{cw}" data-cp-h="{ch}"
               data-classic="img/{c["classic"]}" data-classic-w="{kw}" data-classic-h="{kh}" fetchpriority="high">
          <span class="cx-glare" aria-hidden="true"></span>
        </button>
      </div>
      <p class="cx-hint">{t("cx_tap_flip")}</p>
    </div>
    <div class="cx-intro">
      <nav class="cx-crumb" aria-label="Breadcrumb"><a href="index.html">{t("all_cards")}</a><span aria-hidden="true">/</span>{eyebrow}</nav>
      <p class="cx-numeral" aria-hidden="true">{num_label(c)}</p>
      <h1 class="display cx-name" data-card="{c["id"]}">{esc(c["name"])}</h1>
      <p class="cx-alt" data-card-alt="{c["id"]}">{esc(c["name_mn"])}</p>
      {bi(c["keywords"], m.get("keywords"), chips, "ul", "cx-chips")}
      {bi(lead_en, lead_mn, lambda s: f"“{esc(s)}”", "p", "cx-lead") if lead_en else ""}
      <div class="cx-controls">
        <div class="cx-seg" role="group" aria-label="{UI["en"]["cx_orient"]}">
          <span class="cx-seg-label">{t("cx_orient")}</span>
          <button type="button" data-orient="upright" aria-pressed="true">{t("upright")}</button>
          <button type="button" data-orient="reversed" aria-pressed="false">{t("reversed")}</button>
        </div>
        {art_switch}
      </div>
      <a class="cx-btn" href="../reading.html"><span>{t("cx_cta")}</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg></a>
    </div>
  </section>

  <section class="cx-body">
    {'<p class="cx-note" data-i18n="en_note"></p>' if missing else ""}
    <div class="cx-block cx-meaning">
      <h2 class="cx-h"><span>{t("cx_meaning")}</span>
        <em class="cx-m-tag cx-m-up">↑ {t("upright")}</em><em class="cx-m-tag cx-m-rev">↓ {t("reversed")}</em></h2>
      <div class="cx-m cx-m-up" data-m="upright"><h3 class="cx-sub">↑ {t("upright")}</h3>{bi(c["meanings"]["upright"], mm.get("upright"), ul)}</div>
      <div class="cx-m cx-m-rev" data-m="reversed"><h3 class="cx-sub">↓ {t("reversed")}</h3>{bi(c["meanings"]["reversed"], mm.get("reversed"), ul)}</div>
    </div>
    <div class="cx-grid2">
      <div class="cx-block"><h2 class="cx-h"><span>{t("cx_fortune")}</span></h2>{bi(c["fortune_telling"], m.get("fortune_telling"), ul)}</div>
      <div class="cx-block"><h2 class="cx-h"><span>{t("cx_questions")}</span></h2>{bi(c["questions"], m.get("questions"), lambda q: '<ol class="cx-q">' + "".join(f"<li>{esc(x)}</li>" for x in q) + "</ol>")}</div>
    </div>
    <div class="cx-block cx-factsblock">
      <h2 class="cx-h"><span>{t("cx_facts")}</span></h2>
      <dl class="cx-facts">{facts_html}</dl>
      {quotes}
    </div>
  </section>

  <nav class="cx-pager" aria-label="Cards">{neighbour(prev, "cx-prev", "prev")}{neighbour(nxt, "cx-next", "next")}</nav>

  <section class="cx-cta">
    <p class="eyebrow">{t("cx_cta_eyebrow")}</p>
    <h2 class="display">{t("cx_cta_title")}</h2>
    <p>{t("cx_cta_text")}</p>
    <a class="cx-btn" href="../reading.html"><span>{t("cx_cta")}</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg></a>
  </section>
</div>'''
    desc = f'{c["name"]} tarot card meaning, upright and reversed: ' + ", ".join(c["keywords"]) + "."
    return page(f'{c["name"]} · Tarot card meaning', body, "../", desc, current="cards",
                css=["cards.css"], js=["cards.js"])


def build():
    deck = load()
    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "cards" / "img").mkdir(parents=True)
    shutil.copytree(SITE / "static", DIST / "assets")
    for c in deck:
        shutil.copy(ROOT / "images" / c["classic"], DIST / "cards" / "img" / c["classic"])
    shutil.copytree(SITE / "img" / "cp", DIST / "cards" / "img" / "cp")
    names = {c["id"]: c["name_mn"] for c in deck}
    (DIST / "assets" / "js" / "names-mn.js").write_text(
        "window.CARD_NAMES_MN=" + json.dumps(names, ensure_ascii=False) + ";", encoding="utf-8")
    (DIST / "index.html").write_text(home(deck), encoding="utf-8")
    (DIST / "cards" / "index.html").write_text(library(deck), encoding="utf-8")
    for i, c in enumerate(deck):
        (DIST / "cards" / f'{c["slug"]}.html').write_text(
            card_page(c, deck[i - 1], deck[(i + 1) % len(deck)]), encoding="utf-8")
    print(f"Built {len(deck) + 2} pages into {DIST}")


if __name__ == "__main__":
    build()
