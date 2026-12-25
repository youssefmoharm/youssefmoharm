"""Build the terminal-style profile README: SVG panels, live stats and links.

The README is one continuous "terminal window" made of stacked SVG slices, so
that each link, project and repository stays clickable. Everything is drawn
here with the standard library only.

    GITHUB_TOKEN=... python scripts/build_profile.py          # live data
    python scripts/build_profile.py --data some.json          # saved data
    python scripts/build_profile.py --save-data some.json     # keep the data

.github/workflows/profile.yml runs it every day. Edit the CONTENT block to
change text, links, projects or skills.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import random
import re
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "terminal"
FONTS = ROOT / "scripts" / "fonts"
README = ROOT / "README.md"

# ---- CONTENT -------------------------------------------------------------
LOGIN = "youssefmoharm"
NAME = "YOUSSEF MOHARM"
SYSTEM = "SYS://ALEXANDRIA // NODE:YOUSSEF"
STATUS = "ONLINE · OPEN TO AI/ML INTERNSHIPS"
INTRO = [
    ("AI engineer · machine learning · software developer", ""),
    ("AI student at Alamein International University", ""),
    ("building real-time voice translation with ", "VOLINGO"),
]
PORTFOLIO = "https://youssefmoharmportfolio.vercel.app"
VOLINGO = "https://volingo-live-voice-translation-production-0bc335ed.up.railway.app/"

# icon, title, subtitle, url
LINKS = [
    ("globe", "Portfolio", "see my work", PORTFOLIO),
    ("linkedin", "LinkedIn", "in/youssefmoharm", "https://www.linkedin.com/in/youssefmoharm"),
    ("mail", "Email", "say hi", "mailto:youssefmoharm74@gmail.com"),
    ("repo", "Repos", "@youssefmoharm", f"https://github.com/{LOGIN}?tab=repositories"),
    ("wave", "VoLingo", "try it live", VOLINGO),
]

# label, value: from the experience table in the README
EXPERIENCE_STATS = [
    ("CERTIFICATIONS", "21"),
    ("ITI TRAINING", "500h+"),
    ("WORKSHOPS RUN", "8+"),
    ("STUDENTS", "150+"),
    ("MENTORED", "20+"),
]

GH = f"https://github.com/{LOGIN}"
# slug, title, tag, description lines, stack, repo url, live url, live label
PROJECTS = [
    ("volingo", "VoLingo", "REAL-TIME AI",
     ["Translated video calls between Egyptian", "Arabic, English and French, spoken back", "in a natural voice."],
     "React · TypeScript · WebRTC · LLMs", f"{GH}/Volingo-live-voice-translation", VOLINGO, "open app"),
    ("text-to-sql", "Text-to-SQL", "LLM + RAG",
     ["Ask a company database in English. Every", "query is validated and read-only, and", "document answers cite their source."],
     "FastAPI · PostgreSQL · pgvector", f"{GH}/iti-text-to-sql-platform", "https://iti-text-to-sql-platform.vercel.app", "open app"),
    ("nerve", "NERVE Store", "E-COMMERCE",
     ["A real store for an Egyptian streetwear", "brand: variants, cart, checkout, order", "tracking and an admin dashboard."],
     "React · TypeScript · Supabase", f"{GH}/Nervee.shop", "https://www.nerveey.shop/", "open store"),
    ("examly", "Examly", "TEAM PROJECT",
     ["Exam platform for teachers. Its Telegram", "bot turns a PDF of questions into a", "scheduled exam."],
     "Next.js · Supabase · Gemini", "https://github.com/KerolosNader69/examly", "https://examly.site", "open site"),
    ("misinformation", "Misinformation", "NLP",
     ["Flags fake news from the text alone.", "95.9% accuracy on 7,965 held-out", "articles, running in your browser."],
     "PyTorch · Transformers · scikit-learn", f"{GH}/Detecting-Misinformation-in-News-Articles", "https://second-read-youssef-moharm.vercel.app", "open demo"),
    ("fraudguard", "FraudGuard", "MACHINE LEARNING",
     ["Card-fraud detection on heavily skewed", "data, with a live threshold slider that", "shows the precision/recall trade-off."],
     "Python · scikit-learn", f"{GH}/Credit-card-fraud-detector-", "https://credit-card-fraud-detector-zeta.vercel.app", "open demo"),
    ("medtriage", "MedTriage", "EXPERT SYSTEM",
     ["Rule-based triage demo. A forward-", "chaining engine ranks by urgency and", "explains how it got every result."],
     "Python · Flask · Docker", f"{GH}/medical-diagnosis-knowledge-base-system-", "https://medtriage-eta.vercel.app", "open app"),
    ("fuelquest", "FuelQuest RL", "REINFORCEMENT",
     ["Value Iteration, Q-learning and", "REINFORCE compared fairly in a grid", "world where fuel runs out."],
     "Python · NumPy · Pygame", f"{GH}/Refuel-Reach", "", "runs locally"),
]

STACK = [
    ("languages", ["Python", "TypeScript", "JavaScript", "Java", "SQL"]),
    ("machine-learning", ["PyTorch", "scikit-learn", "Transformers", "OpenCV"]),
    ("generative-ai", ["LLM pipelines", "RAG", "Whisper", "Azure Speech"]),
    ("back-end", ["FastAPI", "Node.js", "Flask", "WebSockets", "WebRTC"]),
    ("front-end", ["React", "Next.js", "Vite", "Tailwind CSS"]),
    ("data", ["PostgreSQL", "Supabase", "pgvector"]),
    ("deploy", ["Docker", "Vercel", "Azure", "Railway", "GitHub Actions"]),
]

EXPERIENCE = [
    ("2025 - now", "AI Member & Organizing Committee", "IEEE, Alexandria",
     "8+ AI workshops for 150+ students; mentors 20+ junior members"),
    ("Jan - Oct 2025", "AI & Machine Learning Trainee", "ITI",
     "500+ hours: NLP chatbot, Python/Java back ends, Text-to-SQL platform"),
    ("2024 - 2025", "Freelance AI Consultant", "Outlier AI",
     "refined 500+ training datasets; evaluated vision, NLP and reasoning models"),
    ("2023 - 2027", "B.Sc. Artificial Intelligence", "Alamein International University",
     "algorithms, databases, machine learning, data structures"),
]

RECENT_LIMIT = 5
SKIP = {LOGIN, "modaragna"}  # this repo, and one with nothing to open yet
# Used where the GitHub description is missing, misleading or too long.
DESCRIPTIONS = {
    "youssefmoharmportfolio": "Portfolio site with an assistant that answers questions about my work",
    "volingo-live-voice-translation": "Real-time voice translation for video calls in Egyptian Arabic",
    "nervee.shop": "Production e-commerce store for an Egyptian streetwear brand",
    "iti-text-to-sql-platform": "Text-to-SQL and document chat with validated, read-only SQL",
    "image-enhancer": "Web app that enhances medical images",
    "refuel-reach": "Value Iteration, Q-learning and REINFORCE compared in a grid world",
    "medical-diagnosis-knowledge-base-system-": "Rule-based triage demo that explains every result",
    "detecting-misinformation-in-news-articles": "Fake-news detection from text, running in the browser",
    "hospital-system": "Desktop Java app for patients, appointments and billing",
    "transportation-company": "Desktop Java app for booking trips and managing drivers",
}

# ---- DESIGN --------------------------------------------------------------
W = 840                 # every full-width slice; matches GitHub's column
PL, PR = 15, 825        # panel edges
CL, CR = 50, 790        # content edges
BG, CARD = "#02040a", "#040f16"
CYAN, GREEN, PINK = "#00d9ff", "#3fb950", "#ff2bd6"
TEXT, SOFT, MUTED, DIM = "#f0f6fc", "#c9d1d9", "#8b949e", "#6e7681"
EDGE = "#0b4a5a"
LANG_COLORS = [CYAN, PINK, GREEN, "#e3b341", "#bc8cff", "#6e7681"]

CSS = """
text{font-family:JBM,'JetBrains Mono',Consolas,monospace;white-space:pre}
.b{font-weight:700}.x{font-weight:800}
.blink{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}
.pulse{animation:pu 2.4s ease-in-out infinite}@keyframes pu{50%{opacity:.35}}
.g1{animation:g1 5s steps(1) infinite}.g2{animation:g2 5s steps(1) infinite}
@keyframes g1{92%{transform:translate(-4px,1px)}95%{transform:translate(3px,-1px)}98%{transform:none}}
@keyframes g2{92%{transform:translate(4px,-1px)}95%{transform:translate(-3px,1px)}98%{transform:none}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def font_css(weights: set[int]) -> str:
    files = {400: "Regular", 700: "Bold", 800: "ExtraBold"}
    css = ""
    for w in sorted(weights):
        b64 = base64.b64encode((FONTS / f"JetBrainsMono-{files[w]}.woff2").read_bytes()).decode()
        css += f"@font-face{{font-family:JBM;font-weight:{w};src:url(data:font/woff2;base64,{b64}) format('woff2')}}"
    return css


def t(x, y, s, size=12.5, fill=SOFT, cls="", anchor="", extra="") -> str:
    a = f' text-anchor="{anchor}"' if anchor else ""
    c = f' class="{cls}"' if cls else ""
    return f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{fill}"{a}{c}{extra}>{escape(s)}</text>'


def glow(x, y, s, size, cls="b", extra="") -> str:
    return t(x, y, s, size, CYAN, cls, extra=' filter="url(#glow)"' + extra)


def spans(x, y, parts, size=12.5) -> str:
    inner = "".join(f'<tspan fill="{c}"{" font-weight=%s700%s" % (chr(34), chr(34)) if b else ""}>{escape(s)}</tspan>'
                    for s, c, b in parts)
    return f'<text x="{x:g}" y="{y:g}" font-size="{size:g}">{inner}</text>'


def prompt(y, cmd, comment="") -> str:
    return spans(CL, y, [("$ ", GREEN, False), (cmd, MUTED, False), (comment, DIM, False)])


def heading(name, num, y=40) -> str:
    return (spans(CL, y, [("~/", CYAN, True), (name, TEXT, True)], 19)
            + t(CR, y, f"// {num:02d}", 11, DIM, anchor="end", extra=' letter-spacing="1"')
            + f'<path d="M{CL} {y + 14.5}H{CR}" stroke="{EDGE}"/>'
            + f'<path d="M{CL} {y + 14.5}h114" stroke="{CYAN}" stroke-width="7" stroke-opacity=".18"/>'
            + f'<path d="M{CL} {y + 14.5}h114" stroke="{CYAN}" stroke-width="2"/>')


def box(x, y, w, h, bracket=True) -> str:
    s = f'<rect x="{x + .5:g}" y="{y + .5:g}" width="{w - 1:g}" height="{h - 1:g}" fill="{CARD}" stroke="{EDGE}"/>'
    if bracket:
        s += f'<path d="M{x + .5:g} {y + 12:g}V{y + .5:g}h11.5" fill="none" stroke="{CYAN}" stroke-width="2"/>'
    return s


def slice_(name, h, body, *, x0=0, w=W, top=False, bottom=False) -> None:
    """Write one piece of the window. x0 is its left edge inside the 840 grid."""
    y1 = 8 if top else -40
    y2 = h - 8 if bottom else h + 40
    weights = {400}
    if 'class="b' in body or 'font-weight="700"' in body:
        weights.add(700)
    if 'class="x' in body:
        weights.add(800)
    frame = f'M{PL} {y1}H{PR}V{y2}H{PL}Z'
    # The glow is three plain strokes, not a blur, so it lines up across slices.
    halo = "".join(f'<path d="{frame}" fill="none" stroke="{CYAN}" stroke-opacity="{o}" stroke-width="{sw}"/>'
                   for sw, o in ((14, .05), (9, .08), (5, .13)))
    grid = (f'<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">'
            f'<path d="M24 0H0V24" fill="none" stroke="{CYAN}" stroke-opacity=".045"/></pattern>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:g} 0 {w:g} {h:g}" width="{w:g}" height="{h:g}">'
           f'<defs><style>{font_css(weights)}{CSS}</style>{grid}'
           f'<filter id="glow" x="-20%" y="-60%" width="140%" height="220%" filterUnits="objectBoundingBox">'
           f'<feGaussianBlur stdDeviation="3" result="g"/><feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
           f'{halo}<path d="{frame}" fill="{BG}"/><path d="{frame}" fill="url(#grid)"/>'
           f'{body}<path d="{frame}" fill="none" stroke="{CYAN}" stroke-opacity=".75" stroke-width="1.5"/></svg>\n')
    path = OUT / f"{name}.svg"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg.replace('filter="url(#glow)" filter="url(#glow)"', 'filter="url(#glow)"'), encoding="utf-8")


# ---- SECTIONS ------------------------------------------------------------
def header() -> None:
    b = (f'<path d="M{PL} 8H{PR}V41H{PL}Z" fill="#04141b"/><path d="M{PL} 41H{PR}" stroke="{EDGE}"/>'
         f'<path d="M8 25V1.5H32M808 1.5H832V25" fill="none" stroke="{CYAN}" stroke-width="2"/>')
    b += t(31, 29, SYSTEM, 10, CYAN, extra=' letter-spacing="1.2"')
    wid = len(STATUS) * 7.2
    b += t(807, 29, STATUS, 10, MUTED, anchor="end", extra=' letter-spacing="1.2"')
    b += f'<circle class="pulse" cx="{807 - wid - 14:g}" cy="25.5" r="4" fill="{GREEN}"/>'
    b += prompt(88, "whoami")
    b += t(CL - 2.5, 156, NAME, 56, PINK, "x g1", extra=' opacity=".75"')
    b += t(CL + 2.5, 156, NAME, 56, CYAN, "x g2", extra=' opacity=".75"')
    b += t(CL, 156, NAME, 56, TEXT, "x")
    for i, (a, hot) in enumerate(INTRO):
        b += spans(CL, 199 + i * 23.5, [(">> ", CYAN, False), (a, SOFT, False), (hot, CYAN, True)], 13)
    b += t(CL, 282, "$", 12.5, GREEN)
    b += f'<rect class="blink" x="67" y="270" width="10" height="16" fill="{CYAN}" filter="url(#glow)"/>'
    slice_("header", 332, b, top=True)


ICONS = {
    "globe": '<circle cx="9" cy="9" r="7.5"/><ellipse cx="9" cy="9" rx="3.4" ry="7.5"/><path d="M1.5 9h15"/>',
    "mail": '<rect x="1.5" y="3.5" width="15" height="11"/><path d="M1.5 4l7.500 6 7.500-6"/>',
    "repo": '<path d="M3.500 15V3.500a2 2 0 0 1 2-2h9v13h-9a2 2 0 0 0 0 3h9M7 5h5"/>',
    "wave": '<path d="M2 7v4M5.500 4v10M9 1.500v15M12.500 5v8M16 7.500v3"/>',
}


def links() -> None:
    slice_("links", 118, heading("links", 1) + prompt(91, f"ping {LOGIN} --all-channels"))
    cw, step, sw = 118, (CR - CL - 118) / 4, W / 5
    for i, (icon, title, sub, _) in enumerate(LINKS):
        x = CL + step * i
        c = 13
        b = (f'<path d="M{x + .5} 8.500H{x + cw - c}L{x + cw - .5} {8 + c}V62.500H{x + .5}Z" fill="{CARD}" stroke="{EDGE}"/>'
             f'<path d="M{x + cw - c - 1} 7.500L{x + cw + .5} {9 + c}" stroke="{CYAN}" stroke-width="2.5"/>')
        if icon == "linkedin":
            b += (f'<rect x="{x + 11}" y="19" width="17" height="17" rx="2" fill="{CYAN}"/>'
                  + t(x + 19.5, 32, "in", 11.5, BG, "b", "middle"))
        else:
            b += f'<g transform="translate({x + 10.500} 18.500)" fill="none" stroke="{CYAN}" stroke-width="1.6">{ICONS[icon]}</g>'
        b += glow(x + 36, 32.5, title, 12.5) + t(x + 11, 52.5, sub, 9.8, MUTED)
        slice_(f"links/{icon}", 74, b, x0=sw * i, w=sw)


def fmt(n) -> str:
    return f"{n:,}"


def stats(d) -> str:
    b = heading("stats", 2) + prompt(91, f"gh stats --user {LOGIN}")
    first = (("TOTAL STARS", fmt(d["stars"]), "across all repos") if d["stars"]
             else ("PUBLIC REPOS", fmt(d["repos"]), "original, no forks"))
    cards = [first,
             (f"CONTRIBUTIONS {d['year']}", fmt(d["year_total"]), f"{fmt(d['all_total'])} all time"),
             ("PULL REQUESTS", fmt(d["prs"]), f"{fmt(d['merged'])} merged"),
             ("CURRENT STREAK", f"{d['streak']}d", f"longest: {d['longest']} days")]
    for i, (lab, val, sub) in enumerate(cards):
        x = CL + i * 188.67
        b += box(x, 112, 174, 89) + t(x + 15, 133, lab, 9.3, MUTED, extra=' letter-spacing="1.3"')
        b += glow(x + 15, 161, val, 27) + t(x + 15, 188, sub, 10.500, DIM)
    b += box(CL, 215, 287, 144)
    rows = [("followers", fmt(d["followers"])), ("public repos", fmt(d["repos"])),
            ("member since", d["since"]), ("live demos", f"{d['live']}")]
    if d["stars"] == 0:
        rows[1] = ("active days", f"{d['active']} this year")
    for i, (k, v) in enumerate(rows):
        b += spans(66, 251 + i * 26.5, [(k.ljust(16, "."), CYAN, False), (" " + v, TEXT, False)], 12.8)
    x, w = 351, 439
    b += box(x, 215, w, 144) + t(x + 15, 239, "TOP LANGUAGES", 9.3, MUTED, extra=' letter-spacing="1.3"')
    bx, full = x + 15.0, w - 32
    for i, (lang, pct) in enumerate(d["langs"]):
        seg = full * pct / 100
        b += f'<rect x="{bx:.1f}" y="255" width="{max(seg - 1.5, 1):.1f}" height="8" fill="{LANG_COLORS[i]}"/>'
        bx += seg
        col, row = i % 2, i // 2
        lx, ly = x + 15 + col * 206, 289 + row * 25
        b += (f'<rect x="{lx}" y="{ly - 9}" width="9" height="9" fill="{LANG_COLORS[i]}"/>'
              + t(lx + 18, ly, lang, 12.2) + t(lx + 183, ly, f"{pct:.1f}%", 12.2, MUTED, anchor="end"))
    b += prompt(392, "cat ~/experience/numbers.log")
    for i, (lab, val) in enumerate(EXPERIENCE_STATS):
        x = CL + i * 150
        b += box(x, 408, 140, 73) + t(x + 15, 428, lab, 9.3, MUTED, extra=' letter-spacing="1.3"')
        b += glow(x + 15, 459, val, 27)
    b += t(CR, 508, f"// last sync {d['synced']}", 9.8, DIM, anchor="end")
    slice_("stats", 530, b)
    return (f"Stats: {fmt(d['year_total'])} contributions in {d['year']}, {fmt(d['all_total'])} all time; "
            f"{fmt(d['prs'])} pull requests ({fmt(d['merged'])} merged); current streak {d['streak']} days, "
            f"longest {d['longest']} days; {d['repos']} public repositories; member since {d['since']}. Top languages: "
            + ", ".join(f"{l} {p:.1f}%" for l, p in d["langs"])
            + ". Experience: " + ", ".join(f"{v} {k.lower()}" for k, v in EXPERIENCE_STATS) + ".")


def city(d) -> str:
    """Isometric skyline: weeks run down-right, weekdays up-right."""
    days = d["days"]
    first = date.fromisoformat(days[0][0])
    pad = (first.weekday() + 1) % 7                 # GitHub weeks start on Sunday
    cells = {divmod(i + pad, 7): (n, day) for i, (day, n) in enumerate(days)}
    weeks = max(w for w, _ in cells) + 1
    ux, uy = 11.8, 5.9
    ox, oy = CL + 15, 214
    top = max(n for _, n in days) or 1
    rnd = random.Random(42)

    def pt(w, s, z=0.0):
        return ox + (w + s) * ux, oy + (w - s) * uy - z

    def poly(pts, fill, extra=""):
        return f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}Z" fill="{fill}"{extra}/>'

    b = heading("contribution-city", 3) + prompt(91, "render-city --last 365d", " # one building per day")
    for _ in range(46):
        x, y = rnd.uniform(400, 785), rnd.uniform(112, 262)
        if abs(x - 733) > 42 or abs(y - 153) > 42:
            b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.choice((.7, .7, 1.1))}" fill="#fff" opacity="{rnd.uniform(.3, .85):.2f}"/>'
    b += ('<defs><radialGradient id="moon"><stop offset="0" stop-color="#fff" stop-opacity=".22"/>'
          '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>'
          '<circle cx="733" cy="153" r="42" fill="url(#moon)"/><circle cx="731" cy="154" r="14" fill="#f0f6fc"/>'
          '<circle cx="736.500" cy="149.500" r="12.500" fill="#05070d"/>')
    b += poly([pt(-.6, -.6), pt(weeks + .1, -.6), pt(weeks + .1, 7.1), pt(-.6, 7.1)], "#0a0f16", f' stroke="{EDGE}" stroke-opacity=".6"')
    # Painter's order: far weekday first, then down the week axis.
    for (w, s), (n, _) in sorted(cells.items(), key=lambda c: (c[0][0] - c[0][1], c[0][0])):
        g = .1
        a, r, f, l = (w + g, s + 1 - g), (w + 1 - g, s + 1 - g), (w + 1 - g, s + g), (w + g, s + g)
        if n == 0:
            b += poly([pt(*a), pt(*r), pt(*f), pt(*l)], "#10161f")
            continue
        level = (n / top) ** .5
        z = 9 + 84 * level
        roof = "#22d3ff" if level > .5 else "#1f8fff" if level > .33 else "#1f5fd0" if level > .2 else "#163f8f"
        b += poly([pt(*l, z), pt(*f, z), pt(*f), pt(*l)], "#1a2540")   # left wall
        b += poly([pt(*f, z), pt(*r, z), pt(*r), pt(*f)], "#111a30")   # right wall
        b += poly([pt(*a, z), pt(*r, z), pt(*f, z), pt(*l, z)], roof)
        for k in range(int((z - 5) // 6)):
            for m in (.3, .7):
                for wall in (0, 1):
                    if rnd.random() < .42:
                        continue
                    x, y = pt(w + g + m * .8, s + g, z - 5.5 - k * 6) if wall == 0 else pt(w + 1 - g, s + g + m * .8, z - 5.5 - k * 6)
                    sl = 1.1 if wall == 0 else -1.1
                    color = "#7fe9ff" if wall == 0 else "#2f8fc4"
                    b += f'<path d="M{x - 1.1:.1f} {y - sl / 2:.1f}l2.2 {sl}v2.4l-2.2 {-sl}z" fill="{color}"/>'
    busy_day, busy = max(days, key=lambda x: x[1])
    total, active = sum(n for _, n in days), sum(1 for _, n in days if n)
    bd = date.fromisoformat(busy_day)
    label = f"{bd:%b} {bd.day}"

    def right(y, parts):
        inner = "".join(f'<tspan fill="{c}"{" class=%sb%s" % (chr(34), chr(34)) if bold else ""}>{escape(s)}</tspan>' for s, c, bold in parts)
        return f'<text x="{CR}" y="{y}" font-size="11.2" text-anchor="end">{inner}</text>'
    b += right(287, [(fmt(total), CYAN, True), (" contributions · last 365 days", MUTED, False)])
    b += right(306, [("busiest day ", MUTED, False), (label, TEXT, True), (f" · {busy}", MUTED, False)])
    b += right(325, [(f"{active} active days", MUTED, False)])
    slice_("contribution-city", 556, b)
    return (f"Contribution city: an isometric night skyline with one building per day of the last year. "
            f"{fmt(total)} contributions, busiest day {label} with {busy}, {active} active days.")


def projects() -> None:
    slice_("projects", 104, heading("projects", 4) + prompt(91, "open ~/portfolio/island", " # every building is a project"))
    # island.webp sits here: a recording of the 3D island on the portfolio site.
    hint = "turn the island yourself on my portfolio →"
    w = len(hint) * 7.5 + 36
    b = (f'<rect x="{(W - w) / 2:.1f}" y="6.5" width="{w:.1f}" height="32" fill="{CARD}" stroke="{EDGE}"/>'
         + t(W / 2, 27, hint, 12.5, CYAN, "b", "middle"))
    slice_("island-link", 58, b)
    slice_("projects-list", 48, prompt(33, "ls ~/projects --featured"))
    for i, (slug, title, tag, lines, stack, repo, live, live_label) in enumerate(PROJECTS):
        right = i % 2
        x0 = right * 420
        x, w = (CL, 362) if not right else (428, 362)
        b = (f'<path d="M{x + .5} 200V8.500H{x + w - 16}L{x + w - .5} 24V200" fill="{CARD}" stroke="{EDGE}"/>'
             f'<path d="M{x + w - 17} 7.500L{x + w + .5} 25" stroke="{CYAN}" stroke-width="2.5"/>')
        b += glow(x + 18, 40, title, 17) + t(x + w - 30, 39, tag, 9.3, PINK if live else MUTED, anchor="end", extra=' letter-spacing="1.3"')
        for k, line in enumerate(lines):
            b += t(x + 18, 67 + k * 19, line, 12.5)
        b += t(x + 18, 132, stack, 10.8, MUTED)
        slice_(f"projects/{slug}", 146, b, x0=x0, w=420)
        # button strip: two halves, each its own link
        half = x + w / 2
        frame = f'<path d="M{x + .5} -9V39.500H{x + w - .5}V-9" fill="{CARD}" stroke="{EDGE}"/>'
        frame += f'<path d="M{x + 1} .5H{x + w - 1}M{half} 0V39" stroke="{EDGE}"/>'
        slice_(f"projects/{slug}-code", 50, frame + t((x + half) / 2, 24.5, "view code", 12, SOFT, anchor="middle"), x0=x0, w=half - x0)
        lab = (t((half + x + w) / 2, 24.5, live_label + " →", 12, CYAN, "b", "middle") if live
               else t((half + x + w) / 2, 24.5, live_label, 12, DIM, anchor="middle"))
        slice_(f"projects/{slug}-live", 50, frame + lab, x0=half, w=x0 + 420 - half)


def stack() -> None:
    b = heading("stack", 5) + prompt(91, "tree ~/stack")
    y = 122
    for i, (cat, items) in enumerate(STACK):
        branch = "`-- " if i == len(STACK) - 1 else "|-- "
        b += spans(CL, y, [(branch, DIM, False), (cat, CYAN, False)], 12.5)
        x = 224
        for item in items:
            w = len(item) * 7.2 + 22
            b += f'<rect x="{x + .5:.1f}" y="{y - 16.5}" width="{w:.1f}" height="24" fill="{CARD}" stroke="{EDGE}"/>' + t(x + 11.5, y, item, 12)
            x += w + 9
        y += 34
    slice_("stack", y + 2, b)


def experience() -> None:
    b = heading("experience", 6) + prompt(91, "git log --author=youssef --oneline")
    y = 126
    n = len(EXPERIENCE)
    b += f'<path d="M55 {y - 4}V{y + (n - 1) * 54 - 4}" stroke="{EDGE}" stroke-width="1.5"/>'
    for i, (when, role, org, what) in enumerate(EXPERIENCE):
        b += f'<circle cx="55" cy="{y - 4}" r="5" fill="{BG if i else CYAN}" stroke="{CYAN}" stroke-width="1.8"/>'
        b += t(76, y, when, 12, MUTED) + spans(200, y, [(role, TEXT, True), (" @ ", DIM, False), (org, CYAN, False)], 13)
        b += t(200, y + 20, what, 11.8, MUTED)
        y += 54
    slice_("experience", y - 6, b)


def recent(d) -> list[tuple[str, str]]:
    slice_("recent", 106, heading("recently-updated", 7) + prompt(91, "ls -lt ~/repos | head -5"))
    out = []
    for i, r in enumerate(d["recent"], 1):
        b = box(CL, 4, CR - CL, 52, bracket=False) + f'<path d="M{CL + 1} 4.5v51" stroke="{CYAN}" stroke-width="2.5"/>'
        b += t(CL + 18, 26, r["name"], 13, CYAN, "b") + t(CL + 18, 45, r["desc"], 11.5, MUTED)
        b += t(CR - 16, 26, r["pushed"], 11, DIM, anchor="end") + t(CR - 16, 45, r["lang"], 11, SOFT, anchor="end")
        slice_(f"recent/repo-{i}", 61, b)
        out.append((r["url"], f"{r['name']}: {r['desc']}. Last push {r['pushed']}"))
    return out


def footer() -> None:
    b = prompt(50, "while (curious) { learn(); build(); ship(); }")
    b += t(CL, 76, "connection open: say hi on LinkedIn or by email", 11.5, DIM)
    b += t(CL, 104, "$", 12.5, GREEN) + f'<rect class="blink" x="67" y="92" width="10" height="16" fill="{CYAN}" filter="url(#glow)"/>'
    b += f'<path d="M8 121V144.500H32M808 144.500H832V121" fill="none" stroke="{CYAN}" stroke-width="2"/>'
    slice_("footer", 146, b, bottom=True)


# ---- DATA ----------------------------------------------------------------
def gql(query: str, token: str) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=json.dumps({"query": query}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        body = json.load(resp)
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]


def fetch(token: str) -> dict:
    u = gql(f'''{{ user(login:"{LOGIN}") {{
      createdAt followers {{ totalCount }}
      prs: pullRequests {{ totalCount }}
      merged: pullRequests(states: MERGED) {{ totalCount }}
      repositories(first:100, ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false,
                   orderBy:{{field:PUSHED_AT, direction:DESC}}) {{
        totalCount
        nodes {{ name description url homepageUrl stargazerCount pushedAt
          primaryLanguage {{ name }}
          languages(first:20) {{ edges {{ size node {{ name }} }} }} }} }} }} }}''', token)["user"]
    now = datetime.now(timezone.utc)
    start = int(u["createdAt"][:4])
    cal = "contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }"
    parts = [f'y{y}: contributionsCollection(from:"{y}-01-01T00:00:00Z", to:"{y}-12-31T23:59:59Z") {{ {cal} }}'
             for y in range(start, now.year + 1)]
    years = gql(f'{{ user(login:"{LOGIN}") {{ {" ".join(parts)} }} }}', token)["user"]
    days = {}
    for c in years.values():
        for w in c["contributionCalendar"]["weeks"]:
            for x in w["contributionDays"]:
                days[x["date"]] = x["contributionCount"]
    return {"user": u, "days": sorted(days.items()), "today": now.date().isoformat()}


def summarise(raw: dict) -> dict:
    u, today = raw["user"], date.fromisoformat(raw["today"])
    days = [(d, n) for d, n in raw["days"] if d <= raw["today"]]
    run = longest = 0
    for _, n in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    # A day with nothing yet does not end the streak until it is over.
    tail = days[:-1] if days and days[-1][1] == 0 else days
    streak = 0
    for _, n in reversed(tail):
        if not n:
            break
        streak += 1
    repos = u["repositories"]["nodes"]
    size: dict[str, int] = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            # Notebook bytes are mostly saved outputs and images, not code.
            if e["node"]["name"] != "Jupyter Notebook":
                size[e["node"]["name"]] = size.get(e["node"]["name"], 0) + e["size"]
    total = sum(size.values()) or 1
    ranked = sorted(size.items(), key=lambda kv: -kv[1])
    langs = [(k, 100 * v / total) for k, v in ranked[:5]]
    if len(ranked) > 5:
        langs.append(("Other", 100 * sum(v for _, v in ranked[5:]) / total))
    recents = []
    for r in repos:
        if r["name"].lower() in SKIP:
            continue
        desc = " ".join((DESCRIPTIONS.get(r["name"].lower()) or r["description"] or "No description yet").split())
        if len(desc) > 74:
            desc = desc[:73].rsplit(" ", 1)[0] + "…"
        recents.append(dict(name=r["name"], desc=desc, url=r["url"], pushed=r["pushedAt"][:10],
                            lang=(r["primaryLanguage"] or {}).get("name", "")))
    year = [(d, n) for d, n in days if d >= (today - timedelta(days=364)).isoformat()]
    made = datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00")).date()
    age = today.year - made.year - ((today.month, today.day) < (made.month, made.day))
    return dict(
        stars=sum(r["stargazerCount"] for r in repos), repos=u["repositories"]["totalCount"],
        live=sum(1 for p in PROJECTS if p[6]), followers=u["followers"]["totalCount"],
        prs=u["prs"]["totalCount"], merged=u["merged"]["totalCount"],
        year=today.year, year_total=sum(n for d, n in days if d[:4] == str(today.year)),
        all_total=sum(n for _, n in days), streak=streak, longest=longest,
        active=sum(1 for _, n in year if n), since=f"{made:%b %Y} ({age}y)",
        langs=langs, recent=recents[:RECENT_LIMIT], days=year, synced=today.isoformat())


# ---- README --------------------------------------------------------------
def img(name, alt, width="100%") -> str:
    return f'<img src="./assets/terminal/{name}.svg" width="{width}" align="top" alt="{escape(alt)}">'


def link(url, inner) -> str:
    return f'<a href="{escape(url)}">{inner}</a>' if url else inner


def island() -> str:
    alt = ("A small 3D island that slowly turns. Every building is a project: VoLingo, Text-to-SQL, NERVE, "
           "Fake news, Diagnosis, Examly, Fraud and Image enhancer.")
    # GitHub does not reliably resolve relative paths in srcset, so that one is absolute.
    raw = f"https://raw.githubusercontent.com/{LOGIN}/{LOGIN}/main/assets/terminal/island-still.webp"
    return (f'<picture><source media="(prefers-reduced-motion: reduce)" srcset="{raw}">'
            f'<img src="./assets/terminal/island.webp" width="100%" align="top" alt="{alt}"></picture>')


def readme(stats_alt, city_alt, recents) -> str:
    out = ['<p align="center">',
           img("header", "Youssef Moharm. " + ". ".join(a + b for a, b in INTRO) + ". Open to AI and ML internships."),
           img("links", "Links"),
           "".join(link(u, img(f"links/{ic}", f"{ti}: {su}", "20%")) for ic, ti, su, u in LINKS),
           img("stats", stats_alt), img("contribution-city", city_alt), img("projects", "Featured projects"),
           link(PORTFOLIO, island()), link(PORTFOLIO, img("island-link", "Turn the island yourself on my portfolio")),
           img("projects-list", "Project list")]
    for i in range(0, len(PROJECTS), 2):
        pair = PROJECTS[i:i + 2]
        out.append("".join(link(p[6] or p[5], img(f"projects/{p[0]}", f"{p[1]}. {' '.join(p[3]).replace('forward- ', 'forward-')} {p[4]}", "50%")) for p in pair))
        # The split sits at the middle of each card, not of each half of the panel.
        out.append("".join(link(p[5], img(f"projects/{p[0]}-code", f"{p[1]} code", a))
                           + link(p[6], img(f"projects/{p[0]}-live", f"{p[1]}: {p[7]}", b))
                           for p, (a, b) in zip(pair, (("27.5%", "22.5%"), ("22.5%", "27.5%")))))
    out.append(img("stack", "Tech stack. " + ". ".join(f"{c}: {', '.join(i)}" for c, i in STACK)))
    out.append(img("experience", "Experience. " + ". ".join(f"{w}: {r}, {o}: {x}" for w, r, o, x in EXPERIENCE)))
    out.append(img("recent", "Recently updated repositories"))
    out += [link(u, img(f"recent/repo-{i}", alt)) for i, (u, alt) in enumerate(recents, 1)]
    out += [img("footer", "while (curious) { learn(); build(); ship(); }"), "</p>"]
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path)
    ap.add_argument("--save-data", type=Path)
    a = ap.parse_args()
    if a.data:
        raw = json.loads(a.data.read_text(encoding="utf-8"))
    else:
        raw = fetch(os.environ["GITHUB_TOKEN"])
    if a.save_data:
        a.save_data.write_text(json.dumps(raw), encoding="utf-8")
    d = summarise(raw)
    header(), links(), projects(), stack(), experience(), footer()
    panel = readme(stats(d), city(d), recent(d))
    text = README.read_text(encoding="utf-8")
    pattern = re.compile(r"(<!-- PANEL:START[^>]*-->\n).*?(\n<!-- PANEL:END -->)", re.S)
    if not pattern.search(text):
        print("PANEL markers not found in README.md", file=sys.stderr)
        return 1
    README.write_text(pattern.sub(lambda m: m[1] + panel + m[2], text), encoding="utf-8")
    print(json.dumps({k: v for k, v in d.items() if k not in ("days", "recent")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
