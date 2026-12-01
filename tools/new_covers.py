"""Build new 1097x731 covers from the glyphs and templates already in covers/.

Usage: python tools/new_covers.py  (writes covers/<slug>.svg and .png for each entry in NEW)
"""
import re, collections
D, H = "#16243C", "#586A88"
NEW = {
    "claude-tag-alternatives": ("plain", [[("Claude Tag", H)], [("Alternatives", D)]]),
    "rfp-response-template": ("ribbon", [[("RFP Response", H)], [("Template", D)]]),
}
B20 = dict(zip([f"g{i}" for i in range(37)], "WhatAreIoks?8BgnfSmlTHwRuicMF-UpCbvDx"))
SOURCES = [("covers/hermes-agent-alternatives.svg", None), ("covers/2026-11-23-batch.svg", None),
           ("covers/hyper-ai-alternatives.svg", None), ("covers/2026-11-20-batch.svg", B20)]
glyph, adv = {}, collections.defaultdict(collections.Counter)
for fname, idmap in SOURCES:
    s = open(fname).read()
    name = (lambda g: chr(int(g[1:])) if g.startswith("t") else None) if idmap is None else idmap.get
    for gid, d in re.findall(r'<path id="(\w+)" d="([^"]+)"', s):
        if name(gid): glyph.setdefault(name(gid), d)
    lines, cover = collections.defaultdict(list), 0
    for m in re.finditer(r'translate\(0 (\d+)\)|<use xlink:href="#(\w+)" x="(-?[\d.]+)" y="(-?[\d.]+)"', s):
        if m.group(1): cover = m.group(1); continue
        if m.group(2) and name(m.group(2)): lines[(cover, m.group(4))].append((float(m.group(3)), name(m.group(2))))
    for lst in lines.values():
        lst.sort()
        for (x1, c1), (x2, _) in zip(lst, lst[1:]): adv[c1][round(x2 - x1)] += 1
SP = 215  # space width in font units
A = {c: min(cnt) for c, cnt in adv.items()}  # smallest gap = advance without a following space
batch = open("covers/2026-11-23-batch.svg").read()
def grab(gid):
    i = batch.find(f'<g id="{gid}"'); depth = 0
    for m in re.finditer(r"<g[\s>]|</g>", batch[i:]):
        depth += 1 if m.group(0).startswith("<g") else -1
        if depth == 0: return batch[i:i + m.end()]
for slug, (template, lines) in NEW.items():
    used = sorted({c for line in lines for t, _ in line for c in t if c != " "})
    defs = "".join(f'<path id="t{ord(c)}" d="{glyph[c]}"/>' for c in used)
    defs += grab("logo") + grab("plain") + (grab("ribbon") if template == "ribbon" else "")
    body = ""
    for i, line in enumerate(lines):
        x, y = 1656, -5359 - 1250 * i
        for text, color in line:
            uses = ""
            for c in text:
                if c == " ": x += SP; continue
                uses += f'<use xlink:href="#t{ord(c)}" x="{x}" y="{y}"/>'; x += A[c]
            body += f'<g fill="{color}">{uses}</g>'
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1097" height="731" viewBox="0 0 1097 731">'
           f'<defs>{defs}</defs><use xlink:href="#{template}"/><g transform="scale(0.064 -0.064)">{body}</g></svg>')
    open(f"covers/{slug}.svg", "w").write(svg)
    try:
        import cairosvg
        cairosvg.svg2png(bytestring=svg.encode(), write_to=f"covers/{slug}.png")
    except ImportError:
        pass
    print("wrote", slug)
