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

1. Put a still (about 1152×720, JPG) in `assets/img/` and, if you have one, a screen recording (MP4, H.264) in `assets/video/`.
2. Add an entry to `projects` in `data/portfolio.json`:
   ```json
   {"slug": "my-project", "n": "MY PROJECT", "c": "Short category", "sectors": ["restaurants"],
    "acc": "#FF5A3C", "v": "assets/video/my-project.mp4", "img": "assets/img/my-project.jpg",
    "pos": "50% 50%", "d": "One or two sentences about it.", "f": ["Feature", "Feature"]}
   ```
   Optional: `"type": "concept"` shows a Concept label; `"live": "demos/my-project/"` (or a full URL) adds an "Open live site" button.
3. Run `python3 tools/build.py` and commit the result.

### Add a sector

Copy one entry in `sectors` in `data/portfolio.json`, give it a new `slug`, and write its own
text (needs, includes, steps, FAQ). Write each sector from scratch: pages that only swap a
word read as duplicates to visitors and to Google. Then run `python3 tools/build.py`.

## Structure

```
index.html            home page (sector hub between the SECTORS markers is generated)
sectors/              sector pages (generated)
demos/dentex/         live Dentex demo
data/portfolio.json   projects and sectors: edit this
tools/build.py        builds sector pages, js/data.js, sitemap.xml and robots.txt
css/style.css         animations and responsive rules
css/sector.css        sector pages and sector cards
js/main.js            3D showroom ring with sector filter, service flip, rack, shelf, hero WebGL
js/sector.js          sector pages: project deck, lazy videos, viewer
assets/img            project stills and portrait
assets/video          project screen recordings
```
