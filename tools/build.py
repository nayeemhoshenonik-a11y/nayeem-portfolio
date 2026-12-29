#!/usr/bin/env python3
"""Builds the sector system from data/portfolio.json.

Writes: js/data.js, sectors/index.html, sectors/<slug>/index.html, work/<slug>/index.html
(one case study per project), work/<slug>/explore/index.html (a walkthrough you scroll through,
for recorded projects without a live demo), sitemap.xml, robots.txt, and the sector hub,
project and sector counts inside index.html.

Run from the repository root:  python3 tools/build.py
"""
import colorsys
import hashlib
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data/portfolio.json").read_text(encoding="utf-8"))
SITE, SECTORS, PROJECTS = D["site"], D["sectors"], D["projects"]
BASE = SITE["base"]
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800'
         '&family=Inter:opsz,wght@14..32,400..600&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">')
FONTS_BN = FONTS.replace("&display=swap", "&family=Anek+Bangla:wght@400..700&display=swap")
ARROW = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>')
CHECK = ('<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12 5 5 9-10"/></svg>')

e = lambda t: html.escape(str(t), quote=True)


def lum(c):
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contrast(a, b):
    a, b = sorted((lum(a), lum(b)), reverse=True)
    return (a + .05) / (b + .05)


def readable(c, on="#E8E5DC", need=4.6):
    """A bright accent made dark enough to read as text on the site's light backgrounds. The hue stays."""
    h, l, s = colorsys.rgb_to_hls(*(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    s = max(s, .55) if s > .12 else s
    while True:
        t = "#%02X%02X%02X" % tuple(round(x * 255) for x in colorsys.hls_to_rgb(h, l, s))
        if contrast(t, on) >= need or l <= 0:
            return t
        l -= .01


def on_colour(c):
    """Text on top of a bright accent: dark ink or white, whichever reads better."""
    return max(("#12183F", "#FFFFFF"), key=lambda t: contrast(t, c))


def accent(var, c):
    """--s with --st, --sb and --on, --c with --ct, --pa with --pt (see css/sector.css)."""
    out = f"--{var}:{c};--{ {'s': 'st', 'c': 'ct', 'pa': 'pt'}[var] }:{readable(c)}"
    return out + (f";--sb:{readable(c, need=3.1)};--on:{on_colour(c)}" if var == "s" else "")


def in_sector(slug):
    return [p for p in PROJECTS if slug in p["sectors"]]


def related(s):
    """A sector without its own project yet shows the closest work instead, each with what it brings (sectors[].related)."""
    by = {p["slug"]: p for p in PROJECTS}
    return [(by[r["slug"]], r["why"]) for r in s.get("related", [])]


def wa_link(text):
    return f"https://wa.me/{SITE['whatsapp']}?text={quote(text)}"


def wa_intro(intro, sec):
    """'Hi Nayeem, I saw X. I run a ...', greeting once."""
    rest = re.sub(r"^Hi Nayeem,\s*", "", sec["wa"])
    return f"Hi Nayeem, {intro} {rest[:1].upper()}{rest[1:]}"


def plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


# "concept": my own brand, fictional. "unofficial": my take on a real brand or person, not commissioned.
# Anything else is client work.
KIND = {"concept": "Concept", "unofficial": "Unofficial concept"}
STATUS = {"concept": "Self-initiated concept", "unofficial": "Unofficial concept", "": "Client project"}


COUNT = {2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight"}


def kind(p):
    return p.get("type") if p.get("type") in KIND else ""


def explore_path(p):
    """Recorded projects without a live demo get a walkthrough page you scroll through."""
    return f"work/{p['slug']}/explore/" if p.get("v") and not p.get("live") else ""


def go_button(p, root, cls, live_label):
    """The second way in, next to the case study: the live demo, or the recorded walkthrough."""
    if p.get("live"):
        return f'<a class="{cls}" href="{root}{e(p["live"])}" target="_blank" rel="noopener">{live_label} ↗</a>'
    if explore_path(p):
        return f'<a class="{cls}" href="{root}{explore_path(p)}">Explore the site ↗</a>'
    return ""


def chapters(p):
    """Points in the recording where each key moment appears (cs.mt holds seconds, null if the still isn't from it)."""
    cs = p["cs"]
    out = [{"t": t, "h": cs["moments"][j]["h"]} for j, t in enumerate(cs.get("mt") or [])
           if t is not None and j < len(cs["moments"])]
    return sorted(out, key=lambda c: c["t"])


def recording_note(p):
    k, cs = kind(p), p["cs"]
    if k == "concept":
        return (f"Screen recording of the working site. {e(p['n'])} is a self-initiated concept: the brand, products and "
                "prices are fictional; the design, motion and build are mine.")
    if k == "unofficial":
        note = cs.get("note") or "Unofficial concept. Not made for, or endorsed by, the brand shown."
        return f"Screen recording of the working site. {e(note)} The design, motion and build are mine."
    return "Screen recording of the working site."


def jpeg_size(rel):
    """Width and height of a JPEG, read from its SOF marker (keeps the build stdlib-only)."""
    b = (ROOT / rel).read_bytes()
    i = 2
    while i < len(b):
        if b[i] != 0xFF:
            i += 1
            continue
        m = b[i + 1]
        if m in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(b[i + 7:i + 9], "big"), int.from_bytes(b[i + 5:i + 7], "big")
        i += 2 + int.from_bytes(b[i + 2:i + 4], "big")
    raise ValueError(f"no size in {rel}")


# ---------------------------------------------------------------- shared pieces
def head(title, desc, path, image, root, extra="", og="website", fonts=FONTS):
    canon = BASE + path
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canon)}">
<meta property="og:type" content="{og}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canon)}">
<meta property="og:image" content="{e(BASE + image)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F2F0EB">
<link rel="icon" href="{root}assets/img/favicon.png">
{fonts}
<link rel="stylesheet" href="{root}css/style.css">
<link rel="stylesheet" href="{root}css/sector.css">
{extra}</head>"""


def topbar(root, current):
    links = [("Work", f"{root}#work", None), ("Sectors", f"{root}sectors/", "sectors"),
             ("Services", f"{root}#services", None), ("About", f"{root}#about", None), ("Contact", "#contact", None)]
    cur = ' aria-current="page"'
    nav = "".join(f'<a href="{h}"{cur if k == current else ""}>{t}</a>' for t, h, k in links)
    return f"""<header class="top">
<a class="logo" href="{root}">nayeem<span>.</span></a>
<nav class="navs" aria-label="Main">{nav}</nav>
<a class="btn light sm" href="#contact">Let's talk ↗</a>
<details class="mm"><summary aria-label="Menu"><i></i><i></i></summary><nav aria-label="Menu">{nav}</nav></details>
</header>"""


def sketch(s):
    """Card picture for a sector without its own project: two small screens drawn from its working sample."""
    dm = s["demo"]
    row = lambda a, b, on="": f'<span class="skr{on}"><b>{e(a)}</b><small>{e(b)}</small></span>'
    if dm["kind"] == "week":
        a, b = dm["days"][0], dm["days"][2]
        screens = [(a["d"], [row(c[1], c[0]) for c in a["c"]]), (b["d"], [row(c[1], c[0], " on" if c[3] else "") for c in b["c"]])]
    else:
        sv = dm["services"]
        screens = [("Times", [row(t, dm["days"][2]) for t in dm["times"][:3]]),
                   ("Services", [row(n, minutes(m), " on" if j in dm["pick"] else "") for j, (n, m) in enumerate(sv[:3])])]
    return "".join(f'<span class="skc"><em>{e(t)}</em>{"".join(rows)}</span>' for t, rows in screens)


def minutes(m):
    h, r = divmod(m, 60)
    return " ".join(x for x in (f"{h} hr" if h else "", f"{r} min" if r else "") if x)


def sector_card(s, root, idx):
    ps = in_sector(s["slug"])
    if not ps:
        label, pic = "New", f'<span class="thumbs sk" aria-hidden="true">{sketch(s)}</span>'
        return card_html(s, root, idx, label, pic)
    imgs = "".join(f'<img src="{root}{e(p["img"])}" alt="" loading="lazy" style="object-position:{e(p["pos"])}">' for p in ps[:3])
    one = " one" if len(ps) == 1 else ""
    return card_html(s, root, idx, plural(len(ps), "project"), f'<span class="thumbs{one}" aria-hidden="true">{imgs}</span>')


def card_html(s, root, idx, label, pic):
    return f"""<a class="scard" href="{root}sectors/{s['slug']}/" style="{accent('c', s['acc'])}">
<span class="row"><span>{idx:02d}</span><b>{label}</b></span>
{pic}
<h3>{e(s['name'])}</h3>
<p>{e(s['tagline'])}. {e(s['for'])}.</p>
<span class="go">Web design for {e(s['short'].lower())} {ARROW}</span>
</a>"""


def other_card(root, contact_href):
    return f"""<a class="scard other" href="{contact_href}" style="{accent('c', '#3B5BFF')}">
<span class="row"><span>+</span><b>Your industry</b></span>
<h3>Not on the list?</h3>
<p>Tell me what your business does. If I can build for it, yours can be the next page here.</p>
<span class="go">Tell me about it {ARROW}</span>
</a>"""


NEEDS = [("One-page site", "a one-page site"), ("Full website", "a full website"), ("Online store", "an online store"),
         ("Business software", "business software"), ("Not sure yet", "not sure yet")]


def lead_form(slug="", button="Send on WhatsApp"):
    """Name, business and what they need: js/lead.js turns the answers into a WhatsApp message or an e-mail."""
    opts = "".join(f'<option{" selected" if s["slug"] == slug else ""}>{e(s["name"])}</option>' for s in SECTORS)
    chips = "".join(f'<label><input type="radio" name="need" value="{e(v)}"{" checked" if i == 1 else ""}><span>{e(n)}</span></label>'
                    for i, (n, v) in enumerate(NEEDS))
    call = (f'<a href="{e(SITE["booking"])}" target="_blank" rel="noopener">Book a free 20-minute call</a>' if SITE.get("booking") else "")
    return f"""<form class="lf" data-lead data-wa="{SITE['whatsapp']}" data-mail="{SITE['email']}">
<div class="f"><label for="lfName">Your name</label><input id="lfName" name="name" type="text" autocomplete="name" maxlength="60" required></div>
<div class="f"><label for="lfBiz">Your business</label><select id="lfBiz" name="business" required>{'' if slug else '<option value="" selected disabled>Choose one</option>'}{opts}<option>Something else</option></select></div>
<fieldset class="f"><legend>What do you need?</legend><div class="ch">{chips}</div></fieldset>
<button class="go" type="submit">{e(button)} ↗</button>
<div class="alt"><button type="button" data-by-mail>Send by email instead</button>{call}</div>
<small>Opens WhatsApp with your message written. You press send. I reply within 24 hours.</small>
</form>"""


def contact_band(root, title, lead, wa_text, eyebrow="Let's connect", slug="", button="Send on WhatsApp"):
    return f"""<section id="contact" class="wrap" style="padding-top:clamp(56px,7vw,96px);padding-bottom:clamp(56px,7vw,96px)">
<div class="scta reveal lf-grid">
<div class="lf-w">
<p class="eyebrow">{e(eyebrow)}</p>
<h2>{e(title)}</h2>
<p class="lead">{e(lead)}</p>
</div>
<div class="lf-list">
<a href="mailto:{SITE['email']}"><span>Email</span><b>{SITE['email']} ↗</b></a>
<a href="tel:{SITE['phone']}"><span>Phone</span><b>{SITE['phoneLabel']} ↗</b></a>
<a href="{e(wa_link(wa_text))}"><span>WhatsApp</span><b>Chat with me ↗</b></a>
</div>
<div class="lf-f">{lead_form(slug, button)}</div>
</div>
</section>"""


def quotes():
    """Client words, shown only when there are some. testimonials: [{"q": quote, "n": name, "r": role and company, "img": photo}]"""
    ts = D.get("testimonials") or []
    if not ts:
        return ""
    figs = "".join(f"""<figure><blockquote>{e(t['q'])}</blockquote><figcaption>{f'<img src="{e(t["img"])}" alt="" loading="lazy">' if t.get("img") else ""}<span><b>{e(t['n'])}</b>{e(t.get('r', ''))}</span></figcaption></figure>"""
                   for t in ts)
    return f'<section class="quotes" aria-label="What clients say"><h2>What clients say.</h2>{figs}</section>'


def footer(root, accent_word="real."):
    return f"""<footer class="sf">
<p class="big reveal">Make it<br>feel <span>{accent_word}</span></p>
<div class="bar">
<span>© 2026 {e(SITE['person'])}. Designed &amp; built by me.</span>
<nav aria-label="Footer"><a href="{root}">Home</a><a href="{root}#work">Work</a><a href="{root}sectors/">Sectors</a><a href="#contact">Contact</a></nav>
</div>
</footer>"""


def viewer():
    return """<div id="room" class="room" role="dialog" aria-modal="true" aria-labelledby="rName" hidden>
<button type="button" class="shade" data-close aria-label="Close" tabindex="-1"></button>
<div class="box">
<div class="hd"><span class="t"><span id="rName"></span><small id="rCat"></small></span>
<span class="ctas"><a id="rLive" class="btn light sm" href="#" target="_blank" rel="noopener" hidden>Open live site ↗</a><button type="button" id="rClose" class="btn sm" data-close>Close ✕</button></span></div>
<div class="fr"><div class="pm" style="border:0;border-radius:0;box-shadow:none"><div class="bar"><i></i><i></i><i></i></div></div><div id="rMedia" class="m"></div></div>
<p id="rDesc" class="d"></p>
</div>
</div>"""


def headline(parts):
    out, i = [], 0
    for k, seg in enumerate(parts):
        words = []
        for w in seg.split():
            words.append(f'<span class="w"><span style="--i:{i}">{e(w)}</span></span>')
            i += 1
        chunk = " ".join(words)
        out.append(f"<em>{chunk}</em>" if k % 2 else chunk)
    return " ".join(out)


def jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"


# ---------------------------------------------------------------- sector page
def sector_page(s, idx):
    root = "../../"
    own = in_sector(s["slug"])
    rel = [] if own else related(s)
    ps = own or [p for p, _ in rel]
    why = {p["slug"]: w for p, w in rel}
    path = f"sectors/{s['slug']}/"
    image = ps[0]["img"] if ps else "assets/img/strata.jpg"
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE},
        {"@type": "ListItem", "position": 2, "name": "Sectors", "item": BASE + "sectors/"},
        {"@type": "ListItem", "position": 3, "name": s["name"], "item": BASE + path}]}
    service = {"@context": "https://schema.org", "@type": "Service", "name": f"Website design for {s['name'].lower()}",
               "serviceType": "Website design and development", "url": BASE + path, "description": s["seoDesc"],
               "audience": {"@type": "BusinessAudience", "name": s["for"]}, "areaServed": "Worldwide",
               "provider": {"@type": "Person", "name": SITE["person"], "url": BASE, "email": SITE["email"], "telephone": SITE["phone"]}}
    work = {"@context": "https://schema.org", "@type": "ItemList",
            "name": f"{s['name']} projects" if own else f"Work related to {s['name'].lower()}",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["n"],
                                 "url": BASE + path + "#" + p["slug"]} for i, p in enumerate(ps)]}
    dm = s.get("demo")
    extra = jsonld(crumbs) + jsonld(service) + jsonld(work)

    needs = "".join(f"""<article class="need reveal" data-d="{i*90}"><span class="n">{i+1:02d}</span><h3>{e(n['t'])}</h3><p>{e(n['d'])}</p></article>"""
                    for i, n in enumerate(s["needs"]))
    rows = []
    for i, p in enumerate(ps):
        badge = f'<span class="badge">{KIND[kind(p)]}</span>' if kind(p) else ""
        live = go_button(p, root, "btn light sm", "Open live site")
        chips = "".join(f'<span class="chip">{e(f)}</span>' for f in p["f"])
        watch = "Watch it move" if p.get("v") else "View it big"
        rows.append(f"""<article class="proj reveal" id="{p['slug']}" style="{accent('pa', p['acc'])}">
<div class="pm"><div class="bar"><i></i><i></i><i></i><span>{e(p['n'].lower())}</span></div>
<div class="media" data-media="{p['slug']}"><img src="{root}{e(p['img'])}" alt="{e(p['n'])}, {e(p['c'])}" loading="lazy" style="object-position:{e(p['pos'])}"></div>
<button type="button" class="open" data-open="{p['slug']}" aria-label="Open {e(p['n'])} big"></button></div>
<div class="pinfo"><span class="num">{i+1:02d} / {len(ps):02d}</span>
<h3><a href="{root}work/{p['slug']}/">{e(p['n'])}</a></h3><div><span class="cat">{e(p['c'])}</span>{badge}</div>
{f'<p class="why"><b>What it brings to a {e(s["noun"])} site</b>{e(why[p["slug"]])}</p>' if p["slug"] in why else f'<p>{e(p["d"])}</p>'}<div class="chips">{chips}</div>
<div class="pact"><a class="btn light sm" href="{root}work/{p['slug']}/">Case study {ARROW}</a><button type="button" class="btn sm" data-open="{p['slug']}">{watch} ↗</button>{live}</div></div>
</article>""")
    notes = []
    if any(kind(p) == "concept" for p in ps):
        notes.append("Projects marked <b>Concept</b> are self-initiated: the brand is fictional, the design, motion and build are mine.")
    if any(kind(p) == "unofficial" for p in ps):
        notes.append("<b>Unofficial concept</b> means my own take on a real brand or person, not commissioned or endorsed by them.")
    if notes:
        notes.append("Each one has a case study with the brief, the idea and stills from the recording.")
    if any(explore_path(p) for p in ps):
        notes.append("No live link? <b>Explore the site</b> lets you scroll through the recording at your own pace, like the real page.")
    concept_note = f'<p class="forl" style="margin-top:36px">{" ".join(notes)}</p>' if notes else ""
    incs = "".join(f"<li><i>{CHECK}</i><span>{e(t)}</span></li>" for t in s["includes"])
    addons = "".join(f'<span class="chip">+ {e(a)}</span>' for a in s["addons"])
    steps = "".join(f"""<div class="step"><span class="n">{i+1:02d}</span><h3>{e(st['t'])}</h3><p>{e(st['d'])}</p></div>"""
                    for i, st in enumerate(s["steps"]))
    faq = "".join(f"<details><summary>{e(q['q'])}</summary><p>{e(q['a'])}</p></details>" for q in s["faq"])
    others = "".join(sector_card(o, root, j + 1) for j, o in enumerate(SECTORS) if o["slug"] != s["slug"]) + other_card(root, "#contact")
    sdata = json.dumps([{k: p.get(k, "") for k in ("slug", "n", "c", "acc", "v", "img", "pos", "d", "type", "live")}
                        | {"x": explore_path(p)} for p in ps], ensure_ascii=False).replace("</", "<\\/")
    count = (plural(len(own), "project") if own else "New").replace(" ", "\u00a0")
    if own:
        work_head = (f"{e(s['name'])}, built.", f"{plural(len(own), 'project')} in this sector. Tap any screen to watch it move, or open the case study.")
    else:
        work_head = ("The closest work.", f"There's no {e(s['noun'])} site in the portfolio yet. These are the projects nearest to it, and what each one brings.")
    stage = (f'''<div class="try" data-try aria-label="{e(dm['title'])}, working sample"></div>
<script type="application/json" id="tdata">{json.dumps(dm, ensure_ascii=False).replace("</", "<\\/")}</script>''' if dm else
             f'<div class="deck" data-deck tabindex="0" aria-label="{e(s["name"])} projects. Use the arrow keys to browse."></div>')
    # Bangla line for visitors from Bangladesh
    bangla = f'''<div class="bn fade" lang="bn" style="--d:.62s"><p>{e(s["bn"])}</p>
<a href="{e(wa_link(s["bnwa"]))}">WhatsApp-এ বাংলায় লিখুন ↗</a></div>''' if s.get("bn") else ""
    return f"""{head(s['seoTitle'], s['seoDesc'], path, image, root, extra, fonts=FONTS_BN)}
<body class="sp" data-root="{root}" style="{accent('s', s['acc'])}">
<div class="prog" aria-hidden="true" style="position:fixed;top:0;left:0;right:0;height:3px;z-index:60;transform-origin:left;transform:scaleX(0)"></div>
{topbar(root, 'sectors')}
<main>
<section class="shero">
<div class="bgword" aria-hidden="true"><span>{e(s['word'])}</span><span>{e(s['word'])}</span></div>
<div class="wrap hgrid">
<div>
<ol class="crumbs fade" style="--d:.1s"><li><a href="{root}">Home</a></li><li><a href="{root}sectors/">Sectors</a></li><li aria-current="page">{e(s['name'])}</li></ol>
<p class="eyebrow fade" style="--d:.15s">Sector {idx:02d} · {e(s['name'])} · {count}</p>
<h1>{headline(s['headline'])}</h1>
<p class="lead fade" style="--d:.55s">{e(s['lead'])}</p>
<div class="ctas fade" style="--d:.7s"><a class="btn pri" href="{e(wa_link(s['wa']))}">Start your {e(s['noun'])} site ↗</a><a class="btn" href="#work">See the work</a></div>
{bangla}
<p class="forl fade" style="--d:.85s"><b>For</b> {e(s['for'].lower())}.</p>
</div>
{stage}
</div>
</section>

<section class="sec" id="needs">
<div class="wrap">
<div class="shead reveal"><div><p class="eyebrow">01 / What it takes</p><h2>{e(s['needsTitle'])}</h2></div>
<p>{e(s['tagline'])}. These four jobs decide whether a visitor becomes a {e(s['customer'])}.</p></div>
<div class="needs">{needs}</div>
</div>
</section>

<section class="sec" id="work" style="background:var(--bg2)">
<div class="wrap">
<div class="shead reveal"><div><p class="eyebrow">02 / The work</p><h2>{work_head[0]}</h2></div>
<p>{work_head[1]}</p></div>
<div class="work">{''.join(rows)}</div>
{concept_note}
</div>
</section>

<section class="sec" id="included">
<div class="wrap pack">
<div class="side reveal"><p class="eyebrow">03 / What's included</p><h2>Everything a {e(s['noun'])} site needs.</h2>
<p>Every {e(s['noun'])} project comes with these. Add what you need on top.</p>
<div class="addons"><p class="eyebrow">Add-ons</p><div class="chips">{addons}</div></div></div>
<ul class="inc">{incs}</ul>
</div>
</section>

<section class="sec" id="process">
<div class="wrap">
<div class="shead reveal"><div><p class="eyebrow">04 / How we'll build it</p><h2>From first chat to launch.</h2></div>
<p>Four steps, with a look at the design before any code.</p></div>
<div class="steps">{steps}</div>
</div>
</section>

<section class="sec" id="faq">
<div class="wrap">
<div class="shead reveal"><div><p class="eyebrow">05 / Questions</p><h2>Asked by {e(s['owners'])}.</h2></div></div>
<div class="faq reveal">{faq}</div>
</div>
</section>
</main>

{contact_band(root, s['ctaTitle'], s['offer'], s['wa'], "06 / Start yours", s['slug'], s['cta'])}

<section class="sec" style="border-top:1px solid var(--line)">
<div class="wrap">
<div class="shead reveal"><div><p class="eyebrow">More sectors</p><h2>Other industries I build for.</h2></div></div>
<div class="sgrid">{others}</div>
</div>
</section>

{footer(root)}
{viewer()}
<script type="application/json" id="sdata">{sdata}</script>
<script src="{root}js/menu.js"></script>
<script src="{root}js/lead.js"></script>
<script src="{root}js/sector.js"></script>
{f'<script src="{root}js/try.js"></script>' if dm else ""}</body>
</html>
"""


# ---------------------------------------------------------------- case studies
def work_page(p, idx):
    root = "../../"
    cs = p["cs"]
    path = f"work/{p['slug']}/"
    sec = next(s for s in SECTORS if s["slug"] == p["sectors"][0])
    n_all = len(PROJECTS)
    prev_p, next_p = PROJECTS[(idx - 1) % n_all], PROJECTS[(idx + 1) % n_all]
    kd = kind(p)
    title = f"{p['n']}: {p['c']} website case study · {SITE['name']}"
    desc = cs["line"] + {"concept": " A self-initiated concept, designed and built by Nayeem Hoshen.",
                         "unofficial": " An unofficial concept, designed and built by Nayeem Hoshen.", "": ""}[kd]
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE},
        {"@type": "ListItem", "position": 2, "name": sec["name"], "item": BASE + f"sectors/{sec['slug']}/"},
        {"@type": "ListItem", "position": 3, "name": p["n"], "item": BASE + path}]}
    work = {"@context": "https://schema.org", "@type": "CreativeWork", "name": p["n"], "headline": cs["line"],
            "description": p["d"], "url": BASE + path, "image": BASE + p["img"], "genre": sec["name"],
            "creativeWorkStatus": "Concept" if kd else "Published", "inLanguage": "en",
            "creator": {"@type": "Person", "name": SITE["person"], "url": BASE},
            "isPartOf": {"@type": "WebSite", "name": SITE["name"], "url": BASE}}
    if p.get("v"):
        work["video"] = {"@type": "VideoObject", "name": f"{p['n']}: screen recording", "description": p["d"],
                         "contentUrl": BASE + p["v"], "thumbnailUrl": BASE + p["img"], "uploadDate": SITE["updated"]}
    extra = jsonld(crumbs) + jsonld(work) + f'<link rel="stylesheet" href="{root}css/work.css">\n'

    meta = [("Sector", f'<a href="{root}sectors/{sec["slug"]}/">{e(sec["name"])}</a>'), ("Project", e(p["c"]))]
    if cs.get("where"):
        meta.append(("Setting", e(cs["where"])))
    meta.append(("Role", "Concept, design and build"))
    if p.get("platform"):
        meta.append(("Platform", e(p["platform"])))
    meta.append(("Status", STATUS[kd]))
    meta_html = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in meta)
    # real, measured numbers only: cs.results = [{"v": "1.8 s", "k": "to load, down from 5.2 s"}]
    results = ('<ul class="res fade" style="--d:.6s">' + "".join(f"<li><b>{e(r['v'])}</b><span>{e(r['k'])}</span></li>" for r in cs["results"]) + "</ul>"
               if cs.get("results") else "")
    live = go_button(p, root, "btn light", "Open the live demo")
    xp = explore_path(p)
    note = recording_note(p) + (f' <a href="{root}{xp}">Scroll through it yourself ↗</a>' if xp else "")

    num = iter(range(1, 20))
    sections = []
    sections.append(f"""<section class="sec" id="brief">
<div class="wrap duo">
<div class="reveal"><p class="eyebrow">{next(num):02d} / The challenge</p><p class="say">{e(cs['brief'])}</p></div>
<div class="reveal" data-d="120"><p class="eyebrow">{next(num):02d} / The solution</p><p class="say">{e(cs['idea'])}</p></div>
</div>
</section>""")

    sdata = [{"slug": p["slug"], "n": p["n"], "c": p["c"], "acc": p["acc"], "v": p.get("v", ""), "img": p["img"],
              "pos": p["pos"], "d": p["d"], "type": p.get("type", ""), "live": p.get("live", ""), "x": xp}]
    if cs.get("kitchens"):
        cards = []
        for j, k in enumerate(cs["kitchens"]):
            sdata.append({"slug": k["slug"], "n": k["n"], "c": k["c"], "acc": k["palette"][1], "v": k["v"], "img": k["img"],
                          "pos": "50% 50%", "d": k["p"], "type": p.get("type", ""), "live": "", "x": ""})
            dots = "".join(f'<i style="background:{c}" title="{c}"></i>' for c in k["palette"])
            cards.append(f"""<article class="kit reveal" data-d="{j*90}" style="{accent('pa', k['palette'][1])}">
<div class="pm"><div class="bar"><i></i><i></i><i></i><span>{e(k['n'].lower())}</span></div>
<div class="media" data-media="{k['slug']}" style="aspect-ratio:{k['ar']}"><img src="{root}{e(k['img'])}" alt="{e(k['n'])}, {e(k['c'])}" loading="lazy"></div>
<button type="button" class="open" data-open="{k['slug']}" aria-label="Open {e(k['n'])} big"></button></div>
<div class="kin"><span class="dots" aria-hidden="true">{dots}</span><h3>{e(k['n'])}</h3><span class="cat">{e(k['c'])}</span><p>{e(k['p'])}</p></div>
</article>""")
        sections.append(f"""<section class="sec" id="kitchens" style="background:var(--bg2)">
<div class="wrap">
<div class="shead reveal"><div><p class="eyebrow">{next(num):02d} / The kitchens</p><h2>{COUNT.get(len(cs["kitchens"]), len(cs["kitchens"]))} restaurants, one build.</h2></div>
<p>Each kitchen is a full site of its own. Tap a screen to watch it.</p></div>
<div class="kits">{''.join(cards)}</div>
</div>
</section>""")

    figs = []
    for j, m in enumerate(cs["moments"]):
        src = f"assets/work/{p['slug']}/{j+1}.jpg"
        w, h = jpeg_size(src)
        figs.append(f"""<figure class="mom reveal" data-d="{(j % 2) * 120}">
<div class="shot"><img src="{root}{src}" width="{w}" height="{h}" alt="{e(p['n'])}: {e(m['h'])}" loading="lazy"></div>
<figcaption><span class="n">{j+1:02d}</span><div><h3>{e(m['h'])}</h3><p>{e(m['p'])}</p></div></figcaption>
</figure>""")
    sections.append(f"""<section class="sec" id="moments">
<div class="wrap">
<div class="shead reveal"><div><p class="eyebrow">{next(num):02d} / Key moments</p><h2>Frame by frame.</h2></div>
<p>Stills from the recording, in the order you meet them.</p></div>
<div class="moms">{''.join(figs)}</div>
</div>
</section>""")

    sw = "".join(f'<div class="sw" style="--c:{c}"><i></i><span>{c}</span></div>' for c in cs.get("palette", []))
    sections.append(f"""<section class="sec" id="system">
<div class="wrap duo">
<div class="reveal"><p class="eyebrow">{next(num):02d} / Colour and type</p><h2>The look.</h2><p class="say">{e(cs['type'])}</p></div>
<div class="reveal" data-d="120"><div class="sws">{sw}</div><p class="fine">Colours sampled from the recording.</p></div>
</div>
</section>""")

    incs = "".join(f"<li><i>{CHECK}</i><span>{e(t)}</span></li>" for t in cs["built"])
    sections.append(f"""<section class="sec" id="built">
<div class="wrap pack">
<div class="side reveal"><p class="eyebrow">{next(num):02d} / On the site</p><h2>What it does.</h2>
<p>Everything on this list is in the recording above.</p></div>
<ul class="inc">{incs}</ul>
</div>
</section>""")

    wa = wa_intro(f"I saw the {p['n']} case study.", sec)
    sections.append(f"""<section class="sec" id="live">
<div class="wrap duo">
<div class="reveal"><p class="eyebrow">{next(num):02d} / Taking it live</p><h2>What a real launch needs.</h2></div>
<div class="reveal" data-d="120"><p class="say">{e(cs['next'])}</p>
<div class="ctas" style="margin-top:28px"><a class="btn pri" href="{e(wa_link(wa))}">Build one like this ↗</a><a class="btn" href="{root}sectors/{sec['slug']}/">More {e(sec['short'].lower())} work</a></div></div>
</div>
</section>""")

    nav = f"""<nav class="wnext" aria-label="More case studies">
<a class="wn prev" href="{root}work/{prev_p['slug']}/"><span>← Previous</span><b>{e(prev_p['n'])}</b><small>{e(prev_p['c'])}</small></a>
<a class="wn next" href="{root}work/{next_p['slug']}/" style="--pa:{next_p['acc']}"><img src="{root}{e(next_p['img'])}" alt="" loading="lazy"><span>Next case study →</span><b>{e(next_p['n'])}</b><small>{e(next_p['c'])}</small></a>
</nav>"""

    sjson = json.dumps(sdata, ensure_ascii=False).replace("</", "<\\/")
    return f"""{head(title, desc, path, p['img'], root, extra, og="article")}
<body class="sp wp" data-root="{root}" style="{accent('s', sec['acc'])};{accent('pa', p['acc'])}">
<div class="prog" aria-hidden="true" style="position:fixed;top:0;left:0;right:0;height:3px;z-index:60;transform-origin:left;transform:scaleX(0)"></div>
{topbar(root, "case")}
<main>
<section class="whero">
<div class="glow" aria-hidden="true"></div>
<div class="wrap">
<ol class="crumbs fade" style="--d:.1s"><li><a href="{root}">Home</a></li><li><a href="{root}sectors/{sec['slug']}/">{e(sec['name'])}</a></li><li aria-current="page">{e(p['n'])}</li></ol>
<p class="eyebrow fade" style="--d:.15s">Case study {idx+1:02d} / {n_all:02d}</p>
<h1 class="wt fade" style="--d:.25s">{e(p['n'])}</h1>
<p class="lead fade" style="--d:.4s">{e(cs['line'])}</p>
<dl class="meta fade" style="--d:.55s">{meta_html}</dl>
{results}
{f'<div class="ctas fade" style="--d:.65s">{live}</div>' if live else ''}
</div>
</section>

<section class="wfilm" id="film">
<div class="wrap">
<div class="pm reveal"><div class="bar"><i></i><i></i><i></i><span>{e(p['n'].lower())}</span></div>
<div class="media" data-media="{p['slug']}" style="aspect-ratio:{p['ar']}"><img src="{root}{e(p['img'])}" alt="{e(p['n'])}, {e(p['c'])}" style="object-position:{e(p['pos'])}"></div>
<button type="button" class="open" data-open="{p['slug']}" aria-label="Open {e(p['n'])} big"></button></div>
<p class="fine">{note}</p>
</div>
</section>

{''.join(sections)}
{nav}
</main>

{contact_band(root, f"Want a site like {p['n']}?", "Tell me what you'd keep and what you'd change. Three quick answers and your message is written.", wa, "Start yours", sec["slug"])}
{footer(root)}
{viewer()}
<script type="application/json" id="sdata">{sjson}</script>
<script src="{root}js/menu.js"></script>
<script src="{root}js/lead.js"></script>
<script src="{root}js/sector.js"></script>
</body>
</html>
"""


# ---------------------------------------------------------------- recorded walkthroughs
BACK = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>')
MOUSE = ('<svg class="t-mouse" viewBox="0 0 16 22" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">'
         '<rect x="1" y="1" width="14" height="20" rx="7"/><circle class="dot" cx="8" cy="6.5" r="1.7" fill="currentColor" stroke="none"/></svg>')
FINGER = ('<svg class="t-touch" viewBox="0 0 16 22" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true">'
          '<path d="M8 19V5M4.5 8.5 8 5l3.5 3.5" opacity=".45"/><circle class="tip" cx="8" cy="16" r="3" fill="currentColor" stroke="none"/></svg>')
PLAYPAUSE = ('<svg class="i-pause" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="4.5" width="4" height="15" rx="1.2"/>'
             '<rect x="14" y="4.5" width="4" height="15" rx="1.2"/></svg>'
             '<svg class="i-play" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7.5 4.8v14.4a.8.8 0 0 0 1.2.7l11.3-7.2a.8.8 0 0 0 0-1.4L8.7 4.1a.8.8 0 0 0-1.2.7z"/></svg>')


def clock(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def explore_page(p):
    """The recording in a browser window that follows your scroll, for projects that can't be shown live."""
    root = "../../../"
    sec = next(s for s in SECTORS if s["slug"] == p["sectors"][0])
    w, h = (float(x) for x in p["ar"].split("/"))
    chs = chapters(p)
    chs = chs if len(chs) > 1 else []
    title = f"{p['n']}: scroll through the site · {SITE['name']}"
    desc = f"A recorded walkthrough of the {p['n']} website. Scroll, swipe or drag to move through it at your own pace."
    wa = e(wa_link(wa_intro(f"I explored the {p['n']} walkthrough.", sec)))
    chips = "".join(f'<button type="button" class="xc" title="{e(c['h'])}"><span>{i+1:02d}</span><b>{e(c["h"])}</b><em>{clock(c["t"])}</em></button>'
                    for i, c in enumerate(chs))
    xdata = json.dumps({"chapters": chs}, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="{e(BASE + 'work/' + p['slug'] + '/')}">
<meta name="theme-color" content="#F2F0EB">
<link rel="icon" href="{root}assets/img/favicon.png">
{FONTS}
<link rel="stylesheet" href="{root}css/explore.css">
</head>
<body class="paused" style="{accent('pa', p['acc'])};--arn:{w / h:.4f}">
<header class="xbar">
<a class="xback" href="../">{BACK}<span>Case study</span></a>
<h1 class="xid"><b>{e(p['n'])}</b><span>Recorded walkthrough<i> · {e(p['c'])}</i></span></h1>
<a class="xgo" href="{wa}">Build one like this ↗</a>
</header>
<main class="xmain">
<div class="xwin" id="win">
<div class="xchrome" aria-hidden="true"><i></i><i></i><i></i><span>{e(p['n'].lower())}</span></div>
<div class="xview" style="aspect-ratio:{p['ar']}">
<video id="v" src="{root}{e(p['v'])}" poster="{root}{e(p['img'])}" muted playsinline loop preload="auto" disablepictureinpicture aria-label="Screen recording of the {e(p['n'])} website"></video>
<div class="xsb" id="sb" aria-hidden="true"><i></i></div>
<p class="xhint" id="hint" aria-hidden="true">{MOUSE}{FINGER}<span class="t-mouse">Scroll to explore</span><span class="t-touch">Swipe up to explore</span></p>
</div>
</div>
<div class="xctl">
<button type="button" class="xplay" id="play" aria-label="Play">{PLAYPAUSE}</button>
<div class="xtl" id="tl" role="slider" tabindex="0" aria-label="Position in the recording" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><span class="xfill"></span></div>
<span class="xtime" id="time">0:00 / 0:00</span>
</div>
{f'<div class="xchs" role="group" aria-label="Jump to a moment">{chips}</div>' if chips else ''}
<p class="xfine">{recording_note(p)}</p>
<div class="xacts"><a class="xbtn pri" href="{wa}">Build one like this ↗</a><a class="xbtn" href="../">Read the case study</a></div>
</main>
<script type="application/json" id="xdata">{xdata}</script>
<script src="{root}js/explore.js"></script>
</body>
</html>
"""


# ---------------------------------------------------------------- sectors index
def sectors_index():
    root = "../"
    cards = "".join(sector_card(s, root, i + 1) for i, s in enumerate(SECTORS)) + other_card(root, "#contact")
    total = len(PROJECTS)
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE},
        {"@type": "ListItem", "position": 2, "name": "Sectors", "item": BASE + "sectors/"}]}
    lst = {"@context": "https://schema.org", "@type": "ItemList", "name": "Industries",
           "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": s["name"], "url": BASE + f"sectors/{s['slug']}/"}
                               for i, s in enumerate(SECTORS)]}
    title = "Web Design by Industry | Nayeem Hoshen"
    desc = ("Websites for restaurants, clinics, gyms, salons, fashion stores, food brands, architects, schools, "
            "software products, car brands and luxury houses. Pick your industry to see the work.")
    return f"""{head(title, desc, 'sectors/', 'assets/img/strata.jpg', root, jsonld(crumbs) + jsonld(lst))}
<body class="sp" data-root="{root}" style="{accent('s', '#3B5BFF')}">
<div class="prog" aria-hidden="true" style="position:fixed;top:0;left:0;right:0;height:3px;z-index:60;transform-origin:left;transform:scaleX(0)"></div>
{topbar(root, 'sectors')}
<main>
<section class="shero" style="padding-bottom:clamp(24px,3vw,40px);border-bottom:0">
<div class="bgword" aria-hidden="true"><span>SECTORS</span><span>SECTORS</span></div>
<div class="wrap">
<ol class="crumbs fade" style="--d:.1s"><li><a href="{root}">Home</a></li><li aria-current="page">Sectors</li></ol>
<p class="eyebrow fade" style="--d:.15s">{len(SECTORS)} sectors · {total} projects</p>
<h1 style="max-width:13ch">{headline(['Pick your', 'industry.'])}</h1>
<p class="lead fade" style="--d:.55s">Each sector has its own page: the work, what a site in that field has to do, what's included and how we'd build yours.</p>
</div>
</section>
<section class="sec" style="padding-top:clamp(8px,1.5vw,20px)">
<div class="wrap"><div class="sgrid">{cards}</div></div>
</section>
</main>
{contact_band(root, "Let's build yours.", "Pick your business and what you need. Your message to me writes itself.", "Hi Nayeem, I'd like a website for my business.")}
{footer(root)}
<script src="{root}js/menu.js"></script>
<script src="{root}js/lead.js"></script>
<script src="{root}js/sector.js"></script>
</body>
</html>
"""


# ---------------------------------------------------------------- home page hub (injected into index.html)
def home_hub():
    cards = "".join(sector_card(s, "", i + 1) for i, s in enumerate(SECTORS)) + other_card("", "#contact")
    return f"""<!-- SECTORS:START (generated by tools/build.py; edit data/portfolio.json instead) -->
<section id="sectors" style="position: relative; overflow: hidden; overflow: clip; border-bottom: 1px solid var(--line); padding: clamp(72px, 9vw, 120px) 0">
<div class="rv" style="max-width: 1280px; margin: 0 auto; padding: 0 clamp(20px, 5vw, 80px); display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 20px 48px; margin-bottom: clamp(32px, 4vw, 52px)">
<div>
<p style="margin: 0 0 16px; font-family: 'JetBrains Mono', monospace; font-size: 12px; letter-spacing: 0.14em; text-transform: uppercase; color: var(--hi)">02 / Sectors</p>
<h2 style="margin: 0; font-family: 'Bricolage Grotesque', sans-serif; font-weight: 700; font-size: clamp(44px, 6.2vw, 90px); line-height: 0.92; letter-spacing: -0.04em">Pick your industry.<br><span style="color: var(--hi)">See what I'd build.</span></h2>
</div>
<p style="margin: 0; max-width: 380px; font-size: 17px; line-height: 1.6; color: var(--mut)">{len(SECTORS)} sectors, each with its own page: the work, what a site in that field has to do, and what's included.</p>
</div>
<div style="max-width: 1280px; margin: 0 auto; padding: 0 clamp(20px, 5vw, 80px)"><div class="sgrid">{cards}</div></div>
</section>
<!-- SECTORS:END -->"""


def inject_home():
    p = ROOT / "index.html"
    s = p.read_text(encoding="utf-8")
    s, n = re.subn(r"<!-- SECTORS:START.*?<!-- SECTORS:END -->", home_hub(), s, flags=re.S)
    assert n == 1, "sector markers missing in index.html"
    s = re.sub(r"(<span data-count>)\d+(</span>)", lambda m: f"{m.group(1)}{len(PROJECTS)}{m.group(2)}", s)
    s = re.sub(r"(<span data-sector-count>)\d+(</span>)", lambda m: f"{m.group(1)}{sum(1 for x in SECTORS if in_sector(x["slug"]))}{m.group(2)}", s)
    for tag, note, body in (("LEAD", "generated by tools/build.py", lead_form()),
                            ("QUOTES", 'generated by tools/build.py from "testimonials"; nothing shows while that list is empty', quotes())):
        s, n = re.subn(rf"<!-- {tag}:START.*?<!-- {tag}:END -->", lambda m: f"<!-- {tag}:START ({note}) -->{body}<!-- {tag}:END -->", s, flags=re.S)
        assert n == 1, f"{tag} markers missing in index.html"
    p.write_text(s, encoding="utf-8")


def stamp():
    """Adds ?v=<content hash> to every css and js link, so browsers fetch a file again as soon as it changes
    instead of showing new pages with old styles."""
    ver = {f"{f.parent.name}/{f.name}": hashlib.sha256(f.read_bytes()).hexdigest()[:8]
           for d in ("css", "js") for f in (ROOT / d).iterdir() if f.is_file()}
    pat = re.compile(r'((?:href|src)="(?:\.\./)*)((?:css|js)/[\w.-]+?\.(?:css|js))(?:\?v=[0-9a-f]+)?"')
    pages = [ROOT / "index.html", *(ROOT / "sectors").rglob("*.html"), *(ROOT / "work").rglob("*.html")]
    for p in pages:
        s = p.read_text(encoding="utf-8")
        t = pat.sub(lambda m: f'{m.group(1)}{m.group(2)}?v={ver[m.group(2)]}"', s)
        if t != s:
            p.write_text(t, encoding="utf-8")


# ---------------------------------------------------------------- write everything
def main():
    slugs = [s["slug"] for s in SECTORS]
    for p in PROJECTS:
        for k in p["sectors"]:
            assert k in slugs, f"{p['n']}: unknown sector {k}"
    # the home page doesn't need case-study text; x is the walkthrough page, if the project has one
    lite = [{k: v for k, v in p.items() if k != "cs"} | {"x": explore_path(p), "at": readable(p["acc"])} for p in PROJECTS]
    data = {"sectors": [{k: s[k] for k in ("slug", "name", "short", "acc", "tagline")} | {"at": readable(s["acc"]), "count": len(in_sector(s["slug"]))}
                        for s in SECTORS], "projects": lite}
    (ROOT / "js/data.js").write_text("/* Generated by tools/build.py from data/portfolio.json */\nwindow.PORTFOLIO = "
                                     + json.dumps(data, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
    (ROOT / "sectors").mkdir(exist_ok=True)
    (ROOT / "sectors/index.html").write_text(sectors_index(), encoding="utf-8")
    for i, s in enumerate(SECTORS):
        d = ROOT / "sectors" / s["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(sector_page(s, i + 1), encoding="utf-8")
    for i, p in enumerate(PROJECTS):
        d = ROOT / "work" / p["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(work_page(p, i), encoding="utf-8")
        x = d / "explore"
        if explore_path(p):
            x.mkdir(exist_ok=True)
            (x / "index.html").write_text(explore_page(p), encoding="utf-8")
        elif x.exists():  # it has a live demo now
            shutil.rmtree(x)
    keep = {p["slug"] for p in PROJECTS}
    for d in (ROOT / "work").iterdir():  # drop pages of projects that were removed from the data
        if d.is_dir() and d.name not in keep:
            shutil.rmtree(d)
    inject_home()
    stamp()
    urls = [BASE, BASE + "sectors/"] + [BASE + f"sectors/{s['slug']}/" for s in SECTORS] + \
           [BASE + f"work/{p['slug']}/" for p in PROJECTS] + \
           [BASE + p["live"] for p in PROJECTS if p.get("live")]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{e(u)}</loc><lastmod>{SITE['updated']}</lastmod></url>" for u in urls]
    sm.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
    walks = sum(1 for p in PROJECTS if explore_path(p))
    print(f"built {len(SECTORS)} sector pages, {len(PROJECTS)} case studies, {walks} walkthroughs, {len(urls)} sitemap urls")


if __name__ == "__main__":
    main()
