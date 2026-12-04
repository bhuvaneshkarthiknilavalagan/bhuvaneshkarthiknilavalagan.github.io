# Open questions

Facts I did not have and did not invent. Each one is either a visible `[CONFIRM: ...]`
placeholder on the live page or a gap you may want to fill. Answer them by editing
`content/content.json` and re-running `python3 scripts/build.py`.

## Visible on the page right now

1. **Stelis Biopharma internship dates.** The page currently shows the literal text
   `[CONFIRM: Jul 2023 – Aug 2023 or Jul 2022]` in the experience timeline.
   → `content.json` → `experience[1].dates`

2. **Spelling of your course advisor's name.** The VWF project card shows
   "guided by Sudhakar Prabakaran [CONFIRM spelling]".
   → `content.json` → `projects[0].context`

3. **"Currently reading / learning" shelf.** You said you would fill this in. It is
   currently a visible placeholder. If you want it to be a list, replace the
   `placeholder` string with an `items` array of `{title, author, note}` — the
   renderer already handles both shapes.
   → `content.json` → `shelf`

4. **"Outside the lab" section.** Same: visible placeholder, waiting on you. One or two
   sentences is plenty.
   → `content.json` → `outsideLab`

5. **`assets/resume.pdf`.** Not present, and I did not ship a dummy PDF — handing a
   recruiter a placeholder download is worse than not offering one. Instead the Resume
   buttons check for the file at page load and, if it is missing, relabel themselves to
   "Resume — email me for a copy" rather than serving a 404. **Drop your real PDF at
   `assets/resume.pdf` and the buttons start working with no other change.**

## Not on the page, but worth deciding

6. **A photo of you.** There is none on the site. Recruiters often like one. If you want
   it, put a square image at `assets/photo.jpg` and tell me — it needs alt text you
   write yourself, and a `photo` key in `content.json`.

7. **Custom domain.** The site is built for `bhuvaneshkarthiknilavalagan.github.io`.
   If you ever point a domain at it, the JSON-LD `url` and the canonical link need
   updating (`content.json` → `meta.siteUrl`).

8. **Google Scholar / ORCID / publications.** Not mentioned anywhere in what you gave me.
   If you have any, they belong in the contact row.

9. **Work authorization line.** Some biotech recruiters look for one. You did not ask for
   it and I have not added it. Your call.

10. **Seismic Therapeutic co-op dates are in the future relative to today
    (Jan 2026 – Jun 2026, and today is Dec 2026).** I wrote them exactly as you gave
    them and the page presents the role in the past tense. If the dates are right,
    nothing to do. If one of them is a typo, this is the place to fix it.
    → `content.json` → `experience[0].dates`

11. **VWF project start date.** You wrote "Sep 2026 – present". Kept verbatim.

## Deliberately absent

Per your "Do NOT claim" list, the site says nothing about RNA/IVT/LNP, cell-based
functional assays, cIEF or PA 800, formal DoE execution, tech transfer ownership,
hands-on cryo-EM, PROTAC or degradation assays, clinical genomics, or small-molecule
isolation — and contains no Seismic or Stelis program names, figures, or data.
No number appears on the site that you did not give me.
