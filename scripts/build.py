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
    return html.escape(str(s), quote=True)


CONFIRM_RE = re.compile(r"\[CONFIRM:?([^\]]*)\]")


def rich(s: str) -> str:
    """Escape, and make any [CONFIRM: ...] marker visible rather than silent."""
    out = e(s)
    return CONFIRM_RE.sub(lambda m: '<mark class="confirm">[CONFIRM:%s]</mark>' % e(m.group(1)), out)


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def icon(name: str) -> str:
    """Small UI glyphs (buttons, nav). Line drawings live in draw()."""
    paths = {
        "mail": '<path d="M3 5.5h18v13H3z"/><path d="m3 6.5 9 6.5 9-6.5"/>',
        "linkedin": '<path d="M4.5 9.5v10M4.5 5.5v.01M10.5 19.5v-10M10.5 13.2a3.3 3.3 0 0 1 6.6 0v6.3"/>',
        "github": '<path d="M9.2 19.3c-3.6 1.1-3.6-2.2-5-2.6m10 4.3v-3.3a2.9 2.9 0 0 0-.8-2.2c2.7-.3 5.5-1.3 5.5-5.9a4.6 4.6 0 0 0-1.3-3.2 4.3 4.3 0 0 0-.1-3.2s-1 -.3-3.4 1.3a11.6 11.6 0 0 0-6 0C5.7 2.9 4.7 3.2 4.7 3.2a4.3 4.3 0 0 0-.1 3.2A4.6 4.6 0 0 0 3.3 9.6c0 4.6 2.8 5.6 5.5 5.9a2.9 2.9 0 0 0-.8 2.2v3.3"/>',
        "download": '<path d="M12 3.5v11m0 0 4-4m-4 4-4-4"/><path d="M4 16.5v2.5a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2.5"/>',
        "external": '<path d="M14 4h6v6"/><path d="M20 4 10.5 13.5"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
        "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M19.1 4.9l-1.4 1.4M6.3 17.7l-1.4 1.4"/>',
        "moon": '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/>',
        "play": '<path d="m7.5 4.5 11 7.5-11 7.5z"/>',
    }
    return (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
        + paths[name] + "</svg>"
    )


# ---------------------------------------------------------------- line drawings
# Hand-plotted coral line art, in the spirit of the reference layout.


def helix(big: bool = False) -> str:
    """A DNA double helix: two sine strands with rungs between them."""
    w, h = 220, 340
    cx, amp = w / 2, 62
    turns = 2.6
    def strand(phase: float) -> str:
        pts = []
        for i in range(81):
            t = i / 80
            y = 18 + t * (h - 36)
            x = cx + amp * math.sin(t * turns * 2 * math.pi + phase)
            pts.append(f"{x:.1f} {y:.1f}")
        return "M " + " L ".join(pts)
    rungs = []
    for i in range(1, 26):
        t = i / 26
        y = 18 + t * (h - 36)
        x1 = cx + amp * math.sin(t * turns * 2 * math.pi)
        x2 = cx + amp * math.sin(t * turns * 2 * math.pi + math.pi)
        if abs(x1 - x2) < 13:
            continue
        rungs.append(f'<line class="ln ln-thin" x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}"/>')
        rungs.append(f'<circle class="dot" cx="{x1:.1f}" cy="{y:.1f}" r="2.6"/>')
        rungs.append(f'<circle class="dot" cx="{x2:.1f}" cy="{y:.1f}" r="2.6"/>')
    cls = ' class="draw helix-sway"' if big else ' class="draw"'
    return f"""<svg viewBox="0 0 {w} {h}"{cls} role="img" aria-labelledby="helix-title{'-big' if big else ''}">
  <title id="helix-title{'-big' if big else ''}">A line drawing of a DNA double helix</title>
  {''.join(rungs)}
  <path class="ln" d="{strand(0)}"/>
  <path class="ln" d="{strand(math.pi)}"/>
</svg>"""


DRAWINGS = {
    "microscope": ('A line drawing of a microscope', """
  <path class="ln" d="M36 98h56"/>
  <path class="ln" d="M48 98c0-6 4-10 10-10h8c6 0 10 4 10 10"/>
  <path class="ln" d="M62 88V74"/>
  <path class="ln" d="M40 74h44"/>
  <path class="soft" d="M54 67h16v7H54z"/>
  <path class="ln ln-thin" d="M54 67h16v7H54z"/>
  <path class="ln" d="M84 74c10-14 6-34-10-40"/>
  <path class="ln" d="M52 34h18v24H52z"/>
  <path class="ln" d="M56 58v6h10v-6"/>
  <path class="ln" d="M55 34l6-16h10l-6 16"/>
  <circle class="ln ln-thin" cx="80" cy="56" r="4"/>
"""),
    "flask": ('A line drawing of a conical flask', """
  <path class="ln" d="M54 16h20v24l20 44a8 8 0 0 1-7 12H41a8 8 0 0 1-7-12l20-44z"/>
  <path class="soft" d="M45 64h38l10 22a6 6 0 0 1-5 9H40a6 6 0 0 1-5-9z"/>
  <path class="ln" d="M45 64h38"/>
  <circle class="dot" cx="54" cy="80" r="3"/>
  <circle class="dot" cx="70" cy="86" r="2.5"/>
  <circle class="dot" cx="62" cy="74" r="2"/>
  <path class="ln ln-thin" d="M50 16h28"/>
"""),
    "column": ('A line drawing of a chromatography column with separated bands', """
  <rect class="ln" x="46" y="18" width="36" height="76" rx="6"/>
  <path class="ln ln-thin" d="M58 18V8h12v10"/>
  <path class="ln ln-thin" d="M64 94v10"/>
  <rect class="soft" x="50" y="28" width="28" height="14" rx="4"/>
  <rect class="soft" x="50" y="50" width="28" height="10" rx="4"/>
  <path class="ln ln-thin" d="M50 28h28M50 42h28M50 50h28M50 60h28M50 72h28"/>
  <circle class="dot" cx="64" cy="35" r="3"/>
  <circle class="dot" cx="58" cy="55" r="2.5"/>
  <circle class="dot" cx="70" cy="55" r="2.5"/>
"""),
    "bioreactor": ('A line drawing of a stirred bioreactor vessel', """
  <rect class="ln" x="34" y="26" width="60" height="68" rx="10"/>
  <path class="soft" d="M39 58h50v30a6 6 0 0 1-6 6H45a6 6 0 0 1-6-6z"/>
  <path class="ln" d="M39 58h50"/>
  <path class="ln ln-thin" d="M64 26V12"/>
  <path class="ln ln-thin" d="M50 12h28"/>
  <path class="ln" d="M64 32v48"/>
  <path class="ln" d="M52 70h24M52 80h24"/>
  <circle class="dot" cx="48" cy="68" r="2.5"/>
  <circle class="dot" cx="80" cy="76" r="2.5"/>
"""),
    "gel": ('A line drawing of an SDS-PAGE gel with lanes and bands', """
  <rect class="ln" x="26" y="16" width="76" height="86" rx="6"/>
  <path class="ln ln-thin" d="M45 16v86M64 16v86M83 16v86"/>
  <rect class="dot" x="31" y="34" width="9" height="5" rx="2"/>
  <rect class="dot" x="50" y="36" width="9" height="5" rx="2"/>
  <rect class="dot" x="69" y="35" width="9" height="5" rx="2"/>
  <rect class="dot" x="88" y="35" width="9" height="5" rx="2"/>
  <rect class="dot" x="31" y="58" width="9" height="4" rx="2"/>
  <rect class="dot" x="50" y="59" width="9" height="4" rx="2"/>
  <rect class="dot" x="69" y="58" width="9" height="4" rx="2"/>
  <rect class="dot" x="88" y="59" width="9" height="4" rx="2"/>
"""),
    "tubes": ('A line drawing of three test tubes holding different volumes of liquid', """
  <path class="ln" d="M26 22v52a9 9 0 0 0 18 0V22"/>
  <path class="ln" d="M21 22h28"/>
  <path class="soft" d="M29 50h12v24a6 6 0 0 1-12 0z"/>
  <path class="ln" d="M55 22v52a9 9 0 0 0 18 0V22"/>
  <path class="ln" d="M50 22h28"/>
  <path class="soft" d="M58 42h12v32a6 6 0 0 1-12 0z"/>
  <path class="ln" d="M84 22v52a9 9 0 0 0 18 0V22"/>
  <path class="ln" d="M79 22h28"/>
  <path class="soft" d="M87 58h12v16a6 6 0 0 1-12 0z"/>
  <circle class="dot" cx="35" cy="62" r="2.6"/>
  <circle class="dot" cx="64" cy="54" r="2.6"/>
  <circle class="dot" cx="93" cy="66" r="2.3"/>
"""),
    "camera": ('A line drawing of a film camera', """
  <path class="ln" d="M20 38h18l7-10h38l7 10h18a6 6 0 0 1 6 6v42a6 6 0 0 1-6 6H20a6 6 0 0 1-6-6V44a6 6 0 0 1 6-6z"/>
  <circle class="ln" cx="64" cy="64" r="20"/>
  <circle class="ln ln-thin" cx="64" cy="64" r="11"/>
  <circle class="dot" cx="64" cy="64" r="3.5"/>
  <circle class="dot" cx="100" cy="48" r="3"/>
  <rect class="ln ln-thin" x="24" y="44" width="14" height="6" rx="3"/>
"""),
}


def draw(name: str, cls: str = "draw spot") -> str:
    title, body = DRAWINGS[name]
    uid = f"draw-{name}"
    return f"""<svg viewBox="0 0 128 112" class="{cls}" role="img" aria-labelledby="{uid}">
  <title id="{uid}">{e(title)}</title>{body}</svg>"""


def wave(into_band: bool = False) -> str:
    """The soft divider between a tinted band and the page."""
    cls = "wave wave-into-band" if into_band else "wave"
    return (f'<svg class="{cls}" viewBox="0 0 1440 70" preserveAspectRatio="none" aria-hidden="true" focusable="false">'
            '<path d="M0 44c180-38 340-38 520-6 180 32 340 40 520 12 160-25 290-33 400-22v36H0z"/></svg>')


# ---------------------------------------------------------------- flow figure


def flow_svg(steps) -> str:
    n = len(steps)
    w, h = 760, 190
    pad = 44
    gap = (w - 2 * pad) / (n - 1)
    groups = []
    for i, st in enumerate(steps):
        cx = pad + gap * i
        groups.append(
            f'<g class="stage-group{" is-active" if i == 0 else ""}" data-stage="{i}" '
            f'transform="translate({cx:.1f} 84)">{_stage_art(i)}'
            f'<text class="stage-label" x="0" y="60" text-anchor="middle">{e(st["title"])}</text></g>'
        )
    return f"""<svg viewBox="0 0 {w} {h}" role="img" aria-labelledby="flow-title" preserveAspectRatio="xMidYMid meet">
  <title id="flow-title">A six stage purification flow from left to right: harvest, clarify, capture, polish, formulate, characterize. The current stage is highlighted.</title>
  <path class="pipe flowline" d="M {pad} 84 H {w - pad}"/>
  {''.join(groups)}
</svg>"""


def _stage_art(i: int) -> str:
    if i == 0:
        return ('<rect class="vessel" x="-17" y="-28" width="34" height="48" rx="6"/>'
                '<rect class="liquid" x="-13" y="-8" width="26" height="24" rx="4"/>'
                '<circle class="good" cx="-5" cy="2" r="2.6"/><circle class="bad" cx="4" cy="9" r="2.6"/>'
                '<circle class="bad" cx="2" cy="-2" r="2.2"/><path class="pipe" d="M-9 -28v-7M9 -28v-7"/>')
    if i == 1:
        return ('<path class="vessel" d="M-19 -26h38L7 2v18H-7V2z"/>'
                '<path class="liquid" d="M-12 -18h24L4 0v13H-4V0z"/>'
                '<line class="pipe" x1="-19" y1="-9" x2="19" y2="-9" stroke-dasharray="3 3"/>'
                '<circle class="bad" cx="-8" cy="-16" r="2.6"/><circle class="bad" cx="8" cy="-14" r="2.2"/>'
                '<circle class="good" cx="0" cy="9" r="2.6"/>')
    if i == 2:
        return ('<rect class="vessel" x="-13" y="-30" width="26" height="56" rx="5"/>'
                '<rect class="liquid" x="-9" y="-26" width="18" height="48" rx="4"/>'
                '<rect class="good" x="-9" y="-17" width="18" height="10" rx="3"/>'
                '<circle class="bad" cx="-4" cy="11" r="2.4"/><circle class="bad" cx="5" cy="17" r="2.4"/>')
    if i == 3:
        return ('<rect class="vessel" x="-13" y="-30" width="26" height="56" rx="5"/>'
                '<rect class="liquid" x="-9" y="-26" width="18" height="48" rx="4"/>'
                '<rect class="bad" x="-9" y="-21" width="18" height="6" rx="3"/>'
                '<rect class="good" x="-9" y="-6" width="18" height="9" rx="3"/>'
                '<rect class="bad" x="-9" y="11" width="18" height="5" rx="2"/>')
    if i == 4:
        return ('<rect class="vessel" x="-22" y="-21" width="23" height="40" rx="4"/>'
                '<path class="pipe" d="M-18 -12h15M-18 -1h15M-18 10h15"/>'
                '<rect class="vessel" x="8" y="-7" width="17" height="26" rx="4"/>'
                '<rect class="liquid" x="11" y="2" width="11" height="14" rx="3"/>')
    return ('<rect class="vessel" x="-24" y="-24" width="48" height="43" rx="5"/>'
            '<path d="M-18 11C-12 11 -10 -13 -6 -13 -2 -13 -1 11 3 11 6 11 7 -4 10 -4 13 -4 14 11 18 11" '
            'fill="none" stroke="var(--coral)" stroke-width="2.2" stroke-linecap="round"/>'
            '<line class="axis" x1="-19" y1="13" x2="19" y2="13"/>')


# ---------------------------------------------------------------- chromatogram toy

TOY_W, TOY_H = 580, 310
PAD_L, PAD_R, PAD_T, PAD_B = 46, 18, 18, 40


def toy_curves(slope: float, charge: float):
    """Illustrative only: a toy mapping from (gradient slope, charge) to peak
    position and width. Not a simulation, not anyone's data.
    Mirrored exactly in docs/js/main.js so the static and live frames agree."""
    species = [("mono", 1.00, 1.00, 1.00), ("agg", 1.26, 1.18, 0.42), ("hcp", 0.68, 1.45, 0.30)]
    out = {}
    for key, rt_f, w_f, hgt in species:
        centre = (0.18 + 0.52 * charge * rt_f) / (0.35 + 0.65 * slope)
        centre = min(max(centre, 0.06), 0.97)
        out[key] = (centre, (0.055 + 0.075 * (1 - slope)) * w_f, hgt)
    return out


def toy_path(centre: float, width: float, height: float) -> str:
    pw, ph = TOY_W - PAD_L - PAD_R, TOY_H - PAD_T - PAD_B
    pts = []
    for i in range(161):
        t = i / 160
        y = height * math.exp(-((t - centre) ** 2) / (2 * width * width))
        pts.append(f"{PAD_L + t * pw:.1f} {PAD_T + ph - y * ph * 0.82:.1f}")
    return "M " + " L ".join(pts)


def toy_salt_path(slope: float) -> str:
    pw, ph = TOY_W - PAD_L - PAD_R, TOY_H - PAD_T - PAD_B
    hold = 0.12
    end = hold + (1 - hold) * (1.05 - 0.75 * slope)
    pts = []
    for i in range(61):
        t = i / 60
        frac = 0.0 if t <= hold else min((t - hold) / max(end - hold, 1e-6), 1.0)
        pts.append(f"{PAD_L + t * pw:.1f} {PAD_T + ph - frac * ph * 0.9:.1f}")
    return "M " + " L ".join(pts)


def toy_svg(slope: float, charge: float) -> str:
    pw, ph = TOY_W - PAD_L - PAD_R, TOY_H - PAD_T - PAD_B
    c = toy_curves(slope, charge)
    grid = "".join(
        f'<line class="gridline" x1="{PAD_L}" y1="{PAD_T + ph * i / 4:.1f}" '
        f'x2="{TOY_W - PAD_R}" y2="{PAD_T + ph * i / 4:.1f}"/>' for i in range(1, 4)
    )
    return f"""<svg viewBox="0 0 {TOY_W} {TOY_H}" role="img" aria-labelledby="toy-title" aria-describedby="toy-desc toy-readout">
  <title id="toy-title">Illustrative chromatogram</title>
  <desc id="toy-desc">A drawn elution profile with three overlapping peaks, monomer, aggregate and host cell protein, against a rising salt gradient. The shapes come from a toy equation rather than experimental data. The figures beside the plot give the current peak positions.</desc>
  {grid}
  <path id="trace-salt" class="trace-salt" d="{toy_salt_path(slope)}"/>
  <path id="trace-hcp" class="trace-hcp" d="{toy_path(*c['hcp'])}"/>
  <path id="trace-agg" class="trace-agg" d="{toy_path(*c['agg'])}"/>
  <path id="trace-mono" class="trace-mono" d="{toy_path(*c['mono'])}"/>
  <line class="axis" x1="{PAD_L}" y1="{PAD_T}" x2="{PAD_L}" y2="{PAD_T + ph}"/>
  <line class="axis" x1="{PAD_L}" y1="{PAD_T + ph}" x2="{TOY_W - PAD_R}" y2="{PAD_T + ph}"/>
  <text class="axis-label" x="{PAD_L + pw / 2}" y="{TOY_H - 12}" text-anchor="middle">Column volumes</text>
  <text class="axis-label" x="-{PAD_T + ph / 2}" y="15" text-anchor="middle" transform="rotate(-90)">Signal (arbitrary)</text>
</svg>"""


# ---------------------------------------------------------------- sections


def render_education(edu) -> str:
    cards = []
    for ed in edu:
        chips = "".join(f'<li class="chip">{e(c)}</li>' for c in ed["coursework"])
        detail = f'<span class="sep">/</span>{e(ed["detail"])}' if ed["detail"] else ""
        cards.append(f"""<article class="card edu-card">
  <h3>{e(ed['degree'])}</h3>
  <p class="job-meta"><strong>{e(ed['school'])}</strong><span class="sep">/</span>{e(ed['location'])}{detail}</p>
  <p><span class="date-tag">{rich(ed['dates'])}</span></p>
  <h4 class="visually-hidden">Coursework</h4>
  <ul class="chips">{chips}</ul>
</article>""")
    return f'<div class="grid-2">{"".join(cards)}</div>'


def render_experience(jobs) -> str:
    items = []
    for j in jobs:
        bullets = "".join(f"<li>{rich(b)}</li>" for b in j["bullets"])
        note = f' ({e(j["orgNote"])})' if j["orgNote"] else ""
        items.append(f"""<li>
  <div class="job-head"><h3>{e(j['role'])}</h3><span class="date-tag">{rich(j['dates'])}</span></div>
  <p class="job-meta"><strong>{e(j['org'])}</strong>{note}<span class="sep">/</span>{e(j['location'])}</p>
  <ul class="bullets">{bullets}</ul>
</li>""")
    return f'<ol class="timeline">{"".join(items)}</ol>'


def render_projects(projects) -> str:
    cards = []
    for p in projects:
        featured = " featured" if p["id"] == "vwf" else ""
        art = draw(p["icon"]) if p["icon"] in DRAWINGS else helix()
        status = f'<p><span class="status-pill">{e(p["status"])}</span></p>' if p["status"] else ""
        did = "".join(f"<li>{rich(b)}</li>" for b in p["whatIDid"])
        prog = ""
        if p["inProgress"]:
            lis = "".join(f"<li>{rich(x)}</li>" for x in p["inProgress"])
            prog = f'<div><dt>In progress</dt><dd><ul class="bullets">{lis}</ul></dd></div>'
        buttons = ""
        if p["buttons"]:
            bs = "".join(
                f'<a class="btn{" btn-primary" if b["primary"] else ""}" href="{e(b["href"])}" '
                f'target="_blank" rel="noopener noreferrer">{e(b["label"])}'
                f'<span class="visually-hidden"> (opens in a new tab)</span>{icon("external")}</a>'
                for b in p["buttons"]
            )
            buttons = f'<div class="card-actions"><div class="btn-row">{bs}</div></div>'
        dates = f'<span class="sep">/</span>{rich(p["dates"])}' if p["dates"] else ""
        cards.append(f"""<article class="card project{featured}" aria-labelledby="proj-{e(p['id'])}">
  {art}
  <div>
    {status}
    <h3 id="proj-{e(p['id'])}">{e(p['title'])}</h3>
    <p class="ctx">{rich(p['context'])}{dates}</p>
    <dl>
      <div><dt>What it is</dt><dd>{rich(p['whatItIs'])}</dd></div>
      <div><dt>What I did</dt><dd><ul class="bullets">{did}</ul></dd></div>
      {prog}
      <div><dt>What I learned</dt><dd>{rich(p['whatILearned'])}</dd></div>
      <div class="limits"><dt>Limits</dt><dd>{rich(p['limits'])}</dd></div>
    </dl>
    {buttons}
  </div>
</article>""")
    return f'<div class="projects">{"".join(cards)}</div>'


def render_skills(groups, legend, learning) -> str:
    leg = "".join(
        f'<li><span class="lvl lvl-{slug(k)}">{e(k)}</span><span>{e(v)}</span></li>'
        for k, v in legend.items()
    )
    gs = "".join(
        '<div><h3>{}</h3><ul class="skill-list">{}</ul></div>'.format(
            e(g["group"]),
            "".join(f'<li><span>{e(it["name"])}</span>'
                    f'<span class="lvl lvl-{slug(it["level"])}">{e(it["level"])}</span></li>'
                    for it in g["items"]),
        ) for g in groups
    )
    chips = "".join(f'<li class="chip">{e(x)}</li>' for x in learning)
    return f"""<ul class="legend">{leg}</ul>
<div class="skill-groups">{gs}</div>
<div class="learning-now"><h3>Learning now</h3><ul class="chips">{chips}</ul></div>"""


def render_flow(steps) -> str:
    cards = "".join(
        f'<div class="num-item{" is-active" if i == 0 else ""}" data-step="{i}">'
        f'<div class="num-badge">{i + 1}</div><h3>{e(s["title"])}</h3><p>{e(s["text"])}</p></div>'
        for i, s in enumerate(steps)
    )
    return f"""<figure class="flow-figure" id="flow-figure">{flow_svg(steps)}</figure>
<div class="flow-controls js-only">
  <button type="button" class="btn btn-primary" id="flow-play">{icon('play')}<span id="flow-play-label">Play</span></button>
  <p class="visually-hidden" id="flow-status" role="status" aria-live="polite"></p>
</div>
<div class="numbered" id="flow-steps">{cards}</div>"""


def render_toy(toy) -> str:
    slope, charge = 0.5, 0.5
    c = toy_curves(slope, charge)
    return f"""<p><span class="illustrative">{e(toy['label'])}</span></p>
<div class="toy-grid">
  <figure class="toy-plot">{toy_svg(slope, charge)}
    <figcaption class="key">
      <span class="swatch" style="border-top-color: var(--coral)"></span> monomer &nbsp;
      <span class="swatch" style="border-top-color: var(--deep-soft); border-top-style: dashed"></span> aggregate &nbsp;
      <span class="swatch" style="border-top-color: var(--line-strong); border-top-style: dotted"></span> host cell protein &nbsp;
      <span class="swatch" style="border-top-color: var(--line-strong)"></span> salt
    </figcaption>
  </figure>
  <div>
    <div class="controls js-only">
      <div class="control">
        <label for="slope">Gradient slope <span class="val" id="slope-val">medium</span></label>
        <input type="range" id="slope" min="0" max="100" value="{int(slope * 100)}" step="1" aria-describedby="slope-hint">
        <p class="hint" id="slope-hint">Shallow gradients take longer and separate more. Steep ones bring everything off together.</p>
      </div>
      <div class="control">
        <label for="charge">Net positive charge <span class="val" id="charge-val">medium</span></label>
        <input type="range" id="charge" min="0" max="100" value="{int(charge * 100)}" step="1" aria-describedby="charge-hint">
        <p class="hint" id="charge-hint">On a cation exchanger, more positive charge means tighter binding and later elution.</p>
      </div>
    </div>
    <dl class="readout" id="toy-readout">
      <div><dt>Monomer elutes at</dt><dd id="rt-mono">{c['mono'][0]:.2f} CV</dd></div>
      <div><dt>Aggregate elutes at</dt><dd id="rt-agg">{c['agg'][0]:.2f} CV</dd></div>
      <div><dt>Gap between them</dt><dd id="rt-gap">{c['agg'][0] - c['mono'][0]:.2f} CV</dd></div>
    </dl>
    <p>{e(toy['blurb'])}</p>
  </div>
</div>"""


def render_lessons(lessons) -> str:
    items = "".join(
        f'<div class="lesson"><div class="num-badge">{i + 1}</div>'
        f'<div><h3>{e(l["title"])}</h3><p>{e(l["text"])}</p></div></div>'
        for i, l in enumerate(lessons)
    )
    return f'<div class="lessons">{items}</div>'


def jsonld(d) -> str:
    idy, L = d["identity"], d["identity"]["links"]
    data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": idy["name"],
        "url": d["meta"]["siteUrl"],
        "email": "mailto:" + idy["email"],
        "jobTitle": "Bench scientist, protein production and purification",
        "description": d["meta"]["description"],
        "address": {"@type": "PostalAddress", "addressLocality": "Boston",
                    "addressRegion": "MA", "addressCountry": "US"},
        "alumniOf": [{"@type": "CollegeOrUniversity", "name": ed["school"]} for ed in d["education"]],
        "knowsAbout": [
            "Protein production", "Protein purification", "Downstream process development",
            "Chromatography", "Monoclonal antibodies", "Bispecific antibodies",
            "Fc-fusion proteins", "VHH / nanobodies", "Analytical development",
            "Assay development", "Protein characterization",
        ],
        "sameAs": [L["linkedin"], L["github"]],
    }
    return json.dumps(data, indent=2, ensure_ascii=False)


def resume_btn(href: str, primary: bool = False) -> str:
    """Checked at build time so the page never requests a file that isn't there."""
    cls = "btn btn-primary" if primary else "btn"
    if (OUTDIR / href).exists():
        return f'<a class="{cls}" href="{e(href)}" download>{icon("download")}Resume</a>'
    return (f'<a class="{cls} resume-missing" href="{e(href)}" role="button" aria-disabled="true" '
            f'title="Resume PDF not uploaded yet, please email me for a copy">'
            f'{icon("download")}Resume on request</a>')


# ---------------------------------------------------------------- page


def build() -> str:
    d = json.loads(CONTENT.read_text(encoding="utf-8"))
    idy, L, meta = d["identity"], d["identity"]["links"], d["meta"]
    outside = d["outsideLab"]

    nav = "".join(
        f'<a href="#{i}"{" class=\"nav-wide\"" if wide else ""}>{e(t)}</a>'
        for i, t, wide in [
            ("experience", "Experience", False), ("projects", "Projects", False),
            ("skills", "Skills", False), ("purification", "Purification", True),
            ("lessons", "Lessons", True), ("about", "About", True), ("contact", "Contact", False),
        ]
    )
    ticks = "".join(f"<li>{rich(x)}</li>" for x in idy["heroPoints"])
    about_ps = "".join(f"<p>{rich(p)}</p>" for p in d["about"]["paragraphs"])
    outside_ps = "".join(f"<p>{e(p)}</p>" for p in outside["paragraphs"])

    mark = ('<svg viewBox="0 0 24 24" fill="none" stroke="var(--coral)" stroke-width="2" '
            'stroke-linecap="round" aria-hidden="true" focusable="false">'
            '<path d="M6 3c0 6 12 6 12 12M18 3c0 6-12 6-12 12M6 21h12M6 3h12"/></svg>')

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
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23c74524' stroke-width='2.5' stroke-linecap='round'%3E%3Cpath d='M6 3c0 6 12 6 12 12M18 3c0 6-12 6-12 12M6 21h12M6 3h12'/%3E%3C/svg%3E">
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
    <a class="brand" href="#top">{mark}Bhuvanesh Karthik</a>
    <nav class="site-nav" aria-label="Sections">
      {nav}
      <button type="button" class="theme-toggle" id="theme-toggle" aria-pressed="false">
        <span id="theme-icon">{icon('moon')}</span><span id="theme-label">Dark</span>
        <span class="visually-hidden"> theme</span>
      </button>
    </nav>
  </div>
</header>

<main id="main">

<section class="hero" id="top" aria-labelledby="name">
  <div class="wrap hero-grid">
    <div>
      <p class="pill-note"><span class="dot"></span>{e(idy['availability'])}</p>
      <h1 id="name">{e(idy['name'])}</h1>
      <p class="tagline">{e(idy['tagline'])}</p>
      <p class="loc">{e(idy['location'])}</p>
      <p class="lede">{rich(idy['positioning'])}</p>
      <ul class="ticks">{ticks}</ul>
      <div class="btn-row">
        <a class="btn btn-primary" href="mailto:{e(idy['email'])}">{icon('mail')}Email me</a>
        {resume_btn(L['resume'])}
        <a class="btn" href="{e(L['linkedin'])}" target="_blank" rel="noopener noreferrer">{icon('linkedin')}LinkedIn<span class="visually-hidden"> (opens in a new tab)</span></a>
        <a class="btn" href="{e(L['github'])}" target="_blank" rel="noopener noreferrer">{icon('github')}GitHub<span class="visually-hidden"> (opens in a new tab)</span></a>
      </div>
    </div>
    <figure class="hero-figure">
      {helix(big=True)}
      <figcaption>{e(idy['heroNote'])}</figcaption>
    </figure>
  </div>
</section>
{wave()}

<section id="purification" aria-labelledby="purif-h">
  <div class="wrap">
    <div class="split" style="margin-bottom:3rem">
      <div class="split-art">{draw('tubes', 'draw')}</div>
      <div>
        <p class="eyebrow">Illustrative</p>
        <h2 id="purif-h">Protein purification in 60 seconds</h2>
        <p>The shape of a downstream campaign, one sentence per step. This is generic, not any particular molecule or process.</p>
      </div>
    </div>
    {render_flow(d['purificationSteps'])}
  </div>
</section>

<section id="experience" class="band-alt" aria-labelledby="exp-h">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">Where I have worked</p>
      <h2 id="exp-h">Experience</h2>
      <p>Bench roles across biotech and a CDMO. Nothing here includes company data, figures, or program names.</p>
    </div>
    {render_experience(d['experience'])}
    <div class="section-head" style="margin-top:3.5rem">
      <p class="eyebrow">Where I studied</p>
      <h2>Education</h2>
    </div>
    {render_education(d['education'])}
  </div>
</section>

<section id="projects" aria-labelledby="proj-h">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">What I have built and tried</p>
      <h2 id="proj-h">Projects</h2>
      <p>Each one says what it is, what I did, what I learned, and the part that matters most, where it stops.</p>
    </div>
    {render_projects(d['projects'])}
  </div>
</section>

<section id="skills" class="band-alt" aria-labelledby="skills-h">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">What I can actually do</p>
      <h2 id="skills-h">Skills and tools</h2>
      <p>Tagged by honest depth rather than listed flat, so you know what you would be getting.</p>
    </div>
    {render_skills(d['skills'], d['skillsLegend'], d['learningNow'])}
  </div>
</section>

<section id="chromatogram" aria-labelledby="toy-h">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">Have a play</p>
      <h2 id="toy-h">{e(d['chromatogramToy']['title'])}</h2>
      <p>Move the sliders and watch the peaks move. It is drawn from a toy equation to build intuition. It is not a simulation and it is not my data.</p>
    </div>
    {render_toy(d['chromatogramToy'])}
  </div>
</section>

<section id="lessons" class="band-alt" aria-labelledby="lessons-h">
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
    <div class="split">
      <div class="split-art">{draw('microscope', 'draw')}</div>
      <div>
        <p class="eyebrow">A bit more</p>
        <h2 id="about-h">About</h2>
        {about_ps}
      </div>
    </div>
    <div class="split" style="margin-top:4rem">
      <div class="split-art">{draw('camera', 'draw')}</div>
      <div class="outside">
        <p class="eyebrow">Away from the bench</p>
        <h3>{e(outside['title'])}</h3>
        {outside_ps}
      </div>
    </div>
  </div>
</section>

{wave(into_band=True)}
<section id="contact" class="contact-band" aria-labelledby="contact-h">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">Say hello</p>
      <h2 id="contact-h">Let us talk</h2>
      <p>I finish my M.S. in December 2026 and I am looking for roles in downstream and process development, analytical and assay development, or protein sciences. Email is the surest way to reach me.</p>
    </div>
    <div class="btn-row">
      <a class="btn btn-primary" href="mailto:{e(idy['email'])}">{icon('mail')}{e(idy['email'])}</a>
      {resume_btn(L['resume'])}
    </div>
  </div>
</section>

</main>

<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <span class="brand">{mark}Bhuvanesh Karthik</span>
        <p class="blurb">{e(idy['tagline'])}</p>
      </div>
      <div>
        <h4>Sections</h4>
        <ul class="footer-list">
          <li><a href="#experience">Experience</a></li>
          <li><a href="#projects">Projects</a></li>
          <li><a href="#skills">Skills</a></li>
          <li><a href="#lessons">Lessons</a></li>
        </ul>
      </div>
      <div>
        <h4>Elsewhere</h4>
        <ul class="footer-list">
          <li><a href="mailto:{e(idy['email'])}">Email</a></li>
          <li><a href="{e(L['linkedin'])}" target="_blank" rel="noopener noreferrer">LinkedIn</a></li>
          <li><a href="{e(L['github'])}" target="_blank" rel="noopener noreferrer">GitHub</a></li>
          <li><a href="https://bhuvaneshkarthiknilavalagan.github.io/vwf-assessment/" target="_blank" rel="noopener noreferrer">VWF analysis</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-note">
      <p>&copy; <span id="year">2026</span> {e(idy['name'])}. Built by hand, no trackers, no cookies.</p>
      <p>{e(idy['location'])}</p>
    </div>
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
