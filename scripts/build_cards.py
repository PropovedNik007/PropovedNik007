#!/usr/bin/env python3
"""Build the profile README's SVG cards from data/stats.json.

    python3 scripts/build_cards.py

Writes a dark and a light version of each card (assets/header-dark.svg,
assets/header-light.svg, assets/insights-dark.svg, assets/insights-light.svg);
the README picks one per GitHub theme. No dependencies. The stats
are an anonymised aggregate (no organisation or repository names), the same
numbers the portfolio site publishes on /insights.
"""

import calendar
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATS = json.loads((ROOT / "data" / "stats.json").read_text())
OUT = ROOT / "assets"

# Palettes. Dark is the portfolio site's (src/lib/design/tokens.css); light is
# the same hues on warm paper, with accents darkened for contrast on white.
THEMES = {
    "dark": dict(
        BG="#151514", RAISED="#1d1d1b", BORDER="#31312d", BORDER_STRONG="#48463f",
        TEXT="#cbc7bd", MUTED="#8f8c84", HEADING="#fbf8f2",
        CORAL="#e17b5a", GOLD="#dda544", ION="#7fd3e3", RED="#d76060", PERIWINKLE="#8fa8e8",
    ),
    "light": dict(
        BG="#faf8f4", RAISED="#ffffff", BORDER="#e6e0d6", BORDER_STRONG="#cdc5b8",
        TEXT="#3f3c36", MUTED="#75716a", HEADING="#151514",
        CORAL="#c9583a", GOLD="#c48a22", ION="#2f9fb5", RED="#c44b4b", PERIWINKLE="#5874c8",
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


def ellipse_len(rx, ry):
    h = ((rx - ry) / (rx + ry)) ** 2
    return math.pi * (rx + ry) * (1 + 3 * h / (10 + math.sqrt(4 - 3 * h)))


def fmt(n):
    return f"{n:,}"


# --------------------------------------------------------------------------
# Header: name and headline beside a part being "printed" layer by layer.
# Base attributes hold the finished frame, for renderers that skip animation.
# --------------------------------------------------------------------------
def header():
    w, h = 840, 240
    cx = 686
    layers = 11
    step = 13
    base_y = 196
    cycle = 9  # seconds
    start, per = 0.03, 0.045  # fractions of the cycle
    hold_end, fade_end = 0.86, 0.95

    rings = []
    for i in range(layers):
        t = i / (layers - 1)
        rx = 56 + 30 * math.sin(math.pi * (0.18 + 0.78 * t))
        ry = rx * 0.25
        cy = base_y - i * step
        rings.append((rx, ry, cy, lerp_hex(GOLD, CORAL, t)))

    # Nozzle path: every layer as one closed sub-path, starting where an
    # <ellipse> starts its stroke (cx + rx, cy) and running the same way.
    d, lengths = [], []
    for rx, ry, cy, _ in rings:
        x0, x1 = cx + rx, cx - rx
        d.append(
            f"M{x0:.2f},{cy:.2f} A{rx:.2f},{ry:.2f} 0 1 1 {x1:.2f},{cy:.2f} "
            f"A{rx:.2f},{ry:.2f} 0 1 1 {x0:.2f},{cy:.2f}"
        )
        lengths.append(ellipse_len(rx, ry))
    total = sum(lengths)

    key_times, key_points = [0.0], [0.0]
    acc = 0.0
    for i, length in enumerate(lengths):
        s = start + i * per
        key_times += [s]
        key_points += [acc / total]
        acc += length
        key_times += [s + per * 0.999]
        key_points += [acc / total]
    key_times += [1.0]
    key_points += [1.0]
    # Drop duplicate times (the first layer starts after 0).
    kt = ";".join(f"{x:.4f}" for x in key_times)
    kp = ";".join(f"{x:.4f}" for x in key_points)

    ring_svg = []
    for i, (rx, ry, cy, color) in enumerate(rings):
        s = start + i * per
        e = s + per
        ring_svg.append(
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx:.2f}" ry="{ry:.2f}" fill="none" '
            f'stroke="{color}" stroke-width="2.4" pathLength="1" stroke-dasharray="1" '
            f'stroke-dashoffset="0" stroke-linecap="round">'
            f'<animate attributeName="stroke-dashoffset" values="1;1;0;0" '
            f'keyTimes="0;{s:.4f};{e:.4f};1" dur="{cycle}s" repeatCount="indefinite"/>'
            f"</ellipse>"
        )

    fade = (
        f'<animate attributeName="opacity" values="1;1;0;0" '
        f'keyTimes="0;{hold_end};{fade_end};1" dur="{cycle}s" repeatCount="indefinite"/>'
    )

    plate_y = base_y + 16
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">
<title id="t">Artur Sogomonyan, AI Engineer</title>
<desc id="d">AI Engineer in Vienna, Austria: machine learning, computer vision and LLM systems, currently turning 3D models into robot toolpaths at Flexam. An animation prints a part layer by layer.</desc>
<defs>
  <pattern id="grid" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="{BORDER}"/></pattern>
  <linearGradient id="fadeL" x1="0" x2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>
  <radialGradient id="glow"><stop offset="0" stop-color="{CORAL}" stop-opacity="0.9"/><stop offset="1" stop-color="{CORAL}" stop-opacity="0"/></radialGradient>
</defs>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18" fill="{BG}" stroke="{BORDER}"/>
<rect x="520" y="1" width="{w - 521}" height="{h - 2}" fill="url(#grid)"/>
<rect x="520" y="1" width="120" height="{h - 2}" fill="url(#fadeL)"/>

<text x="44" y="66" font-family="{MONO}" font-size="13" letter-spacing="2.6" fill="{CORAL}">AI ENGINEER · VIENNA, AUSTRIA</text>
<text x="42" y="124" font-family="{SERIF}" font-size="50" fill="{HEADING}">Artur Sogomonyan</text>
<text x="44" y="164" font-family="{SANS}" font-size="17" fill="{TEXT}">Machine learning, computer vision &amp; LLM systems,</text>
<text x="44" y="188" font-family="{SANS}" font-size="17" fill="{TEXT}">now turning 3D models into robot toolpaths at <tspan fill="{HEADING}">Flexam</tspan>.</text>

<ellipse cx="{cx}" cy="{plate_y}" rx="112" ry="25" fill="none" stroke="{BORDER_STRONG}" stroke-dasharray="3 5"/>
<g>
{fade}
{chr(10).join(ring_svg)}
<g>
  <circle r="9" fill="url(#glow)"/>
  <path d="M-5,-20 L5,-20 L2,-5 L-2,-5 Z" fill="{BORDER_STRONG}"/>
  <circle r="2.6" fill="{HEADING}"/>
  <animateMotion dur="{cycle}s" repeatCount="indefinite" calcMode="linear" keyTimes="{kt}" keyPoints="{kp}" path="{' '.join(d)}"/>
</g>
</g>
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
        (OUT / f"header-{theme}.svg").write_text(header())
        (OUT / f"insights-{theme}.svg").write_text(insights())
        print("wrote", f"assets/header-{theme}.svg", f"assets/insights-{theme}.svg")
