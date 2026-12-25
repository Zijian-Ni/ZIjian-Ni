#!/usr/bin/env python3
"""Generate the v3 Aurora add-on SVG assets for the GitHub profile README.

Only NEW files are written (metrics strip, ship log, ecosystem map, journey
timeline, collaboration CTA). Every existing asset (hero, typing, status,
bento, headers, tech, footer, project cards) is left byte-for-byte untouched,
so the owner's edits and .github/scripts/update_cards.py stay compatible.

Every string below is copied from facts already stated in README.md.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

SANS = "Inter, 'Segoe UI', 'Helvetica Neue', Arial, 'Noto Sans CJK SC', 'PingFang SC', 'Microsoft YaHei', sans-serif"
MONO = "'Geist Mono', 'JetBrains Mono', 'SFMono-Regular', Menlo, Consolas, 'Noto Sans Mono CJK SC', monospace"

DARK = dict(
    name="dark",
    card="#0C1124", card2="#111833", inner="#0A0F22",
    stroke="#FFFFFF", strokeO=0.10,
    text="#F4F6FF", sub="#C9D1F0", meta="#98A3CC", faint="#6F7BA6",
    accent=("#5EEAD4", "#A277FF", "#F0ABFC"),
    accentText=("#5EEAD4", "#B9A3FF", "#F0ABFC"),
    pillBg="#FFFFFF", pillBgO=0.05, pillStroke="#FFFFFF", pillStrokeO=0.14,
    grid="#8EA2FF", gridO=0.06,
)
LIGHT = dict(
    name="light",
    card="#FFFFFF", card2="#F6F5FF", inner="#F8F7FF",
    stroke="#5B4BC4", strokeO=0.16,
    text="#141033", sub="#2E2A55", meta="#56527E", faint="#7C78A0",
    accent=("#0D9488", "#7C3AED", "#C026D3"),
    accentText=("#0F766E", "#6D28D9", "#A21CAF"),
    pillBg="#6D5BD0", pillBgO=0.06, pillStroke="#6D5BD0", pillStrokeO=0.22,
    grid="#5B5BD6", gridO=0.06,
)


def write(name, content):
    path = os.path.join(ASSETS, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", os.path.relpath(path, ROOT))


def defs(t, gid="accent"):
    d = t["name"] == "dark"
    a = t["accent"]
    return f'''
    <linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{a[0]}"/><stop offset="0.5" stop-color="{a[1]}"/><stop offset="1" stop-color="{a[2]}"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="-0.6 0; 0.6 0; -0.6 0" dur="9s" repeatCount="indefinite"/>
    </linearGradient>
    <linearGradient id="numg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{a[0]}"/><stop offset="1" stop-color="{a[1]}"/>
    </linearGradient>
    <linearGradient id="surface" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{t["card"]}"/><stop offset="1" stop-color="{t["card2"]}"/>
    </linearGradient>
    <linearGradient id="border" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{a[0]}" stop-opacity="{0.55 if d else 0.45}"/>
      <stop offset="0.5" stop-color="{a[1]}" stop-opacity="{0.45 if d else 0.38}"/>
      <stop offset="1" stop-color="{a[2]}" stop-opacity="{0.55 if d else 0.45}"/>
    </linearGradient>
    <radialGradient id="glowL" cx="0.08" cy="0" r="0.8">
      <stop offset="0" stop-color="{a[1]}" stop-opacity="{0.22 if d else 0.10}"/>
      <stop offset="1" stop-color="{a[1]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowR" cx="0.95" cy="1" r="0.8">
      <stop offset="0" stop-color="{a[0]}" stop-opacity="{0.16 if d else 0.09}"/>
      <stop offset="1" stop-color="{a[0]}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M32 0H0V32" fill="none" stroke="{t["grid"]}" stroke-opacity="{t["gridO"]}" stroke-width="1"/>
    </pattern>'''


def frame_open(t, W, H, rx=18):
    return f'''  <g clip-path="url(#frame)">
    <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="{rx}" fill="url(#surface)"/>
    <rect x="1" y="1" width="{W-2}" height="{H-2}" fill="url(#grid)"/>
    <rect x="1" y="1" width="{W-2}" height="{H-2}" fill="url(#glowL)"/>
    <rect x="1" y="1" width="{W-2}" height="{H-2}" fill="url(#glowR)"/>'''


def frame_close(t, W, H, rx=18):
    return f'''    <rect x="1" y="{H-4}" width="{W-2}" height="3" fill="url(#accent)" opacity="0.85"/>
  </g>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="{rx}" fill="none" stroke="url(#border)" stroke-width="1.4"/>
</svg>
'''


def clip(W, H, rx=18):
    return f'<clipPath id="frame"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="{rx}"/></clipPath>'


def head(W, H, label):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">'


# ---------------------------------------------------------------- METRICS STRIP
METRICS = [
    ("30", "Public Repos", "公开仓库"),
    ("307+", "Total Stars", "总星标"),
    ("146", "Forks", "Fork 数"),
    ("9", "Live Demos", "在线演示站"),
    ("1,850+", "Curated Resources", "精选资源 · 38 类"),
    ("40%", "Avg Eval Compute Saved", "评测算力平均节省"),
]


def metrics(t):
    d = t["name"] == "dark"
    a = t["accent"]
    at = t["accentText"]
    W, H = 1200, 150
    n = len(METRICS)
    cw = (W - 2) / n
    cells = []
    for i, (num, en, zh) in enumerate(METRICS):
        cx = 1 + cw * i + cw / 2
        col = at[i % 3]
        if i:
            x = 1 + cw * i
            cells.append(f'    <line x1="{x:.1f}" y1="34" x2="{x:.1f}" y2="{H-34}" stroke="{t["stroke"]}" stroke-opacity="{0.10 if d else 0.16}"/>')
        cells.append(f'    <text x="{cx:.1f}" y="76" text-anchor="middle" font-family="{SANS}" font-size="44" font-weight="700" fill="{col}" letter-spacing="-0.5">{num}</text>')
        cells.append(f'    <text x="{cx:.1f}" y="106" text-anchor="middle" font-family="{SANS}" font-size="16" font-weight="600" fill="{t["text"]}">{en}</text>')
        cells.append(f'    <text x="{cx:.1f}" y="128" text-anchor="middle" font-family="{SANS}" font-size="13.5" fill="{t["meta"]}" letter-spacing="1">{zh}</text>')
    body = "\n".join(cells)
    label = "Impact metrics: 30 public repos, 307+ total stars, 146 forks, 9 live demos, 1,850+ curated resources, 40% average eval compute saved"
    return f'''{head(W, H, label)}
  <defs>{defs(t)}
    {clip(W, H)}
  </defs>
{frame_open(t, W, H)}
    <rect x="1" y="1" width="{W-2}" height="3" fill="url(#accent)" opacity="0.0"/>
{body}
{frame_close(t, W, H)}'''


# ---------------------------------------------------------------- SHIP LOG
SHIPLOG = [
    ("2026.12", "SHIPPED", 0, "earlycall", "Sequential LLM/agent A/B evals · guaranteed error rate", "40% avg compute saved · 4,816 races"),
    ("2026.12", "PRODUCTION v2", 1, "Staye", "3-rail live payments · SG + London Neon PG 18 WAL sync", "236 test files · 2,214+ tests green"),
    ("2026.12", "SCALED", 2, "Awesome AI Agents 2026", "1,850+ resources · 38 categories · en / zh / ja lockstep", "262★ · 143⑂ · Agent Almanac"),
    ("2026.12", "OPS &amp; R&amp;D", 0, "Aurora Cloud Ops &amp; Spatial R&amp;D", "aurora-paas · aurora-sentinel 24/7 · Vision Pro WebXR", "6-server sentinel · 90 fps hand-tracking"),
    ("2026.08–11", "EXPANDED", 1, "Aurora Evidence Suite &amp; Tianji 天机", "Local-first agent trust tooling · multi-server hardening", "Tianji 19★ · Evidence Suite portal"),
]


def shiplog(t):
    d = t["name"] == "dark"
    a = t["accent"]
    at = t["accentText"]
    W = 1200
    top = 62
    rh = 66
    H = top + rh * len(SHIPLOG) + 18
    rail_x = 196
    rows = []
    for i, (date, tag, ci, title, desc, metric) in enumerate(SHIPLOG):
        y = top + rh * i
        cy = y + rh / 2
        col = at[ci]
        base = a[ci]
        if i < len(SHIPLOG) - 1:
            rows.append(f'    <line x1="{rail_x}" y1="{cy+9:.1f}" x2="{rail_x}" y2="{cy+rh-9:.1f}" stroke="url(#accent)" stroke-width="2" opacity="0.45"/>')
        rows.append(f'    <text x="{rail_x-30}" y="{cy+6:.1f}" text-anchor="end" font-family="{MONO}" font-size="18" font-weight="600" fill="{t["text"]}">{date}</text>')
        rows.append(f'    <circle cx="{rail_x}" cy="{cy:.1f}" r="9" fill="{base}" opacity="0.18"/>')
        rows.append(f'    <circle cx="{rail_x}" cy="{cy:.1f}" r="4.5" fill="{col}"/>')
        tx = rail_x + 32
        rows.append(f'    <text x="{tx}" y="{cy-6:.1f}" font-family="{SANS}" font-size="21" font-weight="700" fill="{t["text"]}">{title}</text>')
        rows.append(f'    <text x="{tx}" y="{cy+22:.1f}" font-family="{SANS}" font-size="16" fill="{t["sub"]}">{desc}</text>')
        # tag chip + metric on the right
        tag_w = len(tag.replace("&amp;", "&")) * 8.2 + 22
        rx1 = W - 36 - tag_w
        rows.append(f'    <rect x="{rx1:.1f}" y="{cy-27:.1f}" width="{tag_w:.1f}" height="24" rx="12" fill="{base}" fill-opacity="{0.14 if d else 0.10}" stroke="{base}" stroke-opacity="0.45"/>')
        rows.append(f'    <text x="{rx1 + tag_w/2:.1f}" y="{cy-10:.1f}" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="600" letter-spacing="1.2" fill="{col}">{tag}</text>')
        rows.append(f'    <text x="{W-36}" y="{cy+22:.1f}" text-anchor="end" font-family="{MONO}" font-size="14.5" fill="{t["meta"]}">{metric}</text>')
        if i:
            rows.append(f'    <line x1="{tx}" y1="{y}" x2="{W-36}" y2="{y}" stroke="{t["stroke"]}" stroke-opacity="{0.07 if d else 0.12}"/>')
    body = "\n".join(rows)
    label = "Ship log: 2026.12 earlycall, Staye Production v2, Awesome AI Agents 2026, Aurora Cloud Ops and Spatial R&amp;D; 2026.08–11 Aurora Evidence Suite and Tianji"
    return f'''{head(W, H, label)}
  <defs>{defs(t)}
    {clip(W, H)}
  </defs>
{frame_open(t, W, H)}
    <text x="36" y="42" font-family="{MONO}" font-size="14" letter-spacing="2.4" fill="{t["meta"]}">SHIP LOG · 交付日志</text>
    <text x="{W-36}" y="42" text-anchor="end" font-family="{MONO}" font-size="13" letter-spacing="1.6" fill="{t["faint"]}">2026.08 → 2026.12 · 5 ENTRIES</text>
    <line x1="36" y1="56" x2="{W-36}" y2="56" stroke="{t["stroke"]}" stroke-opacity="{0.08 if d else 0.14}"/>
{body}
{frame_close(t, W, H)}'''


# ---------------------------------------------------------------- ECOSYSTEM MAP
ECO = [
    ("LIVE PRODUCTS", "已上线产品", 0, [
        ("Staye", "stayewith.com · 3-rail live pay"),
        ("Philiapedia 云庠教育", "philiapedia.com · since 2023"),
    ]),
    ("EVALS &amp; AGENT TRUST", "评测与可信", 1, [
        ("earlycall", "sequential A/B evals"),
        ("Aurora QA", "evidence-graded QA"),
        ("Agent Replay Debugger", "record · replay · debug"),
        ("Aurora Evidence Suite", "9 local-first repos"),
    ]),
    ("OPEN SOURCE &amp; CATALOG", "开源与目录", 2, [
        ("Awesome AI Agents 2026", "1,850+ · 262★ · 143⑂"),
        ("Tianji 天机", "offline web app · 19★"),
        ("SemantiCache", "semantic LLM cache"),
        ("MCP Gateway · Bilibili MCP", "MCP infrastructure"),
    ]),
    ("AURORA UNIVERSE &amp; OPS", "极光宇宙与运维", 0, [
        ("OpenClaw 2026.11 Fleet", "24/7 · 102K+ KB files"),
        ("aurora-paas · sentinel", "deploy CLI · 24/7 monitor"),
        ("Vision Pro WebXR", "spatial R&amp;D · Dec 2026"),
        ("Lord of Mysteries Mod", "Forge 1.20.1 · w/ Herdeny"),
    ]),
]


def ecosystem(t):
    d = t["name"] == "dark"
    a = t["accent"]
    at = t["accentText"]
    W, H = 1200, 372
    pad = 22
    gap = 16
    cw = (W - pad * 2 - gap * 3) / 4
    top = 66
    ch = H - top - 22
    cols = []
    for i, (en, zh, ci, items) in enumerate(ECO):
        x = pad + i * (cw + gap)
        col = at[ci]
        base = a[ci]
        cols.append(f'    <rect x="{x:.1f}" y="{top}" width="{cw:.1f}" height="{ch}" rx="14" fill="{t["pillBg"]}" fill-opacity="{0.035 if d else 0.035}" stroke="{t["stroke"]}" stroke-opacity="{0.10 if d else 0.16}"/>')
        cols.append(f'    <rect x="{x:.1f}" y="{top}" width="{cw:.1f}" height="3" rx="1.5" fill="{base}" opacity="0.9"/>')
        cols.append(f'    <text x="{x+18:.1f}" y="{top+32}" font-family="{MONO}" font-size="13" font-weight="600" letter-spacing="1.4" fill="{col}">{en}</text>')
        cols.append(f'    <text x="{x+18:.1f}" y="{top+54}" font-family="{SANS}" font-size="13.5" fill="{t["faint"]}" letter-spacing="1">{zh}</text>')
        for j, (name, sub) in enumerate(items):
            iy = top + 86 + j * 52
            cols.append(f'    <circle cx="{x+23:.1f}" cy="{iy-5}" r="3.5" fill="{col}"/>')
            cols.append(f'    <text x="{x+36:.1f}" y="{iy}" font-family="{SANS}" font-size="16.5" font-weight="600" fill="{t["text"]}">{name}</text>')
            cols.append(f'    <text x="{x+36:.1f}" y="{iy+20}" font-family="{SANS}" font-size="13.5" fill="{t["meta"]}">{sub}</text>')
    body = "\n".join(cols)
    label = "Ecosystem map: live products (Staye, Philiapedia); evals and agent trust (earlycall, Aurora QA, Agent Replay Debugger, Aurora Evidence Suite); open source and catalog (Awesome AI Agents 2026, Tianji, SemantiCache, MCP Gateway, Bilibili MCP); Aurora Universe and ops (OpenClaw 2026.11 fleet, aurora-paas, aurora-sentinel, Vision Pro WebXR, Lord of Mysteries mod)"
    return f'''{head(W, H, label)}
  <defs>{defs(t)}
    {clip(W, H)}
  </defs>
{frame_open(t, W, H)}
    <text x="36" y="42" font-family="{MONO}" font-size="14" letter-spacing="2.4" fill="{t["meta"]}">ECOSYSTEM MAP · 生态全景</text>
    <text x="{W-36}" y="42" text-anchor="end" font-family="{MONO}" font-size="13" letter-spacing="1.6" fill="{t["faint"]}">30 PUBLIC REPOS · 9 LIVE DEMOS</text>
    <line x1="36" y1="54" x2="{W-36}" y2="54" stroke="{t["stroke"]}" stroke-opacity="{0.08 if d else 0.14}"/>
{body}
{frame_close(t, W, H)}'''


# ---------------------------------------------------------------- JOURNEY TIMELINE
JOURNEY = [
    ("2026.12", 0, "Shipped earlycall &amp; Interactive Explorer", "40% avg savings · 4,816 SWE-bench Verified races"),
    ("2026.12", 1, "Staye Production v2 &amp; Dual-Region WAL", "3-rail live payments · SG + London Neon PG 18 WAL"),
    ("2026.12", 2, "Multi-Server Security Hardening, aurora-paas &amp; aurora-sentinel", "systemd-isolated deploy CLI · 24/7 6-node monitor"),
    ("2026.12", 0, "Apple Vision Pro WebXR &amp; Spatial HUD R&amp;D", "90 fps · 25-joint hand-tracking · Three.js"),
    ("2026.11", 1, "OpenClaw 2026.11 Upgrade &amp; Tianji Offline Release", "100+ skills aligned · Tianji 19★ · 3⑂"),
    ("2026.09", 2, "Multi-Node Aurora Fleet Federation", "macOS 小雨 + Tokyo cloud 小恋 · Tailscale mesh"),
    ("2026.08", 0, "Aurora Evidence Suite Launch", "9 local-first agent trust repos · 102K+ KB / 241K+ vectors"),
    ("2026.07", 1, "Graduated — University of Leeds", "BSc (Hons) CS with AI · Class II Division i / 2:1"),
]


def timeline(t):
    d = t["name"] == "dark"
    a = t["accent"]
    at = t["accentText"]
    W = 1200
    top = 60
    rh = 60
    H = top + rh * len(JOURNEY) + 12
    rail_x = 176
    rows = []
    for i, (date, ci, title, out) in enumerate(JOURNEY):
        y = top + rh * i
        cy = y + rh / 2
        col = at[ci]
        base = a[ci]
        if i < len(JOURNEY) - 1:
            rows.append(f'    <line x1="{rail_x}" y1="{cy+8:.1f}" x2="{rail_x}" y2="{cy+rh-8:.1f}" stroke="url(#accent)" stroke-width="2" opacity="0.4"/>')
        rows.append(f'    <text x="{rail_x-28}" y="{cy+6:.1f}" text-anchor="end" font-family="{MONO}" font-size="17" font-weight="600" fill="{t["text"]}">{date}</text>')
        rows.append(f'    <circle cx="{rail_x}" cy="{cy:.1f}" r="8" fill="{base}" opacity="0.18"/>')
        rows.append(f'    <circle cx="{rail_x}" cy="{cy:.1f}" r="4" fill="{col}"/>')
        tx = rail_x + 30
        rows.append(f'    <text x="{tx}" y="{cy-3:.1f}" font-family="{SANS}" font-size="19" font-weight="600" fill="{t["text"]}">{title}</text>')
        rows.append(f'    <text x="{tx}" y="{cy+21:.1f}" font-family="{MONO}" font-size="14.5" fill="{t["meta"]}">{out}</text>')
        if i:
            rows.append(f'    <line x1="{tx}" y1="{y}" x2="{W-36}" y2="{y}" stroke="{t["stroke"]}" stroke-opacity="{0.07 if d else 0.12}"/>')
    body = "\n".join(rows)
    label = "Journey timeline, Jul – Dec 2026: earlycall, Staye Production v2, multi-server security hardening with aurora-paas and aurora-sentinel, Apple Vision Pro WebXR R&amp;D, OpenClaw 2026.11 and Tianji, multi-node Aurora fleet federation, Aurora Evidence Suite launch, graduation from the University of Leeds"
    return f'''{head(W, H, label)}
  <defs>{defs(t)}
    {clip(W, H)}
  </defs>
{frame_open(t, W, H)}
    <text x="36" y="42" font-family="{MONO}" font-size="14" letter-spacing="2.4" fill="{t["meta"]}">TIMELINE · 时间线</text>
    <text x="{W-36}" y="42" text-anchor="end" font-family="{MONO}" font-size="13" letter-spacing="1.6" fill="{t["faint"]}">2026.07 → 2026.12 · 8 MILESTONES</text>
    <line x1="36" y1="56" x2="{W-36}" y2="56" stroke="{t["stroke"]}" stroke-opacity="{0.08 if d else 0.14}"/>
{body}
{frame_close(t, W, H)}'''


# ---------------------------------------------------------------- COLLAB CTA
CTA_ITEMS = [
    (1, "AI Evaluation, Reliability &amp; Agent Infrastructure R&amp;D"),
    (2, "Open Source Contributions"),
    (0, "Innovative Project Ideas (Evals / MCP / Agent Memory / Security / Edge &amp; Spatial AI)"),
    (1, "Aurora Universe Expansion"),
    (2, "Startup &amp; Product Opportunities — Philiapedia · Staye"),
]


def cta(t):
    d = t["name"] == "dark"
    a = t["accent"]
    at = t["accentText"]
    W, H = 1200, 288
    parts = []
    # header band
    parts.append(f'    <text x="44" y="52" font-family="{MONO}" font-size="14" letter-spacing="2.6" fill="{at[0]}">OPEN TO COLLABORATION · 欢迎合作</text>')
    parts.append(f'    <text x="44" y="100" font-family="{SANS}" font-size="34" font-weight="700" fill="{t["text"]}" letter-spacing="-0.3">Let\'s Build the Future Together</text>')
    parts.append(f'    <text x="{W-44}" y="98" text-anchor="end" font-family="{SANS}" font-size="20" fill="{t["meta"]}" letter-spacing="2">让我们一起构建未来</text>')
    parts.append(f'    <line x1="44" y1="122" x2="{W-44}" y2="122" stroke="{t["stroke"]}" stroke-opacity="{0.08 if d else 0.14}"/>')
    # hiring panel
    parts.append(f'    <rect x="44" y="146" width="440" height="118" rx="14" fill="{a[1]}" fill-opacity="{0.12 if d else 0.07}" stroke="{a[1]}" stroke-opacity="0.40"/>')
    parts.append(f'    <circle cx="72" cy="180" r="5" fill="{at[0]}"/>')
    parts.append(f'    <circle cx="72" cy="180" r="10" fill="{a[0]}" opacity="0.22"/>')
    parts.append(f'    <text x="92" y="187" font-family="{SANS}" font-size="21" font-weight="700" fill="{t["text"]}">Hiring? I\'m available</text>')
    parts.append(f'    <text x="68" y="220" font-family="{SANS}" font-size="16" fill="{t["sub"]}">AI / Agent Engineering · Full-Stack (TypeScript + Python)</text>')
    parts.append(f'    <text x="68" y="246" font-family="{SANS}" font-size="16" fill="{t["meta"]}">flexible start, remote or on-site</text>')
    lx = 524
    parts.append(f'    <line x1="{lx-22}" y1="146" x2="{lx-22}" y2="264" stroke="{t["stroke"]}" stroke-opacity="{0.10 if d else 0.16}"/>')
    for i, (ci, txt) in enumerate(CTA_ITEMS):
        y = 160 + i * 26
        col = at[ci]
        parts.append(f'    <rect x="{lx}" y="{y-15}" width="22" height="22" rx="7" fill="{a[ci]}" fill-opacity="{0.16 if d else 0.10}" stroke="{a[ci]}" stroke-opacity="0.45"/>')
        parts.append(f'    <text x="{lx+11}" y="{y+1}" text-anchor="middle" font-family="{MONO}" font-size="11.5" font-weight="600" fill="{col}">0{i+1}</text>')
        parts.append(f'    <text x="{lx+34}" y="{y+1}" font-family="{SANS}" font-size="16" fill="{t["sub"]}">{txt}</text>')
    body = "\n".join(parts)
    label = "Open to collaboration: Hiring? I'm available — AI / Agent Engineering, Full-Stack (TypeScript + Python), flexible start, remote or on-site. AI Evaluation, Reliability and Agent Infrastructure R&amp;D; Open Source Contributions; Innovative Project Ideas; Aurora Universe Expansion; Startup and Product Opportunities — Philiapedia, Staye."
    return f'''{head(W, H, label)}
  <defs>{defs(t)}
    {clip(W, H, 20)}
  </defs>
{frame_open(t, W, H, 20)}
{body}
{frame_close(t, W, H, 20)}'''


def main():
    for t in (DARK, LIGHT):
        n = t["name"]
        write(f"metrics-{n}.svg", metrics(t))
        write(f"shiplog-{n}.svg", shiplog(t))
        write(f"ecosystem-{n}.svg", ecosystem(t))
        write(f"timeline-{n}.svg", timeline(t))
        write(f"cta-{n}.svg", cta(t))


if __name__ == "__main__":
    main()
