#!/usr/bin/env python3
"""Render the bespoke featured-project SVG cards (dark + light).

GitHub Actions runs this daily (see .github/workflows/profile-metrics.yml):
it reads the latest star / fork counts from the GitHub REST API and rewrites
assets/cards/card-<slug>-<theme>.svg, so the cards never go stale and never
depend on a third-party badge host.

Usage:
  python3 .github/scripts/update_cards.py            # fetch live counts
  python3 .github/scripts/update_cards.py --offline  # reuse cached counts

Environment:
  GITHUB_TOKEN  optional; raises the API rate limit. The default Actions
                token can read public repositories.

If a request fails, the last known counts in assets/cards/stats.json are
kept, so a transient API error never blanks a card.
Only the standard library is used.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CARDS = os.path.join(ROOT, "assets", "cards")
CACHE = os.path.join(CARDS, "stats.json")

SANS = "Inter, 'Segoe UI', 'Helvetica Neue', Arial, 'Noto Sans CJK SC', 'PingFang SC', 'Microsoft YaHei', sans-serif"
MONO = "'Geist Mono', 'JetBrains Mono', 'SFMono-Regular', Menlo, Consolas, 'Noto Sans Mono CJK SC', monospace"

THEMES = {
    "dark": dict(
        card="#0C1124", card2="#111833", text="#F4F6FF", sub="#C3CBEC", meta="#98A3CC", faint="#6F7BA6",
        accent=("#5EEAD4", "#A277FF", "#F0ABFC"), tag=("#5EEAD4", "#B9A3FF", "#F0ABFC"),
        pillBg="#FFFFFF", pillBgO=0.05, pillStroke="#FFFFFF", pillStrokeO=0.14, pillText="#D6DCF7",
        borderO=(0.46, 0.34, 0.46), glowO=0.22, grid="#8EA2FF", gridO=0.05, rule=0.10, star="#F5D67B",
    ),
    "light": dict(
        card="#FFFFFF", card2="#F6F5FF", text="#141033", sub="#2E2A55", meta="#56527E", faint="#7C78A0",
        accent=("#0D9488", "#7C3AED", "#C026D3"), tag=("#0F766E", "#6D28D9", "#A21CAF"),
        pillBg="#6D5BD0", pillBgO=0.06, pillStroke="#6D5BD0", pillStrokeO=0.22, pillText="#2E2A55",
        borderO=(0.40, 0.30, 0.40), glowO=0.10, grid="#5B5BD6", gridO=0.05, rule=0.14, star="#B7791F",
    ),
}

LANG_COLORS = {
    "Python": "#3572A5", "TypeScript": "#3178C6", "JavaScript": "#F1E05A",
    "HTML": "#E34C26", "CSS": "#563D7C", "C": "#555555", "Java": "#B07219",
}

# Card content: descriptions are taken from the repository descriptions / the
# existing profile README. "stats": "github" shows live star + fork counts;
# "live" is used for Staye, whose source repository is private.
PROJECTS = [
    dict(slug="awesome-ai-agents-2026", repo="Zijian-Ni/awesome-ai-agents-2026", index="01",
         tag="CURATED INDEX", tone=1, title="Awesome AI Agents 2026",
         lines=["1,850+ resources across 38 categories (en/zh/ja)", "with Agent Almanac & CI freshness gates."],
         lang="Python", pills=["1850+ Entries", "Trilingual"], stats="github", link="github.com/Zijian-Ni/awesome-ai-agents-2026"),
    dict(slug="staye", repo=None, index="02",
         tag="FULL-STACK", tone=0, title="Staye",
         lines=["Cross-border short-stay platform — 3-rail live", "payments, dual-region Neon WAL & 2,200+ tests."],
         lang="TypeScript", pills=["Next.js 16", "Neon WAL", "3-Rail Pay"], stats="live", link="stayewith.com"),
    dict(slug="tianji", repo="Zijian-Ni/tianji", index="03",
         tag="PYTHON LIB", tone=2, title="Tianji 天机",
         lines=["Chinese metaphysics library & offline web app:", "BaZi (八字), Liu Yao (六爻), Zi Wei Dou Shu."],
         lang="Python", pills=["BaZi", "Liu Yao", "Zi Wei"], stats="github", link="github.com/Zijian-Ni/tianji"),
    dict(slug="earlycall", repo="Zijian-Ni/earlycall", index="04",
         tag="AI EVALS", tone=0, title="earlycall",
         lines=["Sequential testing for LLM & agent A/B evals —", "40% avg compute savings, guaranteed error rate."],
         lang="Python", pills=["LLM Evals", "Zero Deps"], stats="github", link="github.com/Zijian-Ni/earlycall"),
    dict(slug="aurora-qa", repo="Zijian-Ni/aurora-qa", index="05",
         tag="AGENT QA", tone=1, title="Aurora QA",
         lines=["AI QA with evidence grading — severity", "is capped by what can be proven."],
         lang="TypeScript", pills=["Multi-Agent", "MCP Server", "SARIF"], stats="github", link="github.com/Zijian-Ni/aurora-qa"),
    dict(slug="agent-replay", repo="Zijian-Ni/agent-replay", index="06",
         tag="TRACING", tone=2, title="Agent Replay Debugger",
         lines=["Record, replay, and time-travel-debug", "AI agent execution traces."],
         lang="TypeScript", pills=["Replay", "Vite Viewer", "CLI"], stats="github", link="github.com/Zijian-Ni/agent-replay"),
]

W, H = 580, 264


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def load_cache():
    try:
        with open(CACHE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def fetch_repo(repo, token):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}",
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "profile-card-updater",
            "X-GitHub-Api-Version": "2022-11-28",
            **({"Authorization": f"Bearer {token}"} if token else {}),
        },
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.load(r)
    return {
        "stars": int(data.get("stargazers_count", 0)),
        "forks": int(data.get("forks_count", 0)),
        "language": data.get("language"),
    }


def fmt(n):
    return f"{n/1000:.1f}k" if n >= 1000 else str(n)


def pill_width(label, fs=13):
    w = 0
    for ch in label:
        w += fs * (1.0 if ord(ch) > 0x2E80 else 0.56)
    return w + 22


def card(p, theme_name, stats):
    t = THEMES[theme_name]
    d = theme_name == "dark"
    a, tg = t["accent"], t["tag"]
    tone = tg[p["tone"]]
    bo = t["borderO"]

    # top-right meta: index + arrow
    parts = []
    parts.append(f'<text x="{W-28}" y="50" text-anchor="end" font-family="{MONO}" font-size="13" letter-spacing="2" fill="{t["faint"]}">{p["index"]} ↗</text>')

    # category tag
    tag_w = len(p["tag"]) * 12 * 0.62 + 12 * 1.8 + 26
    parts.append(
        f'<rect x="28" y="28" width="{tag_w:.1f}" height="26" rx="13" fill="{tone}" fill-opacity="{0.12 if d else 0.09}" stroke="{tone}" stroke-opacity="0.45"/>'
        f'<circle cx="42" cy="41" r="3.5" fill="{tone}"/>'
        f'<text x="52" y="45.5" font-family="{MONO}" font-size="12" font-weight="600" letter-spacing="1.8" fill="{tone}">{esc(p["tag"])}</text>'
    )

    # title + description
    parts.append(f'<text x="28" y="100" font-family="{SANS}" font-size="27" font-weight="700" fill="{t["text"]}">{esc(p["title"])}</text>')
    for i, line in enumerate(p["lines"]):
        parts.append(f'<text x="28" y="{132 + i*25}" font-family="{SANS}" font-size="16" fill="{t["sub"]}">{esc(line)}</text>')

    # pills row
    px = 28
    lang = (stats or {}).get("language") or p["lang"]
    lc = LANG_COLORS.get(lang, "#8B8B8B")
    lw = pill_width(lang) + 12
    parts.append(
        f'<rect x="{px}" y="184" width="{lw:.1f}" height="26" rx="8" fill="{t["pillBg"]}" fill-opacity="{t["pillBgO"]}" stroke="{t["pillStroke"]}" stroke-opacity="{t["pillStrokeO"]}"/>'
        f'<circle cx="{px+14}" cy="197" r="4.5" fill="{lc}"/>'
        f'<text x="{px+24}" y="201.5" font-family="{SANS}" font-size="13" font-weight="500" fill="{t["pillText"]}">{esc(lang)}</text>'
    )
    px += lw + 8
    for label in p["pills"]:
        w = pill_width(label)
        if px + w > W - 170:
            break
        parts.append(
            f'<rect x="{px:.1f}" y="184" width="{w:.1f}" height="26" rx="8" fill="{t["pillBg"]}" fill-opacity="{t["pillBgO"]}" stroke="{t["pillStroke"]}" stroke-opacity="{t["pillStrokeO"]}"/>'
            f'<text x="{px + w/2:.1f}" y="201.5" text-anchor="middle" font-family="{SANS}" font-size="13" fill="{t["pillText"]}">{esc(label)}</text>'
        )
        px += w + 8

    # bottom rule + link + stats
    parts.append(f'<line x1="28" y1="224" x2="{W-28}" y2="224" stroke="{"#FFFFFF" if d else "#5B4BC4"}" stroke-opacity="{t["rule"]}"/>')
    parts.append(f'<text x="28" y="248" font-family="{MONO}" font-size="12.5" fill="{t["faint"]}">{esc(p["link"])}</text>')

    if p["stats"] == "github" and stats:
        s, f = fmt(stats["stars"]), fmt(stats["forks"])
        # right aligned: ★ stars   ⑂ forks
        fx = W - 28
        parts.append(f'<text x="{fx}" y="248" text-anchor="end" font-family="{MONO}" font-size="13.5" fill="{t["meta"]}"><tspan fill="{tone}">⑂</tspan> {esc(f)}</text>')
        sx = fx - (len(f) + 2) * 8.2 - 22
        parts.append(f'<text x="{sx:.1f}" y="248" text-anchor="end" font-family="{MONO}" font-size="13.5" fill="{t["meta"]}"><tspan fill="{t["star"]}">★</tspan> {esc(s)}</text>')
    elif p["stats"] == "live":
        parts.append(
            f'<circle cx="{W-118}" cy="243" r="4.5" fill="#22C55E"/>'
            f'<circle cx="{W-118}" cy="243" r="8" fill="#22C55E" opacity="0.22"/>'
            f'<text x="{W-28}" y="248" text-anchor="end" font-family="{MONO}" font-size="13" letter-spacing="1.6" fill="{t["meta"]}">LIVE</text>'
        )

    aria = f'{p["title"]} — {p["tag"]}. ' + " ".join(p["lines"])
    if p["stats"] == "github" and stats:
        aria += f' {stats["stars"]} stars, {stats["forks"]} forks.'

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(aria)}">
  <defs>
    <linearGradient id="surface" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{t["card2"]}"/><stop offset="1" stop-color="{t["card"]}"/>
    </linearGradient>
    <linearGradient id="border" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{a[0]}" stop-opacity="{bo[0]}"/>
      <stop offset="0.5" stop-color="{a[1]}" stop-opacity="{bo[1]}"/>
      <stop offset="1" stop-color="{a[2]}" stop-opacity="{bo[2]}"/>
    </linearGradient>
    <linearGradient id="topline" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{a[0]}" stop-opacity="0"/>
      <stop offset="0.35" stop-color="{tone}" stop-opacity="0.95"/>
      <stop offset="1" stop-color="{a[2]}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.92" cy="0.05" r="0.75">
      <stop offset="0" stop-color="{tone}" stop-opacity="{t["glowO"]}"/>
      <stop offset="1" stop-color="{tone}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M28 0H0V28" fill="none" stroke="{t["grid"]}" stroke-opacity="{t["gridO"]}" stroke-width="1"/>
    </pattern>
    <clipPath id="frame"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18"/></clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="url(#surface)"/>
    <rect x="1" y="1" width="{W-2}" height="{H-2}" fill="url(#grid)"/>
    <rect x="1" y="1" width="{W-2}" height="{H-2}" fill="url(#glow)"/>
    <rect x="40" y="1" width="{W-80}" height="2" fill="url(#topline)"/>
  </g>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="none" stroke="url(#border)" stroke-width="1.3"/>
  {"".join(parts)}
</svg>
'''


def main():
    offline = "--offline" in sys.argv
    token = os.environ.get("GITHUB_TOKEN", "")
    cache = load_cache()
    os.makedirs(CARDS, exist_ok=True)
    changed_stats = False
    for p in PROJECTS:
        if p["repo"] and not offline:
            try:
                fresh = fetch_repo(p["repo"], token)
                if cache.get(p["slug"]) != fresh:
                    changed_stats = True
                cache[p["slug"]] = fresh
                print(f'{p["repo"]}: ★{fresh["stars"]} ⑂{fresh["forks"]} ({fresh["language"]})')
            except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError) as e:
                print(f'warn: could not refresh {p["repo"]}: {e}; keeping cached counts', file=sys.stderr)
        stats = cache.get(p["slug"])
        if p["stats"] == "github" and not stats:
            stats = None  # unknown: the card simply omits the counters
        for theme in ("dark", "light"):
            out = os.path.join(CARDS, f'card-{p["slug"]}-{theme}.svg')
            svg = card(p, theme, stats)
            old = None
            if os.path.exists(out):
                with open(out, encoding="utf-8") as f:
                    old = f.read()
            if old != svg:
                with open(out, "w", encoding="utf-8") as f:
                    f.write(svg)
                print("updated", os.path.relpath(out, ROOT))
    cache["_updated"] = cache.get("_updated") if not changed_stats and cache.get("_updated") else datetime.now(timezone.utc).strftime("%Y-%m-%d")
    with open(CACHE, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=2, ensure_ascii=False, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
