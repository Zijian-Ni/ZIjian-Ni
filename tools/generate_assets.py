#!/usr/bin/env python3
"""Generate the v2 Aurora-themed SVG assets for the GitHub profile README.

Writes dark + light variants of: hero banner, section headers, latest-updates
status card, identity bento grid, tech architecture panel, dividers and footer.
Project cards are generated separately by .github/scripts/update_cards.py
(same visual language), which GitHub Actions re-runs daily with live counts.

Only verified facts from the existing profile README / public repos are used.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

SANS = "Inter, 'Segoe UI', 'Helvetica Neue', Arial, 'Noto Sans CJK SC', 'PingFang SC', 'Microsoft YaHei', sans-serif"
MONO = "'Geist Mono', 'JetBrains Mono', 'SFMono-Regular', Menlo, Consolas, 'Noto Sans Mono CJK SC', monospace"

DARK = dict(
    name="dark",
    bg0="#070A16", bg1="#0B1022", bg2="#0E1530",
    card="#0C1124", card2="#111833", cardO=0.92,
    stroke="#FFFFFF", strokeO=0.10,
    text="#F4F6FF", sub="#C9D1F0", meta="#98A3CC", faint="#6F7BA6",
    accent=("#5EEAD4", "#A277FF", "#F0ABFC"),
    accentText=("#5EEAD4", "#B9A3FF", "#F0ABFC"),
    pillBg="#FFFFFF", pillBgO=0.05, pillStroke="#FFFFFF", pillStrokeO=0.14, pillText="#D6DCF7",
    grid="#8EA2FF", gridO=0.06,
    star="#FFFFFF",
    term="#080C1A",
)
LIGHT = dict(
    name="light",
    bg0="#F8F7FF", bg1="#F2F1FF", bg2="#EAF7F6",
    card="#FFFFFF", card2="#F6F5FF", cardO=0.86,
    stroke="#5B4BC4", strokeO=0.16,
    text="#141033", sub="#2E2A55", meta="#56527E", faint="#7C78A0",
    accent=("#0D9488", "#7C3AED", "#C026D3"),
    accentText=("#0F766E", "#6D28D9", "#A21CAF"),
    pillBg="#6D5BD0", pillBgO=0.06, pillStroke="#6D5BD0", pillStrokeO=0.22, pillText="#2E2A55",
    grid="#5B5BD6", gridO=0.06,
    star="#6D5BD0",
    term="#FFFFFF",
)


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def rng(seed):
    s = seed & 0xFFFFFFFF
    while True:
        s = (s * 1664525 + 1013904223) & 0xFFFFFFFF
        yield s / 4294967296


def write(name, content):
    path = os.path.join(ASSETS, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", os.path.relpath(path, ROOT))


def accent_gradient(t, gid="accent", animate=True):
    a = t["accent"]
    anim = '<animateTransform attributeName="gradientTransform" type="translate" values="-0.6 0; 0.6 0; -0.6 0" dur="9s" repeatCount="indefinite"/>' if animate else ""
    return f'''<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{a[0]}"/><stop offset="0.5" stop-color="{a[1]}"/><stop offset="1" stop-color="{a[2]}"/>{anim}
    </linearGradient>'''


# ---------------------------------------------------------------- HERO
def stars(t, seed, n, w, h):
    r = rng(seed)
    out = []
    for _ in range(n):
        x, y = round(next(r) * w), round(next(r) * h)
        rad = f"{0.6 + next(r) * 1.3:.2f}"
        tw = next(r) < 0.35
        dur = f"{2.5 + next(r) * 4:.1f}"
        delay = f"{next(r) * 5:.1f}"
        cls = f' class="tw" style="animation-duration:{dur}s;animation-delay:-{delay}s"' if tw else ""
        op = t["starO"] * (0.4 + next(r) * 0.6)
        out.append(f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{t["star"]}" opacity="{op:.2f}"{cls}/>')
    return "".join(out)


def hero(t):
    d = t["name"] == "dark"
    t = dict(t)
    t["starO"] = 0.9 if d else 0.45
    chipFillO = 0.05 if d else 0.55
    chipStrokeO = 0.14 if d else 0.22
    panelO = 0.035 if d else 0.35
    panelStrokeO = 0.10 if d else 0.16
    bands = [
        (["#2DD4BF", "#34D399", "#22D3EE"], 0.55 if d else 0.42),
        (["#8B5CF6", "#A277FF", "#C084FC"], 0.50 if d else 0.36),
        (["#22D3EE" if d else "#38BDF8", "#818CF8", "#A277FF"], 0.38 if d else 0.28),
    ]
    bg = ("#05070F", "#0A0F24", "#0D1430") if d else ("#F8F7FF", "#F1F0FF", "#E8F6F5")
    name1, name2 = ("#F8FAFF", "#C4B5FD") if d else ("#141033", "#6D28D9")
    orbit = "#A5B4FC" if d else "#7C6FD6"
    node = "#5EEAD4" if d else "#0D9488"
    core1, core2 = ("#E9D5FF", "#7C3AED")
    chipText = "#DDE3FA" if d else "#2E2A55"
    sub = "#D7DDF5" if d else "#2E2A55"
    meta = "#9AA6CF" if d else "#5B5680"
    faint = "#6F7BA6" if d else "#7C78A0"
    label = "#A5B0DA" if d else "#7C78A0"
    a = t["accent"]
    band_defs = "\n    ".join(
        f'''<linearGradient id="band{i}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{c[0]}" stop-opacity="0"/><stop offset="0.3" stop-color="{c[1]}" stop-opacity="1"/>
      <stop offset="0.65" stop-color="{c[2]}" stop-opacity="0.9"/><stop offset="1" stop-color="{c[2]}" stop-opacity="0"/>
    </linearGradient>''' for i, (c, _) in enumerate(bands))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="380" viewBox="0 0 1200 380" role="img" aria-label="Zijian Ni — CS with AI @ University of Leeds — AI Agent Architect — Building Aurora Universe">
  <title>Zijian Ni · Aurora Universe</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{bg[0]}"/><stop offset="0.55" stop-color="{bg[1]}"/><stop offset="1" stop-color="{bg[2]}"/>
    </linearGradient>
    {accent_gradient(t)}
    <linearGradient id="nameg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{name1}"/><stop offset="0.7" stop-color="{name1}"/><stop offset="1" stop-color="{name2}"/>
    </linearGradient>
    {band_defs}
    <radialGradient id="halo" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="{core2}" stop-opacity="{0.55 if d else 0.30}"/>
      <stop offset="0.6" stop-color="{a[0]}" stop-opacity="{0.12 if d else 0.08}"/>
      <stop offset="1" stop-color="{core2}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="core" cx="0.38" cy="0.35" r="0.7">
      <stop offset="0" stop-color="{core1}"/><stop offset="0.55" stop-color="{a[1]}"/><stop offset="1" stop-color="{core2}"/>
    </radialGradient>
    <filter id="blur1" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="26"/></filter>
    <filter id="blur2" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="38"/></filter>
    <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M40 0H0V40" fill="none" stroke="{t["grid"]}" stroke-opacity="{t["gridO"] + 0.01}" stroke-width="1"/>
    </pattern>
    <clipPath id="frame"><rect x="0" y="0" width="1200" height="380" rx="22"/></clipPath>
    <style>
      .tw {{ animation-name: tw; animation-timing-function: ease-in-out; animation-iteration-count: infinite; }}
      @keyframes tw {{ 0%, 100% {{ opacity: 0.15; }} 50% {{ opacity: 1; }} }}
      .b0 {{ animation: drift0 16s ease-in-out infinite; }}
      .b1 {{ animation: drift1 22s ease-in-out infinite; }}
      .b2 {{ animation: drift2 19s ease-in-out infinite; }}
      @keyframes drift0 {{ 0%, 100% {{ transform: translate(0px, 0px); }} 50% {{ transform: translate(-70px, 14px); }} }}
      @keyframes drift1 {{ 0%, 100% {{ transform: translate(0px, 0px); }} 50% {{ transform: translate(80px, -12px); }} }}
      @keyframes drift2 {{ 0%, 100% {{ transform: translate(0px, 0px) scaleY(1); }} 50% {{ transform: translate(-40px, 10px) scaleY(1.18); }} }}
      .orbitA {{ transform-box: view-box; transform-origin: 930px 186px; animation: spin 48s linear infinite; }}
      .orbitB {{ transform-box: view-box; transform-origin: 930px 186px; animation: spinR 72s linear infinite; }}
      .orbitC {{ transform-box: view-box; transform-origin: 930px 186px; animation: spin 110s linear infinite; }}
      @keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes spinR {{ from {{ transform: rotate(360deg); }} to {{ transform: rotate(0deg); }} }}
      .pulse {{ transform-box: fill-box; transform-origin: center; animation: pulse 4.5s ease-in-out infinite; }}
      @keyframes pulse {{ 0%, 100% {{ opacity: 0.55; transform: scale(1); }} 50% {{ opacity: 1; transform: scale(1.08); }} }}
      .scan {{ animation: scan 7s linear infinite; }}
      @keyframes scan {{ 0% {{ transform: translateX(-260px); opacity: 0; }} 15% {{ opacity: 1; }} 85% {{ opacity: 1; }} 100% {{ transform: translateX(1200px); opacity: 0; }} }}
      @media (prefers-reduced-motion: reduce) {{
        .tw, .b0, .b1, .b2, .orbitA, .orbitB, .orbitC, .pulse, .scan {{ animation: none; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#frame)">
    <rect width="1200" height="380" fill="url(#bg)"/>
    <rect width="1200" height="380" fill="url(#grid)"/>

    <g filter="url(#blur2)" opacity="{bands[2][1]}">
      <path class="b2" d="M-100 70 C 200 -10, 420 120, 700 40 S 1100 90, 1320 20 L 1320 150 C 1000 210, 760 120, 480 190 S 120 130, -100 200 Z" fill="url(#band2)"/>
    </g>
    <g filter="url(#blur1)" opacity="{bands[0][1]}">
      <path class="b0" d="M-120 250 C 160 170, 380 300, 640 220 S 1040 260, 1320 190 L 1320 300 C 1020 360, 720 290, 440 350 S 80 300, -120 360 Z" fill="url(#band0)"/>
    </g>
    <g filter="url(#blur1)" opacity="{bands[1][1]}">
      <path class="b1" d="M-120 310 C 220 250, 460 350, 720 290 S 1080 330, 1320 270 L 1320 400 L -120 400 Z" fill="url(#band1)"/>
    </g>

    <g>{stars(t, 7 if d else 11, 70, 1200, 300)}</g>

    <g font-family="{SANS}">
      <g transform="translate(72 76)">
        <rect x="0" y="-14" width="238" height="28" rx="14" fill="#FFFFFF" fill-opacity="{chipFillO}" stroke="#FFFFFF" stroke-opacity="{chipStrokeO}"/>
        <circle cx="17" cy="0" r="4" fill="{a[0]}" class="pulse"/>
        <text x="31" y="4.5" font-size="12" letter-spacing="2.6" fill="{chipText}" font-family="{MONO}">AURORA UNIVERSE · 极光宇宙</text>
      </g>

      <text x="70" y="184" font-size="80" font-weight="700" letter-spacing="3" fill="url(#nameg)">ZIJIAN NI</text>
      <rect x="74" y="204" width="220" height="4" rx="2" fill="url(#accent)"/>

      <text x="72" y="250" font-size="24" font-weight="500" fill="{sub}">CS with AI @ University of Leeds</text>
      <text x="72" y="287" font-size="19" fill="{meta}"><tspan fill="{a[1] if d else '#6D28D9'}" font-weight="600">AI Agent Architect</tspan><tspan dx="12" fill="{faint}">·</tspan><tspan dx="12">Building Aurora Universe 🌌</tspan></text>
      <text x="72" y="326" font-size="14.5" fill="{meta}" font-family="{MONO}" letter-spacing="0.4">stayewith.com  ·  philiapedia.com  ·  zijian-ni.github.io/portfolio</text>
    </g>

    <g>
      <circle cx="930" cy="186" r="170" fill="url(#halo)"/>
      <circle cx="930" cy="186" r="150" fill="#FFFFFF" fill-opacity="{panelO}" stroke="#FFFFFF" stroke-opacity="{panelStrokeO}"/>
      <g class="orbitC">
        <circle cx="930" cy="186" r="150" fill="none" stroke="{orbit}" stroke-opacity="0.22" stroke-dasharray="2 9"/>
      </g>
      <g class="orbitB">
        <ellipse cx="930" cy="186" rx="124" ry="70" transform="rotate(-24 930 186)" fill="none" stroke="{orbit}" stroke-opacity="0.45" stroke-width="1.2"/>
        <circle cx="806" cy="186" r="5" fill="{a[2]}" transform="rotate(-24 930 186)"/>
        <circle cx="1000" cy="186" r="3.5" fill="{a[1]}" transform="rotate(-24 930 186)"/>
      </g>
      <g class="orbitA">
        <circle cx="930" cy="186" r="96" fill="none" stroke="{orbit}" stroke-opacity="0.55" stroke-width="1.2"/>
        <circle cx="930" cy="90" r="6.5" fill="{node}"/>
        <circle cx="930" cy="90" r="12" fill="{node}" opacity="0.22"/>
        <circle cx="1026" cy="186" r="4.5" fill="{a[1]}"/>
        <circle cx="882" cy="269" r="3.5" fill="{a[2]}"/>
      </g>
      <circle cx="930" cy="186" r="46" fill="{a[1]}" opacity="0.18" filter="url(#soft)" class="pulse"/>
      <circle cx="930" cy="186" r="30" fill="url(#core)"/>
      <ellipse cx="930" cy="186" rx="52" ry="14" transform="rotate(-18 930 186)" fill="none" stroke="{core1}" stroke-opacity="0.7" stroke-width="1.4"/>
    </g>
    <text x="930" y="362" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="2.4" fill="{label}">AURORA · MULTI-AGENT MESH</text>

    <rect x="0" y="376" width="1200" height="4" fill="url(#accent)" opacity="0.9"/>
    <rect class="scan" x="0" y="376" width="180" height="4" fill="#FFFFFF" opacity="{0.55 if d else 0.7}" filter="url(#soft)"/>
    <rect x="0.5" y="0.5" width="1199" height="379" rx="22" fill="none" stroke="#FFFFFF" stroke-opacity="{0.10 if d else 0.0}"/>
    <rect x="0.5" y="0.5" width="1199" height="379" rx="22" fill="none" stroke="{t["stroke"]}" stroke-opacity="{0 if d else 0.18}"/>
  </g>
</svg>
'''


# ---------------------------------------------------------------- SECTION HEADERS
SECTIONS = [
    ("01", "LATEST SIGNALS", "最新动态"),
    ("02", "IDENTITY &amp; VISION", "个人概览"),
    ("03", "FEATURED SYSTEMS", "精选项目"),
    ("04", "AURORA UNIVERSE &amp; APPROACH", "极光宇宙与理念"),
    ("05", "TECH ARCHITECTURE", "技术架构"),
    ("06", "LIVE TELEMETRY", "实时动态"),
    ("07", "JOURNEY &amp; MILESTONES", "历程与里程碑"),
    ("08", "CONNECT", "联系方式"),
]


def header(t, num, en, zh):
    d = t["name"] == "dark"
    a = t["accent"]
    W, H = 1200, 64
    # estimate text widths (monospace ~0.62em)
    en_w = len(en.replace("&amp;", "&")) * 22 * 0.62 + len(en.replace("&amp;", "&")) * 3.2
    zh_w = len(zh) * 19
    right_x = W - 4
    zh_x = right_x - zh_w
    line_start = 64 + 44 + 18 + en_w + 28
    line_end = zh_x - 28
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{num} {en} · {zh}">
  <defs>
    {accent_gradient(t, "accent", False)}
    <linearGradient id="hair" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{a[1]}" stop-opacity="{0.55 if d else 0.45}"/>
      <stop offset="1" stop-color="{a[2]}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="numg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{a[0]}"/><stop offset="1" stop-color="{a[1]}"/>
    </linearGradient>
    <filter id="glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="3"/></filter>
    <style>
      .dot {{ animation: blink 3.6s ease-in-out infinite; }}
      @keyframes blink {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
      @media (prefers-reduced-motion: reduce) {{ .dot {{ animation: none; }} }}
    </style>
  </defs>
  <text x="0" y="41" font-family="{MONO}" font-size="26" font-weight="600" fill="url(#numg)" letter-spacing="1">{num}</text>
  <text x="50" y="40" font-family="{MONO}" font-size="22" fill="{t["faint"]}">//</text>
  <text x="82" y="40" font-family="{MONO}" font-size="22" font-weight="600" letter-spacing="3.2" fill="{t["text"]}">{en}</text>
  <line x1="{line_start:.0f}" y1="33" x2="{line_end:.0f}" y2="33" stroke="url(#hair)" stroke-width="1.2"/>
  <circle class="dot" cx="{line_start + 0:.0f}" cy="33" r="3" fill="{a[0]}"/>
  <text x="{right_x}" y="40" text-anchor="end" font-family="{SANS}" font-size="19" font-weight="500" fill="{t["meta"]}" letter-spacing="2">{zh}</text>
  <rect x="0" y="58" width="{W}" height="1" fill="{t["stroke"]}" fill-opacity="{0.08 if d else 0.12}"/>
  <rect x="0" y="57" width="120" height="3" rx="1.5" fill="url(#accent)"/>
</svg>
'''


# ---------------------------------------------------------------- STATUS CARD (latest updates)
def status(t):
    d = t["name"] == "dark"
    a = t["accent"]
    at = t["accentText"]
    W, H = 1200, 326
    rows = [
        ("01", at[0], "earlycall", "Sequential A/B eval library &amp; live demo · ~40% compute savings across 4,816 SWE-bench Verified races"),
        ("02", at[1], "Staye", "3-rail live payments (Stripe / PayPal / WeChat v3) · SG+UK Neon PG18 WAL sync · 2,200+ tests green"),
        ("03", at[2], "Awesome AI", "1,850+ resources · 38 categories (en/zh/ja) · Agent Almanac live · 262★ / 143⑂ · CI audited"),
        ("04", at[0], "Aurora Ops", "OpenClaw 2026.11 · 102K+ KB (241K vec) · aurora-paas + 24/7 sentinel · Vision Pro WebXR R&amp;D"),
        ("05", at[1], "Open Roles", "BSc (Hons) CS with AI (Leeds, 2:1) · Open to AI / Agent / Full-Stack engineering roles · Flexible start"),
    ]
    lines_svg = []
    for idx, (num, col, tag, desc) in enumerate(rows):
        y = 126 + idx * 34
        lines_svg.append(
            f'      <text x="36" y="{y}" font-family="{MONO}" font-size="14" fill="{col}">{num}</text>\n'
            f'      <text x="68" y="{y}" font-family="{MONO}" font-size="14.5" font-weight="600" fill="{t["text"]}">{tag}</text>\n'
            f'      <text x="184" y="{y}" font-family="{MONO}" font-size="14" fill="{t["faint"]}">│</text>\n'
            f'      <text x="204" y="{y}" font-family="{SANS}" font-size="16" fill="{t["sub"]}">{desc}</text>'
        )
    body = "\n".join(lines_svg)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Latest signals (Dec 2026): earlycall sequential evals, Staye 3-rail live payments and dual-region Neon WAL sync, Awesome AI Agents 2026 at 1850+ resources, Aurora Ops and Vision Pro WebXR R&amp;D, open to AI / Agent / Full-Stack roles.">
  <defs>
    {accent_gradient(t)}
    <linearGradient id="surface" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{t["card"]}"/><stop offset="1" stop-color="{t["card2"]}"/>
    </linearGradient>
    <linearGradient id="border" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{a[0]}" stop-opacity="{0.55 if d else 0.45}"/>
      <stop offset="0.5" stop-color="{a[1]}" stop-opacity="{0.45 if d else 0.38}"/>
      <stop offset="1" stop-color="{a[2]}" stop-opacity="{0.55 if d else 0.45}"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.1" cy="0" r="0.9">
      <stop offset="0" stop-color="{a[1]}" stop-opacity="{0.20 if d else 0.10}"/>
      <stop offset="1" stop-color="{a[1]}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M32 0H0V32" fill="none" stroke="{t["grid"]}" stroke-opacity="{t["gridO"]}" stroke-width="1"/>
    </pattern>
    <clipPath id="frame"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18"/></clipPath>
    <style>
      .cursor {{ animation: blink 1.1s steps(1) infinite; }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      .live {{ animation: pulse 2.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      @keyframes pulse {{ 0%, 100% {{ opacity: 0.5; }} 50% {{ opacity: 1; }} }}
      @media (prefers-reduced-motion: reduce) {{ .cursor, .live {{ animation: none; }} }}
    </style>
  </defs>
  <g clip-path="url(#frame)">
    <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="url(#surface)"/>
    <rect x="1" y="1" width="{W-2}" height="{H-2}" fill="url(#grid)"/>
    <rect x="1" y="1" width="{W-2}" height="{H-2}" fill="url(#glow)"/>
    <!-- terminal title bar -->
    <rect x="1" y="1" width="{W-2}" height="46" fill="{t["pillBg"]}" fill-opacity="{0.03 if d else 0.5}"/>
    <line x1="1" y1="47" x2="{W-1}" y2="47" stroke="{t["stroke"]}" stroke-opacity="{t["strokeO"]}"/>
    <circle cx="28" cy="24" r="5.5" fill="#FF5F57" opacity="0.9"/>
    <circle cx="48" cy="24" r="5.5" fill="#FEBC2E" opacity="0.9"/>
    <circle cx="68" cy="24" r="5.5" fill="#28C840" opacity="0.9"/>
    <text x="96" y="29" font-family="{MONO}" font-size="14" fill="{t["meta"]}" letter-spacing="1.2">aurora@universe: ~/latest-signals</text>
    <g class="live">
      <circle cx="{W-166}" cy="24" r="4.5" fill="{a[0]}"/>
    </g>
    <text x="{W-154}" y="29" font-family="{MONO}" font-size="13" letter-spacing="2" fill="{t["meta"]}">LIVE · 2026.12</text>

    <g>
      <text x="36" y="88" font-family="{MONO}" font-size="17" fill="{a[1] if d else '#6D28D9'}">❯<tspan dx="12" fill="{t["sub"]}">status --now --verified</tspan><tspan dx="16" font-size="13.5" fill="{t["faint"]}"># 30 public repos · 307+ stars · 9 live demos</tspan></text>
{body}
      <text x="36" y="298" font-family="{MONO}" font-size="17" fill="{a[0] if d else '#0F766E'}">❯</text>
      <rect class="cursor" x="60" y="283" width="10" height="19" rx="1.5" fill="{a[0] if d else '#0F766E'}" opacity="0.9"/>
    </g>
    <rect x="1" y="{H-4}" width="{W-2}" height="3" fill="url(#accent)" opacity="0.85"/>
  </g>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="none" stroke="url(#border)" stroke-width="1.4"/>
</svg>
'''


# ---------------------------------------------------------------- IDENTITY BENTO
def card_shell(t, x, y, w, h, gid, rx=18):
    return f'''<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="url(#{gid})"/>
    <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="none" stroke="url(#border)" stroke-width="1.2"/>'''


def pill(t, x, y, label, color=None, h=26, fs=12.5, mono=True, pad=12):
    # width estimate
    if mono:
        w = len(label) * fs * 0.62 + pad * 2
    else:
        w = sum(fs if ord(ch) > 0x2E80 else fs * 0.56 for ch in label) + pad * 2
    col = color or t["pillText"]
    s = f'''<g><rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h/2}" fill="{t["pillBg"]}" fill-opacity="{t["pillBgO"]}" stroke="{t["pillStroke"]}" stroke-opacity="{t["pillStrokeO"]}"/>
    <text x="{x + w/2:.1f}" y="{y + h/2 + fs*0.36:.1f}" text-anchor="middle" font-family="{MONO if mono else SANS}" font-size="{fs}" fill="{col}">{esc(label)}</text></g>'''
    return s, w


def bento(t):
    d = t["name"] == "dark"
    a = t["accent"]
    at = t["accentText"]
    W, H = 1200, 548
    g = 16
    # columns
    lw = 560
    rx0 = lw + g
    rw = W - rx0
    top_h = 330
    bot_y = top_h + g
    bot_h = H - bot_y
    half = (rw - g) / 2

    parts = []
    # ---- Card A: identity (left, tall)
    parts.append(card_shell(t, 0.6, 0.6, lw - 1.2, top_h - 1.2, "surfA"))
    parts.append(f'''
    <g clip-path="url(#clipA)">
      <circle cx="{lw-40}" cy="40" r="150" fill="url(#haloA)"/>
      <g opacity="{0.55 if d else 0.45}" fill="none" stroke="{a[1]}" stroke-opacity="0.35">
        <circle cx="{lw-30}" cy="30" r="70"/><circle cx="{lw-30}" cy="30" r="104"/><circle cx="{lw-30}" cy="30" r="138" stroke-dasharray="2 7"/>
      </g>
      <circle cx="{lw-30+70*0.707:.1f}" cy="{30+70*0.707:.1f}" r="4" fill="{a[0]}"/>
    </g>
    <text x="32" y="50" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{at[1]}">IDENTITY · 身份</text>
    <text x="30" y="118" font-family="{SANS}" font-size="50" font-weight="700" letter-spacing="1" fill="{t["text"]}">Zijian Ni</text>
    <text x="32" y="154" font-family="{SANS}" font-size="22" fill="{t["meta"]}">倪子健</text>
    <rect x="32" y="176" width="64" height="3" rx="1.5" fill="url(#accent)"/>
    <text x="32" y="218" font-family="{SANS}" font-size="22" font-weight="500" fill="{t["sub"]}">CS with AI @ University of Leeds</text>
    <text x="32" y="250" font-family="{SANS}" font-size="17" fill="{t["meta"]}">BSc (Hons) · Class II Div i (2:1) · Graduated Jul 2026</text>
    <text x="32" y="276" font-family="{SANS}" font-size="16.5" fill="{t["meta"]}">30 Public Repos · 307+ Stars · 9 Live Demos</text>
    ''')
    p, _ = pill(t, 32, 292, "AI AGENT ARCHITECT", at[1])
    parts.append(p)

    # ---- Card B: current focus (right top)
    parts.append(card_shell(t, rx0 + 0.6, 0.6, rw - 1.2, 190 - 1.2, "surfB"))
    parts.append(f'''
    <text x="{rx0+30}" y="46" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{at[0]}">CURRENT FOCUS · 当前重点</text>
    <text x="{rx0+28}" y="92" font-family="{SANS}" font-size="30" font-weight="700" fill="{t["text"]}">Aurora Universe <tspan fill="{t["meta"]}" font-weight="500" font-size="24">极光宇宙</tspan></text>
    <text x="{rx0+30}" y="126" font-family="{SANS}" font-size="17" fill="{t["sub"]}">Multi-node AI mesh · OpenClaw Agent OS 24/7 · ACP</text>
    <text x="{rx0+30}" y="156" font-family="{SANS}" font-size="16.5" fill="{t["meta"]}">102K+ KB · aurora-paas &amp; sentinel · RPA &amp; Vision Pro WebXR</text>
    ''')

    # ---- Card C: vision (right bottom of top area)
    cy = 190 + g
    ch = top_h - cy
    parts.append(card_shell(t, rx0 + 0.6, cy + 0.6, rw - 1.2, ch - 1.2, "surfC"))
    parts.append(f'''
    <text x="{rx0+30}" y="{cy+42}" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{at[2]}">VISION · 职业愿景</text>
    <text x="{rx0+28}" y="{cy+84}" font-family="{SANS}" font-size="28" font-weight="700" fill="{t["text"]}">AI World Architect</text>
    <text x="{rx0+30}" y="{cy+114}" font-family="{SANS}" font-size="16.5" fill="{t["meta"]}">Humans &amp; AI agents co-create · Evidence over eloquence</text>
    ''')

    # ---- Bottom row: 3 highlight cards
    bw = (W - 2 * g) / 3
    highlights = [
        ("SHIPPED &amp; LIVE", "Staye", "Cross-border short-stay · 跨境短租", "3-rail live pay · SG+UK WAL · 2.2K+ tests", at[0], "stayewith.com"),
        ("SOLO FULL-STACK", "Philiapedia 云庠教育", "AI-driven EdTech platform · AI 留学备考", "Doubao / OpenAI + RAG · 2023–present", at[1], "philiapedia.com"),
        ("DISSERTATION", "BattleSheep AI", "MCTS/UCT agent · hexagonal strategy", "87.5% win-rate vs greedy · Leeds BSc", at[2], "COMP3931"),
    ]
    for i, (k, title, l1, l2, col, foot) in enumerate(highlights):
        x = i * (bw + g)
        parts.append(card_shell(t, x + 0.6, bot_y + 0.6, bw - 1.2, bot_h - 1.2, "surfD"))
        parts.append(f'''
    <rect x="{x+0.6}" y="{bot_y+22}" width="3" height="{bot_h-44}" rx="1.5" fill="{col}" opacity="0.9"/>
    <text x="{x+28}" y="{bot_y+42}" font-family="{MONO}" font-size="12.5" letter-spacing="2.6" fill="{col}">{k}</text>
    <text x="{x+27}" y="{bot_y+82}" font-family="{SANS}" font-size="26" font-weight="700" fill="{t["text"]}">{title}</text>
    <text x="{x+28}" y="{bot_y+114}" font-family="{SANS}" font-size="16" fill="{t["sub"]}">{l1}</text>
    <text x="{x+28}" y="{bot_y+140}" font-family="{SANS}" font-size="15.5" fill="{t["meta"]}">{l2}</text>
    <text x="{x+28}" y="{bot_y+172}" font-family="{MONO}" font-size="13" fill="{t["faint"]}" letter-spacing="0.6">{foot}</text>
    ''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Zijian Ni · 倪子健 — CS with AI @ University of Leeds, graduated Summer 2026 — AI Agent Architect. Current focus: Aurora Universe 极光宇宙. Vision: AI World Architect. Highlights: Staye, Philiapedia 云庠教育, BattleSheep AI.">
  <defs>
    {accent_gradient(t, "accent", False)}
    <linearGradient id="border" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{a[0]}" stop-opacity="{0.42 if d else 0.38}"/>
      <stop offset="0.5" stop-color="{a[1]}" stop-opacity="{0.32 if d else 0.30}"/>
      <stop offset="1" stop-color="{a[2]}" stop-opacity="{0.42 if d else 0.38}"/>
    </linearGradient>
    <linearGradient id="surfA" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["card2"]}"/><stop offset="1" stop-color="{t["card"]}"/></linearGradient>
    <linearGradient id="surfB" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["card"]}"/><stop offset="1" stop-color="{t["card2"]}"/></linearGradient>
    <linearGradient id="surfC" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["card2"]}"/><stop offset="1" stop-color="{t["card"]}"/></linearGradient>
    <linearGradient id="surfD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["card"]}"/><stop offset="1" stop-color="{t["card2"]}"/></linearGradient>
    <radialGradient id="haloA" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="{a[1]}" stop-opacity="{0.30 if d else 0.16}"/><stop offset="1" stop-color="{a[1]}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="clipA"><rect x="0.6" y="0.6" width="{lw - 1.2}" height="{top_h - 1.2}" rx="18"/></clipPath>
  </defs>
  {"".join(parts)}
</svg>
'''


# ---------------------------------------------------------------- TECH ARCHITECTURE
TECH = [
    ("AI &amp; AGENT SYSTEMS", "AI 与 Agent 系统", 1, [
        ("MCP", True), ("ACP", True), ("RAG", True), ("Agent Memory", False),
        ("Ollama", True), ("LoRA / Unsloth", False), ("Multi-Agent Orchestration", False), ("LLM Evaluation", False),
    ]),
    ("CORE LANGUAGES &amp; WEB", "核心语言与 Web", 0, [
        ("Python", True), ("TypeScript", True), ("JavaScript", True), ("React", True),
        ("Next.js", True), ("Node.js", True), ("Java", True), ("Tailwind CSS", True),
    ]),
    ("INFRA, DATA &amp; TOOLING", "基础设施、数据与工具", 2, [
        ("PostgreSQL", True), ("Prisma", True), ("Redis", True), ("FastAPI", True),
        ("Django", True), ("Docker", True), ("Linux · systemd", True), ("GitHub Actions", True),
    ]),
]


def tech(t):
    d = t["name"] == "dark"
    a = t["accent"]
    at = t["accentText"]
    W = 1200
    g = 16
    cw = (W - 2 * g) / 3
    rowh, gap_r, top = 44, 12, 100
    nrows = 5
    H = top + nrows * rowh + (nrows - 1) * gap_r + 24
    parts = []
    for i, (en, zh, ci, items) in enumerate(TECH):
        x = i * (cw + g)
        col = at[ci]
        parts.append(card_shell(t, x + 0.6, 0.6, cw - 1.2, H - 1.2, f"surf{i}"))
        parts.append(f'''
    <rect x="{x+0.6}" y="26" width="3" height="34" rx="1.5" fill="{col}"/>
    <text x="{x+26}" y="42" font-family="{MONO}" font-size="14" font-weight="600" letter-spacing="2.2" fill="{col}">{en}</text>
    <text x="{x+26}" y="64" font-family="{SANS}" font-size="14" fill="{t["faint"]}" letter-spacing="1.5">{zh}</text>
    <line x1="{x+26}" y1="82" x2="{x+cw-26}" y2="82" stroke="{t["stroke"]}" stroke-opacity="{t["strokeO"]}"/>''')
        pw = (cw - 52 - 12) / 2
        full = cw - 52
        # rows: list of lists of labels; a single long label takes the full row
        rows, pending = [], []
        for label, _ in items:
            if len(label) > 17:
                if pending:
                    rows.append(pending); pending = []
                rows.append([label])
            else:
                pending.append(label)
                if len(pending) == 2:
                    rows.append(pending); pending = []
        if pending:
            rows.append(pending)
        for r, row in enumerate(rows):
            py = top + r * (rowh + gap_r)
            for c, label in enumerate(row):
                w = full if len(row) == 1 else pw
                px = x + 26 + c * (pw + 12)
                parts.append(f'''
    <rect x="{px:.1f}" y="{py}" width="{w:.1f}" height="{rowh}" rx="12" fill="{t["pillBg"]}" fill-opacity="{t["pillBgO"]}" stroke="{t["pillStroke"]}" stroke-opacity="{t["pillStrokeO"]}"/>
    <circle cx="{px+18:.1f}" cy="{py+rowh/2}" r="3.5" fill="{col}" opacity="0.9"/>
    <text x="{px+32:.1f}" y="{py+rowh/2+5.5}" font-family="{SANS}" font-size="16" font-weight="500" fill="{t["pillText"]}">{esc(label)}</text>''')
    grads = "\n    ".join(
        f'<linearGradient id="surf{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["card"]}"/><stop offset="1" stop-color="{t["card2"]}"/></linearGradient>'
        for i in range(3))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Tech architecture: AI &amp; Agent Systems — MCP, ACP, RAG, Agent Memory, Multi-Agent Orchestration, LLM Evaluation, Ollama, LoRA / Unsloth. Core Languages &amp; Web — Python, TypeScript, JavaScript, React, Next.js, Node.js, Vite, Tailwind CSS. Infra, Data &amp; Tooling — PostgreSQL, Prisma, Redis, FastAPI, Django, Docker, Linux, Git, GitHub.">
  <defs>
    {accent_gradient(t, "accent", False)}
    <linearGradient id="border" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{a[0]}" stop-opacity="{0.40 if d else 0.36}"/>
      <stop offset="0.5" stop-color="{a[1]}" stop-opacity="{0.30 if d else 0.28}"/>
      <stop offset="1" stop-color="{a[2]}" stop-opacity="{0.40 if d else 0.36}"/>
    </linearGradient>
    {grads}
  </defs>
  {"".join(parts)}
</svg>
'''


# ---------------------------------------------------------------- DIVIDER
def divider(t):
    d = t["name"] == "dark"
    a = t["accent"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="28" viewBox="0 0 1200 28" role="img" aria-label="">
  <defs>
    <linearGradient id="line" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{a[0]}" stop-opacity="0"/>
      <stop offset="0.25" stop-color="{a[0]}" stop-opacity="0.75"/>
      <stop offset="0.5" stop-color="{a[1]}" stop-opacity="0.95"/>
      <stop offset="0.75" stop-color="{a[2]}" stop-opacity="0.75"/>
      <stop offset="1" stop-color="{a[2]}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="beam" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#FFFFFF" stop-opacity="0.95"/>
      <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <filter id="glow" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="3"/></filter>
    <style>
      .beam {{ animation: run 6.5s ease-in-out infinite; }}
      @keyframes run {{ 0% {{ transform: translateX(-200px); }} 100% {{ transform: translateX(1200px); }} }}
      .dot {{ animation: blink 3.2s ease-in-out infinite; }}
      @keyframes blink {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
      @media (prefers-reduced-motion: reduce) {{ .beam, .dot {{ animation: none; }} }}
    </style>
  </defs>
  <rect x="0" y="13" width="1200" height="2" rx="1" fill="url(#line)"/>
  <rect class="beam" x="0" y="12" width="160" height="4" rx="2" fill="url(#beam)" filter="url(#glow)"/>
  <g class="dot">
    <circle cx="600" cy="14" r="5" fill="{a[1]}" opacity="0.25"/>
    <circle cx="600" cy="14" r="2.6" fill="{"#F5F3FF" if d else "#6D28D9"}"/>
  </g>
  <circle cx="560" cy="14" r="1.6" fill="{a[0]}" opacity="0.8"/>
  <circle cx="640" cy="14" r="1.6" fill="{a[2]}" opacity="0.8"/>
</svg>
'''


# ---------------------------------------------------------------- FOOTER
def footer(t):
    d = t["name"] == "dark"
    a = t["accent"]
    W, H = 1200, 220
    t2 = dict(t)
    t2["starO"] = 0.9 if d else 0.45
    bg = ("#05070F", "#0A0F24", "#0D1430") if d else ("#F8F7FF", "#F1F0FF", "#E8F6F5")
    bands = [
        (["#2DD4BF", "#34D399", "#22D3EE"], 0.55 if d else 0.42),
        (["#8B5CF6", "#A277FF", "#C084FC"], 0.55 if d else 0.40),
        (["#22D3EE" if d else "#38BDF8", "#818CF8", "#A277FF"], 0.40 if d else 0.28),
    ]
    band_defs = "\n    ".join(
        f'''<linearGradient id="band{i}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{c[0]}" stop-opacity="0"/><stop offset="0.3" stop-color="{c[1]}" stop-opacity="1"/>
      <stop offset="0.65" stop-color="{c[2]}" stop-opacity="0.9"/><stop offset="1" stop-color="{c[2]}" stop-opacity="0"/>
    </linearGradient>''' for i, (c, _) in enumerate(bands))
    title = "#F8FAFF" if d else "#141033"
    sub = "#A5B0DA" if d else "#5B5680"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Building the Aurora Universe, one AI innovation at a time · 构建极光宇宙，一次一个 AI 创新">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{bg[0]}"/><stop offset="0.55" stop-color="{bg[1]}"/><stop offset="1" stop-color="{bg[2]}"/>
    </linearGradient>
    {accent_gradient(t)}
    {band_defs}
    <filter id="blur1" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="22"/></filter>
    <filter id="blur2" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="34"/></filter>
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M40 0H0V40" fill="none" stroke="{t["grid"]}" stroke-opacity="{t["gridO"] + 0.01}" stroke-width="1"/>
    </pattern>
    <clipPath id="frame"><rect x="0" y="0" width="{W}" height="{H}" rx="22"/></clipPath>
    <style>
      .tw {{ animation-name: tw; animation-timing-function: ease-in-out; animation-iteration-count: infinite; }}
      @keyframes tw {{ 0%, 100% {{ opacity: 0.15; }} 50% {{ opacity: 1; }} }}
      .b0 {{ animation: drift0 18s ease-in-out infinite; }}
      .b1 {{ animation: drift1 24s ease-in-out infinite; }}
      .b2 {{ animation: drift2 20s ease-in-out infinite; }}
      @keyframes drift0 {{ 0%, 100% {{ transform: translate(0px, 0px); }} 50% {{ transform: translate(80px, -10px); }} }}
      @keyframes drift1 {{ 0%, 100% {{ transform: translate(0px, 0px); }} 50% {{ transform: translate(-90px, 8px); }} }}
      @keyframes drift2 {{ 0%, 100% {{ transform: translate(0px, 0px); }} 50% {{ transform: translate(50px, 12px); }} }}
      @media (prefers-reduced-motion: reduce) {{ .tw, .b0, .b1, .b2 {{ animation: none; }} }}
    </style>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <rect width="{W}" height="{H}" fill="url(#grid)"/>
    <rect x="0" y="0" width="{W}" height="3" fill="url(#accent)" opacity="0.9"/>
    <g filter="url(#blur2)" opacity="{bands[2][1]}">
      <path class="b2" d="M-100 120 C 200 60, 420 160, 700 100 S 1100 140, 1320 80 L 1320 170 C 1000 220, 760 150, 480 210 S 120 160, -100 220 Z" fill="url(#band2)"/>
    </g>
    <g filter="url(#blur1)" opacity="{bands[0][1]}">
      <path class="b0" d="M-120 170 C 160 120, 380 210, 640 160 S 1040 190, 1320 140 L 1320 250 L -120 250 Z" fill="url(#band0)"/>
    </g>
    <g filter="url(#blur1)" opacity="{bands[1][1]}">
      <path class="b1" d="M-120 200 C 220 160, 460 230, 720 190 S 1080 220, 1320 180 L 1320 250 L -120 250 Z" fill="url(#band1)"/>
    </g>
    <g>{stars(t2, 21 if d else 5, 46, W, 150)}</g>
    <text x="600" y="92" text-anchor="middle" font-family="{SANS}" font-size="26" font-weight="600" letter-spacing="0.5" fill="{title}">Building the Aurora Universe, one AI innovation at a time</text>
    <text x="600" y="130" text-anchor="middle" font-family="{SANS}" font-size="19" fill="{sub}" letter-spacing="2">构建极光宇宙，一次一个 AI 创新</text>
    <g transform="translate(600 166)">
      <line x1="-120" y1="0" x2="-16" y2="0" stroke="url(#accent)" stroke-width="1.2" opacity="0.8"/>
      <line x1="16" y1="0" x2="120" y2="0" stroke="url(#accent)" stroke-width="1.2" opacity="0.8"/>
      <circle cx="0" cy="0" r="4" fill="{a[1]}"/>
      <circle cx="0" cy="0" r="8" fill="{a[1]}" opacity="0.25"/>
    </g>
    <text x="600" y="200" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{sub}">AURORA UNIVERSE · 极光宇宙</text>
    <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="22" fill="none" stroke="{t["stroke"]}" stroke-opacity="{0.10 if d else 0.18}"/>
  </g>
</svg>
'''


def main():
    for t in (DARK, LIGHT):
        n = t["name"]
        write(f"hero-{n}.svg", hero(t))
        for num, en, zh in SECTIONS:
            write(f"headers/section-{num}-{n}.svg", header(t, num, en, zh))
        write(f"status-{n}.svg", status(t))
        write(f"bento-identity-{n}.svg", bento(t))
        write(f"tech-{n}.svg", tech(t))
        write(f"divider-{n}.svg", divider(t))
        write(f"footer-{n}.svg", footer(t))


if __name__ == "__main__":
    main()
