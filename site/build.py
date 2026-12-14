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
