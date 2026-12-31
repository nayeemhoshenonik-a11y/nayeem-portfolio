# Nayeem Hoshen — Portfolio

Personal portfolio of Mohammad Nayeem Hoshen, 3D web designer & developer.

## Run locally

Serve the folder (sector pages use folder URLs, so open it through a server):

```
python3 tools/serve.py 8000
```

then visit http://localhost:8000. `python3 -m http.server` works too, but it can't serve part of a
file, so videos can't jump around and the walkthrough pages won't scrub.

## Publish with GitHub Pages

1. Push this folder to a GitHub repository.
2. Repository → Settings → Pages → Source: `Deploy from a branch`, Branch: `main` / `(root)`.
3. The site goes live at `https://<username>.github.io/<repository>/`.

### Custom domain

The site runs on **nayeem3d.xyz**. The `CNAME` file in the root tells GitHub Pages the domain; keep it.
At the domain registrar, the DNS needs:

| Type | Host | Value |
| --- | --- | --- |
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| CNAME | www | nayeemhoshenonik-a11y.github.io |

Once the domain works, turn on Settings → Pages → Enforce HTTPS. `site.base` in
`data/portfolio.json` holds the address used in canonical links and the sitemap.

## Sectors

Work is organised by industry. Each sector has its own page at `sectors/<slug>/`
with the projects, what a site in that field needs, what's included, the process,
questions and a WhatsApp link that already says which sector the visitor is from.

| Sector | Page |
| --- | --- |
| Restaurants & Cafés | `sectors/restaurants/` |
| Healthcare & Clinics | `sectors/healthcare/` |
| Gyms & Fitness | `sectors/gyms/` |
| Salons & Beauty | `sectors/salons/` |
| Fashion & Retail | `sectors/fashion-retail/` |
| Food & Drink Brands | `sectors/food-brands/` |
| Architecture & Interiors | `sectors/architecture/` |
| Education & Kids | `sectors/education/` |
| Tech & SaaS | `sectors/tech/` |
| Automotive & Motorsport | `sectors/automotive/` |
| Luxury & Real Estate | `sectors/luxury/` |

Everything comes from one file: `data/portfolio.json`.

### Add a project

Every project gets a case study page at `work/<slug>/`: the brief, the idea, key moments
(stills from the recording), colour and type, what the site does, and what a real launch needs.

1. Put the screen recording (MP4, H.264, no audio, about 1152 px wide, a keyframe every second so the
   walkthrough can scrub smoothly) in `assets/video/` and a still for the card (JPG, about 1152×720)
   in `assets/img/`:
   ```
   ffmpeg -i in.mp4 -an -vf scale=1152:-2 -c:v libx264 -preset veryfast -crf 24 -g 30 -keyint_min 30 \
     -sc_threshold 0 -pix_fmt yuv420p -movflags +faststart assets/video/my-project.mp4
   ```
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
   `"type"` says what kind of work it is:
   - `"concept"`: self-initiated, with a fictional brand (Concept label; the case study says so).
   - `"unofficial"`: my own take on a real brand or person, not commissioned. Shows an
     "Unofficial concept" label; put the disclaimer in `cs.note`, e.g.
     `"note": "Unofficial concept. Not made for, or endorsed by, Porsche."`
   - anything else (e.g. `"client"`): client work.

   Optional: `"where"` inside `cs` (the setting named in the site's copy), `"mt"` inside `cs`
   (the second in the recording where each still appears, `null` if a still isn't from it; these
   become the chapters of the walkthrough), `"platform"` (e.g. "Shopify theme concept"), and
   `"live"` (e.g. `"demos/my-project/"`) for an "Open live site" button. `ar` is the recording's
   width / height.
4. Run `python3 tools/build.py` and commit the result (run it after changing any css or js file too: it renews the `?v=` on their links). Removing a project from the data also
   removes its case study page on the next build.

### Walkthroughs

A project with a recording and no live demo gets a walkthrough page at `work/<slug>/explore/`,
linked as "Scroll through it" wherever a live demo would be. It shows the recording in a browser
window: it plays on its own, and scrolling, swiping, the arrow keys or dragging the bar move through
it like scrolling the real page. The chapters come from `cs.mt`. These pages are kept out of the
sitemap and point search engines to the case study.

### Projects made with someone else

Set `"by": "their name"` on a project and `"type": "collab"` (or `"unofficial"` for a real brand). The name then appears wherever
the project does: the list, the viewer, the theatre, its industry page and its case study.

### Favourites

The home list opens with the first `site.picks` projects; the others are behind "All". The order in `projects` is the order
everywhere, so put the strongest first. An industry page shows its first six big and the rest as a grid once it has nine or more.

Only describe what the recording shows. No invented clients, reviews or results.

### Change the site's colours

They are all at the top of `css/style.css`: `--bg` is the page, `--bg2` the quieter bands, `--ink` the headings and dark
buttons, `--hi` links. The walkthrough pages have the same list at the top of `css/explore.css`. A project's colour is `acc` in
`data/portfolio.json`; `tools/build.py` works out whether dark or white text reads better on it. An industry's colours are in its
`look` (see below). Run `python3 tools/build.py` after a change.

### Results, client words and calls

Nothing shows until these are filled in `data/portfolio.json`. Use real numbers and real words only.

- Results on a case study: `"results": [{"v": "1.8 s", "k": "to load, down from 5.2 s"}]` inside `cs`.
- Client words on the home page: `"testimonials": [{"q": "Two lines from the client.", "n": "Name", "r": "Role, company", "img": "assets/img/client.jpg"}]` (`img` is optional).
- A calendar link in the contact form: `"booking": "https://calendly.com/…"` inside `site`.

### Add a sector

Copy one entry in `sectors` in `data/portfolio.json`, give it a new `slug`, and write its own
text (needs, includes, steps, FAQ). Write each sector from scratch: pages that only swap a
word read as duplicates to visitors and to Google. Then run `python3 tools/build.py`.

Extra fields in a sector:

- `"look"`: how it appears on the home page, on its own page and as a tile. `img` is a cut-out picture in `assets/things/` (WebP
  with a transparent background, taken from one of the projects), `credit` that project's slug, `word` the big word behind it and
  `font` its letters (a small font file in `assets/fonts` that holds only the letters of its words: a new word needs a new
  file). `bg` is three colours from the middle out, or a CSS gradient; `name` colours the word, `ink` the text, `on` the text on
  the button. `h` or `w` is the size of the thing in screen heights or widths, `x`, `y`, `rot` nudge it, `cap` is the tallest the
  word may get. `at` is `top` for something that hangs from the top edge, or `floor` for a picture that fills the bottom.
  For `floor`, `sky` is the empty part of the picture above the scene (0 to 1) and `tile` the colour of the name on its tile.
- `"run"`: how it reads in the contact sentence ("I run a clinic").
- `"offer"` and `"cta"`: the line and the button of the contact block.
- `"related"` and `"demo"`: for a sector without its own project yet (gyms, salons). `related` lists the closest
  projects and what each one brings; `demo` is a working sample (`js/try.js`, kinds `week` and `book`).
  Add a real project to the sector and the page switches to that project by itself.

## Structure

```
index.html            home page (the blocks between START and END markers are generated)
sectors/              industry pages (generated)
work/                 one case study per project, plus work/<slug>/explore/ walkthroughs (generated)
demos/                live demos (Dentex, BUBBA)
data/portfolio.json   projects and sectors: edit this
tools/build.py        builds everything above, js/data.js, sitemap.xml and robots.txt
tools/serve.py        local preview server that lets videos seek
tools/wall.py         the picture sheet of the first screen; run it after a project's still changes
tools/thumbs.py       small stills for the row along the stage of the theatre; run it after adding a project
tools/scenes/         the Blender (bpy) scripts behind the theatre

css/style.css         colours, letters, buttons, menu, the full-screen viewer: every page
css/wall.css          home 1: two curved bands of real sites around the headline        js/wall.js (WebGL)
css/list.css          home 2: every project as a name, the one you're on plays          js/list.js
css/sell.css          home 3 and sector pages: a colour, a word and a product           js/sell.js
css/layers.css        home 4: one site pulled apart into six layers as you scroll       js/main.js
css/cinema.css        home 5: the theatre, lit by the film that is playing              js/hall.js, js/main.js
css/process.css       home 6: one page at four stages                                   js/main.js
css/me.css            home 7: about
css/say.css           contact: one sentence with gaps, on every page                    js/lead.js
css/letters.css       the end of every page: NAYEEM, each letter a running site         js/letters.js
css/page.css          sector pages, the sector index and case studies                   js/sector.js, js/try.js
css/explore.css       walkthrough pages                                                 js/explore.js
js/menu.js            the floating menu

assets/img            project stills and portrait
assets/video          project screen recordings
assets/work           case study stills (assets/work/<slug>/1.jpg …)
assets/wall           first screen: the picture sheet, three short films, and the same view as a still
assets/things         the products, cut out of the projects' own pictures
assets/letters        short, small films for the closing letters and the wall
assets/fonts          Instrument Sans (text, and a narrow cut for headings) and the letters of the big words. All SIL Open
                      Font License, see assets/fonts/LICENSE.txt
```
