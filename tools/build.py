#!/usr/bin/env python3
"""Builds the sector system from data/portfolio.json.

Writes: js/data.js, sectors/index.html, sectors/<slug>/index.html, work/<slug>/index.html
(one case study per project), sitemap.xml, robots.txt, and the sector hub + project counts
inside index.html.

Run from the repository root:  python3 tools/build.py
"""
import html
import json
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data/portfolio.json").read_text(encoding="utf-8"))
SITE, SECTORS, PROJECTS = D["site"], D["sectors"], D["projects"]
BASE = SITE["base"]
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800'
         '&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">')
ARROW = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>')
CHECK = ('<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12 5 5 9-10"/></svg>')

e = lambda t: html.escape(str(t), quote=True)


def in_sector(slug):
    return [p for p in PROJECTS if slug in p["sectors"]]


def wa_link(text):
    return f"https://wa.me/{SITE['whatsapp']}?text={quote(text)}"


def plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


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
def head(title, desc, path, image, root, extra="", og="website"):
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
<meta name="theme-color" content="#0A0B0F">
<link rel="icon" href="{root}assets/img/favicon.png">
{FONTS}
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
</header>"""


def sector_card(s, root, idx):
    ps = in_sector(s["slug"])
    imgs = "".join(f'<img src="{root}{e(p["img"])}" alt="" loading="lazy" style="object-position:{e(p["pos"])}">' for p in ps[:3])
    one = " one" if len(ps) == 1 else ""
    return f"""<a class="scard" href="{root}sectors/{s['slug']}/" style="--c:{s['acc']}">
<span class="row"><span>{idx:02d}</span><b>{plural(len(ps), 'project')}</b></span>
<span class="thumbs{one}" aria-hidden="true">{imgs}</span>
<h3>{e(s['name'])}</h3>
<p>{e(s['tagline'])}. {e(s['for'])}.</p>
<span class="go">Web design for {e(s['short'].lower())} {ARROW}</span>
</a>"""


def other_card(root, contact_href):
    return f"""<a class="scard other" href="{contact_href}" style="--c:#F2F0EB">
<span class="row"><span>+</span><b>Your industry</b></span>
<h3>Not on the list?</h3>
<p>Every sector here started with one project. Tell me about your business and yours can be next.</p>
<span class="go">Tell me about it {ARROW}</span>
</a>"""


def contact_band(root, title, lead, wa_text, eyebrow="Let's connect"):
    return f"""<section id="contact" class="wrap" style="padding-top:clamp(56px,7vw,96px);padding-bottom:clamp(56px,7vw,96px)">
<div class="scta reveal">
<span class="orb" aria-hidden="true" style="right:-120px;top:-160px;width:460px;height:460px"></span>
<span class="orb" aria-hidden="true" style="right:-40px;top:-80px;width:300px;height:300px;animation-duration:16s;animation-direction:reverse"></span>
<div style="flex:1 1 420px;min-width:0">
<p class="eyebrow">{e(eyebrow)}</p>
<h2>{e(title)}</h2>
<p class="lead">{e(lead)}</p>
<div class="ctas" style="margin-top:28px">
<a class="btn dark" href="{e(wa_link(wa_text))}">WhatsApp me ↗</a>
<a class="btn" href="mailto:{SITE['email']}?subject={quote('Website enquiry')}">Email</a>
</div>
</div>
<div class="clist">
<a href="mailto:{SITE['email']}"><span>Email</span><span>{SITE['email']} ↗</span></a>
<a href="tel:{SITE['phone']}"><span>Phone</span><span>{SITE['phoneLabel']} ↗</span></a>
<a href="{e(wa_link(wa_text))}"><span>WhatsApp</span><span>Chat with me ↗</span></a>
<div><span>Location</span><span>Bangladesh · Working worldwide</span></div>
</div>
</div>
</section>"""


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
    ps = in_sector(s["slug"])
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
    work = {"@context": "https://schema.org", "@type": "ItemList", "name": f"{s['name']} projects",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["n"],
                                 "url": BASE + path + "#" + p["slug"]} for i, p in enumerate(ps)]}
    extra = jsonld(crumbs) + jsonld(service) + jsonld(work)

    needs = "".join(f"""<article class="need reveal" data-d="{i*90}"><span class="n">{i+1:02d}</span><h3>{e(n['t'])}</h3><p>{e(n['d'])}</p></article>"""
                    for i, n in enumerate(s["needs"]))
    rows = []
    for i, p in enumerate(ps):
        badge = '<span class="badge">Concept</span>' if p.get("type") == "concept" else ""
        live = (f'<a class="btn light sm" href="{root}{e(p["live"])}" target="_blank" rel="noopener">Open live site ↗</a>'
                if p.get("live") else "")
        chips = "".join(f'<span class="chip">{e(f)}</span>' for f in p["f"])
        watch = "Watch it move" if p.get("v") else "View it big"
        rows.append(f"""<article class="proj reveal" id="{p['slug']}" style="--pa:{p['acc']}">
<div class="pm"><div class="bar"><i></i><i></i><i></i><span>{e(p['n'].lower())}</span></div>
<div class="media" data-media="{p['slug']}"><img src="{root}{e(p['img'])}" alt="{e(p['n'])}, {e(p['c'])}" loading="lazy" style="object-position:{e(p['pos'])}"></div>
<button type="button" class="open" data-open="{p['slug']}" aria-label="Open {e(p['n'])} big"></button></div>
<div class="pinfo"><span class="num">{i+1:02d} / {len(ps):02d}</span>
<h3><a href="{root}work/{p['slug']}/">{e(p['n'])}</a></h3><div><span class="cat">{e(p['c'])}</span>{badge}</div>
<p>{e(p['d'])}</p><div class="chips">{chips}</div>
<div class="pact"><a class="btn light sm" href="{root}work/{p['slug']}/">Case study {ARROW}</a><button type="button" class="btn sm" data-open="{p['slug']}">{watch} ↗</button>{live}</div></div>
</article>""")
    concept_note = ""
    if any(p.get("type") == "concept" for p in ps):
        concept_note = '<p class="forl" style="margin-top:36px">Projects marked <b>Concept</b> are self-initiated: the brand is fictional, the design, motion and build are mine. Each one has a case study with the brief, the idea and stills from the recording.</p>'
    incs = "".join(f"<li><i>{CHECK}</i><span>{e(t)}</span></li>" for t in s["includes"])
    addons = "".join(f'<span class="chip">+ {e(a)}</span>' for a in s["addons"])
    steps = "".join(f"""<div class="step"><span class="n">{i+1:02d}</span><h3>{e(st['t'])}</h3><p>{e(st['d'])}</p></div>"""
                    for i, st in enumerate(s["steps"]))
    faq = "".join(f"<details><summary>{e(q['q'])}</summary><p>{e(q['a'])}</p></details>" for q in s["faq"])
    others = "".join(sector_card(o, root, j + 1) for j, o in enumerate(SECTORS) if o["slug"] != s["slug"])
    sdata = json.dumps([{k: p.get(k, "") for k in ("slug", "n", "c", "acc", "v", "img", "pos", "d", "type", "live")} for p in ps],
                       ensure_ascii=False).replace("</", "<\\/")
    count = plural(len(ps), "project")
    return f"""{head(s['seoTitle'], s['seoDesc'], path, image, root, extra)}
<body class="sp" data-root="{root}" style="--s:{s['acc']}">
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
<p class="forl fade" style="--d:.85s"><b>For</b> {e(s['for'].lower())}.</p>
</div>
<div class="deck" data-deck tabindex="0" aria-label="{e(s['name'])} projects. Use the arrow keys to browse."></div>
</div>
</section>

<section class="sec" id="needs">
<div class="wrap">
<div class="shead reveal"><div><p class="eyebrow">01 / What it takes</p><h2>{e(s['needsTitle'])}</h2></div>
<p>{e(s['tagline'])}. These four jobs decide whether a visitor becomes a {e(s['customer'])}.</p></div>
<div class="needs">{needs}</div>
</div>
</section>

<section class="sec" id="work" style="background:#07080B">
<div class="wrap">
<div class="shead reveal"><div><p class="eyebrow">02 / The work</p><h2>{e(s['name'])}, built.</h2></div>
<p>{count} in this sector. Tap any screen to watch it move, or open the case study.</p></div>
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

{contact_band(root, s['ctaTitle'], "Tell me about your business on WhatsApp. I'll reply with ideas and a plan for your site.", s['wa'], "06 / Start yours")}

<section class="sec" style="border-top:1px solid var(--line)">
<div class="wrap">
<div class="shead reveal"><div><p class="eyebrow">More sectors</p><h2>Other industries I build for.</h2></div></div>
<div class="sgrid">{others}</div>
</div>
</section>

{footer(root)}
{viewer()}
<script type="application/json" id="sdata">{sdata}</script>
<script src="{root}js/sector.js"></script>
</body>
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
    concept = p.get("type") == "concept"
    title = f"{p['n']}: {p['c']} website case study · {SITE['name']}"
    desc = cs["line"] + (" A self-initiated concept, designed and built by Nayeem Hoshen." if concept else "")
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE},
        {"@type": "ListItem", "position": 2, "name": sec["name"], "item": BASE + f"sectors/{sec['slug']}/"},
        {"@type": "ListItem", "position": 3, "name": p["n"], "item": BASE + path}]}
    work = {"@context": "https://schema.org", "@type": "CreativeWork", "name": p["n"], "headline": cs["line"],
            "description": p["d"], "url": BASE + path, "image": BASE + p["img"], "genre": sec["name"],
            "creativeWorkStatus": "Concept" if concept else "Published", "inLanguage": "en",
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
    meta.append(("Status", "Self-initiated concept" if concept else "Client project"))
    meta_html = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in meta)
    live = (f'<a class="btn light" href="{root}{e(p["live"])}" target="_blank" rel="noopener">Open the live demo ↗</a>'
            if p.get("live") else "")
    note = (f"Screen recording of the working site. {e(p['n'])} is a self-initiated concept: the brand, products and prices are "
            "fictional; the design, motion and build are mine." if concept else "Screen recording of the working site.")

    num = iter(range(1, 20))
    sections = []
    sections.append(f"""<section class="sec" id="brief">
<div class="wrap duo">
<div class="reveal"><p class="eyebrow">{next(num):02d} / The brief</p><p class="say">{e(cs['brief'])}</p></div>
<div class="reveal" data-d="120"><p class="eyebrow">{next(num):02d} / The idea</p><p class="say">{e(cs['idea'])}</p></div>
</div>
</section>""")

    sdata = [{"slug": p["slug"], "n": p["n"], "c": p["c"], "acc": p["acc"], "v": p.get("v", ""), "img": p["img"],
              "pos": p["pos"], "d": p["d"], "type": p.get("type", ""), "live": p.get("live", "")}]
    if cs.get("kitchens"):
        cards = []
        for j, k in enumerate(cs["kitchens"]):
            sdata.append({"slug": k["slug"], "n": k["n"], "c": k["c"], "acc": k["palette"][1], "v": k["v"], "img": k["img"],
                          "pos": "50% 50%", "d": k["p"], "type": p.get("type", ""), "live": ""})
            dots = "".join(f'<i style="background:{c}" title="{c}"></i>' for c in k["palette"])
            cards.append(f"""<article class="kit reveal" data-d="{j*90}" style="--pa:{k['palette'][1]}">
<div class="pm"><div class="bar"><i></i><i></i><i></i><span>{e(k['n'].lower())}</span></div>
<div class="media" data-media="{k['slug']}" style="aspect-ratio:{k['ar']}"><img src="{root}{e(k['img'])}" alt="{e(k['n'])}, {e(k['c'])}" loading="lazy"></div>
<button type="button" class="open" data-open="{k['slug']}" aria-label="Open {e(k['n'])} big"></button></div>
<div class="kin"><span class="dots" aria-hidden="true">{dots}</span><h3>{e(k['n'])}</h3><span class="cat">{e(k['c'])}</span><p>{e(k['p'])}</p></div>
</article>""")
        sections.append(f"""<section class="sec" id="kitchens" style="background:#07080B">
<div class="wrap">
<div class="shead reveal"><div><p class="eyebrow">{next(num):02d} / The kitchens</p><h2>Four restaurants, one build.</h2></div>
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

    wa = f"Hi Nayeem, I saw the {p['n']} case study. " + sec["wa"]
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
<body class="sp wp" data-root="{root}" style="--s:{sec['acc']};--pa:{p['acc']}">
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

{contact_band(root, f"Want a site like {p['n']}?", "Tell me about your business on WhatsApp. I'll reply with ideas and a plan for your site.", wa, "Start yours")}
{footer(root)}
{viewer()}
<script type="application/json" id="sdata">{sjson}</script>
<script src="{root}js/sector.js"></script>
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
    desc = ("Websites for restaurants, clinics, fashion stores, food and drink brands, architects and schools. "
            "Pick your industry to see the work and what's included.")
    return f"""{head(title, desc, 'sectors/', 'assets/img/strata.jpg', root, jsonld(crumbs) + jsonld(lst))}
<body class="sp" data-root="{root}" style="--s:#3B5BFF">
<div class="prog" aria-hidden="true" style="position:fixed;top:0;left:0;right:0;height:3px;z-index:60;transform-origin:left;transform:scaleX(0)"></div>
{topbar(root, 'sectors')}
<main>
<section class="shero" style="padding-bottom:clamp(24px,3vw,40px);border-bottom:0">
<div class="bgword" aria-hidden="true"><span>SECTORS</span><span>SECTORS</span></div>
<div class="wrap">
<ol class="crumbs fade" style="--d:.1s"><li><a href="{root}">Home</a></li><li aria-current="page">Sectors</li></ol>
<p class="eyebrow fade" style="--d:.15s">{len(SECTORS)} sectors · {total} projects</p>
<h1 style="max-width:13ch">{headline(['Pick your', 'industry.'])}</h1>
<p class="lead fade" style="--d:.55s">Each sector has its own page: the work I've built for it, what a site in that field has to do, what's included and how we'd build yours.</p>
</div>
</section>
<section class="sec" style="padding-top:clamp(8px,1.5vw,20px)">
<div class="wrap"><div class="sgrid">{cards}</div></div>
</section>
</main>
{contact_band(root, "Let's build yours.", "Tell me about your business on WhatsApp. I'll reply with ideas and a plan for your site.", "Hi Nayeem, I'd like a website for my business.")}
{footer(root)}
<script src="{root}js/sector.js"></script>
</body>
</html>
"""


# ---------------------------------------------------------------- home page hub (injected into index.html)
def home_hub():
    cards = "".join(sector_card(s, "", i + 1) for i, s in enumerate(SECTORS)) + other_card("", "#contact")
    return f"""<!-- SECTORS:START (generated by tools/build.py; edit data/portfolio.json instead) -->
<section id="sectors" style="position: relative; overflow: hidden; overflow: clip; border-bottom: 1px solid #1B1E2A; padding: clamp(72px, 9vw, 120px) 0">
<div class="rv" style="max-width: 1280px; margin: 0 auto; padding: 0 clamp(20px, 5vw, 80px); display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 20px 48px; margin-bottom: clamp(32px, 4vw, 52px)">
<div>
<p style="margin: 0 0 16px; font-family: 'JetBrains Mono', monospace; font-size: 12px; letter-spacing: 0.14em; text-transform: uppercase; color: #A7B5FF">02 / Sectors</p>
<h2 style="margin: 0; font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800; font-size: clamp(44px, 6.2vw, 90px); line-height: 0.92; letter-spacing: -0.04em">Pick your industry.<br><span style="color: #A7B5FF">See what I'd build.</span></h2>
</div>
<p style="margin: 0; max-width: 380px; font-size: 17px; line-height: 1.6; color: #A9ACB9">{len(SECTORS)} sectors, each with its own page: the work, what a site in that field has to do, and what's included.</p>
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
    p.write_text(s, encoding="utf-8")


# ---------------------------------------------------------------- write everything
def main():
    slugs = [s["slug"] for s in SECTORS]
    for p in PROJECTS:
        for k in p["sectors"]:
            assert k in slugs, f"{p['n']}: unknown sector {k}"
    lite = [{k: v for k, v in p.items() if k != "cs"} for p in PROJECTS]  # the home page doesn't need case-study text
    data = {"sectors": [{k: s[k] for k in ("slug", "name", "short", "acc", "tagline")} | {"count": len(in_sector(s["slug"]))}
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
    keep = {p["slug"] for p in PROJECTS}
    for d in (ROOT / "work").iterdir():  # drop pages of projects that were removed from the data
        if d.is_dir() and d.name not in keep:
            for f in d.iterdir():
                f.unlink()
            d.rmdir()
    inject_home()
    urls = [BASE, BASE + "sectors/"] + [BASE + f"sectors/{s['slug']}/" for s in SECTORS] + \
           [BASE + f"work/{p['slug']}/" for p in PROJECTS] + \
           [BASE + p["live"] for p in PROJECTS if p.get("live")]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{e(u)}</loc><lastmod>{SITE['updated']}</lastmod></url>" for u in urls]
    sm.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
    print(f"built {len(SECTORS)} sector pages, {len(PROJECTS)} case studies, {len(urls)} sitemap urls")


if __name__ == "__main__":
    main()
