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

# Text for the reading page (reading.html). reading_page() merges it into UI while it builds,
# so data-i18n and main.js see it there and the other pages stay as they were.
READING_UI = {
    "en": {
        "rd_eyebrow": "The reading", "rd_title": "Ask the cards",
        "rd_lede": "Choose a spread, hold a question in mind, and draw. The cards do not predict. They reflect.",
        "rd_spread": "Choose a spread", "rd_q_label": "Your question (optional)",
        "rd_q_ph": "What do I need to know about…", "rd_begin": "Shuffle & draw",
        "rd_last": "Your last reading", "rd_view_last": "Open it",
        "rd_shuffling": "Shuffling the deck…", "rd_pick_1": "Choose one card", "rd_pick_n": "Choose {n} cards",
        "rd_pick_hint": "Click or tap a card. Arrow keys and Enter work too.",
        "rd_revealing": "The cards are turning…",
        "rd_reading": "Your reading", "rd_asked": "You asked", "rd_new": "New reading",
        "rd_copy": "Copy as text", "rd_copied": "Copied to clipboard", "rd_copy_fail": "Copy failed. Select the text instead.",
        "rd_saved": "Saved on this device", "rd_change": "Change spread", "rd_card": "Card",
        "rd_en_note": "", "rd_cards_word": "cards", "rd_card_word": "card", "rd_read": "Read your cards",
        "sp_one": "One card", "sp_one_d": "A single clear message.",
        "sp_ppf": "Past · Present · Future", "sp_ppf_d": "How you got here, and where it leads.",
        "sp_sop": "Situation · Obstacle · Advice", "sp_sop_d": "What is, what blocks, what helps.",
        "sp_cross": "The Cross", "sp_cross_d": "Five cards around the heart of the matter.",
        "pos_card": "The message", "pos_card_d": "What you need to hear now",
        "pos_past": "Past", "pos_present": "Present", "pos_future": "Future",
        "pos_past_d": "What brought you here", "pos_present_d": "Where you stand",
        "pos_future_d": "Where this is heading",
        "pos_situation": "Situation", "pos_situation_d": "What is really going on",
        "pos_obstacle": "Obstacle", "pos_obstacle_d": "What stands in the way",
        "pos_advice": "Advice", "pos_advice_d": "What will help",
        "pos_heart": "The heart", "pos_heart_d": "The core of the matter",
        "pos_root": "Foundation", "pos_root_d": "What lies underneath",
        "pos_crown": "Potential", "pos_crown_d": "The best that can come of it",
        "sum_one": "{a}: a message of {k1} and {k2}.",
        "sum_ppf": "From {a} in the past, through {b} now, toward {c}.",
        "sum_sop": "Facing {a}, held back by {b}, guided toward {c}.",
        "sum_cross": "At the heart lies {a}. Rooted in {d}, leaving {b} behind and moving toward {c}, with {e} as your potential.",
        "sum_major_1": "A Major Arcana card: this is one of the big themes of your life right now.",
        "sum_major_n": "{n} Major Arcana cards: larger forces are at work here.",
        "sum_rev_1": "One card is reversed: look at what is blocked or turned inward.",
        "sum_rev_n": "{n} cards are reversed: look at what is blocked or turned inward.",
        "sum_cups": "Cups lead: feelings and relationships.", "sum_wands": "Wands lead: drive, passion and action.",
        "sum_swords": "Swords lead: thoughts, words and decisions.", "sum_pentacles": "Pentacles lead: work, money and the body.",
    },
    "mn": {
        "rd_eyebrow": "Мэргэ", "rd_title": "Хөзрөөс асуу",
        "rd_lede": "Дэлгэлтээ сонго, асуултаа бодож, хөзрөө тат. Хөзөр ирээдүйг зөгнөдөггүй. Тусгаж харуулдаг.",
        "rd_spread": "Дэлгэлт сонгох", "rd_q_label": "Таны асуулт (заавал биш)",
        "rd_q_ph": "Би юуг мэдэх хэрэгтэй вэ…", "rd_begin": "Холиод тат",
        "rd_last": "Таны сүүлийн мэргэ", "rd_view_last": "Нээх",
        "rd_shuffling": "Хөзрийг хольж байна…", "rd_pick_1": "Нэг хөзөр сонго", "rd_pick_n": "{n} хөзөр сонго",
        "rd_pick_hint": "Хөзөр дээр дар. Сум товч, Enter ч ажиллана.",
        "rd_revealing": "Хөзрүүд эргэж байна…",
        "rd_reading": "Таны мэргэ", "rd_asked": "Таны асуулт", "rd_new": "Шинэ мэргэ",
        "rd_copy": "Текстээр хуулах", "rd_copied": "Хуулагдлаа", "rd_copy_fail": "Хуулж чадсангүй. Текстийг сонгоно уу.",
        "rd_saved": "Энэ төхөөрөмжид хадгалагдсан", "rd_change": "Дэлгэлт солих", "rd_card": "Хөзөр",
        "rd_en_note": "Энэ хөзрийн утга одоохондоо англиар байна.", "rd_cards_word": "хөзөр", "rd_card_word": "хөзөр", "rd_read": "Тайлалыг унших",
        "sp_one": "Нэг хөзөр", "sp_one_d": "Ганц тодорхой захиас.",
        "sp_ppf": "Өнгөрсөн · Одоо · Ирээдүй", "sp_ppf_d": "Энд хэрхэн ирсэн, цаашид хаашаа.",
        "sp_sop": "Байдал · Саад · Зөвлөгөө", "sp_sop_d": "Юу байна, юу саадлана, юу тусална.",
        "sp_cross": "Загалмай", "sp_cross_d": "Асуудлын гол цөмийг тойрсон таван хөзөр.",
        "pos_card": "Захиас", "pos_card_d": "Яг одоо сонсох ёстой зүйл",
        "pos_past": "Өнгөрсөн", "pos_present": "Одоо", "pos_future": "Ирээдүй",
        "pos_past_d": "Таныг энд авчирсан зүйл", "pos_present_d": "Та одоо хаана байна",
        "pos_future_d": "Энэ хаашаа чиглэж байна",
        "pos_situation": "Нөхцөл байдал", "pos_situation_d": "Үнэндээ юу болж байна",
        "pos_obstacle": "Саад", "pos_obstacle_d": "Юу замд саад болж байна",
        "pos_advice": "Зөвлөгөө", "pos_advice_d": "Юу тусална",
        "pos_heart": "Гол цөм", "pos_heart_d": "Асуудлын гол",
        "pos_root": "Үндэс", "pos_root_d": "Доор нь юу байна",
        "pos_crown": "Боломж", "pos_crown_d": "Үүнээс гарах хамгийн сайн үр дүн",
        "sum_one": "{a}: {k1}, {k2} гэсэн захиас.",
        "sum_ppf": "Өнгөрсөнд — {a}, одоо — {b}, цаашид — {c}.",
        "sum_sop": "Нөхцөл байдал — {a}, саад — {b}, зөвлөгөө — {c}.",
        "sum_cross": "Гол цөм — {a}. Үндэс — {d}, ард үлдэж буй — {b}, урагшлах зүг — {c}, боломж — {e}.",
        "sum_major_1": "Их арканы хөзөр: энэ бол яг одоо таны амьдралын том сэдвүүдийн нэг.",
        "sum_major_n": "Их арканы {n} хөзөр: илүү том хүчнүүд нөлөөлж байна.",
        "sum_rev_1": "Нэг хөзөр урвуу буусан: юу хаагдсан, дотогшоо эргэснийг ажигла.",
        "sum_rev_n": "{n} хөзөр урвуу буусан: юу хаагдсан, дотогшоо эргэснийг ажигла.",
        "sum_cups": "Цом давамгайлж байна: сэтгэл хөдлөл, харилцаа.", "sum_wands": "Таяг давамгайлж байна: хүсэл тэмүүлэл, үйлдэл.",
        "sum_swords": "Илд давамгайлж байна: бодол, үг, шийдвэр.", "sum_pentacles": "Зоос давамгайлж байна: ажил, мөнгө, бие махбод.",
    },
}

# Spreads: id -> position keys, in the order the cards are drawn.
SPREADS = {
    "one": ["card"],
    "ppf": ["past", "present", "future"],
    "sop": ["situation", "obstacle", "advice"],
    "cross": ["heart", "past", "future", "root", "crown"],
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


def mn_card_texts():
    """Mongolian card texts by card id: data/i18n/mn.json cards, plus the swarm's part files if present."""
    out = {}
    for name in ("mn_cards_a.json", "mn_cards_b.json", "mn.json"):
        f = ROOT / "data" / "i18n" / name
        if not f.exists():
            continue
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            continue
        cards = data.get("cards", data) if isinstance(data, dict) else {}
        for cid, v in cards.items():
            if isinstance(v, dict):
                out.setdefault(cid, {}).update({k: x for k, x in v.items() if x})
    return out


def reading_page(deck):
    """reading.html: choose a spread, shuffle, pick from a fan, flip, read."""
    saved = {lang: dict(v) for lang, v in UI.items()}
    for lang in UI:
        UI[lang].update(READING_UI[lang])
    try:
        return _reading_page(deck)
    finally:
        for lang in UI:
            UI[lang].clear()
            UI[lang].update(saved[lang])


def _reading_page(deck):
    mn = mn_card_texts()

    def texts(src):
        m = src.get("meanings") or {}
        t_ = {"name": src.get("name"), "kw": (src.get("keywords") or [])[:4],
              "up": (m.get("upright") or [])[:3], "rev": (m.get("reversed") or [])[:3],
              "ft": (src.get("fortune_telling") or [])[:1]}
        return {k: v for k, v in t_.items() if v}

    data = [{
        "id": c["id"], "slug": c["slug"], "img": c["img"], "suit": c["suit"] if c["arcana"] == "minor" else "major",
        "en": texts(c), "mn": texts(mn.get(c["id"], {})),
    } for c in deck]

    def mini(spread):
        cells = "".join(f'<i class="p-{p}"></i>' for p in SPREADS[spread])
        return f'<span class="rd-mini rd-mini-{spread}" aria-hidden="true">{cells}</span>'

    tiles = "".join(f'''
      <label class="rd-tile">
        <input type="radio" name="spread" value="{k}"{" checked" if k == "ppf" else ""}>
        <span class="rd-tile-box">{mini(k)}
          <span class="rd-tile-name">{t("sp_" + k)}</span>
          <span class="rd-tile-desc">{t("sp_" + k + "_d")}</span>
          <span class="rd-tile-count">{len(SPREADS[k])} {t("rd_card_word" if len(SPREADS[k]) == 1 else "rd_cards_word")}</span>
        </span>
      </label>''' for k in SPREADS)
    hero_art = "".join(
        f'<div class="rd-hero-card" style="--i:{i}"><img src="cards/img/cp/{cid}.jpg" alt="" width="360" height="730"></div>'
        for i, cid in enumerate(["m17", "m00", "m19"]))
    body = f'''
<section class="rd-hero" id="setup">
  <div class="rd-glow" aria-hidden="true"></div>
  <div class="rd-hero-text">
    <p class="eyebrow">{t("rd_eyebrow")}</p>
    <h1 class="display rd-h1">{t("rd_title")}</h1>
    <p class="rd-lede">{t("rd_lede")}</p>
    <form class="rd-form" data-rd-form novalidate>
      <fieldset class="rd-spreads">
        <legend class="rd-label">{t("rd_spread")}</legend>
        <div class="rd-tiles">{tiles}</div>
      </fieldset>
      <label class="rd-label" for="rd-q">{t("rd_q_label")}</label>
      <input class="rd-q" id="rd-q" name="q" type="text" maxlength="160" autocomplete="off"
        placeholder="{esc(UI["en"]["rd_q_ph"])}" data-i18n-placeholder="rd_q_ph">
      <div class="rd-actions">
        <button class="btn solid rd-begin" type="submit">{t("rd_begin")}</button>
        <button class="rd-last" type="button" data-rd-last hidden></button>
      </div>
    </form>
  </div>
  <div class="rd-hero-art" aria-hidden="true">{hero_art}</div>
</section>

<section class="rd-table" id="table" data-rd-table data-state="idle" aria-labelledby="rd-status">
  <p class="rd-status" id="rd-status" aria-live="polite" data-rd-status></p>
  <p class="rd-hint" data-rd-hint>{t("rd_pick_hint")}</p>
  <div class="rd-slots" data-rd-slots></div>
  <div class="rd-fan" data-rd-fan role="group" aria-label="Deck"></div>
  <a class="rd-read" href="#result" data-rd-read>{t("rd_read")} <span aria-hidden="true">↓</span></a>
</section>

<section class="rd-result" id="result" data-rd-result hidden>
  <div class="rd-result-head">
    <p class="eyebrow">{t("rd_reading")} · <span data-rd-spread-name></span></p>
    <p class="rd-asked" data-rd-asked hidden><span data-i18n="rd_asked">{UI["en"]["rd_asked"]}</span>: <q data-rd-q></q></p>
    <p class="rd-summary" data-rd-summary></p>
  </div>
  <div class="rd-items" data-rd-items></div>
  <div class="rd-result-actions">
    <button class="btn solid" type="button" data-rd-new>{t("rd_new")}</button>
    <button class="btn" type="button" data-rd-copy>{t("rd_copy")}</button>
    <a class="btn rd-ghost" href="#setup" data-rd-change>{t("rd_change")}</a>
  </div>
  <p class="rd-note" aria-live="polite" data-rd-note></p>
</section>
<script type="application/json" id="rd-data">{json.dumps({"cards": data, "spreads": SPREADS}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")}</script>
'''
    return page("Tarot reading · Ask the cards", body, "",
                "A free tarot reading: choose a spread, shuffle, draw your cards and read what they say.",
                current="reading", css=["reading.css"], js=["reading.js"])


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
    (DIST / "reading.html").write_text(reading_page(deck), encoding="utf-8")
    for i, c in enumerate(deck):
        (DIST / "cards" / f'{c["slug"]}.html').write_text(
            card_page(c, deck[i - 1], deck[(i + 1) % len(deck)]), encoding="utf-8")
    print(f"Built {len(deck) + 2} pages into {DIST}")


if __name__ == "__main__":
    build()
