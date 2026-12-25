"""Rewrite the "Recently Updated" block of README.md from the GitHub API.

Lists the most recently pushed public, non-fork repositories of the profile
owner. Run by .github/workflows/recent.yml; safe to run locally:
    GITHUB_REPOSITORY_OWNER=youssefmoharm python scripts/update_recent.py
"""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from pathlib import Path

README = Path(__file__).resolve().parent.parent / "README.md"
START, END = "<!-- RECENT:START -->", "<!-- RECENT:END -->"
LIMIT = 5

# Repositories with nothing for a visitor to open yet.
SKIP = {"modaragna"}

# Shown instead of the GitHub description where that is missing or misleading.
DESCRIPTIONS = {
    "youssefmoharmportfolio": "Personal portfolio site: React, Three.js and an assistant that answers questions about my work",
    "nervee.shop": "Production e-commerce store for an Egyptian streetwear brand, on React and Supabase",
    "iti-text-to-sql-platform": "Multi-tenant text-to-SQL and document chat with validated, read-only SQL",
    "refuel-reach": "Value Iteration, Q-learning and REINFORCE compared in a grid world with limited fuel",
    "medical-diagnosis-knowledge-base-system-": "Rule-based triage demo with a forward-chaining engine that explains every result",
    "hospital-system": "Desktop Java app for patients, appointments and billing, built on a BST and priority queues",
    "transportation-company": "Desktop Java app for booking trips and managing drivers and vehicles",
}


def fetch_repos(owner: str) -> list[dict]:
    url = f"https://api.github.com/users/{owner}/repos?per_page=100&sort=pushed&type=owner"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-readme"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def render(repos: list[dict], owner: str) -> str:
    rows = ["| Project | What it is | Last push |", "|---|---|---|"]
    for r in repos:
        if r["fork"] or r["private"] or r["name"].lower() in SKIP | {owner.lower()}:
            continue
        desc = (DESCRIPTIONS.get(r["name"].lower()) or r.get("description") or "").replace("|", "\\|").replace("\n", " ").strip()
        if len(desc) > 110:
            desc = desc[:107].rsplit(" ", 1)[0] + "…"
        link = f"[{r['name']}]({r['html_url']})"
        if r.get("homepage"):
            link += f" · [demo]({r['homepage']})"
        rows.append(f"| {link} | {desc or '—'} | {r['pushed_at'][:10]} |")
        if len(rows) - 2 == LIMIT:
            break
    return "\n".join(rows)


def main() -> int:
    owner = os.environ.get("GITHUB_REPOSITORY_OWNER", "youssefmoharm")
    table = render(fetch_repos(owner), owner)
    text = README.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(text):
        print("markers not found", file=sys.stderr)
        return 1
    new = pattern.sub(lambda _: f"{START}\n{table}\n{END}", text)
    if new != text:
        README.write_text(new, encoding="utf-8")
        print("README updated")
    else:
        print("no change")
    return 0


if __name__ == "__main__":
    sys.exit(main())
