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


# Text used only by the home page. Merged into UI so t() and the language switcher see it.
HOME_UI = {
    "en": {
        "h_eyebrow": "Night City Tarot · 78 cards",
        "h_line1": "The cards", "h_line2": "already know.",
        "h_sub": "A free tarot reading under neon. Hold a question, draw three cards, and let the Major Arcana of Night City answer.",
        "cta_draw": "Draw your cards", "cta_browse": "Browse the deck",
        "sc_eyebrow": "The Major Arcana",
        "sc_title": "Twenty-two steps from the Fool to the World.",
        "sc_hint": "Keep scrolling to turn the cards.",
        "sc_open": "Open card",
        "day_title": "Your card for today",
        "day_note": "One card a day, the same for everyone. It changes at midnight.",
        "how_eyebrow": "How it works", "how_title": "Three cards. Three minutes.",
        "s1_t": "Ask", "s1_p": "Hold one honest question in mind. Keep it open: not “will I”, but “what should I know”.",
        "s2_t": "Draw", "s2_p": "Pick three cards face down. They fall into the past, the present and the future.",
        "s3_t": "Reflect", "s3_p": "Read each meaning, upright or reversed, and notice what it stirs in you.",
        "lib_eyebrow": "The full deck", "lib_h": "All 78 cards",
        "lib_p": "Every card with its upright and reversed meanings, keywords and questions to ask yourself.",
        "lib_cta": "Browse all 78 cards", "suits4": "Suits",
        "app_h": "Tarot in your pocket.",
        "app_p": "Free, offline, no account. A daily reading on your phone or desktop, in English, Mongolian and Vietnamese.",
        "app_free": "Free", "app_get": "Get it on GitHub",
    },
    "mn": {
        "h_eyebrow": "Night City тарот · 78 хөзөр",
        "h_line1": "Хөзөр", "h_line2": "аль хэдийн мэднэ.",
        "h_sub": "Неон гэрэл дор үнэгүй тарот мэргэ. Асуултаа бодоод гурван хөзөр сугал, Night City-ийн их аркан хариулна.",
        "cta_draw": "Хөзрөө сугал", "cta_browse": "Багцыг үзэх",
        "sc_eyebrow": "Их аркан",
        "sc_title": "Тэнэгээс Ертөнц хүртэлх хорин хоёр алхам.",
        "sc_hint": "Хөзрийг эргүүлэхийн тулд гүйлгэсээр бай.",
        "sc_open": "Хөзрийг нээх",
        "day_title": "Өнөөдрийн таны хөзөр",
        "day_note": "Өдөрт нэг хөзөр, хүн бүрт ижил. Шөнө дунд солигдоно.",
        "how_eyebrow": "Хэрхэн ажилладаг вэ", "how_title": "Гурван хөзөр. Гурван минут.",
        "s1_t": "Асуу", "s1_p": "Нэг үнэн асуултыг бодолдоо барь. Нээлттэй асуу: “болох уу” биш, “юуг мэдэх ёстой вэ” гэж.",
        "s2_t": "Сугал", "s2_p": "Нүүрээрээ доош харсан гурван хөзөр сонго. Тэд өнгөрсөн, одоо, ирээдүйд буна.",
        "s3_t": "Эргэцүүл", "s3_p": "Хөзөр бүрийн шулуун эсвэл урвуу утгыг уншаад, сэтгэлд чинь юу сэдрэхийг ажигла.",
        "lib_eyebrow": "Бүтэн багц", "lib_h": "Бүх 78 хөзөр",
        "lib_p": "Хөзөр бүрийн шулуун ба урвуу утга, түлхүүр үгс, өөрөөсөө асуух асуултууд.",
        "lib_cta": "Бүх 78 хөзрийг үзэх", "suits4": "Зүсэм",
        "app_h": "Халаасан дахь тарот.",
        "app_p": "Үнэгүй, интернэтгүй, бүртгэлгүй. Утас эсвэл компьютер дээрээ өдөр бүр мэргэ, англи, монгол, вьетнам хэлээр.",
        "app_free": "Үнэгүй", "app_get": "GitHub-аас авах",
    },
}
for _lang in HOME_UI:
    UI[_lang].update(HOME_UI[_lang])


def home(deck):
    majors = [c for c in deck if c["arcana"] == "major"]
    by_id = {c["id"]: c for c in deck}
    cp_cards = [c for c in deck if c["has_cp"]]

    def img(c, lazy=True, alt=None):
        a = esc(c["name"]) if alt is None else alt
        load_attr = ' loading="lazy"' if lazy else ""
        return f'<img src="cards/img/{c["img"]}" alt="{a}" width="360" height="730"{load_attr} decoding="async">'

    back = '<svg viewBox="0 0 200 345" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><use href="#card-back"/></svg>'

    # Hero: a fan of five Night City cards, the middle one large.
    hero_ids = ["m01", "m17", "m00", "m18", "m02"]
    hero_cards = "".join(
        f'<a class="hc hc-{i}" href="cards/{by_id[cid]["slug"]}.html" tabindex="-1" aria-hidden="true">'
        f'<span class="hc-in">{img(by_id[cid], lazy=False, alt="")}</span></a>'
        for i, cid in enumerate(hero_ids))

    # Showcase: the 22 majors, each a card that flips out of a deck into a wheel.
    sc_cards = "".join(
        f'<a class="sc-card" href="cards/{c["slug"]}.html" data-i="{i}" aria-label="{esc(c["name"])}">'
        f'<span class="sc-inner"><span class="sc-face sc-front">{img(c, alt="")}</span>'
        f'<span class="sc-face sc-back">{back}</span></span>'
        f'<span class="sc-label"><b>{ROMAN[int(c["number"])]}</b> <span data-card="{c["id"]}">{esc(c["name"])}</span></span></a>'
        for i, c in enumerate(majors))
    sc_caps = "".join(
        f'<div class="sc-cap" data-cap="{i}" aria-hidden="true">'
        f'<p class="sc-num">{ROMAN[int(c["number"])]}</p>'
        f'<h3 class="sc-name" data-card="{c["id"]}">{esc(c["name"])}</h3>'
        f'<p class="sc-arch">{esc(c.get("archetype", ""))}</p>'
        f'<p class="sc-kw">{" · ".join(esc(k) for k in c["keywords"][:4])}</p>'
        f'<a class="sc-link" href="cards/{c["slug"]}.html" tabindex="-1">{t("sc_open")} <span aria-hidden="true">→</span></a></div>'
        for i, c in enumerate(majors))

    # Browse: two rows of art that slide in opposite directions while scrolling.
    row_a = majors[:11] + [c for c in cp_cards if c["arcana"] == "minor"][:8]
    row_b = majors[11:] + [c for c in cp_cards if c["arcana"] == "minor"][8:]
    def row(cards):
        return "".join(f'<a href="cards/{c["slug"]}.html" tabindex="-1">{img(c)}</a>' for c in cards)

    # Step visuals for "how it works".
    steps = [
        ("01", "s1", f'<div class="step-art one">{img(by_id["m02"], alt="")}</div>'),
        ("02", "s2", '<div class="step-art two">' + "".join(f'<span class="mini-back b{i}">{back}</span>' for i in range(3)) + "</div>"),
        ("03", "s3", f'<div class="step-art three">{img(by_id["m09"], alt="")}</div>'),
    ]
    steps_html = "".join(
        f'<li class="step">{art_html}<p class="step-n">{n}</p><h3>{t(k + "_t")}</h3><p>{t(k + "_p")}</p></li>'
        for n, k, art_html in steps)

    platforms = "".join(
        f'<li><span class="pf-name">{p}</span><span class="pf-free">{t("app_free")}</span></li>'
        for p in ["Android", "Windows", "Linux", "macOS"])

    js_deck = [{
        "id": c["id"], "slug": c["slug"], "name": c["name"], "mn": c["name_mn"], "img": c["img"],
        "arcana": c["arcana"], "suit": c["suit"],
        "roman": ROMAN[int(c["number"])] if c["arcana"] == "major" else "", "kw": c["keywords"][:4], "up": c["meanings"]["upright"][:3],
        "ft": c["fortune_telling"][:1],
    } for c in deck]

    body = f'''
<section class="h-hero" id="top">
  <div class="h-hero-bg" aria-hidden="true">{img(by_id["m17"], lazy=False, alt="")}</div>
  <div class="h-hero-inner">
    <div class="h-hero-copy">
      <p class="eyebrow h-in">{t("h_eyebrow")}</p>
      <h1 class="display h-title"><span class="h-in">{t("h_line1")}</span><em class="h-in">{t("h_line2")}</em></h1>
      <p class="h-sub h-in">{t("h_sub")}</p>
      <div class="h-actions h-in">
        <a class="btn solid h-cta" href="reading.html">{t("cta_draw")} <span aria-hidden="true">→</span></a>
        <a class="btn ghost-btn" href="cards/index.html">{t("cta_browse")}</a>
      </div>
    </div>
    <div class="h-fan" data-hero-fan>{hero_cards}</div>
  </div>
  <div class="h-scroll" aria-hidden="true"><span></span></div>
</section>

<section class="sc" id="arcana" aria-labelledby="sc-title">
  <div class="sc-pin">
    <div class="sc-intro">
      <p class="eyebrow">{t("sc_eyebrow")}</p>
      <h2 class="display" id="sc-title">{t("sc_title")}</h2>
      <p class="sc-hint">{t("sc_hint")}</p>
    </div>
    <div class="sc-caps">{sc_caps}</div>
    <div class="sc-meter" aria-hidden="true"><span class="sc-count"><b data-sc-count>00</b> / 21</span><span class="sc-bar"><i data-sc-bar></i></span></div>
    <div class="sc-stage" data-sc-stage>{sc_cards}</div>
  </div>
</section>

<section class="day" id="today">
  <div class="day-card">
    <a class="day-flip" data-day-link href="cards/index.html">
      <span class="day-glow" aria-hidden="true"><img data-day-glow src="cards/img/cp/m00.jpg" alt="" width="360" height="730"></span>
      <span class="day-inner" data-day-inner>
        <span class="day-face day-front"><img data-day-img src="cards/img/cp/m00.jpg" alt="" width="360" height="730"></span>
        <span class="day-face day-back">{back}</span>
      </span>
    </a>
  </div>
  <div class="day-copy">
    <p class="eyebrow"><span data-i18n="daily_eyebrow">{esc(UI["en"]["daily_eyebrow"])}</span> · <span data-day-date></span></p>
    <h2 class="display day-name" data-day-name>The Fool</h2>
    <p class="day-label" data-day-label></p>
    <ul class="day-kw" data-day-kw></ul>
    <blockquote class="day-quote" data-day-quote></blockquote>
    <ul class="day-up" data-day-up></ul>
    <div class="day-actions">
      <a class="btn solid" data-day-link href="cards/index.html">{t("daily_cta")} <span aria-hidden="true">→</span></a>
    </div>
    <p class="day-note">{t("day_note")}</p>
  </div>
</section>

<section class="how" id="draw">
  <div class="how-head">
    <p class="eyebrow">{t("how_eyebrow")}</p>
    <h2 class="display">{t("how_title")}</h2>
  </div>
  <ol class="steps">{steps_html}</ol>
  <div class="how-cta"><a class="btn solid h-cta" href="reading.html">{t("cta_draw")} <span aria-hidden="true">→</span></a></div>
</section>

<section class="browse" id="browse">
  <div class="browse-head">
    <div>
      <p class="eyebrow">{t("lib_eyebrow")}</p>
      <h2 class="display">{t("lib_h")}</h2>
    </div>
    <div class="browse-side">
      <p>{t("lib_p")}</p>
      <dl class="stats">
        <div><dt>22</dt><dd>{t("major")}</dd></div>
        <div><dt>56</dt><dd>{t("minor")}</dd></div>
        <div><dt>4</dt><dd>{t("suits4")}</dd></div>
      </dl>
    </div>
  </div>
  <div class="rows" aria-hidden="true">
    <div class="row" data-row="-1">{row(row_a)}</div>
    <div class="row" data-row="1">{row(row_b)}</div>
  </div>
  <div class="browse-cta"><a class="btn solid" href="cards/index.html">{t("lib_cta")} <span aria-hidden="true">→</span></a></div>
</section>

<section class="get" id="app">
  <div class="get-phone"><div class="phone-frame"><img src="assets/app-screen.png" alt="The Tarot app showing a daily reading" width="390" height="844" loading="lazy"></div></div>
  <div class="get-copy">
    <p class="eyebrow">{t("app_eyebrow")}</p>
    <h2 class="display">{t("app_h")}</h2>
    <p class="get-p">{t("app_p")}</p>
    <ul class="pf">{platforms}</ul>
    <div class="get-actions">
      <a class="btn solid" href="{REPO_URL}">{t("app_get")} <span aria-hidden="true">→</span></a>
      <a class="get-src" href="{REPO_URL}">{t("app_source")} · {REPO_URL.replace("https://", "")}</a>
    </div>
  </div>
</section>
<script type="application/json" id="home-deck">{json.dumps(js_deck, ensure_ascii=False)}</script>
'''
    return page("Tarot · Night City card readings", body, "",
                "Free tarot readings with Cyberpunk 2077 Night City art: draw three cards, card of the day, and all 78 cards explained.",
                css=["home.css"], js=["home.js"])


def library(deck):
    items = "".join(
        f'<a href="{c["slug"]}.html" data-suit="{c["suit"] if c["arcana"] == "minor" else "major"}" '
        f'data-search="{esc((c["name"] + " " + c["name_mn"] + " " + " ".join(c["keywords"])).lower())}">'
        f'<img src="img/{c["img"]}" alt="{esc(c["name"])}" loading="lazy" width="350" height="600">'
        f'<div class="gname" data-card="{c["id"]}">{esc(c["name"])}</div>'
        f'<div class="gsub">{esc(card_label(c))}</div></a>'
        for c in deck)
    filters = "".join(
        f'<button type="button" data-filter="{k}"{" class=\"on\"" if k == "all" else ""}>{t("f_" + k)}</button>'
        for k in ["all", "major", "cups", "pentacles", "swords", "wands"])
    body = f'''
<div class="page">
  <div class="page-head">
    <p class="eyebrow">78</p>
    <h1 class="display">{t("lib_title")}</h1>
    <p>{t("lib_sub")}</p>
  </div>
  <div class="filters">{filters}<input type="search" data-search-input placeholder="{esc(UI["en"]["search"])}" data-i18n-placeholder="search" aria-label="Search"></div>
  <div class="grid" data-grid>{items}</div>
</div>'''
    return page("All 78 tarot cards · Tarot", body, "../",
                "All 78 tarot cards with upright and reversed meanings.", current="cards")


def card_page(c, prev, nxt):
    def ul(items):
        return "<ul>" + "".join(f"<li>{esc(i)}</li>" for i in items) + "</ul>"
    facts = [("Arcana", "Major" if c["arcana"] == "major" else "Minor"),
             ("Suit", c["suit"].title() if c["arcana"] == "minor" else "Trump"),
             ("Number", c["number"])]
    for key, label in [("archetype", "Archetype"), ("elemental", "Element"), ("astrology", "Astrology"),
                       ("numerology", "Numerology"), ("hebrew_alphabet", "Hebrew letter"),
                       ("mythical_spiritual", "Myth"), ("affirmation", "Affirmation")]:
        if c.get(key):
            facts.append((label, c[key]))
    facts_html = "".join(f"<dt>{esc(k)}</dt><dd>{esc(v)}</dd>" for k, v in facts)
    questions = f'<h2>{t("questions")}</h2>{ul(c["questions"])}' if c.get("questions") else ""
    body = f'''
<div class="page">
  <div class="card-page">
    <div class="card-figure" data-figure>
      <img src="img/{c["img"]}" alt="{esc(c["name"])}" width="350" height="600" data-art-img data-cp="img/{c["img"]}" data-classic="img/{c["classic"]}">
      <button class="btn" type="button" data-flip>{t("show_rev")}</button>
      {f'<button class="btn ghost" type="button" data-art-toggle>{t("art_classic")}</button>' if c["has_cp"] else ""}
    </div>
    <div class="card-body">
      <p class="eyebrow"><a href="index.html" style="text-decoration:none">{t("all_cards")}</a> · {esc(card_label(c))}</p>
      <h1 class="display" data-card="{c["id"]}">{esc(c["name"])}</h1>
      <div class="alt" data-card-alt="{c["id"]}">{esc(c["name_mn"])}</div>
      <div class="chips">{"".join(f'<span class="chip">{esc(k)}</span>' for k in c["keywords"])}</div>
      <p class="eyebrow" style="color:var(--muted)" data-i18n="en_note"></p>
      <h2>{t("upright")} <small>↑</small></h2>{ul(c["meanings"]["upright"])}
      <h2>{t("reversed")} <small>↓</small></h2>{ul(c["meanings"]["reversed"])}
      <h2>{t("fortune")}</h2>{ul(c["fortune_telling"])}
      {questions}
      <h2>{t("details")}</h2><dl class="facts">{facts_html}</dl>
      <nav class="pager">
        <a href="{prev["slug"]}.html"><small>{t("prev")}</small><span data-card="{prev["id"]}">{esc(prev["name"])}</span></a>
        <a href="{nxt["slug"]}.html" style="text-align:right"><small>{t("next")}</small><span data-card="{nxt["id"]}">{esc(nxt["name"])}</span></a>
      </nav>
    </div>
  </div>
</div>'''
    desc = f'{c["name"]} tarot card meaning: ' + ", ".join(c["keywords"]) + "."
    return page(f'{c["name"]} · Tarot card meaning', body, "../", desc, current="cards")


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
