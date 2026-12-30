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
linked as "Explore the site" wherever a live demo would be. It shows the recording in a browser
window: it plays on its own, and scrolling, swiping, the arrow keys or dragging the bar move through
it like scrolling the real page. The chapters come from `cs.mt`. These pages are kept out of the
sitemap and point search engines to the case study.

Only describe what the recording shows. No invented clients, reviews or results.

### Change the site's colours

They are all at the top of `css/style.css`: `--bg` is the page, `--bg2` the quieter bands, `--card` the cards, `--ink` the
headings and dark buttons, `--hall` the dark cinema. The walkthrough pages have the same list at the top of `css/explore.css`.
Sector and project colours come from `acc` in `data/portfolio.json`; `tools/build.py` works out a darker version of each one
for text, so bright yellows and limes stay readable. Run `python3 tools/build.py` after a change.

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

- `"offer"` and `"cta"`: the line and the button of the contact block at the bottom of the page.
- `"related"` and `"demo"`: for a sector without its own project yet (gyms, salons). `related` lists the closest
  projects and what each one brings; `demo` is the working sample on the first screen (`js/try.js`, kinds `week` and `book`).
  Add a real project to the sector and the page switches to that project by itself; remove `demo` to get the project deck back.

## Structure

```
index.html            home page (sector hub between the SECTORS markers is generated)
sectors/              sector pages (generated)
work/                 one case study per project, plus work/<slug>/explore/ walkthroughs (generated)
demos/                live demos (Dentex, BUBBA)
data/portfolio.json   projects and sectors: edit this
tools/build.py        builds sector pages, case studies, walkthroughs, js/data.js, sitemap.xml and robots.txt
tools/serve.py        local preview server that lets videos seek
css/style.css         animations and responsive rules
css/front.css         home page first screen: the cinema front at dusk
css/lobby.css         home page showroom: the lobby with the revolving stage
css/props.css         the wall of turning objects, one per industry
css/cut.css           "Keep moving. Keep building.": the film on the light table, under a loupe
css/ticket.css        the contact form as a cinema ticket, and the closing shot, on every page
css/inner.css         sector pages and case studies in the look of the home page
css/sector.css        sector pages
css/work.css          case study pages
css/explore.css       walkthrough pages
css/layers.css        home page "What I do": one site pulled apart into six layers as you scroll
css/cinema.css        home page "Work that speaks": the theatre, with every project along the stage
js/hall.js            draws the theatre and lights it with the colours of the film that is playing
css/booth.css         home page about section: the projector and the film cans (skills), and the last line of the page
css/process.css       home page "From idea to final site": one page at four stages
tools/thumbs.py       small stills for the row along the stage; run it after adding a project image
tools/scenes/         the Blender (bpy) scripts behind the theatre and the projector renders
js/main.js            3D showroom ring with sector filter, the six layers, the theatre, the four stages
js/front.js           first screen: switches the lamps of the cinema on, one group after another
js/cut.js             the loupe on the light table
js/props.js           plays the turning objects while you can see them
js/stage.js           case studies: the film in the theatre
js/sector.js          sector and case study pages: lazy videos, viewer
js/menu.js            menu button on phones
js/lead.js            contact form: writes the WhatsApp message or e-mail, and fills in the stub of the ticket
js/try.js             working samples on the gym and salon pages
js/explore.js         walkthrough pages: scroll, swipe, keys and drag move through the recording
assets/img            project stills and portrait
assets/video          project screen recordings
assets/fonts          the letters of the big name on the first screen (Fraunces, SIL Open Font License). Headings are
                      Bricolage Grotesque, text is Inter, labels are JetBrains Mono, all from Google Fonts
assets/work           case study stills (assets/work/<slug>/1.jpg …)
```
