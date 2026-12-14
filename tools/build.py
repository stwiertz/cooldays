"""Génère les pages HTML du site (FR à la racine, NL dans nl/, DE dans de/).

Usage, depuis la racine du projet :  python tools/build.py
Nécessite Pillow (pip install pillow), uniquement pour lire la taille des images.
Les textes sont dans tools/i18n.py. Attention : écrase les fichiers .html générés.
"""
import os, sys, json, html, datetime
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n import T, PHOTO_ALTS, CALC

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["fr", "nl", "de"]
LI = {"fr": 0, "nl": 1, "de": 2}
PAGES = ["index.html", "gite-1.html", "gite-2.html", "photos.html", "tarifs.html", "environs.html", "contact.html"]

_dims = {}
def dims(rel):
    if rel not in _dims:
        with Image.open(os.path.join(ROOT, rel)) as im:
            _dims[rel] = im.size
    return _dims[rel]

esc = lambda s: html.escape(s, quote=True)

class Page:
    def __init__(self, lang, name):
        self.lang, self.name, self.t = lang, name, T[lang]
        self.up = "" if lang == "fr" else "../"

    def a(self, rel):  # chemin vers une ressource
        return self.up + rel

    def url(self, lang, name):
        return self.up + ("" if lang == "fr" else lang + "/") + name

    def img(self, rel, alt, cls="", lazy=True, extra=""):
        w, h = dims(rel)
        s = f'<img src="{self.a(rel)}" alt="{esc(alt)}" width="{w}" height="{h}"'
        if cls: s += f' class="{cls}"'
        if lazy: s += ' loading="lazy" decoding="async"'
        if extra: s += " " + extra
        return s + ">"

def svg(d, size=20, sw=2.2, stroke="currentColor", style=""):
    st = f' style="{style}"' if style else ""
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"{st}>{d}</svg>')

I_CAL = '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>'
I_PHONE = '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>'
I_MAIL = '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>'
I_ARROW = '<path d="M5 12h14M13 5l7 7-7 7"/>'
I_CHECK = '<path d="M20 6 9 17l-5-5"/>'
I_MENU = '<path d="M3 6h18M3 12h18M3 18h18"/>'
I_PIN = '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>'
ARROW = svg(I_ARROW, 18, 2.4)

def check_list(items):
    li = "".join(f'<li>{svg(I_CHECK, 20, 3, "#A2B52F")}<span>{t}</span></li>' for t in items)
    return f'<ul class="checks">{li}</ul>'

# Format international partout (+32), pour les visiteurs néerlandais et allemands (lot D, #8).
TEL_FIXE = ("+3287785307", "+32 87 78 53 07")
TEL_MN = ("+32495706985", "+32 495 70 69 85")
TEL_CH = ("+32474726595", "+32 474 72 65 95")
EMAIL = "info@cooldays.be"
STREET, CITY = "Rue de Beusdael 81", "4851 Sippenaeken"
ADDRESS = f"{STREET}, {CITY}"
MAPS = "https://www.google.com/maps/dir/?api=1&destination=Rue+de+Beusdael+81%2C+4851+Sippenaeken%2C+Belgique"

NAV = [("gites", "index.html#gites", "var(--pink)"),
       ("tarifs", "tarifs.html", "var(--orange)"), ("env", "environs.html", "var(--plum)"),
       ("photos", "photos.html", "var(--cyan)"), ("contact", "contact.html", "var(--grey)")]

G1 = ["communes1", "communes3", "communes2", "communes8", "communes6", "communes7", "img_6856", "img_6867",
      "chambres2", "chambres3", "chambres0", "chambres1", "chambres9", "chambres13", "chambres4", "chambres7",
      "chambres6", "chambres16", "chambres8", "communes10", "communes12", "communes11", "communes13",
      "communes14", "communes15", "environs9", "environs6", "environs10"]
G2 = ["mg_4724", "mg_4742", "mg_4763", "mg_4717", "img_5378", "img_5370", "img_5377", "img_5496b",
      "img_5415", "img_5413", "img_5416", "img_5417", "img_5403", "img_5397", "img_5400", "img_6879",
      "img_5429", "img_5439", "img_5430", "img_5441", "img_5469", "img_5445", "img_5449", "img_5451",
      "img_5482", "img_5461", "img_5468", "img_5487"]

def gallery(p, folder, names):
    out = []
    for n in names:
        rel = f"assets/img/{folder}/{n}.jpg"
        out.append(f'<a href="{p.a(rel)}">{p.img(rel, PHOTO_ALTS[n][LI[p.lang]])}</a>')
    return '<div class="gallery">' + "".join(out) + "</div>"

# Diaporama des pages gîtes (retour des propriétaires, lot C #7) : défile seul toutes les 5 s,
# avec pause, précédente, suivante. Sans JavaScript : la première photo seule.
DIAPO = {1: ["exterieur-2", "gite-1/communes1", "gite-1/communes3", "gite-1/communes2", "gite-1/communes8",
             "gite-1/chambres2", "gite-1/chambres3", "gite-1/communes10", "gite-1/communes12", "gite-1/environs9"],
         2: ["gite-2/mg_4724", "gite-2/mg_4742", "gite-2/img_5378", "gite-2/img_5370", "gite-2/img_5415",
             "gite-2/img_5413", "gite-2/img_5429", "gite-2/img_5439", "gite-2/img_5469", "gite-2/img_5482"]}

def diaporama(p, n, first_alt):
    t = p.t
    slides = ""
    for i, r in enumerate(DIAPO[n]):
        alt = first_alt if i == 0 else PHOTO_ALTS[r.split("/")[1]][LI[p.lang]]
        cls = "diapo-img is-active" if i == 0 else "diapo-img"
        slides += p.img(f"assets/img/{r}.jpg", alt, cls=cls, lazy=i > 0)
    nb = len(DIAPO[n])
    return f"""<div class="diapo" role="group" aria-roledescription="{t['diapo_role']}" aria-label="{t['in_pictures'].format(n=n)}">
<div class="diapo-vue">{slides}</div>
<div class="diapo-ctrl" hidden>
<button type="button" class="diapo-prec" aria-label="{t['diapo_prev']}">‹</button>
<button type="button" class="diapo-pause" data-pause="{t['diapo_pause']}" data-lecture="{t['diapo_play']}">{t['diapo_pause']}</button>
<button type="button" class="diapo-suiv" aria-label="{t['diapo_next']}">›</button>
<span class="diapo-num" aria-hidden="true">1 / {nb}</span>
</div>
</div>"""

def euro(lang, v):
    if lang == "fr":
        return f"{v:,}".replace(",", " ") + " €"
    s = f"{v:,}".replace(",", ".")
    return f"€ {s}" if lang == "nl" else f"{s} €"

# ---------- Gabarit ----------
# Adresse publique du site, pour les liens absolus (canonical, hreflang, sitemap, partage).
# À la mise en ligne définitive : changer ici et retirer le noindex (voir README).
SITE = "https://cooldays.warden.team/"

def url_absolue(lang, name):
    return SITE + ("" if lang == "fr" else lang + "/") + ("" if name == "index.html" else name)

def head(p, title, desc, extra=""):
    alt = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{url_absolue(l, p.name)}">' for l in LANGS)
    alt += f'\n<link rel="alternate" hreflang="x-default" href="{url_absolue("fr", p.name)}">'
    ici = url_absolue(p.lang, p.name)
    return f"""<!DOCTYPE html>
<html lang="{p.lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<!-- Version de test : à retirer à la mise en ligne définitive -->
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#5C5850">
<link rel="canonical" href="{ici}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Cool Days">
<meta property="og:url" content="{ici}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}assets/img/exterieur.jpg">
<meta property="og:locale" content="{p.t['locale']}">
{alt}
<link rel="icon" type="image/png" href="{p.a('assets/img/logo.png')}">
<link rel="preload" href="{p.a('assets/fonts/baloo2-latin.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{p.a('assets/fonts/nunito-sans-latin.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{p.a('assets/css/style.css')}">
<script>document.documentElement.classList.add("js")</script>
<script src="{p.a('assets/js/main.js')}" defer></script>
{extra}</head>
"""

def lang_switch(p, cls):
    links = "".join(
        f'<a href="{p.url(l, p.name)}" hreflang="{l}" lang="{l}"' + (' aria-current="true"' if l == p.lang else "") + f">{l.upper()}</a>"
        for l in LANGS)
    tag = "div" if cls == "lang--menu" else "nav"
    role = ' role="group"' if tag == "div" else ""
    return f'<{tag} class="lang {cls}"{role} aria-label="{p.t["lang_label"]}">{links}</{tag}>'

def header(p, active, home=False):
    t = p.t
    nav = "\n".join(
        f'<a href="{href}" style="--c:{c}"' + (' aria-current="page"' if key == active else "") + f">{label}</a>"
        for (key, href, c), label in zip(NAV, t["nav"]))
    return f"""<body{' class="is-home"' if home else ''}>
<a class="skip-link" href="#contenu">{t['skip']}</a>
<header class="site-header">
<div class="wrap">
<a class="header-logo" href="index.html" aria-label="{t['home_label']}">{p.img("assets/img/logo.png", "Cool Days", lazy=False)}</a>
<nav class="main-nav" id="menu" aria-label="{t['nav_label']}">
{nav}
{lang_switch(p, "lang--menu")}
</nav>
<div class="header-actions">
{lang_switch(p, "lang--header")}
<a class="header-call" href="tel:{TEL_MN[0]}" aria-label="{t['call_label']} {TEL_MN[1]}">{svg(I_PHONE, 22, 2)}</a>
<button type="button" class="menu-toggle" aria-expanded="false" aria-controls="menu">{svg(I_MENU, 20, 2.4)}{t['menu']}</button>
<a class="btn btn--lime" href="contact.html">{t['cta']}</a>
</div>
</div>
</header>
<main id="contenu">
"""

def contact_strip(p):
    t = p.t
    return f"""<section class="contact-strip" aria-labelledby="question">
<div class="wrap">
<div class="text">
<h2 id="question">{t['question']}</h2>
<p class="muted">{ADDRESS} · <a href="{MAPS}" style="font-weight:700">{t['itinerary']}</a></p>
</div>
<div class="actions">
<a class="btn btn--lime btn--lg" href="tel:{TEL_FIXE[0]}">{svg(I_PHONE, 20, 2)}{TEL_FIXE[1]}</a>
<a class="btn btn--lg" href="tel:{TEL_MN[0]}">GSM {TEL_MN[1]}</a>
<a class="btn btn--lg" href="mailto:{EMAIL}">{svg(I_MAIL, 20, 2)}{EMAIL}</a>
</div>
</div>
</section>
"""

def footer(p):
    t = p.t
    fl = t["footer_links"]
    return f"""</main>
<img class="footer-hill" src="{p.a('assets/img/colline.png')}" alt="" width="1262" height="240" loading="lazy">
<footer class="site-footer">
<div class="wrap">
<div class="footer-top">
<strong>Cool Days · Sippenaeken</strong>
<a href="environs.html#liens">{fl[0]}</a>
<a href="photos.html">{fl[1]}</a>
<a href="tarifs.html">{fl[2]}</a>
<a href="contact.html">{fl[3]}</a>
</div>
<div class="footer-bottom">
<address>
{t['owners']} · {ADDRESS}<br>
<a href="tel:{TEL_FIXE[0]}">{TEL_FIXE[1]}</a> · <a href="tel:{TEL_MN[0]}">{TEL_MN[1]}</a> · <a href="mailto:{EMAIL}">{EMAIL}</a>
</address>
{lang_switch(p, "lang--footer")}
<div class="labels">
<a href="https://www.accueilchampetre.be/shop/cool-days-1-2754" rel="noopener">{p.img("assets/img/label-accueil-champetre.png", "Accueil Champêtre en Wallonie")}</a>
</div>
</div>
</div>
</footer>
<nav class="quick-actions" aria-label="{t['quick_label']}">
<a class="btn" href="tel:{TEL_MN[0]}">{svg(I_PHONE, 20, 2)}{t['call']}</a>
<a class="btn btn--lime" href="contact.html">{t['cta']}</a>
</nav>
</body>
</html>
"""

def page_hero(p, tag_cls, tag, title, intro):
    cloud = p.a("assets/img/nuage.png")
    return f"""<section class="page-hero">
<img class="cloud cloud--a" src="{cloud}" alt="" width="47" height="39">
<img class="cloud cloud--b" src="{cloud}" alt="" width="47" height="39">
<div class="wrap">
<span class="tag {tag_cls}">{tag}</span>
<h1>{title}</h1>
<p>{intro}</p>
</div>
</section>
"""

def write(p, content):
    d = ROOT if p.lang == "fr" else os.path.join(ROOT, p.lang)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, p.name), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)

# ================= ACCUEIL =================
def build_index(lang):
    p = Page(lang, "index.html"); t = p.t; nav = t["nav"]
    jsonld = {
        "@context": "https://schema.org", "@type": "LodgingBusiness", "name": "Cool Days",
        "description": t["home_desc"],
        "address": {"@type": "PostalAddress", "streetAddress": STREET, "postalCode": "4851",
                    "addressLocality": "Sippenaeken", "addressCountry": "BE"},
        "telephone": TEL_FIXE[1], "email": EMAIL,
        "url": url_absolue(lang, "index.html"), "image": SITE + "assets/img/exterieur.jpg",
    }
    s = head(p, t["home_title"], t["home_desc"], f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>\n')
    s += header(p, "", home=True)
    cloud = p.a("assets/img/nuage.png")
    stats = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in t["stats"])
    chips = "".join(f'<span class="chip">{c}</span>' for c in t["garden_items"])
    teaser = "".join(f'<a class="link-card" href="environs.html#{slug}"><strong>{n}</strong><span>{d}</span></a>' for slug, n, d in t["env_teaser"])
    hp = list(zip(["gite-2/img_5378", "gite-1/communes10", "gite-2/img_5469", "gite-1/environs9"], t["home_photo_alts"]))
    photos = "".join(f'<a href="{p.a("assets/img/" + r + ".jpg")}">{p.img("assets/img/" + r + ".jpg", alt)}</a>' for r, alt in hp)

    def card(n, rel, alt, points):
        return f"""<article class="card">
{p.img(rel, alt)}
<div class="card-body">
<h3>{t['gite'].format(n=n)} <small>· {t['people'].format(n=22 if n == 1 else 20)}</small></h3>
{check_list(points)}
<div class="card-actions">
<a class="btn" href="gite-{n}.html">{t['discover'].format(n=n)} {ARROW}</a>
<a href="photos.html#photos-gite-{n}">{t['photos_link']}</a>
</div>
</div>
</article>"""

    s += f"""<section class="hero">
<img class="cloud cloud--a" src="{cloud}" alt="" width="47" height="39">
<img class="cloud cloud--b" src="{cloud}" alt="" width="47" height="39">
<div class="wrap">
<a class="hero-logo" href="index.html" aria-label="{t['home_label']}">{p.img("assets/img/logo.png", "Cool Days", lazy=False)}</a>
<div class="hero-text">
<span class="kicker">{t['kicker']}</span>
<h1>{t['h1']}</h1>
<p>{t['hero_p']}</p>
<div class="btn-row">
<a class="btn btn--lime btn--lg" href="contact.html">{svg(I_CAL)}{t['cta']}</a>
<a class="btn btn--ghost btn--lg" href="tarifs.html">{t['see_prices']}</a>
</div>
</div>
{p.img("assets/img/exterieur.jpg", t['hero_alt'], "hero-img", lazy=False, extra='fetchpriority="high"')}
</div>
</section>

<section class="stats" aria-label="{t['stats_label']}">
<dl class="wrap">{stats}</dl>
</section>

<section id="gites" class="wrap section" aria-labelledby="gites-titre">
<div class="section-head">
<span class="tag tag--gites">{nav[0]}</span>
<h2 id="gites-titre">{t['gites_h2']}</h2>
</div>
<div class="grid-2">
{card(1, "assets/img/gite-1/communes1.jpg", t['g1_card_alt'], t['g1_points'])}
{card(2, "assets/img/gite-2/img_5415.jpg", t['g2_card_alt'], t['g2_points'])}
</div>
<div class="chips"><strong>{t['garden']}</strong>{chips}</div>
</section>

<section class="wrap section section--tight-top grid-cards" aria-label="{t['prices_label']}">
<div class="card">
<div class="card-body">
<span class="tag tag--tarifs">{nav[1]}</span>
<p class="card-big">{t['prices_big']}</p>
<p class="muted">{t['prices_small']}</p>
<div class="card-actions"><a class="btn" href="tarifs.html">{t['prices_btn']}</a></div>
</div>
</div>
</section>

<section class="section--pink" aria-labelledby="photos-titre">
<div class="wrap section">
<div class="section-head section-head--row">
<div>
<span class="tag tag--photos">{nav[3]}</span>
<h2 id="photos-titre">{t['tour_h2']}</h2>
</div>
<a class="btn" href="photos.html">{t['see_all_photos']}</a>
</div>
<div class="gallery">{photos}</div>
</div>
</section>

<section class="wrap section" aria-labelledby="env-titre">
<div class="section-head">
<span class="tag tag--env">{nav[2]}</span>
<h2 id="env-titre">{t['env_h2']}</h2>
</div>
<div class="links-grid">{teaser}</div>
</section>
"""
    s += contact_strip(p) + footer(p)
    write(p, s)

# ================= GÎTES =================
def build_gite(lang, n):
    p = Page(lang, f"gite-{n}.html"); t = p.t
    people = 22 if n == 1 else 20
    k = f"g{n}_"
    floors = ""
    for title, items, note in t[k + "floors"]:
        lis = "".join(f"<li>{i}</li>" for i in items)
        nh = f'<p class="note">{note}</p>' if note else ""
        floors += f'<div class="floor"><h3>{title}</h3><ul>{lis}</ul>{nh}</div>'
    s = head(p, t["gite_title"].format(n=n, p=people), t["gite_desc"].format(n=n, p=people))
    s += header(p, "gites")
    s += page_hero(p, "tag--gites", t["nav"][0], f"{t['gite'].format(n=n)} · {t['people'].format(n=people)}", t[k + "intro"])
    s += f"""<section class="wrap section" aria-labelledby="essentiel">
<div class="grid-2" style="align-items:start">
{diaporama(p, n, t[k + 'img_alt'])}
<div class="callout">
<h2 id="essentiel" style="font-size:30px">{t['essentials']}</h2>
{check_list(t[k + 'extras'])}
<div class="btn-row" style="padding-top:8px">
<a class="btn btn--lime" href="contact.html">{svg(I_CAL)}{t['cta']}</a>
<a class="btn" href="tarifs.html">{t['nav'][1]}</a>
</div>
</div>
</div>
<h2 class="floors-title">{t['floor_by_floor']}</h2>
<div class="floors">{floors}</div>
</section>

<section class="section--pink" aria-labelledby="photos-g">
<div class="wrap section">
<div class="section-head section-head--row">
<div><span class="tag tag--photos">{t['nav'][3]}</span><h2 id="photos-g">{t['in_pictures'].format(n=n)}</h2></div>
<a class="btn" href="gite-{3 - n}.html">{t['see_other'].format(n=3 - n)} {ARROW}</a>
</div>
{gallery(p, f"gite-{n}", G1 if n == 1 else G2)}
</div>
</section>
"""
    s += contact_strip(p) + footer(p)
    write(p, s)

# ================= PHOTOS =================
def build_photos(lang):
    p = Page(lang, "photos.html"); t = p.t
    s = head(p, t["photos_title"], t["photos_desc"]) + header(p, "photos")
    s += page_hero(p, "tag--photos", t["nav"][3], t["tour_h2"], t["photos_intro"])
    for n, names in ((1, G1), (2, G2)):
        people = 22 if n == 1 else 20
        inner = f"""<div class="section-head section-head--row">
<div><h2 id="pg{n}">{t['gite'].format(n=n)} · {t['people'].format(n=people)}</h2></div>
<a class="btn" href="gite-{n}.html">{t['discover'].format(n=n)} {ARROW}</a>
</div>
{gallery(p, f"gite-{n}", names)}"""
        if n == 1:
            s += f'<section id="photos-gite-1" class="wrap section" aria-labelledby="pg1">\n{inner}\n</section>\n'
        else:
            s += f'<section id="photos-gite-2" class="section--pink" aria-labelledby="pg2">\n<div class="wrap section">\n{inner}\n</div>\n</section>\n'
    s += contact_strip(p) + footer(p)
    write(p, s)

# ================= TARIFS =================
# Prix et saisons : une seule source, les fichiers de assets/data/ (voir docs/adr/0001).
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "data")

def load_data(name):
    with open(os.path.join(DATA_DIR, name), encoding="utf-8") as f:
        return json.load(f)

TARIFS = load_data("tarifs.json")
SAISONS_DATA = load_data("saisons.json")
CAL_CLASS = {"basse": "s-basse", "moyenneA": "s-moyA", "moyenneB": "s-moyB", "haute": "s-haute",
             "noel": "s-noel", "nouvelAn": "s-nouvel", "speciaux": "s-speciaux"}
# Loyer pour UN gîte : semaine ; week-end, long week-end ou midweek (même loyer). Les charges s'ajoutent.
SEASONS = [(CAL_CLASS[k], TARIFS["loyerUnGite"][k]) for k in TARIFS["saisons"]]

# Calendrier des saisons (issue #2), généré depuis assets/data/saisons.json
# (lui-même extrait des calendriers des propriétaires par tools/extract_saisons.py).
CAL_YEARS = [2027, 2028]

def season_days():
    days = {}
    for per in SAISONS_DATA["periodes"]:
        d, end = datetime.date.fromisoformat(per["du"]), datetime.date.fromisoformat(per["au"])
        while d <= end:
            days[d] = CAL_CLASS[per["saison"]]
            d += datetime.timedelta(days=1)
    return days

DAYS = season_days()

def calendar_html(lang, t):
    names = dict(zip([c for c, _ in SEASONS], t["seasons"]))
    def day_name(d):
        m = t["months"][d.month - 1]
        return f"{d.day}. {m}" if lang == "de" else f"{d.day} {m.lower()}"
    tabs = "".join(f'<button type="button" data-year="{y}" aria-pressed="false">{y}</button>' for y in CAL_YEARS)
    wk = "".join(f"<span>{w}</span>" for w in t["weekdays"])
    years = ""
    for y in CAL_YEARS:
        rows, items, run = "", "", []
        for m in range(1, 13):
            first = datetime.date(y, m, 1)
            nb = ((datetime.date(y + 1, 1, 1) if m == 12 else datetime.date(y, m + 1, 1)) - first).days
            cells = ""
            for n in range(1, nb + 1):
                d = datetime.date(y, m, n)
                cls = DAYS[d]
                ven = " ven" if d.weekday() == 4 else ""
                cells += f'<li class="d {cls}{ven}" data-date="{d.isoformat()}" title="{day_name(d)} : {names[cls]}">{n}</li>'
                if run and run[-1][1] == cls:
                    run[-1][2] = d
                else:
                    run.append([d, cls, d])
            rows += (f'<div class="month"><span class="month-name">{t["months"][m - 1]}</span>'
                     f'<div class="wk" aria-hidden="true">{wk}</div>'
                     f'<ol class="days" style="--start:{first.weekday() + 1}">{cells}</ol></div>\n')
        for a, cls, b in run:
            when = day_name(a) if a == b else t["cal_from_to"].format(a=day_name(a), b=day_name(b))
            items += f'<li class="periode"><span class="season {cls}">{names[cls]}</span> {when}</li>'
        years += (f'<div class="year" data-year="{y}">\n<h3 class="year-title">{y}</h3>\n'
                  f'<div class="year-grid" aria-hidden="true">\n{rows}</div>\n'
                  f'<details class="periods"><summary>{t["cal_list"]} · {y}</summary><ul>{items}</ul></details>\n</div>\n')
    return (f'<div class="cal-box">\n<div class="year-tabs" role="group" aria-label="{t["cal_years"]}">{tabs}</div>\n'
            f'{years}<p class="muted cal-note">{t["cal_note"]}</p>\n</div>')

# Calculateur de prix (issue #3) : la page reçoit les données et les textes,
# assets/js/calculateur.js fait le reste. Sans JavaScript, la section reste masquée.
def calculator_html(lang, t, legend):
    c = CALC[lang]
    keys = TARIFS["saisons"]
    textes = dict(lang=lang, mois=t["months"], jours=t["weekdays"], joursCourts=c["joursCourts"],
                  classes={k: CAL_CLASS[k] for k in keys}, saisons=dict(zip(keys, t["seasons"])),
                  formules=dict(zip(TARIFS["formules"], t["formules_noms"])),
                  nuit=c["nuit"], nuits=c["nuits"], indisponible=c["indisponible"],
                  arrivee=c["arrivee"], depart=c["depart"], compteurs=c["compteurs"], gites=c["gites"],
                  lignes=c["lignes"], foisDeux=c["foisDeux"], total=c["total"], voirDetail=c["voirDetail"],
                  messages=c["messages"], mail=c["mail"])
    def js(o):
        return json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    cpts = "".join(
        f'<div class="calc-cpt" data-cle="{k}"><span id="cpt-{k}">{lab}</span><div class="calc-cpt-btns">'
        f'<button type="button" data-pas="-1" aria-label="{c["moins"]} : {lab}">−</button>'
        f'<output aria-labelledby="cpt-{k}">0</output>'
        f'<button type="button" data-pas="1" aria-label="{c["plus"]} : {lab}">+</button></div></div>'
        for k, lab in c["compteurs"].items())
    return f"""<section id="calculateur" class="wrap section calc" aria-labelledby="calc-titre" hidden>
<div class="section-head">
<span class="tag tag--tarifs">{c['tag']}</span>
<h2 id="calc-titre">{c['h2']}</h2>
<p class="lead">{c['intro']}</p>
</div>
<div class="calc-grid">
<div class="calc-cal">
<div class="calc-nav"><button type="button" class="calc-prev" aria-label="{c['prev']}">‹</button><button type="button" class="calc-next" aria-label="{c['next']}">›</button></div>
<div class="calc-months"></div>
<ul class="legend">{legend}</ul>
</div>
<aside class="calc-res" id="calc-resultat" aria-label="{c['aside']}">
<div class="calc-dates"><div><span>{c['arrivee']}</span><strong class="calc-arr">—</strong></div><div><span>{c['depart']}</span><strong class="calc-dep">—</strong></div></div>
<p class="calc-chips"><span class="calc-formule" hidden></span> <span class="calc-saison" hidden></span></p>
<div class="calc-cpts">{cpts}</div>
<p class="calc-gites"></p>
<div class="calc-detail"></div>
<p class="calc-annonce visually-hidden" aria-live="polite"></p>
<a class="btn btn--lime btn--lg calc-mail" href="contact.html#contact-form">{c['mail']['bouton']}</a>
</aside>
</div>
<a class="calc-barre" href="#calc-resultat" hidden><span>{c['barre']}</span><strong></strong></a>
<script type="application/json" id="calc-donnees">{js({"tarifs": TARIFS, "saisons": SAISONS_DATA})}</script>
<script type="application/json" id="calc-textes">{js(textes)}</script>
</section>
"""

def build_tarifs(lang):
    p = Page(lang, "tarifs.html"); t = p.t
    # Un seul tableau : un gîte puis les deux gîtes, chacun en semaine / séjour court.
    def table():
        groupes = "".join(f'<th scope="colgroup" colspan="2">{g}</th>' for g in (t["table_one"], t["table_two"]))
        cols = "".join(f'<th scope="col">{c}</th>' for _ in range(2) for c in t["cols"])
        rows = ""
        for (cls, vals), label in zip(SEASONS, t["seasons"]):
            tds = ""
            for factor, court in ((1, t["groupes_courts"][0]), (2, t["groupes_courts"][1])):
                for c, v in zip(t["cols_courtes"], vals):
                    lab = f"{court} · {c}"
                    if v is None:
                        tds += f'<td class="na" data-label="{lab}"><span aria-label="{t["not_offered"]}">–</span></td>'
                    else:
                        tds += f'<td data-label="{lab}">{euro(lang, v * factor)}</td>'
            rows += f'<tr><th scope="row"><span class="season {cls}">{label}</span></th>{tds}</tr>'
        return f"""<div class="table-box"><table class="price-table price-table--4">
<caption>{t['table_caption']}</caption>
<colgroup><col><col span="2"><col span="2" class="col-deux"></colgroup>
<thead><tr><td></td>{groupes}</tr>
<tr><th scope="col">{t['season_col']}</th>{cols}</tr></thead>
<tbody>{rows}</tbody>
</table></div>"""
    legend = "".join(f'<li><span class="season {cls}" style="font-weight:600">{label}</span></li>' for (cls, _), label in zip(SEASONS, t["seasons"]))
    fees = "".join(f"<li><strong>{a}</strong><span>{b}</span></li>" for a, b in t["fees"])
    s = head(p, t["prices_title"], t["prices_desc"],
             extra=f'<script src="{p.a("assets/js/calculateur.js")}" defer></script>\n') + header(p, "tarifs")
    s += page_hero(p, "tag--tarifs", t["nav"][1], t["prices_h1"], t["prices_intro"])
    s += calculator_html(lang, t, legend)
    s += f"""<section class="wrap section" aria-label="{t['prices_tables_label']}">
{table()}
</section>

<section class="wrap section section--tight-top" aria-labelledby="frais">
<div class="section-head">
<h2 id="frais">{t['fees_h2']}</h2>
<p class="lead">{t['fees_intro']}</p>
</div>
<ul class="fees">{fees}</ul>
</section>

<section class="section--pink" aria-labelledby="calendrier">
<div class="wrap section calendar">
<div class="section-head">
<span class="tag tag--tarifs">{t['cal_tag']}</span>
<h2 id="calendrier">{t['cal_h2']}</h2>
<p class="lead">{t['cal_intro']}</p>
</div>
<ul class="legend">{legend}<li><span class="season ven-key" style="font-weight:600">{t['cal_friday']}</span></li></ul>
{calendar_html(lang, t)}
</div>
</section>
"""
    s += contact_strip(p) + footer(p)
    write(p, s)

# ================= ENVIRONS =================
ENV_META = [("sippenaeken", None), ("le-soigneur", "www.lesoigneur.be"), ("trois-bornes", "www.trois-frontieres.be"),
            ("val-dieu", "www.abbaye-du-val-dieu.be"), ("ligne-38", "www.paysdeherve.be"), ("golf-gemmenich", "www.mergelhof.com"),
            ("teuven", "www.greenvalley.be"), ("hombourg", "www.grain-dorge.com"), ("moresnet", "www.moresnet-chapelle.com"),
            ("aubel", "www.aubel.be"), ("gulpen", "mosaqua.nl"), ("plombieres", "www.paysdesterrils.eu"),
            ("natagora", "visitwallonia.com/en-gb/content/mining-site-plombieres-and-its-nature-reserve"), ("gileppe", "www.gileppe.com"), ("blegny", "www.blegnymine.be"),
            # Ajouts inspirés de la liste de la Villa Capella (12/2026), liens vérifiés.
            ("moulin-val-dieu", "moulinduvaldieu.be"), ("barrage-eupen", "eupener-talsperre.be/fr"), ("forestia", "forestia.be"),
            ("cimetiere-americain", "www.abmc.gov/cemeteries-memorials/about-henri-chapelle-american-cemetery"),
            ("limbourg", "www.ville-limbourg.be"), ("clermont", "www.thimister-clermont.be"), ("commanderie", "commanderie7.com"),
            ("sirop-nyssen", "sirop.be/fr"), ("sirop-charlier", "siropcharlier.be"), ("darcis", "darcis.com"),
            ("aix", "www.aachen-tourismus.de"), ("maastricht", "www.visitmaastricht.com"), ("monschau", "www.monschau.de"),
            ("liege", "www.visitezliege.be"), ("spa", "www.visitspa-hautesfagnes.be/spa"), ("francorchamps", "www.spa-francorchamps.be"),
            ("karting-eupen", "www.experience-factory.com/eupen"), ("equitation", "www.ecuriesdescoudriers.be"),
            ("velos-fourons", "pinckersfietsenverhuur.be"), ("paintball", "paintballcity.be"), ("snowworld", "www.snowworld.com"),
            ("ski-botrange", "www.ski-botrange.be")]
# Thèmes de la page Environs (titres traduits dans i18n : env_groups, même ordre).
ENV_GROUPS = [("restaurants", ["le-soigneur", "hombourg", "moulin-val-dieu"]),
              ("balades", ["sippenaeken", "ligne-38", "trois-bornes", "plombieres", "natagora", "gileppe", "barrage-eupen"]),
              ("visites", ["val-dieu", "moresnet", "aubel", "clermont", "limbourg", "cimetiere-americain", "commanderie",
                           "sirop-nyssen", "sirop-charlier", "darcis", "blegny", "francorchamps"]),
              ("villes", ["aix", "maastricht", "monschau", "liege", "spa"]),
              ("loisirs", ["golf-gemmenich", "teuven", "gulpen", "forestia", "equitation", "velos-fourons", "karting-eupen",
                           "paintball", "snowworld", "ski-botrange"])]
LINK_URLS = ["www.paysdeherve.be", "www.natagora.be", "www.botrange.be", "www.trois-frontieres.be", "www.plombieres.be",
             "www.paysdeherve.be/agenda"]

def build_environs(lang):
    p = Page(lang, "environs.html"); t = p.t
    carte = {}
    for (slug, url), (name, desc) in zip(ENV_META, t["env"]):
        if url:
            carte[slug] = f'<a class="link-card" id="{slug}" href="https://{url}" rel="noopener"><strong>{name}</strong><span>{desc}</span><span class="url">{url.split("/")[0]}</span></a>'
        else:
            carte[slug] = f'<div class="link-card" id="{slug}"><strong>{name}</strong><span>{desc}</span></div>'
    assert sorted(s for _, slugs in ENV_GROUPS for s in slugs) == sorted(carte), "chaque lieu dans un seul thème"
    cards = "".join(
        f'<div class="env-group"><h2>{titre}</h2><div class="links-grid">{"".join(carte[s] for s in slugs)}</div></div>'
        for titre, (_, slugs) in zip(t["env_groups"], ENV_GROUPS))
    links = "".join(f'<a class="link-card" href="https://{u}" rel="noopener"><strong>{n}</strong><span class="url">{u}</span></a>' for n, u in zip(t["links"], LINK_URLS))
    s = head(p, t["env_title"], t["env_desc"]) + header(p, "env")
    s += page_hero(p, "tag--env", t["nav"][2], t["env_h2"], t["env_intro"])
    s += f"""<section class="wrap section" aria-label="{t['env_list_label']}">
{cards}
</section>
<section id="liens" class="section--pink" aria-labelledby="liens-titre">
<div class="wrap section">
<div class="section-head"><h2 id="liens-titre">{t['links_h2']}</h2></div>
<div class="links-grid">{links}</div>
</div>
</section>
"""
    s += contact_strip(p) + footer(p)
    write(p, s)

# ================= CONTACT =================
def build_contact(lang):
    p = Page(lang, "contact.html"); t = p.t
    opts = "".join(f'<option value="{v}">{o}</option>' for v, o in zip(("egal", "gite1", "gite2", "deux"), t["f_options"]))
    s = head(p, t["contact_title"], t["contact_desc"]) + header(p, "contact")
    s += page_hero(p, "tag--contact", t["nav"][4], t["question"], t["contact_intro"])
    s += f"""<section class="wrap section" aria-label="{t['contact_label']}">
<div class="contact-layout">
<form id="contact-form" class="form" action="mailto:{EMAIL}" method="post" enctype="text/plain" data-to="{EMAIL}">
<h2 class="field--full" style="font-size:30px">{t['form_h2']}</h2>
<div class="field"><label for="nom">{t['f_name']}</label><input id="nom" name="nom" autocomplete="name" required></div>
<div class="field"><label for="email">{t['f_email']}</label><input id="email" name="email" type="email" autocomplete="email" required></div>
<div class="field"><label for="telephone">{t['f_phone']} <span class="hint">{t['optional']}</span></label><input id="telephone" name="telephone" type="tel" autocomplete="tel"></div>
<div class="field"><label for="gite">{t['f_want']}</label><select id="gite" name="gite">{opts}</select></div>
<div class="field"><label for="arrivee">{t['f_arrival']}</label><input id="arrivee" name="arrivee" type="date"></div>
<div class="field"><label for="depart">{t['f_departure']}</label><input id="depart" name="depart" type="date"></div>
<div class="field"><label for="personnes">{t['f_people']}</label><input id="personnes" name="personnes" type="number" min="1" max="60" inputmode="numeric"></div>
<div class="field field--full"><label for="message">{t['f_message']}</label><textarea id="message" name="message" required></textarea></div>
<p class="form-note">{t['f_note']}</p>
<div class="form-actions">
<button class="btn btn--lime btn--lg" type="submit">{svg(I_MAIL)}{t['f_send']}</button>
<p class="form-status" role="status"></p>
</div>
<p class="form-secours field--full">{t['f_fallback'].format(tel=f'<a href="tel:{TEL_FIXE[0]}">{TEL_FIXE[1]}</a>', mail=f'<a href="mailto:{EMAIL}">{EMAIL}</a>')}</p>
</form>
<aside class="contact-card" aria-labelledby="coord">
<h2 id="coord" style="font-size:30px">{t['owners']}</h2>
<address>{STREET}<br>{CITY}<br><a href="{MAPS}" style="font-weight:700">{svg(I_PIN, 18, 2, style="vertical-align:-3px")} {t['itinerary']}</a></address>
<a class="btn btn--lime btn--lg" href="tel:{TEL_FIXE[0]}">{svg(I_PHONE, 20, 2)}{t['tel']} {TEL_FIXE[1]}</a>
<a class="btn btn--lg" href="tel:{TEL_MN[0]}">{svg(I_PHONE, 20, 2)}Marie-Noëlle {TEL_MN[1]}</a>
<a class="btn btn--lg" href="tel:{TEL_CH[0]}">{svg(I_PHONE, 20, 2)}Christian {TEL_CH[1]}</a>
<a class="btn btn--lg" href="mailto:{EMAIL}">{svg(I_MAIL, 20, 2)}{EMAIL}</a>
</aside>
</div>
</section>
"""
    s += footer(p)
    write(p, s)

for lang in LANGS:
    build_index(lang); build_gite(lang, 1); build_gite(lang, 2); build_photos(lang)
    build_tarifs(lang); build_environs(lang); build_contact(lang)
    print("ok", lang)

# Plan du site et robots.txt (#15), avec les versions de chaque page dans les autres langues.
plan = ['<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
for name in PAGES:
    alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{url_absolue(l, name)}"/>' for l in LANGS)
    for lang in LANGS:
        plan.append(f"<url><loc>{url_absolue(lang, name)}</loc>{alts}</url>")
plan.append("</urlset>")
with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(plan) + "\n")
with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8", newline="\n") as f:
    f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")
print("ok sitemap.xml, robots.txt")
