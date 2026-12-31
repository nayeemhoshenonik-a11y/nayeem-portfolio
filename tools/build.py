#!/usr/bin/env python3
"""Builds the sector system from data/portfolio.json.

Writes: js/data.js, sectors/index.html, sectors/<slug>/index.html, work/<slug>/index.html
(one case study per project), work/<slug>/explore/index.html (a walkthrough you scroll through,
for recorded projects without a live demo), sitemap.xml, robots.txt, and the sector hub,
project and sector counts inside index.html.

Run from the repository root:  python3 tools/build.py
"""
import hashlib
import html
import json
import math
import re
import shutil
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data/portfolio.json").read_text(encoding="utf-8"))
SITE, SECTORS, PROJECTS = D["site"], D["sectors"], D["projects"]
BASE = SITE["base"]
e = lambda t: html.escape(str(t), quote=True)


def lum(c):
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contrast(a, b):
    a, b = sorted((lum(a), lum(b)), reverse=True)
    return (a + .05) / (b + .05)


INK = "#0E1A2B"


def on_colour(c):
    """Text on top of a colour: dark ink or white, whichever reads better."""
    return max((INK, "#FFFFFF"), key=lambda t: contrast(t, c))


def field(c):
    """A project's colour as a ground for text: a shade darker where neither ink nor white would read well on it."""
    while contrast(on_colour(c), c) < 4.6:
        c = "#" + "".join(f"{round(int(c[i:i + 2], 16) * .97):02X}" for i in (1, 3, 5))
    return c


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
# "collab": made together with another developer, named in "by". Anything else is client work.
# "by" can also be set on an unofficial concept; the name is shown wherever the project is.
KIND = {"concept": "Concept", "unofficial": "Unofficial concept", "collab": "Collaboration"}
STATUS = {"concept": "Self-initiated concept", "unofficial": "Unofficial concept", "collab": "Collaboration", "": "Client project"}


COUNT = {2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight"}


def kind(p):
    return p.get("type") if p.get("type") in KIND else ""


def tag(p):
    """What kind of project it is, in a few words: "concept", "with <developer>", "unofficial concept with <developer>"."""
    k = {"concept": "concept", "unofficial": "unofficial concept"}.get(kind(p), "")
    return " ".join(x for x in (k, f"with {p['by']}" if p.get("by") else "") if x)


def cat(p):
    return p["c"] + (f", {tag(p)}" if tag(p) else "")


def explore_path(p):
    """Recorded projects without a live demo get a walkthrough page you scroll through."""
    return f"work/{p['slug']}/explore/" if p.get("v") and not p.get("live") else ""


def go_button(p, root, cls, live_label):
    """The second way in, next to the case study: the live demo, or the recorded walkthrough."""
    if p.get("live"):
        return f'<a class="{cls}" href="{root}{e(p["live"])}" target="_blank" rel="noopener">{live_label}</a>'
    if explore_path(p):
        return f'<a class="{cls}" href="{root}{explore_path(p)}">Scroll through it</a>'
    return ""


def chapters(p):
    """Points in the recording where each key moment appears (cs.mt holds seconds, null if the still isn't from it)."""
    cs = p["cs"]
    out = [{"t": t, "h": cs["moments"][j]["h"]} for j, t in enumerate(cs.get("mt") or [])
           if t is not None and j < len(cs["moments"])]
    return sorted(out, key=lambda c: c["t"])


def recording_note(p):
    k, cs = kind(p), p["cs"]
    if p.get("by"):
        note = (e(cs["note"]) + " ") if cs.get("note") else ""
        return f"Screen recording of the working site. {note}Designed and built together with <b>{e(p['by'])}</b>."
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
<meta name="theme-color" content="#FFFFFF">
<link rel="icon" href="{root}assets/img/favicon.png">
<link rel="preload" href="{root}assets/fonts/instrument-cond.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}css/style.css">
<link rel="stylesheet" href="{root}css/sell.css">
<link rel="stylesheet" href="{root}css/page.css">
<link rel="stylesheet" href="{root}css/say.css">
<link rel="stylesheet" href="{root}css/letters.css">
{extra}</head>"""


def menu(root, current=""):
    home = root or "#top"
    links = [("Work", f"{root}#work", ""), ("Industries", f"{root}sectors/" if root else "#sectors", "sectors"), ("What I do", f"{root}#services", ""),
             ("About", f"{root}#about", "")]
    nav = "".join(f'<a href="{h}"{' aria-current="page"' if k and k == current else ""}>{t}</a>' for t, h, k in links)
    return f"""<header class="nv">
<a class="nv-n" href="{home}">Nayeem Hoshen</a>
<nav aria-label="Main">{nav}</nav>
<a class="b" href="#contact">Start a project</a>
<details class="mm"><summary aria-label="Menu"><i></i><i></i></summary><nav aria-label="Menu">{nav}<a href="#contact">Contact</a></nav></details>
</header>"""


# ---------------------------------------------------------------- an industry's look: colour, word and product (sectors[].look)
def ground(k):
    b = k["bg"]
    return b if isinstance(b, str) else f"radial-gradient(circle at 50% 44%,{b[0]} 0,{b[1]} 42%,{b[2]} 100%)"


def webp_size(rel):
    """Width and height of a WebP with alpha (VP8X header)."""
    b = (ROOT / rel).read_bytes()
    assert b[12:16] == b"VP8X", rel
    return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")


def look(s):
    """What js/sell.js needs to stage a sector."""
    k = s["look"]
    w, h = webp_size(f"assets/things/{k['img']}.webp")
    p = next(p for p in PROJECTS if p["slug"] == k["credit"])
    out = {"k": s["slug"], "n": s["name"], "t": s["tagline"] + ".", "go": k["go"], "i": k["img"], "r": round(w / h, 4), "word": k["word"], "f": k["font"], "cap": k["cap"],
           "bg": ground(k), "ink": k["ink"], "on": k["on"], "nc": k["name"], "sh": k["shadow"],
           "pr": [p["n"], tag(p) or "client work"]}
    for a, b in (("h", "h"), ("w", "w"), ("x", "x"), ("y", "y"), ("rot", "o"), ("bl", "bl"), ("sky", "sky"), ("at", "a")):
        if a in k:
            out[b] = k[a]
    return out


def as_json(o):
    return json.dumps(o, ensure_ascii=False).replace("</", "<\\/")


def tile(s, root):
    k = s["look"]
    w, h = webp_size(f"assets/things/{k['img']}.webp")
    n = len(in_sector(s["slug"]))
    cls = "tl" + (" wide" if w > h and not k.get("at") else "") + (f" {k['at']}" if k.get("at") else "")
    return (f'<a class="{cls}" href="{root}sectors/{s["slug"]}/" style="--kb:{ground(k)};--ki:{k.get("tile") or (k["on"] if k.get("at") == "floor" else k["ink"])};--ks:{k["shadow"]};--o:{k.get("rot", 0)}deg">'
            f'<img src="{root}assets/things/{k["img"]}.webp" width="{w}" height="{h}" alt="" loading="lazy"><b>{e(s["name"])}{f"<small>{plural(n, 'project')}</small>" if n else ""}</b></a>')


NEEDS = ["a full website", "a one-page site", "an online store", "business software", "help choosing what I need"]


def say(title, slug="", colour="", button="Send on WhatsApp"):
    """The contact section: one sentence with gaps, the same on every page. js/lead.js turns it into a WhatsApp message or an e-mail."""
    biz = "".join(f'<option{" selected" if s["slug"] == slug else ""}>{e(s["run"])}</option>' for s in SECTORS) + "<option>another kind of business</option>"
    need = "".join(f"<option>{e(n)}</option>" for n in NEEDS)
    st, dk = "", ""
    if colour:
        on = on_colour(colour)
        st, dk = f' style="--sb:{colour};--sn:{on}"', " dk" if on == INK else ""
    call = f'<a class="u" href="{e(SITE["booking"])}" target="_blank" rel="noopener">Book a free 20-minute call</a>' if SITE.get("booking") else ""
    return f"""<section id="contact" class="sy{dk}"{st} aria-labelledby="syTitle">
<h2 id="syTitle">{e(title)}</h2>
<form data-lead data-wa="{SITE['whatsapp']}" data-mail="{SITE['email']}">
<div class="sy-s">Hi Nayeem, I'm <label><span class="vh">Your name</span><input name="name" type="text" autocomplete="name" maxlength="60" placeholder="your name" required></label>. I run <label><span class="vh">Your business</span><select name="business">{biz}</select></label> and I need <label><span class="vh">What you need</span><select name="need">{need}</select></label>.</div>
<div class="sy-g"><button class="b" type="submit">{e(button)}</button><button class="u" type="button" data-by-mail>Send by email instead</button>{call}<small>Your message opens in WhatsApp, already written. You press send. I reply within 24 hours.</small></div>
</form>
<ul>
<li><small>WhatsApp and phone</small><a href="tel:{SITE['phone']}">{SITE['phoneLabel']}</a></li>
<li><small>Email</small><a href="mailto:{SITE['email']}">{SITE['email']}</a></li>
<li><small>Based in</small>Bangladesh, working worldwide</li>
</ul>
</section>"""


def quotes():
    """Client words, shown only when there are some. testimonials: [{"q": quote, "n": name, "r": role and company, "img": photo}]"""
    ts = D.get("testimonials") or []
    if not ts:
        return ""
    figs = "".join(f"""<figure><blockquote>{e(t['q'])}</blockquote><figcaption>{f'<img src="{e(t["img"])}" alt="" loading="lazy">' if t.get("img") else ""}<span><b>{e(t['n'])}</b>{e(t.get('r', ''))}</span></figcaption></figure>"""
                   for t in ts)
    return f'<section class="quotes" aria-label="What clients say"><h2>What clients say.</h2>{figs}</section>'


# the closing letters: letter, project, and where the product sits in its film (0 to 1 from the left)
LETTERS = [("N", "crosta", .5), ("A", "froth", .47), ("Y", "wok-wave", .5), ("E", "colour-drop", .5), ("E", "strata", .47), ("M", "mr-wala", .56)]


def footer(root):
    by = {p["slug"]: p for p in PROJECTS}
    ls = e(json.dumps([{"l": l, "s": s, "x": x, "n": by[s]["n"], "c": by[s]["c"]} for l, s, x in LETTERS], ensure_ascii=False))
    sec = "".join(f'<a href="{root}sectors/{s["slug"]}/">{e(s["name"])}</a>' for s in SECTORS)
    return f"""<footer class="lt">
<div class="lt-b" data-root="{root}" data-l="{ls}"></div>
<div class="lt-f">
<p><b>{e(SITE['person'])}</b>Web designer and developer. This site is designed and built by me too. © 2026</p>
<nav aria-label="Pages"><a href="{root or '#top'}">Home</a><a href="{root}#work">Work</a><a href="{root}#services">What I do</a><a href="{root}#about">About</a><a href="#contact">Contact</a></nav>
<nav class="s" aria-label="Industries">{sec}</nav>
</div>
</footer>"""


def viewer():
    return """<div id="room" class="room" role="dialog" aria-modal="true" aria-labelledby="rName" hidden>
<button type="button" class="shade" data-close aria-label="Close" tabindex="-1"></button>
<div class="box">
<div class="hd"><span class="t"><span id="rName"></span><small id="rCat"></small></span>
<span class="ctas"><a id="rCase" class="b o" href="#" hidden>Case study</a><a id="rLive" class="b o" href="#" hidden>Open the live site</a><button type="button" id="rClose" class="b w" data-close>Close</button></span></div>
<div id="rMedia" class="m"></div>
<p id="rDesc" class="d"></p>
</div>
</div>"""


def jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"


def scripts(root, *names):
    return "".join(f'<script src="{root}js/{n}.js"></script>\n' for n in ("menu", "lead", "letters", *names))


# ---------------------------------------------------------------- sector page
def sector_page(s, idx):
    root = "../../"
    own = in_sector(s["slug"])
    rel = [] if own else related(s)
    ps = own or [p for p, _ in rel]
    why = {p["slug"]: w for p, w in rel}
    path = f"sectors/{s['slug']}/"
    image = ps[0]["img"] if ps else "assets/img/share.jpg"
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

    needs = "".join(f'<article class="need"><h3>{e(n["t"])}</h3><p>{e(n["d"])}</p></article>' for n in s["needs"])
    rows = []
    big = ps if len(ps) < 9 else ps[:6]  # a long list shows its first six big and the rest as a grid
    for p in big:
        live = go_button(p, root, "u", "Open the live site")
        text = (f'<p class="why"><b>What it brings to a {e(s["noun"])} site</b>{e(why[p["slug"]])}</p>' if p["slug"] in why else f'<p>{e(p["d"])}</p>')
        rows.append(f"""<article class="proj" id="{p['slug']}" style="--pa:{field(p['acc'])};--pon:{on_colour(field(p['acc']))}">
<div class="pm" data-media="{p['slug']}"><img src="{root}{e(p['img'])}" alt="{e(p['n'])}, {e(p['c'])}" loading="lazy" style="object-position:{e(p['pos'])}">
<button type="button" class="open" data-open="{p['slug']}" aria-label="Watch {e(p['n'])} big"></button></div>
<div class="pinfo"><h3><a href="{root}work/{p['slug']}/">{e(p['n'])}</a></h3>
<p class="cat">{e(cat(p))}</p>
{text}
<div class="acts"><a class="b" href="{root}work/{p['slug']}/">Case study</a>{live}</div></div>
</article>""")
    if len(ps) > len(big):
        rows.append('<div class="grid">' + "".join(
            f'<a class="gi" href="{root}work/{p["slug"]}/"><span class="pm" data-media="{p["slug"]}"><img src="{root}{e(p["img"])}" alt="" loading="lazy" style="object-position:{e(p["pos"])}"></span>'
            f'<b>{e(p["n"])}</b><small>{e(cat(p))}</small></a>' for p in ps[len(big):]) + "</div>")
    notes = []
    bys = list(dict.fromkeys(p["by"] for p in ps if p.get("by")))
    if bys:
        notes.append("Projects marked <b>with " + " or ".join(e(b) for b in bys) + "</b> were designed and built together with that developer.")
    if any(kind(p) == "concept" for p in ps):
        notes.append("Projects marked <b>concept</b> are self-initiated: the brand is fictional, the design, motion and build are mine.")
    if any(kind(p) == "unofficial" for p in ps):
        notes.append("<b>Unofficial concept</b> means my own take on a real brand or person, not commissioned or endorsed by them.")
    note = f'<p class="note">{" ".join(notes)}</p>' if notes else ""
    incs = "".join(f"<li>{e(t)}</li>" for t in s["includes"])
    addons = e(", ".join(a[0].lower() + a[1:] if not a[:2].isupper() else a for a in s["addons"]))
    steps = "".join(f'<div class="step"><h3>{e(st["t"])}</h3><p>{e(st["d"])}</p></div>' for st in s["steps"])
    faq = "".join(f"<details><summary>{e(q['q'])}</summary><p>{e(q['a'])}</p></details>" for q in s["faq"])
    sdata = as_json([{k: p.get(k, "") for k in ("slug", "n", "c", "acc", "v", "img", "pos", "d", "live")} | {"x": explore_path(p), "k": tag(p)} for p in ps])
    if own:
        work_head = (f"{e(s['name'])}, built.", f"{plural(len(own), 'project')} so far. Tap a screen to watch it big, or open the case study.")
    else:
        work_head = ("The closest work.", f"There's no {e(s['noun'])} site in the portfolio yet. These are the projects nearest to it, and what each one brings.")
    sample = (f"""<section class="sec g"><div class="tryit"><div><h2>Try a small piece of it.</h2>
<p>A working sample of what your visitors would use. Tap around: the message at the bottom is what reaches you on WhatsApp.</p></div>
<div class="try" data-try aria-label="{e(dm['title'])}, working sample"></div>
<script type="application/json" id="tdata">{as_json(dm)}</script></div></section>
""" if dm else "")
    k = s["look"]
    return f"""{head(s['seoTitle'], s['seoDesc'], path, image, root, extra)}
<body data-root="{root}" style="--s:{k['ink'] if k['ink'] != '#FFFFFF' else k['on']};--on:#fff">
{menu(root, 'sectors')}
<main>
<section class="sl" data-one{" data-floor" if k.get("at") == "floor" else ""} data-root="{root}" style="--ki:{k['ink']};--ko:{k['on']};background:{ground(k)}" aria-label="{e(s['name'])}">
<div class="on-t">
<ol class="crumbs"><li><a href="{root}">Home</a></li><li><a href="{root}sectors/">Industries</a></li><li aria-current="page">{e(s['name'])}</li></ol>
<h1>{e(" ".join(s['headline']).replace(" .", "."))}</h1>
<p>{e(s['lead'])}</p>
<div class="acts"><a class="b" href="#contact">{e(s['cta'] if s.get('cta') and len(s['cta']) < 30 else 'Start a project')}</a><a class="b o" href="#work">See the work</a></div>
</div>
</section>
<p class="for"><b>For</b> {e(s['for'][0].lower() + s['for'][1:])}.</p>

{sample}<section class="sec" id="needs">
<div class="sh"><h2>{e(s['needsTitle'])}</h2><p>{e(s['tagline'])}. These four jobs decide whether a visitor becomes a {e(s['customer'])}.</p></div>
<div class="needs">{needs}</div>
</section>

<section id="work">
<div class="sec" style="padding-top:0;padding-bottom:0"><div class="sh"><h2>{work_head[0]}</h2><p>{work_head[1]}</p></div></div>
{''.join(rows)}
{note}
</section>

<section class="sec" id="included">
<div class="pack">
<div class="side"><h2>Everything a {e(s['noun'])} site needs.</h2>
<p>Every {e(s['noun'])} project comes with these. Add what you need on top.</p>
<div class="addons"><h3>You can add</h3><p>{addons[0].upper() + addons[1:]}.</p></div></div>
<ul class="inc">{incs}</ul>
</div>
</section>

<section class="sec" id="process">
<div class="sh"><h2>From first chat to launch.</h2><p>Four steps, with a look at the design before any code.</p></div>
<div class="steps">{steps}</div>
</section>

<section class="sec" id="faq">
<div class="sh"><h2>Asked by {e(s['owners'])}.</h2></div>
<div class="faq">{faq}</div>
</section>
</main>
{say(s['ctaTitle'], s["slug"], k['chip'] if contrast(on_colour(k['chip']), k['chip']) > 4.5 else k['bg'][2])}
<section aria-labelledby="moreT">
<div class="sec" style="padding-bottom:0"><div class="sh" style="margin-bottom:clamp(24px,3vw,44px)"><h2 id="moreT">Other industries.</h2></div></div>
<div class="more">{''.join(tile(x, root) for x in SECTORS if x is not s)}</div>
</section>
{footer(root)}
{viewer()}
<script type="application/json" id="slData">{as_json([look(s)])}</script>
<script type="application/json" id="sdata">{sdata}</script>
{scripts(root, "sell", "sector", *(["try"] if dm else []))}</body>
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
                         "unofficial": " An unofficial concept, designed and built by Nayeem Hoshen.", "collab": "", "": ""}[kd]
    if p.get("by"):
        desc = cs["line"] + f" Designed and built by Nayeem Hoshen together with {p['by']}."
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE},
        {"@type": "ListItem", "position": 2, "name": sec["name"], "item": BASE + f"sectors/{sec['slug']}/"},
        {"@type": "ListItem", "position": 3, "name": p["n"], "item": BASE + path}]}
    work = {"@context": "https://schema.org", "@type": "CreativeWork", "name": p["n"], "headline": cs["line"],
            "description": p["d"], "url": BASE + path, "image": BASE + p["img"], "genre": sec["name"],
            "creativeWorkStatus": "Concept" if kd in ("concept", "unofficial") else "Published", "inLanguage": "en",
            "creator": {"@type": "Person", "name": SITE["person"], "url": BASE},
            "isPartOf": {"@type": "WebSite", "name": SITE["name"], "url": BASE}}
    if p.get("by"):
        work["contributor"] = {"@type": "Person", "name": p["by"]}
    if p.get("v"):
        work["video"] = {"@type": "VideoObject", "name": f"{p['n']}: screen recording", "description": p["d"],
                         "contentUrl": BASE + p["v"], "thumbnailUrl": BASE + p["img"], "uploadDate": SITE["updated"]}
    extra = jsonld(crumbs) + jsonld(work)

    meta = [("Sector", f'<a href="{root}sectors/{sec["slug"]}/">{e(sec["name"])}</a>'), ("Project", e(p["c"]))]
    if cs.get("where"):
        meta.append(("Setting", e(cs["where"])))
    meta.append(("Role", "Design and build" if p.get("by") else "Concept, design and build"))
    if p.get("by"):
        meta.append(("Made with", e(p["by"])))
    if p.get("platform"):
        meta.append(("Platform", e(p["platform"])))
    meta.append(("Status", STATUS[kd]))
    meta_html = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in meta)
    # real, measured numbers only: cs.results = [{"v": "1.8 s", "k": "to load, down from 5.2 s"}]
    results = '<ul class="res">' + "".join(f"<li><b>{e(r['v'])}</b>{e(r['k'])}</li>" for r in cs["results"]) + "</ul>" if cs.get("results") else ""
    live = go_button(p, root, "b", "Open the live demo")
    xp = explore_path(p)

    sections = [f"""<section class="sec" id="brief"><div class="duo">
<div><h2 class="sm">The challenge</h2><p class="say">{e(cs['brief'])}</p></div>
<div><h2 class="sm">The solution</h2><p class="say">{e(cs['idea'])}</p></div>
</div></section>"""]

    sdata = [{"slug": p["slug"], "n": p["n"], "c": p["c"], "acc": p["acc"], "v": p.get("v", ""), "img": p["img"],
              "pos": p["pos"], "d": p["d"], "k": tag(p), "live": p.get("live", ""), "x": xp}]
    extra_films = cs.get("films") or ({"title": f"{COUNT.get(len(cs['kitchens']), len(cs['kitchens']))} restaurants, one build.",
                                       "lead": "Each kitchen is a full site of its own. Tap a screen to watch it.", "items": cs["kitchens"]} if cs.get("kitchens") else None)
    if extra_films:
        cards = []
        for k in extra_films["items"]:
            sdata.append({"slug": k["slug"], "n": k["n"], "c": k["c"], "acc": k["palette"][1], "v": k["v"], "img": k["img"],
                          "pos": "50% 50%", "d": k["p"], "k": tag(p), "live": "", "x": ""})
            cards.append(f"""<article class="kit"><div class="pm" data-media="{k['slug']}" style="aspect-ratio:{k['ar']}"><img src="{root}{e(k['img'])}" alt="{e(k['n'])}, {e(k['c'])}" loading="lazy">
<button type="button" class="open" data-open="{k['slug']}" aria-label="Watch {e(k['n'])} big"></button></div>
<div class="kin"><h3>{e(k['n'])}</h3><p>{e(k['c'])}. {e(k['p'])}</p></div></article>""")
        sections.append(f"""<section class="sec g" id="kitchens">
<div class="sh"><h2>{e(extra_films['title'])}</h2><p>{e(extra_films['lead'])}</p></div>
<div class="kits{' one' if len(cards) == 1 else ''}">{''.join(cards)}</div>
</section>""")

    figs = []
    for j, m in enumerate(cs["moments"]):
        src = f"assets/work/{p['slug']}/{j+1}.jpg"
        w, h = jpeg_size(src)
        figs.append(f"""<figure class="mom reveal"><img src="{root}{src}" width="{w}" height="{h}" alt="{e(p['n'])}: {e(m['h'])}" loading="lazy">
<figcaption><h3>{e(m['h'])}</h3><p>{e(m['p'])}</p></figcaption></figure>""")
    sections.append(f"""<section class="sec{' g' if not extra_films else ''}" id="moments">
<div class="sh"><h2>What you see as you scroll.</h2><p>Stills from the recording, in the order you meet them.</p></div>
<div class="moms">{''.join(figs)}</div>
</section>""")

    pal = "".join(f'<i style="--c:{c};--o:{on_colour(c)}">{c}</i>' for c in cs.get("palette", []))
    sections.append(f"""<section id="system">
<div class="sec"><div class="sh" style="margin:0"><h2>Its colours and type.</h2><p class="say" style="margin:0">{e(cs['type'])}</p></div></div>
<div class="pal" role="img" aria-label="Colours sampled from the recording: {e(', '.join(cs.get('palette', [])))}">{pal}</div>
</section>""")

    incs = "".join(f"<li>{e(t)}</li>" for t in cs["built"])
    sections.append(f"""<section class="sec" id="built"><div class="pack">
<div class="side"><h2>What it does.</h2><p>Everything on this list is in the recording above.</p></div>
<ul class="inc">{incs}</ul>
</div></section>""")
    sections.append(f"""<section class="sec" id="live"><div class="duo">
<h2>What a real launch needs.</h2>
<div><p class="say" style="margin-top:0">{e(cs['next'])}</p>
<div class="acts" style="margin-top:26px"><a class="b" href="#contact">Build one like this</a><a class="u" href="{root}sectors/{sec['slug']}/">{e(sec['look']['go'])}</a></div></div>
</div></section>""")

    nav = f"""<nav class="wnext" aria-label="More case studies">
<a class="wn" href="{root}work/{prev_p['slug']}/"><img src="{root}{e(prev_p['img'])}" alt="" loading="lazy"><span>Previous project</span><b>{e(prev_p['n'])}</b><small>{e(prev_p['c'])}</small></a>
<a class="wn" href="{root}work/{next_p['slug']}/"><img src="{root}{e(next_p['img'])}" alt="" loading="lazy"><span>Next project</span><b>{e(next_p['n'])}</b><small>{e(next_p['c'])}</small></a>
</nav>"""

    return f"""{head(title, desc, path, p['img'], root, extra, og="article")}
<body data-root="{root}" style="--pa:{field(p['acc'])};--pon:{on_colour(field(p['acc']))}">
{menu(root)}
<main>
<section class="cs">
<div class="cs-t">
<div><ol class="crumbs"><li><a href="{root}">Home</a></li><li><a href="{root}sectors/{sec['slug']}/">{e(sec['name'])}</a></li><li aria-current="page">{e(p['n'])}</li></ol>
<h1>{e(p['n'])}</h1></div>
<div><p>{e(cs['line'])}</p><div class="acts">{live}<button type="button" class="u" data-open="{p['slug']}">Watch it big</button></div></div>
</div>
<div class="film" style="--ar:{p.get('ar', '1.6')}"><div class="pm" data-media="{p['slug']}"><img src="{root}{e(p['img'])}" alt="{e(p['n'])}, {e(p['c'])}" fetchpriority="high" style="object-position:{e(p['pos'])}">
<button type="button" class="open" data-open="{p['slug']}" aria-label="Watch {e(p['n'])} big"></button></div></div>
</section>
<dl class="meta">{meta_html}</dl>
{results}
<p class="fine">{recording_note(p)}</p>
{''.join(sections)}
{nav}
</main>
{say(f"Want a site like {p['n']}?", sec["slug"])}
{footer(root)}
{viewer()}
<script type="application/json" id="sdata">{as_json(sdata)}</script>
{scripts(root, "sector")}</body>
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
<meta name="theme-color" content="#FFFFFF">
<link rel="icon" href="{root}assets/img/favicon.png">
<link rel="stylesheet" href="{root}css/explore.css">
</head>
<body class="paused" style="--pa:{p['acc']};--arn:{w / h:.4f}">
<header class="xbar">
<a class="xback" href="../">{BACK}<span>Case study</span></a>
<h1 class="xid"><b>{e(p['n'])}</b><span>Recorded walkthrough<i>, {e(p['c'][0].lower() + p['c'][1:])}</i></span></h1>
<a class="xgo" href="{wa}">Build one like this</a>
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
<div class="xacts"><a class="xbtn pri" href="{wa}">Build one like this</a><a class="xbtn" href="../">Read the case study</a></div>
</main>
<script type="application/json" id="xdata">{xdata}</script>
<script src="{root}js/explore.js"></script>
</body>
</html>
"""


# ---------------------------------------------------------------- sectors index
def sectors_index():
    root = "../"
    total = len(PROJECTS)
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE},
        {"@type": "ListItem", "position": 2, "name": "Sectors", "item": BASE + "sectors/"}]}
    lst = {"@context": "https://schema.org", "@type": "ItemList", "name": "Industries",
           "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": s["name"], "url": BASE + f"sectors/{s['slug']}/"}
                               for i, s in enumerate(SECTORS)]}
    title = "Web Design by Industry | Nayeem Hoshen"
    desc = ("Websites for restaurants, clinics, gyms, salons, fashion stores, food brands, architects, schools, "
            "travel companies, property developers, weddings and events, software, car and luxury brands. Pick your industry to see the work.")
    return f"""{head(title, desc, 'sectors/', 'assets/img/share.jpg', root, jsonld(crumbs) + jsonld(lst))}
<body data-root="{root}">
{menu(root, 'sectors')}
<main>
<section class="ix">
<ol class="crumbs"><li><a href="{root}">Home</a></li><li aria-current="page">Industries</li></ol>
<h1>What do you sell?</h1>
<p>Pick your industry. Each one has its own page: the work, what a site in that field has to do, and what's included.</p>
</section>
<div class="tiles">{''.join(tile(s, root) for s in SECTORS)}</div>
</main>
{say("Tell me about yours.")}
{footer(root)}
{scripts(root)}</body>
</html>
"""


# ---------------------------------------------------------------- home page (blocks injected into index.html)
# the first screen opens these by itself, one after another; each has a short, small film
LOOPS = {"uniq-burger": "bands", "miravane": "bands", "froth": "letters", "bayline": "bands", "crosta": "letters", "strata": "letters",
         "mr-wala": "letters", "colour-drop": "letters", "wok-wave": "letters"}


def wheel(c):
    """Where a colour goes in the row of bands: round the colour wheel from red to pink, then the greys from light to dark (OKLCH)."""
    r, g, b = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))]
    m = [(.4122214708 * r + .5363325363 * g + .0514459929 * b), (.2119034982 * r + .6806995451 * g + .1073969566 * b), (.0883024619 * r + .2817188376 * g + .6299787005 * b)]
    l_, m_, s_ = [x ** (1 / 3) for x in m]
    L = .2104542553 * l_ + .7936177850 * m_ - .0040720468 * s_
    A, B = 1.9779984951 * l_ - 2.4285922050 * m_ + .4505937099 * s_, .0259040371 * l_ + .7827717662 * m_ - .8086757660 * s_
    return (1, -L) if math.hypot(A, B) < .035 else (0, (math.degrees(math.atan2(B, A)) - 12) % 360)


def home_blocks():
    by = {p["slug"]: p for p in PROJECTS}
    order = sorted(range(len(PROJECTS)), key=lambda i: wheel(PROJECTS[i]["acc"]))
    stops = ",".join(f'{PROJECTS[k]["acc"]} {100 * i / len(order):.2f}% {100 * (i + 1) / len(order):.2f}%' for i, k in enumerate(order))
    loops = {k: f"assets/{d}/{k}.mp4" for k, d in LOOPS.items() if k in by}
    names = "".join(f'<li data-s="{p["slug"]}"><a href="work/{p["slug"]}/"><b>{e(p["n"])}</b><span>{e(cat(p))}</span></a></li>' for p in PROJECTS)
    ls = [look(s) for s in SECTORS]
    chips = "".join(f'<a href="sectors/{x["k"]}/" style="--c:{s["look"]["chip"]}" aria-label="{e(x["n"])}"{" class=" + chr(34) + "wide" + chr(34) if x["r"] > 1 else ""}><img src="assets/things/{x["i"]}.webp" alt="" loading="lazy"></a>'
                    for x, s in zip(ls, SECTORS))
    f, k = ls[0], SECTORS[0]["look"]
    return {
        "MENU": menu(""),
        "BANDS": f"""<div class="bn-c" style="--bn:linear-gradient(90deg,{stops})" data-order="{','.join(map(str, order))}" data-loops="{e(json.dumps(loops))}"><canvas aria-hidden="true"></canvas><a class="bn-l" href="#work" aria-label="Open the site that is showing"></a></div>""",
        "NAMES": f'<ul class="wk-n">{names}</ul>',
        "SECTORS": f"""<section id="sectors" class="sl" style="--ki:{k['ink']};--ko:{k['on']};background:{ground(k)}" aria-labelledby="slTitle">
<div class="sl-t"><h2 id="slTitle">What do you sell?</h2><h3 class="tx">{e(f['n'])}</h3><p class="tx">{e(f['t'])}</p><a class="b" href="sectors/{f['k']}/">{e(f['go'])}</a></div>
<div class="sl-r"><p class="sl-c tx"><b>{e(f['pr'][0])}</b>, {e(f['pr'][1])}</p><nav class="sl-n" aria-label="Industries">{chips}</nav></div>
<script type="application/json" id="slData">{as_json(ls)}</script>
</section>""",
        "QUOTES": quotes(),
        "LEAD": say("Fill in the gaps. That's the whole form."),
        "END": footer(""),
        "VIEWER": viewer(),
    }


def inject_home():
    p = ROOT / "index.html"
    s = p.read_text(encoding="utf-8")
    s = re.sub(r'content="\d+ websites', f'content="{len(PROJECTS)} websites', s)
    s = re.sub(r"(<span data-collabs>)[^<]*(</span>)", lambda m: f"{m.group(1)}{sum(1 for x in PROJECTS if x.get('by'))}{m.group(2)}", s)
    s = re.sub(r"(<span data-count>)\d+(</span>)", lambda m: f"{m.group(1)}{len(PROJECTS)}{m.group(2)}", s)
    for tag, body in home_blocks().items():
        s, n = re.subn(rf"<!-- {tag}:START.*?<!-- {tag}:END -->", lambda m: f"<!-- {tag}:START (made by tools/build.py) -->{body}<!-- {tag}:END -->", s, flags=re.S)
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
    lite = [{k: v for k, v in p.items() if k not in ("cs", "f", "type", "by")} | {"k": tag(p)} | {"x": explore_path(p), "pa": field(p["acc"]), "on": on_colour(field(p["acc"]))} for p in PROJECTS]
    data = {"picks": SITE["picks"], "sectors": [{"slug": s["slug"], "short": s["short"], "count": len(in_sector(s["slug"]))} for s in SECTORS], "projects": lite}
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
