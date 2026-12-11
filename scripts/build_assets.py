"""Generate the SVG assets used by the profile README.

Run from the repository root:  python scripts/build_assets.py
Edit PROJECTS below to change the project cards, then re-run.
"""
from __future__ import annotations

import math
import random
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# ---- Design tokens -------------------------------------------------------
BG = "#0B1220"
SURFACE = "#111B2E"
BORDER = "#1F2C45"
TEXT = "#F8FAFC"
MUTED = "#94A3B8"
CYAN = "#22D3EE"
VIOLET = "#3B82F6"
MINT = "#34D399"
AMBER = "#FBBF24"

SANS = "'Segoe UI',Inter,Ubuntu,'Helvetica Neue',Arial,sans-serif"
MONO = "'JetBrains Mono','Fira Code',Consolas,'Courier New',monospace"

STATUS_COLORS = {"LIVE": MINT, "TEAM": VIOLET, "RESEARCH": CYAN, "IN DEV": AMBER}


def write(name: str, svg: str) -> None:
    path = ASSETS / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg.strip() + "\n", encoding="utf-8")
    print("wrote", path.relative_to(ROOT))


# ---- Hero ----------------------------------------------------------------
def hero() -> str:
    w, h = 1200, 400
    rnd = random.Random(7)
    # neural-net layers on the right side
    layers = [4, 6, 6, 3]
    x0, x1 = 760, 1130
    nodes: list[list[tuple[float, float]]] = []
    for li, n in enumerate(layers):
        x = x0 + (x1 - x0) * li / (len(layers) - 1)
        span = 250
        ys = [h / 2 - span / 2 + span * i / (n - 1) for i in range(n)]
        nodes.append([(x, y) for y in ys])

    edges = []
    k = 0
    for a, b in zip(nodes, nodes[1:]):
        for p in a:
            for q in b:
                if rnd.random() < 0.55:
                    delay = round(rnd.random() * 4, 2)
                    edges.append(
                        f'<line x1="{p[0]:.0f}" y1="{p[1]:.0f}" x2="{q[0]:.0f}" y2="{q[1]:.0f}" class="e"/>'
                        f'<line x1="{p[0]:.0f}" y1="{p[1]:.0f}" x2="{q[0]:.0f}" y2="{q[1]:.0f}" class="s" style="animation-delay:{delay}s"/>'
                    )
                    k += 1
    circles = []
    for li, layer in enumerate(nodes):
        for i, (x, y) in enumerate(layer):
            d = round((li * 0.5 + i * 0.25) % 3, 2)
            fill = CYAN if li in (0, 3) else VIOLET
            circles.append(
                f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="{BG}" stroke="{fill}" stroke-width="2"/>'
                f'<circle cx="{x:.0f}" cy="{y:.0f}" r="4" fill="{fill}" class="n" style="animation-delay:{d}s"/>'
            )

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">
  <title id="t">Youssef Moharm</title>
  <desc id="d">AI Engineer, Machine Learning Engineer and Software Developer from Alexandria, Egypt. An animated neural network sits beside the name.</desc>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="#0F1A33"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" x2="1">
      <stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{VIOLET}"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.78" cy="0.5" r="0.45">
      <stop offset="0" stop-color="{VIOLET}" stop-opacity="0.22"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="1" cy="1" r="1" fill="{MUTED}" fill-opacity="0.12"/>
    </pattern>
    <style>
      .e{{stroke:#2A3A5C;stroke-width:1.2;stroke-opacity:.8}}
      .s{{stroke:url(#accent);stroke-width:1.6;stroke-dasharray:14 400;stroke-dashoffset:414;opacity:.9;animation:flow 4s linear infinite}}
      @keyframes flow{{to{{stroke-dashoffset:0}}}}
      .n{{animation:pulse 3s ease-in-out infinite}}
      @keyframes pulse{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
      .cursor{{animation:blink 1.1s steps(1) infinite}}
      @keyframes blink{{50%{{opacity:0}}}}
      .label{{font:500 15px {MONO};fill:{MUTED};letter-spacing:1px}}
      .name{{font:700 68px {SANS};fill:{TEXT};letter-spacing:-1px}}
      .title{{font:600 21px {SANS};fill:url(#accent)}}
      .tag{{font:400 17px {SANS};fill:{MUTED}}}
      .chip{{font:600 13px {MONO};fill:{TEXT};letter-spacing:.5px}}
    </style>
  </defs>
  <rect width="{w}" height="{h}" rx="20" fill="url(#bg)"/>
  <rect width="{w}" height="{h}" rx="20" fill="url(#dots)"/>
  <rect width="{w}" height="{h}" rx="20" fill="url(#glow)"/>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="20" fill="none" stroke="{BORDER}"/>

  <text x="64" y="100" class="label">~/youssef-moharm <tspan fill="{MINT}">$</tspan> whoami<tspan class="cursor" fill="{CYAN}"> ▍</tspan></text>
  <text x="60" y="182" class="name">Youssef Moharm</text>
  <text x="64" y="226" class="title">AI Engineer · Machine Learning Engineer · Software Developer</text>
  <text x="64" y="264" class="tag">Building intelligent systems that turn complex problems into practical products.</text>

  <g transform="translate(64 300)">
    <rect width="196" height="34" rx="17" fill="{SURFACE}" stroke="{BORDER}"/>
    <circle cx="20" cy="17" r="5" fill="{MINT}" class="n"/>
    <text x="34" y="22" class="chip">Alexandria, Egypt</text>
    <rect x="208" width="250" height="34" rx="17" fill="{SURFACE}" stroke="{BORDER}"/>
    <text x="228" y="22" class="chip">AI @ Alamein Int'l University</text>
  </g>

  <g>{''.join(edges)}</g>
  <g>{''.join(circles)}</g>
  <text x="{x0-14}" y="{h/2+160}" class="label" font-size="12">input</text>
  <text x="{x1-36}" y="{h/2+160}" class="label" font-size="12">output</text>
</svg>
"""


# ---- Divider -------------------------------------------------------------
def divider() -> str:
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="24" viewBox="0 0 1200 24" role="img" aria-label="Section divider">
  <defs>
    <linearGradient id="l" x1="0" x2="1">
      <stop offset="0" stop-color="{CYAN}" stop-opacity="0"/>
      <stop offset="0.5" stop-color="{VIOLET}" stop-opacity="0.8"/>
      <stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
    </linearGradient>
    <style>.p{{animation:m 6s ease-in-out infinite alternate}}@keyframes m{{from{{transform:translateX(200px)}}to{{transform:translateX(1000px)}}}}</style>
  </defs>
  <rect x="0" y="11.5" width="1200" height="1" fill="url(#l)"/>
  <g class="p"><circle cx="0" cy="12" r="3.5" fill="{CYAN}"/><circle cx="0" cy="12" r="8" fill="{CYAN}" fill-opacity="0.18"/></g>
</svg>
"""


# ---- Footer --------------------------------------------------------------
def footer() -> str:
    w, h = 1200, 170
    pts = []
    for i in range(0, 241):
        x = i * 5
        y = 70 + 18 * math.sin(i / 9) * math.exp(-((i - 120) / 70) ** 2) + 6 * math.sin(i / 3.3) * math.exp(-((i - 120) / 35) ** 2)
        pts.append(f"{x:.0f},{y:.1f}")
    wave = " ".join(pts)
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="ft">
  <title id="ft">while (curious) {{ learn(); build(); ship(); }}</title>
  <defs>
    <linearGradient id="a" x1="0" x2="1">
      <stop offset="0" stop-color="{CYAN}" stop-opacity="0"/>
      <stop offset="0.3" stop-color="{CYAN}"/>
      <stop offset="0.7" stop-color="{VIOLET}"/>
      <stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .w{{fill:none;stroke:url(#a);stroke-width:2.2;stroke-dasharray:1500;stroke-dashoffset:1500;animation:d 5s ease-in-out infinite alternate}}
      @keyframes d{{to{{stroke-dashoffset:0}}}}
      .c{{font:500 18px {MONO};fill:{MUTED}}}
      .k{{fill:{VIOLET}}} .f{{fill:{CYAN}}} .x{{fill:{TEXT}}}
    </style>
  </defs>
  <rect width="{w}" height="{h}" rx="20" fill="{BG}"/>
  <polyline points="{wave}" fill="none" stroke="url(#a)" stroke-width="1.5" stroke-opacity="0.25"/>
  <polyline class="w" points="{wave}"/>
  <text x="600" y="135" text-anchor="middle" class="c"><tspan class="k">while</tspan> (curious) {{ <tspan class="f">learn</tspan>(); <tspan class="f">build</tspan>(); <tspan class="f">ship</tspan>(); }}</text>
</svg>
"""


# ---- Project cards -------------------------------------------------------
PROJECTS = [
    dict(slug="cyrkil", title="CYRKIL Live Translation", status="LIVE",
         lines=["Real-time translated video calls between two", "phones: Egyptian Arabic ⇄ English / French,", "spoken back in a natural voice in ~1.5 s."],
         tags=["React", "TypeScript", "WebRTC", "Fastify", "LLMs", "Azure Speech"]),
    dict(slug="text-to-sql", title="Text-to-SQL & Doc Chat", status="RESEARCH",
         lines=["Multi-tenant FastAPI platform: English questions", "become validated read-only SQL, plus RAG over", "uploaded documents with citations."],
         tags=["FastAPI", "PostgreSQL", "pgvector", "SQLGlot", "RAG", "Docker"]),
    dict(slug="nerve", title="NERVE Concept Store", status="LIVE",
         lines=["Production e-commerce for an Egyptian streetwear", "brand: catalogue, variants, cart, checkout,", "order tracking and a full admin dashboard."],
         tags=["React", "TypeScript", "Tailwind", "Supabase", "Edge Functions"]),
    dict(slug="examly", title="Examly", status="TEAM",
         lines=["AI-powered exam platform for teachers. Its", "Telegram bot turns a PDF of MCQs into a ready,", "schedulable exam."],
         tags=["Next.js", "Supabase", "Gemini", "Telegram Bot", "Vercel"]),
    dict(slug="misinformation", title="Misinformation Detector", status="RESEARCH",
         lines=["Fake-news detection that fuses RoBERTa with", "8 linguistic features through a learned gate,", "plus an explainable style-analysis demo."],
         tags=["PyTorch", "Transformers", "scikit-learn", "NLP"]),
    dict(slug="defoloop", title="DefoLoop", status="IN DEV",
         lines=["Human-in-the-loop visual defect inspection:", "inspector corrections become versioned training", "signal. Built for the Meta AI hackathon."],
         tags=["Computer Vision", "Anomaly Detection", "HITL", "Team of 3"]),
    dict(slug="medtriage", title="MedTriage Expert System", status="RESEARCH",
         lines=["Clinical decision support with a forward-chaining", "inference engine, MYCIN-style confidence factors", "and WHY / HOW explanations."],
         tags=["Python", "Flask", "Expert Systems", "Docker"]),
    dict(slug="fuelquest", title="FuelQuest RL", status="RESEARCH",
         lines=["Value Iteration vs Q-learning vs REINFORCE in a", "stochastic, fuel-limited grid world, compared", "on shared seeds and evaluation."],
         tags=["Reinforcement Learning", "NumPy", "Pygame"]),
]


def card(p: dict) -> str:
    w, h = 560, 250
    color = STATUS_COLORS[p["status"]]
    label = {"RESEARCH": "OPEN SOURCE"}.get(p["status"], p["status"])
    lines = "".join(
        f'<text x="32" y="{112 + i*26}" class="b">{escape(t)}</text>' for i, t in enumerate(p["lines"])
    )
    # tag chips, wrapped within the card width
    chips, x, y = [], 32, 200
    for t in p["tags"]:
        tw = 8.2 * len(t) + 24
        if x + tw > w - 32:
            break
        chips.append(
            f'<rect x="{x:.0f}" y="{y}" width="{tw:.0f}" height="28" rx="14" fill="{BG}" stroke="{BORDER}"/>'
            f'<text x="{x + tw/2:.0f}" y="{y+19}" text-anchor="middle" class="t">{escape(t)}</text>'
        )
        x += tw + 8
    lw = 9 * len(label) + 34
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="ct cd">
  <title id="ct">{escape(p['title'])}</title>
  <desc id="cd">{escape(' '.join(p['lines']))} Tech: {escape(', '.join(p['tags']))}.</desc>
  <defs>
    <linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
    <style>
      .h{{font:700 24px {SANS};fill:{TEXT}}}
      .b{{font:400 16px {SANS};fill:{MUTED}}}
      .t{{font:600 12px {MONO};fill:{TEXT}}}
      .s{{font:700 11px {MONO};fill:{color};letter-spacing:1.5px}}
      .dot{{animation:p 2s ease-in-out infinite}} @keyframes p{{50%{{opacity:.3}}}}
    </style>
  </defs>
  <clipPath id="clip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
  <g clip-path="url(#clip)">
    <rect width="{w}" height="{h}" fill="{SURFACE}"/>
    <rect width="{w}" height="4" fill="url(#g)"/>
  </g>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="18" fill="none" stroke="{BORDER}"/>
  <text x="32" y="62" class="h">{escape(p['title'])}</text>
  <rect x="{w - 32 - lw}" y="40" width="{lw}" height="26" rx="13" fill="{color}" fill-opacity="0.12" stroke="{color}" stroke-opacity="0.5"/>
  <circle cx="{w - 32 - lw + 15}" cy="53" r="4" fill="{color}" class="dot"/>
  <text x="{w - 32 - lw + 25}" y="57.5" class="s">{label}</text>
  {lines}
  {''.join(chips)}
</svg>
"""


if __name__ == "__main__":
    write("hero.svg", hero())
    write("divider.svg", divider())
    write("footer.svg", footer())
    for p in PROJECTS:
        write(f"projects/{p['slug']}.svg", card(p))
