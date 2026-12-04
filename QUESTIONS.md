# Open questions

Facts I did not have and did not invent. Each one is either a visible `[CONFIRM: ...]`
placeholder on the live page or a gap you may want to fill. Answer them by editing
`content/content.json` and re-running `python3 scripts/build.py`.

## Visible on the page right now

1. **"Currently reading / learning" shelf.** You said you would fill this in. It is
   currently a visible placeholder. If you want it to be a list rather than a sentence,
   replace the `placeholder` string with an `items` array of
   `{"title": ..., "author": ..., "note": ...}` — the renderer handles both shapes.
   → `content.json` → `shelf`

2. **"Outside the lab" section.** Same: visible placeholder, waiting on you. One or two
   sentences is plenty.
   → `content.json` → `outsideLab`

## Not on the page, but worth deciding

3. **A photo of you.** There is none on the site. Recruiters often like one. If you want
   it, put a square image at `assets/photo.jpg` and tell me — it needs alt text you
   write yourself, and a `photo` key in `content.json`.

4. **Custom domain.** The site is built for `bhuvaneshkarthiknilavalagan.github.io`.
   If you ever point a domain at it, the JSON-LD `url` and the canonical link need
   updating (`content.json` → `meta.siteUrl`).

5. **Google Scholar / ORCID / publications.** Not mentioned anywhere in what you gave me.
   If you have any, they belong in the contact row.

6. **Work authorization line.** Some biotech recruiters look for one. You did not ask for
   it and I have not added it. Your call.

7. **Seismic Therapeutic co-op dates are in the future relative to today
   (Jan 2026 – Jun 2026, and today is Dec 2026).** I wrote them exactly as you gave
   them and the page presents the role in the past tense. If the dates are right,
   nothing to do. If one of them is a typo, this is the place to fix it.
   → `content.json` → `experience[0].dates`

8. **VWF project start date.** You wrote "Sep 2026 – present". Kept verbatim.

9. **The resume PDF has not been cross-checked against the site.** `assets/resume.pdf` is
   your own file, copied in unread — this machine has no PDF text extractor installed
   (no `pdftotext`, no `mutool`, no Homebrew), so I could not compare its wording, dates
   or claims against `content.json`. If the two should agree, read them side by side
   once. Note that the site deliberately omits several things a resume might carry, per
   your "Do NOT claim" list.

## Resolved

- ~~Stelis Biopharma internship dates~~ — confirmed Jul 2023 – Aug 2023.
- ~~Course advisor's name~~ — removed from the VWF card at your request.
- ~~`assets/resume.pdf`~~ — added. The Resume buttons are now live download links.
  `scripts/build.py` checks for the file at build time, so if you ever remove or rename
  it, re-run the build and the buttons go back to "Resume — email me for a copy"
  instead of serving a 404.

## Deliberately absent

Per your "Do NOT claim" list, the site says nothing about RNA/IVT/LNP, cell-based
functional assays, cIEF or PA 800, formal DoE execution, tech transfer ownership,
hands-on cryo-EM, PROTAC or degradation assays, clinical genomics, or small-molecule
isolation — and contains no Seismic or Stelis program names, figures, or data.
No number appears on the site that you did not give me.
