"""Builds the static Berberica website (SR and EN) into docs/.

Usage: python3 src/build.py [--site https://example.rs]
With --site the build adds canonical, hreflang, og:url, absolute og:image and a sitemap.
"""
import argparse
import html
import json
import shutil
from pathlib import Path

from content import (T, SERVICES, ARTICLES, REVIEWS, PHONE_DISPLAY, PHONE_INTL, VIBER, TEL,
                     MAPS_PLACE, MAPS_DIR, INSTAGRAM, GEO, OWNER, PIB, HOURS)
from articles import ART

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "docs"
EXPLICIT_INDEX = False
PREVIEW_META = ""
VER = "20261214"
ARROW = '<svg class="arrow" viewBox="0 0 24 24" fill="none" stroke="#D3202A" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
BACK = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#D3202A" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 6l-6 6 6 6"/></svg>'
VIB_ICON = '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2.5c5.2 0 8.5 2.6 8.5 7.6 0 5-3.3 7.6-8.5 7.6-.9 0-1.7-.1-2.5-.2L6 20.5v-3.6c-1.9-1.3-2.5-3.4-2.5-6.8C3.5 5.1 6.8 2.5 12 2.5z"/><path d="M9.2 7.4c.3-.3.8-.3 1 .1l.7 1.3c.2.3.1.7-.2.9l-.4.3c.4 1 1.2 1.8 2.2 2.2l.3-.4c.2-.3.6-.4.9-.2l1.3.7c.4.2.4.7.1 1-.6.7-1.5 1-2.4.6-1.9-.8-3.3-2.2-4.1-4.1-.4-.9-.1-1.8.6-2.4z" fill="#fff" stroke="none"/></svg>'
TEL_ICON = '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>'
IG_ICON = '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="#141414" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="#141414" stroke="none"/></svg>'
AV_COLORS = ["#D3202A", "#2E3192", "#141414", "#5F4CE0", "#D3202A"]
e = html.escape


def dirs(lang):
    t = T[lang]
    return {"home": t["home"], "svc": t["services_dir"], "tips": t["tips_dir"], "priv": t["privacy_dir"]}


def svc_slug(key, lang):
    for k, _img, sr, en in SERVICES:
        if k == key:
            return sr if lang == "sr" else en


def art_slug(key, lang):
    for k, _img, sr, en, *_ in ARTICLES:
        if k == key:
            return sr if lang == "sr" else en


def join(*p):
    return "/".join(x.strip("/") for x in p if x.strip("/"))


class Page:
    def __init__(self, lang, path, other_path, site):
        self.lang, self.path, self.other, self.site = lang, path.strip("/"), other_path.strip("/"), site
        depth = len([x for x in self.path.split("/") if x])
        self.pre = "../" * depth

    def u(self, target):
        """Relative link to a site directory or file."""
        target = target.strip("/")
        if not target:
            return (self.pre or "./") + ("index.html" if EXPLICIT_INDEX else "")
        if "#" in target:
            base, frag = target.split("#", 1)
            return self.u(base) + "#" + frag if base else "#" + frag
        if "." in target.split("/")[-1]:
            return self.pre + target
        return self.pre + target + ("/index.html" if EXPLICIT_INDEX else "/")

    def abs(self, target):
        target = target.strip("/")
        return self.site.rstrip("/") + "/" + (target + "/" if target else "")


def img(page, name, alt, w, h, cls="", lazy=True, sizes="100vw", pos=""):
    p = page.u("assets/img/" + name + ".jpg")
    sm = page.u("assets/img/" + name + "-sm.jpg")
    st = f' style="object-position:{pos}"' if pos else ""
    return (f'<img src="{p}" srcset="{sm} 700w, {p} 1400w" sizes="{sizes}" alt="{e(alt)}" width="{w}" height="{h}"'
            f'{" loading=\"lazy\"" if lazy else " fetchpriority=\"high\""} decoding="async"{st}{(" class=" + chr(34) + cls + chr(34)) if cls else ""}>')


def header(pg, active, back=None):
    t = T[pg.lang]
    d = dirs(pg.lang)
    home = pg.u(d["home"])
    sr_cur = ' aria-current="true"' if pg.lang == "sr" else ""
    en_cur = ' aria-current="true"' if pg.lang == "en" else ""
    sr_href = pg.u(pg.other if pg.lang == "en" else pg.path)
    en_href = pg.u(pg.other if pg.lang == "sr" else pg.path)
    n = t["nav"]
    links = [("home", n["home"], home), ("services", n["services"], pg.u(join(d["svc"], svc_slug("sisanje", pg.lang)))),
             ("packages", n["packages"], pg.u(d["home"]) + "#paketi"), ("prices", n["prices"], pg.u(d["home"]) + "#cenovnik"),
             ("tips", n["tips"], pg.u(d["tips"])), ("location", n["location"], pg.u(d["home"]) + "#mapa")]
    grid = "\n".join(f'<a href="{h}"{" aria-current=" + chr(34) + "page" + chr(34) if k == active else ""}>{e(l)}</a>' for k, l, h in links)
    dnav = "".join(f'<a href="{h}">{e(l)}</a>' for k, l, h in links[1:])
    back_html = ""
    if back:
        back_html = f'<div class="backbar"><div class="wrap back"><a href="{back[1]}">{BACK}{e(back[0])}</a></div></div>'
    return f"""<a class="skip" href="#main">{e(t["skip"])}</a>
<header class="hdr">
<div class="pole"></div>
<div class="hdr-in">
<a class="brand" href="{home}" aria-label="{e(t["home_aria"])}"><img src="{pg.u("assets/img/logo.svg")}" alt="" width="42" height="42"><span>Berberica</span><i class="hpole" aria-hidden="true"></i></a>
<nav class="dnav" aria-label="{e(n["home"])}">{dnav}<a class="btn btn-viber" href="{VIBER}">{e(t["viber_long"])}</a></nav>
<div class="lang"><a href="{sr_href}" lang="sr-Latn" hreflang="sr"{sr_cur}>SR</a><a href="{en_href}" lang="en" hreflang="en"{en_cur}>EN</a></div>
<button class="burger" type="button" aria-label="{e(t["menu_open"])}" aria-controls="menu" aria-expanded="false"><span></span><span></span><span></span></button>
</div>
{back_html}
</header>
<div class="overlay" data-close-menu></div>
<nav class="menu" id="menu" aria-label="{e(n["home"])}" aria-hidden="true">
<div class="pole" style="height:6px"></div>
<div class="menu-top"><a class="brand" href="{home}"><img src="{pg.u("assets/img/logo.svg")}" alt="" width="42" height="42"><span>Berberica</span></a>
<button class="menu-close" type="button" data-close-menu aria-label="{e(t["menu_close"])}"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#F3EFE6" stroke-width="2.5" stroke-linecap="round" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg></button></div>
<div class="menu-grid">
{grid}
</div>
<div class="menu-bottom">
<div class="menu-lang"><a href="{sr_href}" lang="sr-Latn"{sr_cur}>Srpski</a><a href="{en_href}" lang="en"{en_cur}>English</a></div>
<a class="btn btn-viber" href="{VIBER}">{e(t["viber_long"])}</a>
<a class="btn btn-line-light" href="{TEL}">{e(t["call"])} {PHONE_DISPLAY}</a>
<p class="menu-hours">{e(t["hours_short"])}</p>
</div>
</nav>"""


def footer(pg, third=None):
    t = T[pg.lang]
    d = dirs(pg.lang)
    third = third or (t["route"], MAPS_DIR, "#D3202A")
    return f"""<footer>
<div class="pole"></div>
<div class="foot">
<div class="foot-brand"><img src="{pg.u("assets/img/logo.svg")}" alt="" width="56" height="56" loading="lazy"><div><b>Berberica</b>Trgovačka 30, Beograd 11030</div></div>
<div class="soc-wrap"><div class="soc"><a href="{VIBER}" style="background:#5F4CE0" aria-label="Viber">{VIB_ICON}</a><a href="{TEL}" style="background:#D3202A" aria-label="{e(t["call"])} {PHONE_DISPLAY}">{TEL_ICON}</a><a href="{INSTAGRAM}" rel="noopener" style="background:#F3EFE6" aria-label="Instagram @berbericazarkovo">{IG_ICON}</a></div>
<a class="soc-num" href="{TEL}">{PHONE_DISPLAY}</a></div>
<div class="foot-legal"><a href="{pg.u(d["priv"])}">{e(t["privacy"])}</a><br>{OWNER}, PIB {PIB}<br>© 2026 Berberica. {e(t["footer_made"])}</div>
</div>
</footer>
<nav class="bbar" aria-label="{e(t["call"])}">
<a href="{VIBER}" style="background:#5F4CE0">{e(t["viber"])}</a>
<a href="{TEL}" style="background:#141414">{e(t["call"])}</a>
<a href="{third[1]}" style="background:{third[2]}">{e(third[0])}</a>
</nav>"""


def doc(pg, title, desc, body, ld=None, og_type="website", og_img=None):
    t = T[pg.lang]
    alt_lang = "en" if pg.lang == "sr" else "sr"
    head = []
    if pg.site:
        canon = pg.abs(pg.path)
        sr_url = pg.abs(pg.path if pg.lang == "sr" else pg.other)
        en_url = pg.abs(pg.path if pg.lang == "en" else pg.other)
        head += [f'<link rel="canonical" href="{canon}">',
                 f'<link rel="alternate" hreflang="sr" href="{sr_url}">',
                 f'<link rel="alternate" hreflang="en" href="{en_url}">',
                 f'<link rel="alternate" hreflang="x-default" href="{sr_url}">',
                 f'<meta property="og:url" content="{canon}">']
        og = pg.site.rstrip("/") + "/assets/img/" + (og_img or "og-image") + ".jpg"
    else:
        og = pg.u("assets/img/" + (og_img or "og-image") + ".jpg")
    ld_html = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    return f"""<!doctype html>
<html lang="{t["lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
{PREVIEW_META}<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#141414">
<meta name="color-scheme" content="light">
{"".join(head)}
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Berberica">
<meta property="og:locale" content="{t["og_locale"]}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Berberica, {e(t["loc_city"])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{pg.u("favicon.ico")}" sizes="48x48">
<link rel="icon" href="{pg.u("favicon.svg")}" type="image/svg+xml">
<link rel="apple-touch-icon" href="{pg.u("apple-touch-icon.png")}">
<link rel="manifest" href="{pg.u("site.webmanifest")}">
<link rel="preload" href="{pg.u("assets/fonts/anton.woff2")}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{pg.u("assets/site.css")}?v={VER}">
{ld_html}
</head>
<body>
{body}
<script src="{pg.u("assets/site.js")}?v={VER}" defer></script>
</body>
</html>
"""


def status(t):
    keys = ["st_open", "st_later", "st_tomorrow", "st_monday"]
    data = " ".join(f'data-{k.replace("_", "-")}="{e(t[k])}"' for k in keys)
    return f'<p class="status" {data}><i></i><span>{e(t["hours_short"])}</span></p>'


def hours_list(t):
    rows = []
    for day in [1, 2, 3, 4, 5, 6, 0]:
        h = HOURS[day]
        val = t["closed"] if not h else t["hours_fmt"].format(a=h[0], b=h[1])
        rows.append(f'<li data-day="{day}"><span>{e(t["days"][day])}</span><span>{e(val)}</span></li>')
    return "<ul>" + "".join(rows) + "</ul>"


def business_ld(pg):
    t = T[pg.lang]
    days = {1: "Monday", 2: "Tuesday", 3: "Wednesday", 4: "Thursday", 5: "Friday", 6: "Saturday"}
    ld = {"@context": "https://schema.org", "@type": "HairSalon", "name": "Berberica",
          "description": t["site_desc"], "telephone": PHONE_INTL, "priceRange": "RSD",
          "paymentAccepted": "Cash", "currenciesAccepted": "RSD",
          "address": {"@type": "PostalAddress", "streetAddress": "Trgovačka 30", "addressLocality": "Beograd",
                      "postalCode": "11030", "addressRegion": "Žarkovo", "addressCountry": "RS"},
          "geo": {"@type": "GeoCoordinates", "latitude": GEO[0], "longitude": GEO[1]},
          "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": days[d],
                                         "opens": f"{HOURS[d][0]:02d}:00", "closes": f"{HOURS[d][1]:02d}:00"} for d in range(1, 7)],
          "hasMap": MAPS_PLACE, "sameAs": [INSTAGRAM], "founder": {"@type": "Person", "name": OWNER},
          "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": n}, "priceSpecification":
                          {"@type": "PriceSpecification", "minPrice": int(p.split()[-1].replace(".", "").replace(",", "")), "priceCurrency": "RSD"}}
                         for n, p in t["prices"]]}
    if pg.site:
        ld["url"] = pg.abs(dirs(pg.lang)["home"])
        ld["image"] = pg.site.rstrip("/") + "/assets/img/og-image.jpg"
        ld["logo"] = pg.site.rstrip("/") + "/icon-512.png"
    return ld


def crumbs_ld(pg, items):
    if not pg.site:
        return None
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": pg.abs(p)} for i, (n, p) in enumerate(items)]}


def post_card(pg, key, lang, cls="post"):
    t = T[lang]
    k = [a for a in ARTICLES if a[0] == key][0]
    a = ART[key][lang]
    href = pg.u(join(dirs(lang)["tips"], art_slug(key, lang)))
    return f"""<a class="{cls}" href="{href}"><div class="pimg">{img(pg, k[1], "", 1400, 934, sizes="280px")}<span class="tag t-{k[4]}">{e(t["tags"][k[4]])}</span></div>
<div class="pt"><h3>{e(a["title"])}</h3><small>{e(t["read_min"].format(m=k[5]))}</small></div></a>"""


def build_home(lang, site):
    t = T[lang]
    d = dirs(lang)
    other = dirs("en" if lang == "sr" else "sr")["home"]
    pg = Page(lang, d["home"], other, site)
    tick = "".join(f"<span>{e(w)}</span>" for w in t["ticker"] * 4)
    cards = "".join(f"""<a class="card-img" href="{pg.u(join(d["svc"], svc_slug(k, lang)))}">{img(pg, im, "", 1400, 934, sizes="(min-width:900px) 25vw, 100vw")}
<div class="ci"><div><h3>{e(t["svc"][k]["name"])}</h3><p class="note">{e(t["svc"][k]["note"])}</p></div><span class="pill">{e(t["more"])} {ARROW}</span></div></a>""" for k, im, *_ in SERVICES)
    packs = "".join(f"""<div class="pack{" hl" if i == 2 else ""}"><div class="pole"></div><div class="pack-in">
<h3>{e(name)}</h3><p>{e(lead)}</p>
<ul>{"".join(f"<li>{e(x)}</li>" for x in items)}</ul>
<a class="btn btn-viber" href="{VIBER}">{e(t["book_viber"])}</a></div></div>""" for i, (num, name, lead, items) in enumerate(t["packages"]))
    prices = "".join(f"<li><b>{e(n)}</b><i></i><span>{e(p)}</span></li>" for n, p in t["prices"])
    chips = "".join(f"<span>{e(c)}</span>" for c in t["about_chips"])
    revs = "".join(f"""<figure class="rev"><span class="q" aria-hidden="true">“</span><blockquote{" lang=" + chr(34) + "en" + chr(34) if name == "Nemanja" else (" lang=" + chr(34) + "sr-Latn" + chr(34) if lang == "en" else "")}>{e(text)}</blockquote>
<figcaption><span class="av" style="background:{AV_COLORS[i]}" aria-hidden="true">{name[0]}</span><span><b>{e(name)}</b><small>{e(t["review_src"])}</small></span></figcaption></figure>""" for i, (name, text) in enumerate(REVIEWS))
    posts = "".join(post_card(pg, a[0], lang) for a in ARTICLES)
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in t["faq"])
    season_data = " ".join(f'data-{k}="{e(v)}"' for k, v in t["season"].items())
    quiz = build_quiz(pg, lang)
    body = header(pg, "home") + f"""
<main id="main">
<section class="hero">
<div class="hero-img"><picture><source media="(min-width:900px)" srcset="{pg.u("assets/img/hero-d.jpg")}"><img src="{pg.u("assets/img/hero-m.jpg")}" alt="{e(t["hero_alt"])}" width="760" height="837" fetchpriority="high"></picture></div>
<div class="hero-txt">
{status(t)}
<h1>{t["hero_h1"]}</h1>
<p class="hero-p">{e(t["hero_p"])}</p>
<div class="hero-btns"><a class="btn btn-viber" href="{VIBER}">{e(t["viber_long"])}</a><a class="btn btn-paper" href="{TEL}">{e(t["call"])}</a></div>
</div>
</section>
<div class="ticker" aria-hidden="true"><div class="mq">{tick}</div></div>
<div class="season" hidden {season_data}><div class="wrap"><i class="hpole big" aria-hidden="true"></i><p></p><a class="btn btn-viber" href="{VIBER}">{e(t["book_viber"])}</a></div></div>

<section class="sec" id="usluge"><div class="wrap">
<p class="kicker">{e(t["services_label"])}</p><h2 class="h2">{e(t["services_h2"])}</h2>
<div class="cards">{cards}</div>
</div></section>

{quiz}

<section class="sec" id="paketi"><div class="wrap"><p class="kicker">{e(t["packages_label"])}</p><h2 class="h2">{e(t["packages_h2"])}</h2></div>
<div class="rail">{packs}</div></section>

<section class="prices dark" id="cenovnik">
<div class="pole"></div>
{img(pg, "fade", "", 1400, 933, pos="60% 30%")}
<div class="wrap"><p class="kicker">{e(t["prices_label"])}</p><h2 class="h2">{e(t["prices_h2"])}</h2>
<ul class="plist">{prices}</ul><p class="pnote">{e(t["prices_note"])}</p></div>
</section>

<section class="sec"><div class="wrap"><div class="about">
{img(pg, "petar", t["about_alt"], 940, 841, sizes="(min-width:900px) 50vw, 100vw")}
<div class="about-txt"><p class="kicker">{e(t["about_label"])}</p><h2 class="h2">{t["about_h2"]}</h2><p>{e(t["about_p"])}</p><div class="chips">{chips}</div></div>
</div></div></section>

<section class="sec" id="recenzije"><div class="wrap"><p class="kicker">{e(t["reviews_label"])}</p><h2 class="h2">{e(t["reviews_h2"])}</h2></div>
<div class="rail revs">{revs}</div>
<div class="rev-cta"><a class="btn btn-ink" href="{MAPS_PLACE}" rel="noopener">{e(t["review_cta"])}</a><a class="link" href="{MAPS_PLACE}" rel="noopener">{e(t["review_all"])}</a></div>
</section>

<section class="sec" id="saveti"><div class="wrap"><p class="kicker">{e(t["tips_label"])}</p><h2 class="h2">{e(t["tips_h2"])}</h2></div>
<div class="rail">{posts}</div>
<div class="wrap" style="margin-top:14px"><a class="btn btn-line" href="{pg.u(d["tips"])}">{e(t["tips_all"])} {ARROW}</a></div>
</section>

<section class="sec"><div class="wrap"><p class="kicker">{e(t["faq_label"])}</p><h2 class="h2">{e(t["faq_h2"])}</h2><div class="faq">{faq}</div></div></section>

<section class="sec" id="mapa"><div class="wrap twocol">
<div class="hours"><h2>{e(t["hours_h2"])}</h2>{hours_list(t)}</div>
<div class="loc"><p class="kicker">{e(t["loc_label"])}</p><h2 class="h2">{e(t["loc_h2"])}</h2>
<figure>{img(pg, "izlog", t["izlog_alt"], 746, 790, sizes="(min-width:900px) 60vw, 100vw")}<figcaption>{e(t["loc_caption"])}</figcaption></figure>
<p class="addr">Trgovačka 30, {e(t["loc_city"])}</p>
<div class="loc-btns"><a class="btn btn-blue" href="{MAPS_DIR}" rel="noopener">{e(t["loc_dir"])}</a><a class="btn btn-line" href="{MAPS_PLACE}" rel="noopener">{e(t["loc_open"])}</a></div>
</div></div></section>
</main>
""" + footer(pg)
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]}
    return pg, doc(pg, t["site_title"], t["site_desc"], body, [business_ld(pg), faq_ld])


def build_quiz(pg, lang):
    t = T[lang]
    qs = "".join(f"""<fieldset class="qq" data-i="{i}"{" hidden" if i else ""}><legend><small>{e(t["quiz_q_of"].format(n=i + 1))}</small>{e(q)}</legend>
<div class="opts">{"".join(f'<button type="button" data-v="{v}">{e(l)}</button>' for l, v in opts)}</div></fieldset>""" for i, (q, opts) in enumerate(t["quiz_q"]))
    res = json.dumps({k: [a, b] for k, (a, b) in t["quiz_res"].items()}, ensure_ascii=False)
    art = pg.u(join(dirs(lang)["tips"], art_slug("fade", lang)))
    return f"""<section class="sec" id="kviz"><div class="wrap"><div class="quiz" data-res='{e(res)}' data-draft="{e(t["quiz_draft"])}" data-viber="{VIBER}">
<div class="pole"></div>
<div class="quiz-in">
<p class="kicker">{e(t["quiz_label"])}</p><h2 class="h2">{e(t["quiz_h2"])}</h2><p class="qintro">{e(t["quiz_intro"])}</p>
<div class="dots" aria-hidden="true"><i class="on"></i><i></i><i></i></div>
{qs}
<div class="qres" hidden aria-live="polite"><small>{e(t["quiz_your"])}</small><h3></h3><p></p>
<div class="qbtns"><a class="btn btn-viber qsend" href="{VIBER}">{e(t["quiz_send"])}</a><button type="button" class="btn btn-line-light qagain">{e(t["quiz_again"])}</button></div>
<a class="qmore" href="{art}">{e(t["quiz_more"])} {ARROW}</a></div>
</div></div></div></section>"""


def build_service(lang, key, site):
    t = T[lang]
    s = t["svc"][key]
    d = dirs(lang)
    ol = "en" if lang == "sr" else "sr"
    path = join(d["svc"], svc_slug(key, lang))
    other = join(dirs(ol)["svc"], svc_slug(key, ol))
    pg = Page(lang, path, other, site)
    image = [x[1] for x in SERVICES if x[0] == key][0]
    checks = "".join(f"<li>{e(x)}</li>" for x in s["includes"])
    steps = "".join(f'<div class="step"><b style="background:{c}">0{i + 1}</b><div><h3>{e(a)}</h3><p>{e(b)}</p></div></div>'
                    for i, ((a, b), c) in enumerate(zip(t["steps"], ["#D3202A", "#2E3192", "#141414"])))
    minis = "".join(f'<a class="mini" href="{pg.u(join(d["svc"], svc_slug(k, lang)))}">{img(pg, im, "", 1400, 934, sizes="240px")}<div><h3>{e(t["svc"][k]["name"])}</h3></div></a>'
                    for k, im, *_ in SERVICES if k != key)
    body = header(pg, "services", (t["back_home"], pg.u(d["home"]))) + f"""
<main id="main">
<section class="phero">{img(pg, image, s["alt"], 1400, 934, lazy=False)}
<div class="wrap"><span class="badge">{e(t["services_label"])}</span><h1>{e(s["name"])}</h1><p>{e(s["lead"])}</p>
<p class="pricetag"><span>{e(t["price_label"])}</span><b>{e(s["price"])} RSD</b></p></div></section>
<div class="pole" style="height:10px"></div>
<div class="wrap split">
<section class="sec"><p class="kicker">{e(t["includes_label"])}</p><h2 class="h2">{e(t["includes_h2"])}</h2><ul class="checks">{checks}</ul><p class="extra">{e(s["extra"])}</p></section>
<section class="sec"><p class="kicker">{e(t["steps_label"])}</p><h2 class="h2">{e(t["steps_h2"])}</h2><div class="steps">{steps}</div></section>
</div>
<section class="sec"><div class="wrap"><div class="cta"><h2>{e(t["cta_h2"])}</h2><p>{e(t["cta_p"])}</p>
<div class="btns"><a class="btn btn-viber" href="{VIBER}">{e(t["viber_long"])}</a><a class="btn btn-line-light" href="{TEL}">{e(t["call"])} {PHONE_DISPLAY}</a></div></div></div></section>
<section class="sec"><div class="wrap"><p class="kicker">{e(t["other_services"])}</p></div><div class="rail minis">{minis}</div></section>
</main>
""" + footer(pg, (t["back_home"], pg.u(d["home"]), "#D3202A"))
    ld = [{"@context": "https://schema.org", "@type": "Service", "name": s["title"], "description": s["lead"], "areaServed": "Žarkovo, Beograd",
           "provider": {"@type": "HairSalon", "name": "Berberica", "telephone": PHONE_INTL,
                        "address": {"@type": "PostalAddress", "streetAddress": "Trgovačka 30", "addressLocality": "Beograd", "postalCode": "11030", "addressCountry": "RS"}},
           "offers": {"@type": "Offer", "priceSpecification": {"@type": "PriceSpecification", "minPrice": int(s["price"].split()[-1].replace(".", "").replace(",", "")), "priceCurrency": "RSD"}}}]
    c = crumbs_ld(pg, [(t["nav"]["home"], d["home"]), (s["name"], path)])
    if c:
        ld.append(c)
    return pg, doc(pg, f'{s["title"]} | Berberica', f'{s["lead"]} {s["price"]} RSD.', body, ld)


def build_tips(lang, site):
    t = T[lang]
    d = dirs(lang)
    ol = "en" if lang == "sr" else "sr"
    pg = Page(lang, d["tips"], dirs(ol)["tips"], site)
    feat_key = ARTICLES[0]
    fa = ART[feat_key[0]][lang]
    used = sorted({a[4] for a in ARTICLES})
    chips = f'<button type="button" data-tag="sve" aria-pressed="true">{e(t["tags"]["sve"])}</button>' + "".join(
        f'<button type="button" data-tag="{k}" aria-pressed="false">{e(t["tags"][k])}</button>' for k in ["kosa", "brada", "stilovi", "zanimljivosti"] if k in used)
    rows = "".join(f"""<a class="row" data-tag="{k[4]}" href="{pg.u(join(d["tips"], art_slug(k[0], lang)))}"><div class="ri">{img(pg, k[1], "", 1400, 934, sizes="140px")}</div>
<div class="rt"><span class="tag t-{k[4]}">{e(t["tags"][k[4]])}</span><h3>{e(ART[k[0]][lang]["title"])}</h3><p>{e(ART[k[0]][lang]["lead"])}</p><small>{e(t["read_min"].format(m=k[5]))}</small></div></a>""" for k in ARTICLES)
    body = header(pg, "tips", (t["back_home"], pg.u(d["home"]))) + f"""
<main id="main">
<section class="bhero"><img class="wm" src="{pg.u("assets/img/logo.svg")}" alt="" width="220" height="220"><div class="wrap">
<p class="kicker">{e(t["tips_kicker"])}</p><h1>{t["tips_h1"]}</h1><p>{e(t["tips_intro"])}</p></div></section>
<div class="pole" style="height:10px"></div>
<div class="chipsbar" role="group" aria-label="{e(t["nav"]["tips"])}">{chips}</div>
<section class="sec" style="padding-top:14px"><div class="wrap">
<a class="feat" href="{pg.u(join(d["tips"], art_slug(feat_key[0], lang)))}">{img(pg, feat_key[1], "", 1400, 933)}
<span class="tag t-{feat_key[4]}">{e(t["featured"])}</span>
<div class="ft"><h2>{e(fa["title"])}</h2><p>{e(fa["lead"])}</p><span class="pill">{e(t["read"])} {ARROW}</span></div></a>
<div class="plist2">{rows}</div>
</div></section>
</main>
""" + footer(pg, (t["back_home"], pg.u(d["home"]), "#D3202A"))
    ld = [x for x in [crumbs_ld(pg, [(t["nav"]["home"], d["home"]), (t["nav"]["tips"], d["tips"])])] if x]
    return pg, doc(pg, t["tips_page_title"], t["tips_page_desc"], body, ld)


def render_block(pg, kind, v):
    if kind == "h2":
        return f"<h2>{e(v)}</h2>"
    if kind == "p":
        return f"<p>{e(v)}</p>"
    if kind == "ul":
        return "<ul>" + "".join(f"<li>{e(x)}</li>" for x in v) + "</ul>"
    if kind == "ol":
        return "<ol>" + "".join(f"<li>{e(x)}</li>" for x in v) + "</ol>"
    if kind == "tip":
        return f'<aside class="tipbox"><b>{e(T[pg.lang]["tip_box"])}</b><p>{e(v)}</p></aside>'
    if kind == "img":
        name, alt, cap = v
        return f"<figure>{img(pg, name, alt, 1400, 934, sizes='720px')}<figcaption>{e(cap)}</figcaption></figure>"
    raise ValueError(kind)


def build_article(lang, a, site):
    t = T[lang]
    key, image, _sr, _en, tag, mins, date = a
    d = dirs(lang)
    ol = "en" if lang == "sr" else "sr"
    path = join(d["tips"], art_slug(key, lang))
    pg = Page(lang, path, join(dirs(ol)["tips"], art_slug(key, ol)), site)
    A = ART[key][lang]
    blocks = "\n".join(render_block(pg, k, v) for k, v in A["body"])
    srcs = ""
    if A["sources"]:
        srcs = f'<div class="srcs"><h2>{e(t["sources"])}</h2><ul>' + "".join(
            f'<li><a href="{u}" rel="noopener">{e(n)}</a>, {e(t["checked"])} 14.12.2026.</li>' for n, u in A["sources"]) + "</ul></div>"
    related = "".join(post_card(pg, x[0], lang) for x in ARTICLES if x[0] != key)
    body = header(pg, "tips", (t["back_tips"], pg.u(d["tips"]))) + f"""
<div class="progress pole" aria-hidden="true"></div>
<main id="main">
<section class="ahero">{img(pg, image, "", 1400, 934, lazy=False)}<div class="wrap">
<span class="badge" style="background:{ {"kosa": "#D3202A", "brada": "#2E3192", "stilovi": "#141414", "zanimljivosti": "#5F4CE0"}[tag]}">{e(t["tags"][tag])} · {e(t["read_min"].format(m=mins))}</span>
<h1>{e(A["title"])}</h1><p>{e(A["lead"])}</p></div></section>
<article class="art">
<div class="short"><b>{e(t["short"])}</b><p>{e(A["short"])}</p></div>
{blocks}
{srcs}
<div class="acta"><img src="{pg.u("assets/img/logo.svg")}" alt="" width="72" height="72" loading="lazy"><div><h2>{e(t["art_cta"])}</h2><a class="btn btn-viber" href="{VIBER}">{e(t["book_viber"])}</a></div></div>
</article>
<section class="sec"><div class="wrap"><p class="kicker">{e(t["related"])}</p></div><div class="rail">{related}</div></section>
</main>
""" + footer(pg, (t["back_tips"], pg.u(d["tips"]), "#D3202A"))
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": A["title"], "description": A["desc"],
           "inLanguage": t["lang"], "datePublished": date, "dateModified": date,
           "author": {"@type": "Organization", "name": "Berberica"}, "publisher": {"@type": "Organization", "name": "Berberica"}}]
    if site:
        ld[0]["image"] = site.rstrip("/") + "/assets/img/" + image + ".jpg"
        ld[0]["mainEntityOfPage"] = pg.abs(path)
    c = crumbs_ld(pg, [(t["nav"]["home"], d["home"]), (t["nav"]["tips"], d["tips"]), (A["title"], path)])
    if c:
        ld.append(c)
    return pg, doc(pg, f'{A["title"]} | Berberica', A["desc"], body, ld, og_type="article")


def build_privacy(lang, site):
    t = T[lang]
    d = dirs(lang)
    ol = "en" if lang == "sr" else "sr"
    pg = Page(lang, d["priv"], dirs(ol)["priv"], site)
    paras = "".join(f"<p>{e(p)}</p>" for p in t["privacy_body"])
    body = header(pg, "", (t["back_home"], pg.u(d["home"]))) + f'<main id="main" class="legal"><h1>{e(t["privacy_h1"])}</h1>{paras}</main>' + footer(pg, (t["back_home"], pg.u(d["home"]), "#D3202A"))
    return pg, doc(pg, t["privacy_title"], t["privacy_body"][0], body)


def build_404(site):
    t = T["sr"]
    pg = Page("sr", "", "en", site)
    pg.pre = (site + "/") if site else ""
    body = header(pg, "", None) + f"""<main id="main" class="nf">
<div class="pitch" aria-hidden="true"><div class="goal"><i class="post l"></i><i class="post r"></i><i class="bar"></i><i class="net"></i></div><i class="ball"></i></div>
<div class="wrap"><p class="kicker">{e(t["nf_kicker"])}</p><h1>{e(t["nf_h1"])}</h1><p>{e(t["nf_p"])}</p>
<div class="nf-btns"><a class="btn btn-ink" href="{pg.u("")}">{e(t["back_home"])}</a><a class="btn btn-viber" href="{VIBER}">{e(t["viber_long"])}</a></div></div></main>""" + footer(pg)
    return doc(pg, t["nf_title"], t["nf_p"], body).replace('<meta name="description"', '<meta name="robots" content="noindex">\n<meta name="description"')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default="", help="absolute site URL, e.g. https://berberica.rs")
    ap.add_argument("--preview", action="store_true", help="build a preview copy into dist-preview with explicit index.html links")
    args = ap.parse_args()
    site = args.site.rstrip("/")
    global DIST, EXPLICIT_INDEX, PREVIEW_META
    if args.preview:
        DIST = ROOT / "dist-preview"
        EXPLICIT_INDEX = True
        extra = ROOT.parent / "preview-meta.html"
        PREVIEW_META = extra.read_text(encoding="utf-8") if extra.exists() else ""
        site = ""
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(ROOT / "public", DIST)
    pages = []
    for lang in ["sr", "en"]:
        pages.append(build_home(lang, site))
        for k, *_ in SERVICES:
            pages.append(build_service(lang, k, site))
        pages.append(build_tips(lang, site))
        for a in ARTICLES:
            pages.append(build_article(lang, a, site))
        pages.append(build_privacy(lang, site))
    for pg, html_text in pages:
        out = DIST / pg.path / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html_text, encoding="utf-8")
    (DIST / "404.html").write_text(build_404(site), encoding="utf-8")
    (DIST / "site.webmanifest").write_text(json.dumps({
        "name": "Berberica", "short_name": "Berberica", "start_url": "./", "display": "browser",
        "background_color": "#F3EFE6", "theme_color": "#141414",
        "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"}]}), encoding="utf-8")
    robots = "User-agent: *\nAllow: /\n"
    if site:
        robots += f"\nSitemap: {site}/sitemap.xml\n"
        urls = "".join(f"<url><loc>{site}/{pg.path + '/' if pg.path else ''}</loc></url>" for pg, _ in pages)
        (DIST / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n', encoding="utf-8")
    (DIST / "robots.txt").write_text(robots, encoding="utf-8")
    print(f"{len(pages) + 1} pages -> {DIST} (site: {site or 'relative, no canonical/sitemap'})")


if __name__ == "__main__":
    main()
