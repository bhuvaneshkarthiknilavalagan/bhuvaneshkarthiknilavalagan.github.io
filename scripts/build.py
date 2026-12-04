#!/usr/bin/env python3
"""Generate docs/index.html from content/content.json.

content.json is the single source of truth. Edit it, then run:

    python3 scripts/build.py

This writes docs/index.html. Nothing else is generated; docs/css/style.css and
docs/js/main.js are hand-written and committed as-is.
"""

from __future__ import annotations

import html
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content" / "content.json"
# GitHub Pages serves this repo from /docs, so the generated site lives there.
# Sources (content/, scripts/) stay at the repo root.
OUTDIR = ROOT / "docs"
OUT = OUTDIR / "index.html"

# ---------------------------------------------------------------- helpers


def e(s) -> str:
    """Escape for HTML text / attribute content."""
    return html.escape(str(s), quote=True)


CONFIRM_RE = re.compile(r"\[CONFIRM:?([^\]]*)\]")


def rich(s: str) -> str:
    """Escape, then mark up any [CONFIRM: ...] placeholder so it is visible."""
    out = e(s)
    return CONFIRM_RE.sub(
        lambda m: '<span class="confirm">[CONFIRM:%s]</span>' % e(m.group(1)),
        out,
    )


def resume_btn(href: str, primary: bool = False) -> str:
    """The resume button, in whichever state the file is actually in.

    Checked at build time so the page never fires a request for a file that
    isn't there (a 404 in the console is a smell, even a deliberate one).
    If the PDF is dropped in without re-running this script, main.js re-checks
    lazily on click and follows through.
    """
    cls = "btn btn-primary" if primary else "btn"
    if (OUTDIR / href).exists():
        return f'<a class="{cls}" href="{e(href)}" download>{icon("download")}Resume (PDF)</a>'
    return (
        f'<a class="{cls} resume-missing" href="{e(href)}" role="button" aria-disabled="true" '
        f'title="Resume PDF not uploaded yet — please email me for a copy">'
        f'{icon("download")}Resume — email me for a copy</a>'
    )


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def icon(name: str) -> str:
    paths = {
        "mail": '<path d="M3 5h18v14H3z"/><path d="m3 6 9 7 9-7"/>',
        "linkedin": '<path d="M4.5 9.5v10M4.5 5.5v.01M10 19.5v-10M10 13a3.5 3.5 0 0 1 7 0v6.5"/>',
        "github": '<path d="M9 19c-4 1.5-4-2.5-6-3m12 5v-3.9a3.4 3.4 0 0 0-.9-2.6c3-.3 6.1-1.5 6.1-6.6A5.1 5.1 0 0 0 18.8 4a4.8 4.8 0 0 0-.1-3.5S17.5 0 15 1.8a12.3 12.3 0 0 0-6 0C6.5 0 5.3.5 5.3.5A4.8 4.8 0 0 0 5.2 4a5.1 5.1 0 0 0-1.4 3.6c0 5 3.1 6.3 6.1 6.6a3.4 3.4 0 0 0-.9 2.6V21"/>',
        "download": '<path d="M12 3v12m0 0 4-4m-4 4-4-4"/><path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/>',
        "external": '<path d="M14 4h6v6"/><path d="M20 4 10 14"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
        "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M19.1 4.9l-1.4 1.4M6.3 17.7l-1.4 1.4"/>',
        "moon": '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/>',
        "play": '<path d="m7 4 12 8-12 8z" fill="currentColor" stroke="none"/>',
    }
    return (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
        + paths[name]
        + "</svg>"
    )


# ---------------------------------------------------------------- hero figure


def hero_svg() -> str:
    """A stylised, disulfide-rich domain cartoon. Decorative, not coordinates."""
    # A smooth pseudo-random backbone trace, deterministic.
    pts = [
        (40, 150), (72, 92), (120, 70), (168, 96), (196, 148), (182, 206),
        (138, 240), (86, 236), (54, 200), (68, 150), (112, 128), (160, 140),
        (188, 182), (170, 228), (124, 206), (104, 164),
    ]
    d = "M %d %d" % pts[0]
    for i in range(1, len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        d += " Q %d %d %d %d" % (x0, y0, (x0 + x1) / 2, (y0 + y1) / 2)
    bonds = [(1, 8), (3, 12), (5, 14), (2, 10), (6, 13)]
    bond_svg = []
    for a, b in bonds:
        ax, ay = pts[a]
        bx, by = pts[b]
        bond_svg.append(f'<line class="ss-bond" x1="{ax}" y1="{ay}" x2="{bx}" y2="{by}"/>')
        bond_svg.append(f'<circle class="ss-node" cx="{ax}" cy="{ay}" r="4"/>')
        bond_svg.append(f'<circle class="ss-node" cx="{bx}" cy="{by}" r="4"/>')
    return f"""<svg viewBox="0 0 240 300" role="img" aria-labelledby="hero-fig-title" class="drift">
  <title id="hero-fig-title">A stylised cartoon of a small, disulfide-rich protein domain: a looping backbone trace crossed by five dashed bonds</title>
  <defs>
    <linearGradient id="chain-grad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="var(--accent)"/>
      <stop offset="100%" stop-color="var(--accent-2)"/>
    </linearGradient>
  </defs>
  <path class="chain" d="{d}" stroke="url(#chain-grad)" stroke-width="9" opacity=".22"/>
  <path class="chain" d="{d}" stroke="url(#chain-grad)" stroke-width="3.2"/>
  {''.join(bond_svg)}
</svg>"""


# ---------------------------------------------------------------- purification figure


def purif_svg(steps) -> str:
    """Six stages across a flow path. Stage i is highlighted by JS via .is-active."""
    n = len(steps)
    w, h = 720, 200
    pad = 34
    gap = (w - 2 * pad) / (n - 1)
    groups = []
    for i, st in enumerate(steps):
        cx = pad + gap * i
        label = e(st["title"])
        inner = _stage_art(i, n)
        groups.append(
            f'<g class="stage-group{" is-active" if i == 0 else ""}" data-stage="{i}" '
            f'transform="translate({cx:.1f} 86)">{inner}'
            f'<text class="stage-label" x="0" y="62" text-anchor="middle">{label}</text></g>'
        )
    pipe = (
        f'<path class="pipe flow" d="M {pad} 86 H {w - pad}" stroke-dasharray="5 7"/>'
    )
    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-labelledby="purif-fig-title" preserveAspectRatio="xMidYMid meet">
  <title id="purif-fig-title">A six-stage purification flow, left to right: harvest, clarify, capture, polish, formulate, characterize. The current stage is highlighted.</title>
  {pipe}
  {''.join(groups)}
</svg>"""


def _stage_art(i: int, n: int) -> str:
    """Tiny schematic per stage. Deliberately generic lab glassware / columns."""
    if i == 0:  # harvest — bioreactor
        return (
            '<rect class="vessel" x="-16" y="-26" width="32" height="44" rx="5"/>'
            '<rect class="liquid" x="-13" y="-8" width="26" height="23" rx="3"/>'
            '<circle class="particle-good" cx="-5" cy="2" r="2.4"/>'
            '<circle class="particle-bad" cx="4" cy="8" r="2.4"/>'
            '<circle class="particle-bad" cx="2" cy="-2" r="2"/>'
            '<path class="pipe" d="M-10 -26 v-6 M10 -26 v-6"/>'
        )
    if i == 1:  # clarify — filter funnel
        return (
            '<path class="vessel" d="M-18 -24 H18 L6 2 V18 H-6 V2 Z"/>'
            '<path class="liquid" d="M-12 -18 H12 L3 0 V12 H-3 V0 Z"/>'
            '<line class="pipe" x1="-18" y1="-8" x2="18" y2="-8" stroke-dasharray="3 3"/>'
            '<circle class="particle-bad" cx="-8" cy="-15" r="2.4"/>'
            '<circle class="particle-bad" cx="7" cy="-13" r="2"/>'
            '<circle class="particle-good" cx="0" cy="8" r="2.4"/>'
        )
    if i == 2:  # capture — column with bound band
        return (
            '<rect class="vessel" x="-12" y="-28" width="24" height="52" rx="4"/>'
            '<rect class="liquid" x="-9" y="-24" width="18" height="44" rx="3"/>'
            '<rect x="-9" y="-16" width="18" height="9" rx="2" class="particle-good"/>'
            '<circle class="particle-bad" cx="-4" cy="10" r="2.2"/>'
            '<circle class="particle-bad" cx="5" cy="16" r="2.2"/>'
        )
    if i == 3:  # polish — column with separated bands
        return (
            '<rect class="vessel" x="-12" y="-28" width="24" height="52" rx="4"/>'
            '<rect class="liquid" x="-9" y="-24" width="18" height="44" rx="3"/>'
            '<rect x="-9" y="-20" width="18" height="6" rx="2" class="particle-bad" opacity=".75"/>'
            '<rect x="-9" y="-6" width="18" height="8" rx="2" class="particle-good"/>'
            '<rect x="-9" y="10" width="18" height="5" rx="2" class="particle-bad" opacity=".5"/>'
        )
    if i == 4:  # formulate — TFF cassette + vial
        return (
            '<rect class="vessel" x="-20" y="-20" width="22" height="38" rx="3"/>'
            '<line class="pipe" x1="-16" y1="-12" x2="-2" y2="-12"/>'
            '<line class="pipe" x1="-16" y1="-2" x2="-2" y2="-2"/>'
            '<line class="pipe" x1="-16" y1="8" x2="-2" y2="8"/>'
            '<rect class="vessel" x="8" y="-6" width="16" height="24" rx="3"/>'
            '<rect class="liquid" x="10" y="2" width="12" height="14" rx="2"/>'
        )
    # characterize — a tiny chromatogram readout
    return (
        '<rect class="vessel" x="-22" y="-22" width="44" height="40" rx="4"/>'
        '<path class="trace-mono" d="M-17 10 C-11 10 -9 -12 -5 -12 C-1 -12 0 10 4 10 '
        'C7 10 8 -4 11 -4 C14 -4 15 10 17 10" stroke-width="2"/>'
        '<line class="axis" x1="-18" y1="12" x2="18" y2="12"/>'
    )


# ---------------------------------------------------------------- chromatogram toy

TOY_W, TOY_H = 560, 300
TOY_PAD_L, TOY_PAD_R, TOY_PAD_T, TOY_PAD_B = 44, 16, 16, 38


def toy_curves(slope: float, charge: float):
    """Illustrative only. A toy mapping from (gradient slope, charge) to peak
    position and width -- NOT a simulation and not anyone's data.

    Mirrored exactly in js/main.js so the static frame and the live frame agree.
    """
    species = [
        # key, relative retention factor, relative width factor, height
        ("mono", 1.00, 1.00, 1.00),
        ("agg", 1.26, 1.18, 0.42),
        ("hcp", 0.68, 1.45, 0.30),
    ]
    out = {}
    for key, rt_f, w_f, hgt in species:
        # higher charge -> binds tighter -> elutes later; steeper gradient -> earlier & sharper
        centre = (0.18 + 0.52 * charge * rt_f) / (0.35 + 0.65 * slope)
        centre = min(max(centre, 0.06), 0.97)
        width = (0.055 + 0.075 * (1 - slope)) * w_f
        out[key] = (centre, width, hgt)
    return out


def toy_path(centre: float, width: float, height: float) -> str:
    """Gaussian peak as an SVG path in plot coordinates."""
    pw = TOY_W - TOY_PAD_L - TOY_PAD_R
    ph = TOY_H - TOY_PAD_T - TOY_PAD_B
    pts = []
    steps = 160
    for i in range(steps + 1):
        t = i / steps
        y = height * math.exp(-((t - centre) ** 2) / (2 * width * width))
        px = TOY_PAD_L + t * pw
        py = TOY_PAD_T + ph - y * ph * 0.82
        pts.append(f"{px:.1f} {py:.1f}")
    return "M " + " L ".join(pts)


def toy_salt_path(slope: float) -> str:
    pw = TOY_W - TOY_PAD_L - TOY_PAD_R
    ph = TOY_H - TOY_PAD_T - TOY_PAD_B
    hold = 0.12
    end = hold + (1 - hold) * (1.05 - 0.75 * slope)
    pts = []
    for i in range(61):
        t = i / 60
        if t <= hold:
            frac = 0.0
        else:
            frac = min((t - hold) / max(end - hold, 1e-6), 1.0)
        px = TOY_PAD_L + t * pw
        py = TOY_PAD_T + ph - frac * ph * 0.9
        pts.append(f"{px:.1f} {py:.1f}")
    return "M " + " L ".join(pts)


def toy_svg(slope: float, charge: float) -> str:
    pw = TOY_W - TOY_PAD_L - TOY_PAD_R
    ph = TOY_H - TOY_PAD_T - TOY_PAD_B
    c = toy_curves(slope, charge)
    grid = []
    for i in range(1, 4):
        y = TOY_PAD_T + ph * i / 4
        grid.append(f'<line class="gridline" x1="{TOY_PAD_L}" y1="{y:.1f}" x2="{TOY_W - TOY_PAD_R}" y2="{y:.1f}"/>')
    return f"""<svg viewBox="0 0 {TOY_W} {TOY_H}" role="img" aria-labelledby="toy-title" aria-describedby="toy-desc toy-readout">
  <title id="toy-title">Illustrative chromatogram</title>
  <desc id="toy-desc">A drawn, illustrative elution profile showing three overlapping peaks — monomer, aggregate and host cell protein — against a rising salt gradient. The shapes come from a toy equation, not from experimental data. The numbers beside the plot describe the current peak positions.</desc>
  {''.join(grid)}
  <path id="trace-salt" class="trace-salt" d="{toy_salt_path(slope)}"/>
  <path id="trace-hcp" class="trace-hcp" d="{toy_path(*c['hcp'])}"/>
  <path id="trace-agg" class="trace-agg" d="{toy_path(*c['agg'])}"/>
  <path id="trace-mono" class="trace-mono" d="{toy_path(*c['mono'])}"/>
  <line class="axis" x1="{TOY_PAD_L}" y1="{TOY_PAD_T}" x2="{TOY_PAD_L}" y2="{TOY_PAD_T + ph}"/>
  <line class="axis" x1="{TOY_PAD_L}" y1="{TOY_PAD_T + ph}" x2="{TOY_W - TOY_PAD_R}" y2="{TOY_PAD_T + ph}"/>
  <text class="axis-label" x="{TOY_PAD_L + pw / 2}" y="{TOY_H - 10}" text-anchor="middle">Column volumes &#8594;</text>
  <text class="axis-label" x="-{TOY_PAD_T + ph / 2}" y="14" text-anchor="middle" transform="rotate(-90)">Signal (arbitrary)</text>
</svg>"""


# ---------------------------------------------------------------- sections


def nav(items) -> str:
    links = "".join(
        f'<a href="#{i}"{" class=\"nav-wide\"" if wide else ""}>{e(t)}</a>'
        for i, t, wide in items
    )
    return links


def render_education(edu) -> str:
    cards = []
    for ed in edu:
        chips = "".join(f'<li class="chip">{e(c)}</li>' for c in ed["coursework"])
        detail = f'<span class="sep">·</span>{e(ed["detail"])}' if ed["detail"] else ""
        cards.append(f"""<article class="card edu-card">
  <h3>{e(ed['degree'])}</h3>
  <p class="job-meta">{e(ed['school'])}<span class="sep">·</span>{e(ed['location'])}{detail}</p>
  <p class="job-meta"><span class="tag-date">{rich(ed['dates'])}</span></p>
  <h4 class="visually-hidden">Coursework</h4>
  <ul class="chips">{chips}</ul>
</article>""")
    return f'<div class="grid-2">{"".join(cards)}</div>'


def render_experience(jobs) -> str:
    items = []
    for j in jobs:
        bullets = "".join(f"<li>{rich(b)}</li>" for b in j["bullets"])
        note = f' <span class="job-note">({e(j["orgNote"])})</span>' if j["orgNote"] else ""
        items.append(f"""<li>
  <div class="job-head"><h3>{e(j['role'])}</h3><span class="tag-date">{rich(j['dates'])}</span></div>
  <p class="job-meta"><strong>{e(j['org'])}</strong>{note}<span class="sep">·</span>{e(j['location'])}</p>
  <ul class="bullets">{bullets}</ul>
</li>""")
    return f'<ol class="timeline">{"".join(items)}</ol>'


def render_projects(projects) -> str:
    cards = []
    for i, p in enumerate(projects):
        featured = " featured" if p["id"] == "vwf" else ""
        status = f'<p><span class="status-pill">{e(p["status"])}</span></p>' if p["status"] else ""
        did = "".join(f"<li>{rich(b)}</li>" for b in p["whatIDid"])
        prog = ""
        if p["inProgress"]:
            lis = "".join(f"<li>{rich(x)}</li>" for x in p["inProgress"])
            prog = f'<div><dt>In progress</dt><dd><ul>{lis}</ul></dd></div>'
        buttons = ""
        if p["buttons"]:
            bs = "".join(
                f'<a class="btn{" btn-primary" if b["primary"] else ""}" href="{e(b["href"])}" '
                f'target="_blank" rel="noopener noreferrer">{e(b["label"])}'
                f'<span class="visually-hidden"> (opens in a new tab)</span>{icon("external")}</a>'
                for b in p["buttons"]
            )
            buttons = f'<div class="card-actions">{bs}</div>'
        dates = f'<span class="sep">·</span>{rich(p["dates"])}' if p["dates"] else ""
        cards.append(f"""<article class="card project{featured}" aria-labelledby="proj-{e(p['id'])}">
  {status}
  <h3 id="proj-{e(p['id'])}">{e(p['title'])}</h3>
  <p class="ctx">{rich(p['context'])}{dates}</p>
  <dl>
    <div><dt>What it is</dt><dd>{rich(p['whatItIs'])}</dd></div>
    <div><dt>What I did</dt><dd><ul>{did}</ul></dd></div>
    {prog}
    <div><dt>What I learned</dt><dd>{rich(p['whatILearned'])}</dd></div>
    <div class="limits-box"><dt>Limits</dt><dd>{rich(p['limits'])}</dd></div>
  </dl>
  {buttons}
</article>""")
    return f'<div class="projects">{"".join(cards)}</div>'


def render_skills(groups, legend, learning) -> str:
    leg = "".join(
        f'<li><span class="lvl lvl-{slug(k)}">{e(k)}</span> <span>{e(v)}</span></li>'
        for k, v in legend.items()
    )
    gs = []
    for g in groups:
        lis = "".join(
            f'<li><span class="nm">{e(it["name"])}</span>'
            f'<span class="lvl lvl-{slug(it["level"])}">{e(it["level"])}</span></li>'
            for it in g["items"]
        )
        gs.append(f'<div class="card"><h3>{e(g["group"])}</h3><ul class="skill-list">{lis}</ul></div>')
    chips = "".join(f'<li class="chip">{e(x)}</li>' for x in learning)
    return f"""<ul class="legend">{leg}</ul>
<div class="skill-groups">{''.join(gs)}</div>
<div class="learning-now">
  <h3>Learning now</h3>
  <ul class="chips">{chips}</ul>
</div>"""


def render_purification(steps) -> str:
    dots = "".join(
        f'<li><button type="button" data-step="{i}" aria-current="{"true" if i == 0 else "false"}">'
        f'<span class="visually-hidden">Step </span>{i + 1}'
        f'<span class="visually-hidden">: {e(s["title"])}</span></button></li>'
        for i, s in enumerate(steps)
    )
    static = "".join(
        f'<li><strong>{e(s["title"])}.</strong> {e(s["text"])}</li>' for s in steps
    )
    return f"""<div class="purif">
  <figure class="purif-figure" id="purif-figure">{purif_svg(steps)}</figure>
  <div class="js-only">
    <div class="purif-controls">
      <button type="button" class="btn btn-primary" id="purif-play" aria-live="off">{icon('play')}<span id="purif-play-label">Play</span></button>
      <ul class="step-dots" id="purif-dots">{dots}</ul>
    </div>
    <div class="purif-caption" id="purif-caption" role="status" aria-live="polite">
      <h3 id="purif-title">{e(steps[0]['title'])}</h3>
      <p id="purif-text">{e(steps[0]['text'])}</p>
    </div>
  </div>
  <ol class="purif-static static-fallback">{static}</ol>
</div>"""


def render_toy(toy) -> str:
    slope, charge = 0.5, 0.5
    c = toy_curves(slope, charge)
    return f"""<div class="card">
  <p><span class="illustrative">{e(toy['label'])}</span></p>
  <div class="toy-grid">
    <figure class="toy-plot">{toy_svg(slope, charge)}
      <figcaption class="toy-note">
        <span class="legend-swatch" style="border-top-color: var(--accent)"></span> monomer &nbsp;
        <span class="legend-swatch" style="border-top-color: var(--accent-2); border-top-style: dashed"></span> aggregate &nbsp;
        <span class="legend-swatch" style="border-top-color: var(--text-faint); border-top-style: dotted"></span> host cell protein &nbsp;
        <span class="legend-swatch" style="border-top-color: var(--border-strong)"></span> salt
      </figcaption>
    </figure>
    <div>
      <div class="controls js-only">
        <div class="control">
          <label for="slope">Gradient slope <span class="val" id="slope-val">medium</span></label>
          <input type="range" id="slope" min="0" max="100" value="{int(slope * 100)}" step="1"
                 aria-describedby="slope-hint">
          <p class="hint" id="slope-hint">Shallow gradients take longer and separate more; steep ones elute everything together.</p>
        </div>
        <div class="control">
          <label for="charge">Net positive charge <span class="val" id="charge-val">medium</span></label>
          <input type="range" id="charge" min="0" max="100" value="{int(charge * 100)}" step="1"
                 aria-describedby="charge-hint">
          <p class="hint" id="charge-hint">On a cation exchanger, more positive charge means tighter binding and later elution.</p>
        </div>
      </div>
      <dl class="readout" id="toy-readout">
        <div><dt>Monomer elutes at</dt><dd id="rt-mono">{c['mono'][0]:.2f} CV</dd></div>
        <div><dt>Aggregate elutes at</dt><dd id="rt-agg">{c['agg'][0]:.2f} CV</dd></div>
        <div><dt>Monomer–aggregate gap</dt><dd id="rt-gap">{c['agg'][0] - c['mono'][0]:.2f} CV</dd></div>
      </dl>
      <p class="toy-note">{e(toy['blurb'])}</p>
    </div>
  </div>
</div>"""


def render_outside(block) -> str:
    """The outside-the-lab section: a real card, with a small film-camera accent."""
    ps = "".join(f"<p>{e(x)}</p>" for x in block["paragraphs"])
    cam = """<svg viewBox="0 0 120 96" role="img" aria-labelledby="cam-title" class="cam">
  <title id="cam-title">A line drawing of a small film camera</title>
  <path class="cam-body" d="M8 26h18l8-10h36l8 10h34a6 6 0 0 1 6 6v46a6 6 0 0 1-6 6H8a6 6 0 0 1-6-6V32a6 6 0 0 1 6-6z"/>
  <circle class="cam-lens" cx="60" cy="56" r="21"/>
  <circle class="cam-lens" cx="60" cy="56" r="12"/>
  <circle class="cam-dot" cx="60" cy="56" r="3.5"/>
  <circle class="cam-dot" cx="99" cy="37" r="3"/>
  <rect class="cam-body" x="14" y="34" width="16" height="7" rx="3"/>
</svg>"""
    return f'''<div class="card outside">
  <div class="outside-art">{cam}</div>
  <div class="outside-text">
    <h3>{e(block["title"])}</h3>
    {ps}
  </div>
</div>'''


def render_lessons(lessons) -> str:
    cards = "".join(
        f'<article class="card lesson"><h3>{e(l["title"])}</h3><p>{e(l["text"])}</p></article>'
        for l in lessons
    )
    return f'<div class="lessons">{cards}</div>'


def jsonld(d) -> str:
    idy = d["identity"]
    data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": idy["name"],
        "url": d["meta"]["siteUrl"],
        "email": "mailto:" + idy["email"],
        "jobTitle": "Bench scientist, protein production and purification",
        "description": d["meta"]["description"],
        "address": {"@type": "PostalAddress", "addressLocality": "Boston", "addressRegion": "MA", "addressCountry": "US"},
        "alumniOf": [
            {"@type": "CollegeOrUniversity", "name": ed["school"]} for ed in d["education"]
        ],
        "knowsAbout": [
            "Protein production", "Protein purification", "Downstream process development", "Chromatography",
            "Monoclonal antibodies", "Bispecific antibodies", "Fc-fusion proteins",
            "VHH / nanobodies", "Analytical development", "Assay development",
            "Protein characterization",
        ],
        "sameAs": [idy["links"]["linkedin"], idy["links"]["github"]],
    }
    return json.dumps(data, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------- page


def build() -> str:
    d = json.loads(CONTENT.read_text(encoding="utf-8"))
    idy = d["identity"]
    L = idy["links"]
    meta = d["meta"]

    nav_items = [
        ("experience", "Experience", False),
        ("projects", "Projects", False),
        ("skills", "Skills", False),
        ("lessons", "Lessons", True),
        ("about", "About", True),
        ("contact", "Contact", False),
    ]

    outside = d["outsideLab"]
    about_ps = "".join(f"<p>{rich(p)}</p>" for p in d["about"]["paragraphs"])

    return f"""<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(meta['title'])}</title>
<meta name="description" content="{e(meta['description'])}">
<link rel="canonical" href="{e(meta['siteUrl'])}">
<meta name="color-scheme" content="light dark">
<meta property="og:type" content="profile">
<meta property="og:title" content="{e(meta['title'])}">
<meta property="og:description" content="{e(meta['description'])}">
<meta property="og:url" content="{e(meta['siteUrl'])}">
<meta name="twitter:card" content="summary">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Ctext y='25' x='3' font-size='24'%3E%F0%9F%A7%AC%3C/text%3E%3C/svg%3E">
<link rel="stylesheet" href="css/style.css">
<script>document.documentElement.className='js';(function(){{try{{var t=localStorage.getItem('theme');if(t){{document.documentElement.dataset.theme=t;}}}}catch(e){{}}}})();</script>
<script type="application/ld+json">
{jsonld(d)}
</script>
</head>
<body>
<a class="skip-link" href="#main">Skip to main content</a>

<header class="site-header">
  <div class="wrap">
    <a class="brand" href="#top"><span class="brand-mark">◦</span> Bhuvanesh Karthik</a>
    <nav class="site-nav" aria-label="Sections">
      {nav(nav_items)}
      <button type="button" class="theme-toggle" id="theme-toggle" aria-pressed="false">
        <span id="theme-icon">{icon('moon')}</span>
        <span id="theme-label">Dark</span>
        <span class="visually-hidden"> theme</span>
      </button>
    </nav>
  </div>
</header>

<main id="main">

<section class="hero" id="top" aria-labelledby="name">
  <div class="wrap hero-grid">
    <div>
      <p class="seeking"><span class="dot"></span> {e(idy["availability"])}</p>
      <h1 id="name">{e(idy['name'])}</h1>
      <p class="tagline">{e(idy['tagline'])}</p>
      <p class="hero-loc">{e(idy['location'])}</p>
      <p class="positioning">{rich(idy['positioning'])}</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="mailto:{e(idy['email'])}">{icon('mail')}Email me</a>
        {resume_btn(L["resume"])}
        <a class="btn" href="{e(L['linkedin'])}" target="_blank" rel="noopener noreferrer">{icon('linkedin')}LinkedIn<span class="visually-hidden"> (opens in a new tab)</span></a>
        <a class="btn" href="{e(L['github'])}" target="_blank" rel="noopener noreferrer">{icon('github')}GitHub<span class="visually-hidden"> (opens in a new tab)</span></a>
      </div>
    </div>
    <figure class="hero-figure">
      {hero_svg()}
      <figcaption>{e(idy['heroNote'])}</figcaption>
    </figure>
  </div>
</section>

<section id="experience" aria-labelledby="experience-h">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">Where I've worked</p>
      <h2 id="experience-h">Experience</h2>
      <p>Bench roles across biotech and a CDMO. Nothing here includes company data, figures, or program names.</p>
    </div>
    {render_experience(d['experience'])}
    <div class="section-head" style="margin-top:3rem">
      <p class="eyebrow">Where I studied</p>
      <h2 id="education-h">Education</h2>
    </div>
    {render_education(d['education'])}
  </div>
</section>

<section id="projects" aria-labelledby="projects-h">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">What I've built and tried</p>
      <h2 id="projects-h">Projects</h2>
      <p>Each one says what it is, what I did, what I learned, and — the part that matters most — where it stops.</p>
    </div>
    {render_projects(d['projects'])}
  </div>
</section>

<section id="skills" aria-labelledby="skills-h">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">What I can actually do</p>
      <h2 id="skills-h">Skills &amp; tools</h2>
      <p>Tagged by honest depth rather than listed flat, so you know what you would be getting.</p>
    </div>
    {render_skills(d['skills'], d['skillsLegend'], d['learningNow'])}
  </div>
</section>

<section id="purification" aria-labelledby="purif-h">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">Illustrative</p>
      <h2 id="purif-h">Protein purification in 60 seconds</h2>
      <p>The shape of a downstream campaign, one sentence per step. Generic — not any particular molecule or process.</p>
    </div>
    {render_purification(d['purificationSteps'])}
  </div>
</section>

<section id="chromatogram" aria-labelledby="toy-h">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">Illustrative</p>
      <h2 id="toy-h">{e(d['chromatogramToy']['title'])}</h2>
      <p>Move the sliders and watch the peaks move. Drawn from a toy equation to build intuition — it is not a simulation and it is not my data.</p>
    </div>
    {render_toy(d['chromatogramToy'])}
  </div>
</section>

<section id="lessons" aria-labelledby="lessons-h">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">What the bench taught me</p>
      <h2 id="lessons-h">Lab notebook lessons</h2>
    </div>
    {render_lessons(d['lessons'])}
  </div>
</section>

<section id="about" aria-labelledby="about-h">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">A bit more</p>
      <h2 id="about-h">About</h2>
    </div>
    <div class="about">{about_ps}</div>
    <div style="margin-top:2rem">
      {render_outside(outside)}
    </div>
  </div>
</section>

<section id="contact" aria-labelledby="contact-h">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">Say hello</p>
      <h2 id="contact-h">Contact</h2>
      <p>I'm finishing my M.S. in December 2026 and looking for roles in downstream and process development, analytical and assay development, or protein sciences. Email is the surest way to reach me.</p>
    </div>
    <div class="contact-links">
      <a class="btn btn-primary" href="mailto:{e(idy['email'])}">{icon('mail')}{e(idy['email'])}</a>
      <a class="btn" href="{e(L['linkedin'])}" target="_blank" rel="noopener noreferrer">{icon('linkedin')}LinkedIn<span class="visually-hidden"> (opens in a new tab)</span></a>
      <a class="btn" href="{e(L['github'])}" target="_blank" rel="noopener noreferrer">{icon('github')}GitHub<span class="visually-hidden"> (opens in a new tab)</span></a>
      {resume_btn(L["resume"])}
    </div>
  </div>
</section>

</main>

<footer class="site-footer">
  <div class="wrap">
    <p>© <span id="year">2026</span> {e(idy['name'])}. Built by hand — no trackers, no cookies.</p>
    <p>Content lives in <code>content/content.json</code>.</p>
  </div>
</footer>

<script src="js/main.js" defer></script>
</body>
</html>
"""


if __name__ == "__main__":
    OUTDIR.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size:,} bytes)")
