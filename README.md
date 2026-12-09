# Nayeem Hoshen — Portfolio

Personal portfolio of Mohammad Nayeem Hoshen, 3D web designer & developer.

## Run locally

Serve the folder (sector pages use folder URLs, so open it through a server):

```
python3 -m http.server 8000
```

then visit http://localhost:8000

## Publish with GitHub Pages

1. Push this folder to a GitHub repository.
2. Repository → Settings → Pages → Source: `Deploy from a branch`, Branch: `main` / `(root)`.
3. The site goes live at `https://<username>.github.io/<repository>/`.

## Sectors

Work is organised by industry. Each sector has its own page at `sectors/<slug>/`
with the projects, what a site in that field needs, what's included, the process,
questions and a WhatsApp link that already says which sector the visitor is from.

| Sector | Page |
| --- | --- |
| Restaurants & Cafés | `sectors/restaurants/` |
| Healthcare & Clinics | `sectors/healthcare/` |
| Fashion & Retail | `sectors/fashion-retail/` |
| Food & Drink Brands | `sectors/food-brands/` |
| Architecture & Interiors | `sectors/architecture/` |
| Education & Kids | `sectors/education/` |

Everything comes from one file: `data/portfolio.json`.

### Add a project

Every project gets a case study page at `work/<slug>/`: the brief, the idea, key moments
(stills from the recording), colour and type, what the site does, and what a real launch needs.

1. Put the screen recording (MP4, H.264, no audio, about 1152 px wide) in `assets/video/`
   and a still for the card (JPG, about 1152×720) in `assets/img/`.
2. Put 3–4 stills from the recording in `assets/work/<slug>/1.jpg`, `2.jpg`, … in the order they appear.
3. Add an entry to `projects` in `data/portfolio.json`:
   ```json
   {"slug": "my-project", "n": "MY PROJECT", "c": "Short category", "sectors": ["restaurants"],
    "type": "concept", "acc": "#FF5A3C", "v": "assets/video/my-project.mp4",
    "img": "assets/img/my-project.jpg", "pos": "50% 50%", "ar": "1152 / 720",
    "d": "One or two sentences about it.", "f": ["Feature", "Feature"],
    "cs": {"line": "One-line summary.", "brief": "Who it's for and what the site has to do.",
           "idea": "The one idea the design is built on.",
           "moments": [{"h": "Still 1 title", "p": "What happens in still 1."}],
           "type": "How the type and colour work.", "palette": ["#111111", "#FF5A3C"],
           "built": ["Feature you can see in the recording"], "next": "What a real launch would add."}}
   ```
   `"type": "concept"` marks self-initiated work (shown as a Concept label, and the case study says
   the brand is fictional). Optional: `"where"` inside `cs` (the setting named in the site's copy),
   `"platform"` (e.g. "Shopify theme concept"), and `"live"` (e.g. `"demos/my-project/"`) for an
   "Open live site" button. `ar` is the recording's width / height.
4. Run `python3 tools/build.py` and commit the result. Removing a project from the data also
   removes its case study page on the next build.

Only describe what the recording shows. No invented clients, reviews or results.

### Add a sector

Copy one entry in `sectors` in `data/portfolio.json`, give it a new `slug`, and write its own
text (needs, includes, steps, FAQ). Write each sector from scratch: pages that only swap a
word read as duplicates to visitors and to Google. Then run `python3 tools/build.py`.

## Structure

```
index.html            home page (sector hub between the SECTORS markers is generated)
sectors/              sector pages (generated)
work/                 one case study per project (generated)
demos/dentex/         live Dentex demo
data/portfolio.json   projects and sectors: edit this
tools/build.py        builds sector pages, case studies, js/data.js, sitemap.xml and robots.txt
css/style.css         animations and responsive rules
css/hero.css          home page first screen (everything prefixed hx-)
css/sector.css        sector pages and sector cards
css/work.css          case study pages
js/main.js            3D showroom ring with sector filter, service flip, rack, shelf, hero WebGL
js/hero.js            home page first screen: it builds itself on arrival, layer by layer
js/sector.js          sector and case study pages: project deck, lazy videos, viewer
assets/img            project stills and portrait
assets/video          project screen recordings
assets/fonts          Fraunces for the first screen, self-hosted (SIL Open Font License)
assets/work           case study stills (assets/work/<slug>/1.jpg …)
```
