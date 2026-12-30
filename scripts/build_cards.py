#!/usr/bin/env python3
"""Build the profile README's SVG cards from data/stats.json.

    python3 scripts/build_cards.py

Writes a dark and a light version of each card (assets/header-dark.svg,
assets/header-light.svg, assets/insights-dark.svg, assets/insights-light.svg);
the README picks one per GitHub theme. No dependencies. The header's drawing
lives in scripts/header-art-*.svg and its text outlines in
scripts/header-type.json (see scripts/header_type.py). The stats
are an anonymised aggregate (no organisation or repository names), the same
numbers the portfolio site publishes on /insights.
"""

import calendar
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATS = json.loads((ROOT / "data" / "stats.json").read_text())
OUT = ROOT / "assets"
HEADER_ART = ROOT / "scripts"
HEADER_TYPE = ROOT / "scripts" / "header-type.json"

# Palettes. Dark is the portfolio site's (src/lib/design/tokens.css); light is
# the same hues on warm paper, with accents darkened for contrast on white.
THEMES = {
    "dark": dict(
        BG="#151514", RAISED="#1d1d1b", BORDER="#31312d", BORDER_STRONG="#48463f",
        TEXT="#cbc7bd", MUTED="#8f8c84", HEADING="#fbf8f2",
        CORAL="#e17b5a", GOLD="#dda544", ION="#7fd3e3", RED="#d76060", PERIWINKLE="#8fa8e8",
        EYEBROW="#e17b5a",
    ),
    "light": dict(
        BG="#faf8f4", RAISED="#ffffff", BORDER="#e6e0d6", BORDER_STRONG="#cdc5b8",
        TEXT="#3f3c36", MUTED="#75716a", HEADING="#151514",
        CORAL="#c9583a", GOLD="#c48a22", ION="#2f9fb5", RED="#c44b4b", PERIWINKLE="#5874c8",
        EYEBROW="#b04a2e",  # CORAL is under 4.5:1 on BG at the eyebrow's size
    ),
}
globals().update(THEMES["dark"])  # card functions read the active palette

SERIF = "Newsreader, Georgia, 'Times New Roman', serif"
SANS = "'Hanken Grotesk', -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'Fira Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def lerp_hex(a, b, t):
    a = [int(a[i : i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def fmt(n):
    return f"{n:,}"


# --------------------------------------------------------------------------
# Header: name and headline beside Mount Ararat, painted on its left side and
# meshed on its right. The drawing is still on purpose: inside an <img> an SVG
# animation keeps running for visitors who ask for reduced motion.
# --------------------------------------------------------------------------
# text, weight, size, x (None: carry on after the line above), baseline,
# tracking in em, palette key. After a change run scripts/header_type.py.
HEADER_COPY = [
    ["AI ENGINEER · VIENNA, AUSTRIA", 600, 12.5, 44, 66, 0.13, "EYEBROW"],
    ["Artur Sogomonyan", 600, 50, 42, 124, -0.012, "HEADING"],
    ["Machine learning, computer vision & LLM systems,", 400, 17, 44, 164, 0, "TEXT"],
    ["now turning 3D models into robot toolpaths at ", 400, 17, 44, 188, 0, "TEXT"],
    ["Flexam", 500, 17, None, 188, 0, "HEADING"],
    [".", 400, 17, None, 188, 0, "TEXT"],
]


def header(theme):
    w, h = 840, 240
    outlines = json.loads(HEADER_TYPE.read_text())
    if outlines["copy"] != HEADER_COPY:
        sys.exit("HEADER_COPY changed: run scripts/header_type.py first")
    glyphs = "\n".join(f'<path id="{key}" d="{d}"/>' for key, d in outlines["glyphs"].items())
    text = "\n".join(
        f'<g fill="{globals()[line["color"]]}" transform="translate({line["x"]} {line["y"]})scale({line["scale"]})">'
        + "".join(f'<use href="#{key}" x="{x}"/>' for key, x in line["glyphs"])
        + "</g>"
        for line in outlines["lines"]
    )
    # A complete SVG of the card's size; only its outer tag is dropped here.
    art = (HEADER_ART / f"header-art-{theme}.svg").read_text()
    art = art[art.index(">") + 1 : art.rindex("</svg>")].strip()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">
<title id="t">Artur Sogomonyan, AI Engineer</title>
<desc id="d">AI Engineer in Vienna, Austria: machine learning, computer vision and LLM systems, currently turning 3D models into robot toolpaths at Flexam. Mount Ararat, painted on its left side and turned into a triangle mesh on its right.</desc>
<defs>
<clipPath id="card"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="17.5"/></clipPath>
{glyphs}
</defs>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18" fill="{BG}" stroke="{BORDER}"/>
<g clip-path="url(#card)">
{art}
</g>
{text}
</svg>
"""


# --------------------------------------------------------------------------
# Insights: headline numbers, commits per month, language mix.
# --------------------------------------------------------------------------
def insights():
    w, h = 840, 450
    s = STATS
    out = []
    add = out.append

    add(f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18" fill="{BG}" stroke="{BORDER}"/>')
    add(f'<text x="40" y="48" font-family="{MONO}" font-size="13" letter-spacing="2.6" fill="{CORAL}">2026 · BUILD LOG</text>')
    add(f'<text x="38" y="84" font-family="{SERIF}" font-size="29" fill="{HEADING}">A year of shipping, in numbers</text>')
    add(f'<text x="{w - 40}" y="48" text-anchor="end" font-family="{MONO}" font-size="12" fill="{MUTED}">snapshot {s["snapshot"]}</text>')

    tiles = [
        (fmt(s["contributions_last_year"]), "contributions", "LAST 12 MONTHS"),
        (fmt(s["commits"]), "commits", "PRIVATE · 2026"),
        (fmt(s["pull_requests"]), "pull requests", "PRIVATE REPOS"),
        (str(s["repos"]), "repositories", "CONTRIBUTED TO"),
    ]
    tx, ty, tw, th, gap = 40, 106, 178, 100, 16
    for i, (num, label, sub) in enumerate(tiles):
        x = tx + i * (tw + gap)
        add(f'<rect x="{x}" y="{ty}" width="{tw}" height="{th}" rx="12" fill="{RAISED}" stroke="{BORDER}"/>')
        add(f'<rect x="{x + 16}" y="{ty + 17}" width="3" height="11" rx="1.5" fill="{CORAL}"/>')
        add(f'<text x="{x + 26}" y="{ty + 27}" font-family="{MONO}" font-size="11" letter-spacing="1.2" fill="{MUTED}">{sub}</text>')
        add(f'<text x="{x + 16}" y="{ty + 64}" font-family="{SERIF}" font-size="34" fill="{HEADING}">{num}</text>')
        add(f'<text x="{x + 16}" y="{ty + 86}" font-family="{SANS}" font-size="14" fill="{TEXT}">{label}</text>')

    # Commits per month.
    months = sorted(s["commits_by_month"].items())
    peak_month, peak = max(months, key=lambda kv: kv[1])
    cx0, cy_top, cy_base = 40, 262, 388
    plot_h = cy_base - cy_top - 18
    bw, bgap = 28, 11  # twelve bars must clear the language column
    add(f'<text x="{cx0}" y="240" font-family="{MONO}" font-size="12" letter-spacing="1.6" fill="{MUTED}">COMMITS PER MONTH</text>')
    add(f'<line x1="{cx0}" y1="{cy_base + 0.5}" x2="{cx0 + len(months) * (bw + bgap) - bgap}" y2="{cy_base + 0.5}" stroke="{BORDER_STRONG}"/>')
    add(f'<defs><linearGradient id="bar" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{GOLD}"/><stop offset="1" stop-color="{CORAL}"/></linearGradient></defs>')
    for i, (month, v) in enumerate(months):
        x = cx0 + i * (bw + bgap)
        bh = max(2, round(plot_h * v / peak))
        y = cy_base - bh
        delay = 0.4 + i * 0.07
        k = delay / (delay + 0.7)
        is_peak = v == peak
        fill = "url(#bar)" if is_peak or v >= peak * 0.5 else lerp_hex(BORDER_STRONG, GOLD, 0.55)
        add(
            f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="4" fill="{fill}">'
            # Starts at 0s and holds at zero until its delay, so the bar never
            # shows full height first and then snaps back.
            f'<animate attributeName="height" values="0;0;{bh}" keyTimes="0;{k:.3f};1" dur="{delay + 0.7:.2f}s" fill="freeze" calcMode="spline" keySplines="0 0 1 1;0.22 1 0.36 1"/>'
            f'<animate attributeName="y" values="{cy_base};{cy_base};{y}" keyTimes="0;{k:.3f};1" dur="{delay + 0.7:.2f}s" fill="freeze" calcMode="spline" keySplines="0 0 1 1;0.22 1 0.36 1"/>'
            f"</rect>"
        )
        add(f'<text x="{x + bw / 2}" y="{y - 7}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{HEADING if is_peak else MUTED}">{v}</text>')
        add(f'<text x="{x + bw / 2}" y="{cy_base + 20}" text-anchor="middle" font-family="{SANS}" font-size="12" fill="{MUTED}">{MONTHS[int(month[5:7]) - 1][0]}</text>')

    # Language mix: top five, the rest (markup, notebooks, styles) as Other.
    colors = {"Go": ION, "Python": CORAL, "JavaScript": GOLD, "Rust": RED, "TypeScript": PERIWINKLE}
    langs = sorted(((k, v) for k, v in s["language_bytes"].items() if k != "Other"), key=lambda kv: -kv[1])
    top = [kv for kv in langs if kv[0] in colors][:5]
    rest = sum(v for k, v in s["language_bytes"].items()) - sum(v for _, v in top)
    mix = top + [("Other", rest)]
    total = sum(v for _, v in mix)
    lx, lw = 540, 260
    add(f'<text x="{lx}" y="240" font-family="{MONO}" font-size="12" letter-spacing="1.6" fill="{MUTED}">LANGUAGE MIX</text>')
    add(f'<defs><clipPath id="lbar"><rect x="{lx}" y="258" width="{lw}" height="12" rx="6"/></clipPath></defs>')
    add('<g clip-path="url(#lbar)">')
    x = lx
    for name, v in mix:
        seg = lw * v / total
        add(f'<rect x="{x:.2f}" y="258" width="{seg:.2f}" height="12" fill="{colors.get(name, BORDER_STRONG)}"/>')
        x += seg
    add("</g>")
    for i, (name, v) in enumerate(mix):
        y = 296 + i * 19
        pct = round(100 * v / total)
        label = "Other (HTML, CSS, Shell…)" if name == "Other" else name
        add(f'<rect x="{lx}" y="{y - 9}" width="10" height="10" rx="2" fill="{colors.get(name, BORDER_STRONG)}"/>')
        add(f'<text x="{lx + 18}" y="{y}" font-family="{SANS}" font-size="13" fill="{TEXT}">{esc(label)}</text>')
        add(f'<text x="{lx + lw}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{MUTED}">{pct}%</text>')

    add(f'<line x1="40" y1="{h - 40}" x2="{w - 40}" y2="{h - 40}" stroke="{BORDER}"/>')
    add(
        f'<text x="40" y="{h - 17}" font-family="{SANS}" font-size="12" fill="{MUTED}">'
        f"Most of my work lives in private repositories, so it is shown as an anonymised aggregate. "
        f'Full breakdown: <tspan fill="{CORAL}">sogo.am/insights</tspan></text>'
    )

    desc = (
        f"{fmt(s['contributions_last_year'])} contributions in the last 12 months. In private "
        f"repositories: {fmt(s['commits'])} commits in 2026, {fmt(s['pull_requests'])} pull requests, "
        f"{s['repos']} repositories contributed to. Commits peaked in {calendar.month_name[int(peak_month[5:7])]} ({fmt(peak)}). "
        "Language mix: " + ", ".join(f"{n} {round(100 * v / total)}%" for n, v in mix) + "."
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">\n'
        f'<title id="t">2026 build log</title>\n<desc id="d">{esc(desc)}</desc>\n'
        + "\n".join(out)
        + "\n</svg>\n"
    )


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for theme, palette in THEMES.items():
        globals().update(palette)
        (OUT / f"header-{theme}.svg").write_text(header(theme))
        (OUT / f"insights-{theme}.svg").write_text(insights())
        print("wrote", f"assets/header-{theme}.svg", f"assets/insights-{theme}.svg")
