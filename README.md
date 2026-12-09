# bhuvaneshkarthiknilavalagan.github.io

Personal portfolio site for Bhuvanesh Karthik Nilavalagan bench scientist in protein
purification and characterization, Boston, MA.

Plain HTML, CSS and JavaScript. No framework, no bundler, no dependencies, no build
toolchain to install. The only "build" is one Python script in the standard library.

---

## How to change the text

**All content lives in [`content/content.json`](content/content.json).** That file is the
single source of truth every heading, bullet, project card, skill tag and lesson on
the page comes from it. Do not edit `index.html` by hand; it is generated and your edits
will be overwritten.

1. Edit `content/content.json`.
2. Regenerate the page:

```bash
python3 scripts/build.py
```

3. Preview it locally:

```bash
python3 -m http.server 8000 --directory docs
```

Then open <http://localhost:8000>. (Serve `docs`, not the repo root the root has no
`index.html`.)

4. Commit and push. GitHub Pages serves the new `index.html` within a minute or two.

### Why a generator rather than fetching the JSON in the browser

So the page is real HTML. Search engines, link previews, and anyone with JavaScript
disabled or blocked get the full content; the JavaScript only adds the theme toggle and
the two interactive pieces. The JSON stays the place you edit.

---

## Layout

```
content/content.json    ← edit this (the source of truth)
scripts/build.py        generator (stdlib only, Python 3.8+)

docs/                   what GitHub Pages serves
  index.html            generated do not edit by hand
  css/style.css         hand-written, edit freely
  js/main.js            theme toggle, purification stepper, chromatogram toy
  assets/resume.pdf     the downloadable resume
  .nojekyll             tells Pages to serve the files as-is
```

Sources live at the repo root; everything published lives in `docs/`. GitHub Pages is
set to **Deploy from a branch → `main` → `/docs`**, so only `docs/` is ever served
`content/` and `scripts/` stay private to the repo even though it is public.

## House style

Two rules the copy follows, worth keeping if you edit it:

- **No em dashes.** Use a comma, a full stop, or brackets instead. There are none
  anywhere in the repo and `grep -c "\u2014" content/content.json` should stay at 0.
  En dashes are fine in date ranges (`Sep 2024 - Dec 2026`), which is normal typography.
- **Plain sentences.** Short, specific, and willing to say what did not work. Avoid neat
  aphorisms and "not X, but Y" constructions; they are the thing that makes writing read
  as machine-made.

## Design

Coral line art on white and pale blue, with a dark footer, following a reference layout.
All illustrations are hand-plotted SVG in `scripts/build.py` (`DRAWINGS` and `helix()`),
stroked with `var(--coral)` so they follow the theme. There are no images and no icon
font. If you add a drawing, give it a `<title>` that honestly describes it, because that
title is its alt text.

## Things to know

- **`docs/assets/resume.pdf`** is the downloadable resume. `scripts/build.py` checks for it at
  build time: if it is ever removed or renamed, the Resume buttons relabel themselves to
  "Resume email me for a copy" rather than serving a 404.
- **`[CONFIRM: ...]` markers.** There are none left, but the renderer still understands
  them: put `[CONFIRM: something]` anywhere in a string in `content.json` and it renders
  as visible highlighted text, so a half-known fact can never be mistaken for a finished
  one. Useful while drafting.
- **The chromatogram toy is illustrative**, labelled as such on the page. Its peaks come
  from a toy Gaussian equation in both `scripts/build.py` (`toy_curves`) and
  `docs/js/main.js` (`curves`). If you change one, change the other to match, or the
  no-JavaScript first frame will disagree with the live one.
- **Themes.** Light and dark follow `prefers-color-scheme` by default; the header toggle
  overrides that and remembers the choice in `localStorage`. All colours are CSS custom
  properties at the top of `docs/css/style.css`.
- **No trackers, no analytics, no cookies, no external requests.** The page loads nothing
  from a third party no fonts, no CDN, no scripts. That is deliberate, and it is most of
  why it is fast.

## Adding a project

Append an object to the `projects` array in `content.json`. The shape is:

```json
{
  "id": "short-slug",
  "title": "...",
  "context": "...",
  "dates": "...",
  "status": "",
  "whatItIs": "...",
  "whatIDid": ["...", "..."],
  "whatILearned": "...",
  "limits": "...",
  "inProgress": [],
  "buttons": [{ "label": "View live analysis", "href": "https://...", "primary": true }]
}
```

Every key is required (use `""` or `[]` for the ones you don't need). The card with
`"id": "vwf"` is rendered full-width; everything else falls into a two-column grid.

## Deploying

The repository is named `bhuvaneshkarthiknilavalagan.github.io`, so GitHub Pages serves
it at <https://bhuvaneshkarthiknilavalagan.github.io/>. Pages is configured as
**Settings → Pages → Deploy from a branch → `main` → `/docs`**. There is no workflow;
pushing to `main` redeploys within a minute or two.
