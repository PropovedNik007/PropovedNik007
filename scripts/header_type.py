#!/usr/bin/env python3
"""Turn the header's text into outlines: scripts/header-type.json.

    pip install fonttools brotli
    python3 scripts/header_type.py path/to/@fontsource/hanken-grotesk/files

An SVG shown through <img> cannot load a web font, so the header draws its
text as shapes. Run this only after changing HEADER_COPY in build_cards.py;
build_cards.py itself needs nothing but the JSON.
"""

import json
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

sys.dont_write_bytecode = True  # importing build_cards must not leave a __pycache__ in the repo
from build_cards import HEADER_COPY, HEADER_TYPE  # noqa: E402


def kerning(font):
    """Pair adjustment lookup for the font's kern feature, in font units."""
    if "GPOS" not in font:
        return lambda a, b: 0
    gpos = font["GPOS"].table
    wanted = {
        i
        for record in gpos.FeatureList.FeatureRecord
        if record.FeatureTag == "kern"
        for i in record.Feature.LookupListIndex
    }
    pairs = []
    for i in sorted(wanted):
        for sub in gpos.LookupList.Lookup[i].SubTable:
            sub = sub.ExtSubTable if sub.LookupType == 9 else sub
            if sub.LookupType == 2:
                pairs.append(sub)

    def advance(value):
        return getattr(value, "XAdvance", 0) or 0

    def lookup(a, b):
        for sub in pairs:
            if a not in sub.Coverage.glyphs:
                continue
            if sub.Format == 1:
                for record in sub.PairSet[sub.Coverage.glyphs.index(a)].PairValueRecord:
                    if record.SecondGlyph == b:
                        return advance(record.Value1)
            else:
                first = sub.Class1Record[sub.ClassDef1.classDefs.get(a, 0)]
                return advance(first.Class2Record[sub.ClassDef2.classDefs.get(b, 0)].Value1)
        return 0

    return lookup


def main(folder):
    fonts, glyphs, lines = {}, {}, []
    end = 0.0
    for text, weight, size, x, baseline, tracking, color in HEADER_COPY:
        if weight not in fonts:
            font = TTFont(folder / f"hanken-grotesk-latin-{weight}-normal.woff2")
            fonts[weight] = font, font.getBestCmap(), font.getGlyphSet(), kerning(font)
        font, cmap, shapes, kern = fonts[weight]
        em = font["head"].unitsPerEm
        x = end if x is None else x
        pen_x, previous, placed = 0, None, []
        for char in text:
            name = cmap[ord(char)]
            if previous:
                pen_x += kern(previous, name)
            if char != " ":
                key = f"{weight}-{name}"
                if key not in glyphs:
                    pen = SVGPathPen(shapes, ntos=lambda v: str(round(v)))
                    shapes[name].draw(TransformPen(pen, (1, 0, 0, -1, 0, 0)))
                    glyphs[key] = f"g{len(glyphs)}", pen.getCommands()
                placed.append([glyphs[key][0], round(pen_x)])
            pen_x += shapes[name].width + tracking * em
            previous = name
        end = x + pen_x * size / em
        lines.append(dict(x=round(x, 2), y=baseline, scale=round(size / em, 6), color=color, glyphs=placed))

    data = dict(copy=HEADER_COPY, lines=lines, glyphs=dict(glyphs.values()))
    HEADER_TYPE.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace(':"M', ':\n"M') + "\n")
    print("wrote", HEADER_TYPE.name, f"text ends at x={end:.0f}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
