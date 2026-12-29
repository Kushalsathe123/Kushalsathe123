"""Builds every SVG in assets/ (dark + light). Text is outlined, so it looks the same on every device.
Needs fonttools and Segoe UI Variable (Windows 11). Run: python scripts/build_art.py"""
import os
import re
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
AMBER = "#FF9F0A"
THEMES = {
    "dark": dict(bg="#0D1220", line="#232B40", ink="#F6F1E9", soft="#A9B1C4", accent=AMBER, cell="#1A2236", on="#0D1220", ok="#5FD6A2"),
    "light": dict(bg="#FBF4EA", line="#EADCC8", ink="#12172A", soft="#565C6E", accent="#B96200", cell="#F1E4D1", on="#12172A", ok="#14794F"),
}
_fonts = {}
FACE = TTFont("C:/Windows/Fonts/SegUIVar.ttf")

def font(w, o):
    if (w, o) not in _fonts:
        _fonts[w, o] = (FACE.getGlyphSet(location={"wght": w, "opsz": o}), FACE.getBestCmap())
    return _fonts[w, o]

def text(s, x, y, size, fill, w=400, track=0.0, anchor="start", extra=""):
    gs, cmap = font(w, 36 if size >= 28 else 14)
    k = size / 2048
    names = [cmap[ord(c)] for c in s]
    width = sum(gs[n].width * k + track * size for n in names) - track * size
    if anchor == "middle": x -= width / 2
    if anchor == "end": x -= width
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        gs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += gs[n].width * k + track * size
    return f'<path fill="{fill}" d="{pen.getCommands()}" {extra}/>'

def save(name, theme, w, h, label, css, body):
    t = THEMES[theme]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">'
           f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
           f'<clipPath id="c"><rect width="{w}" height="{h}" rx="16"/></clipPath><g clip-path="url(#c)">'
           f'<rect width="{w}" height="{h}" fill="{t["bg"]}"/>{body}</g>'
           f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="15.5" fill="none" stroke="{t["line"]}"/></svg>')
    with open(os.path.join(OUT, f"{name}-{theme}.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)

# ---------- hero: the amber ribbon is a live request path ----------
def bez(p, t):
    c = [(1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3]
    return tuple(sum(k*q[i] for k, q in zip(c, p)) for i in (0, 1))

def arc_fraction(p, t, n=400):
    pts = [bez(p, i/n) for i in range(n+1)]
    d = [((a[0]-b[0])**2+(a[1]-b[1])**2)**.5 for a, b in zip(pts, pts[1:])]
    return sum(d[:round(t*n)]) / sum(d)

LINES = ["APIs that stay correct when the network does not.", "Interfaces that make busy work disappear.", "Speech and language models for Indian scripts."]

def hero(name, theme, w, h, p, stops, off, nx, ny, size, stacked, small):
    t = THEMES[theme]
    d = "M%g %gC%g %g %g %g %g %g" % tuple(v for q in p for v in q)
    css = (f'.k{{offset-path:path("{d}");offset-rotate:0deg;animation:go 7.5s linear infinite}}@keyframes go{{from{{offset-distance:0%}}to{{offset-distance:100%}}}}'
           '.n{transform-box:fill-box;transform-origin:center;animation:hit 2.5s ease-out infinite}@keyframes hit{0%{transform:scale(1.4)}28%,100%{transform:scale(1)}}'
           '.l{opacity:0;animation:say 12s infinite}.l0{opacity:1}@keyframes say{0%{opacity:0;transform:translateY(8px)}4%,30%{opacity:1;transform:none}34%,100%{opacity:0;transform:translateY(-6px)}}'
           '')
    b = f'<path d="{d}" fill="none" stroke="{AMBER}" stroke-width="{34 if stacked else 44}"/>'
    for i in range(3):
        b += f'<rect class="k" x="-9" y="-5" width="18" height="10" rx="3" fill="#12172A" style="animation-delay:-{i*2.5}s"/>'
    for tt, lab in stops:
        x, y = bez(p, tt)
        b += f'<g class="n" style="animation-delay:{(arc_fraction(p, tt)*7.5) % 2.5 - 2.5:.2f}s"><circle cx="{x:.1f}" cy="{y:.1f}" r="{11 if stacked else 14}" fill="#FBF4EA" stroke="#12172A" stroke-width="4"/></g>'
        b += text(lab, x+off[0], y+off[1], 12.5 if stacked else 14, t["ink"], 600, anchor="middle" if stacked else "start")
    if stacked:
        b += text("Kushal", nx, ny, size, t["ink"], 700, -.03)
        b += text("Sathe", nx, ny+size*.98, size, t["accent"], 700, -.03)
        y = ny + size*.98 + 38
    else:
        b += text("Kushal", nx, ny, size, t["ink"], 700, -.03)
        b += text("Sathe", nx, ny+size*.98, size, t["accent"], 700, -.03)
        y = ny + size*.98 + 44
    b += text("Full-stack .NET engineer with an AI degree", nx, y, small+2, t["ink"], 600)
    for i, s in enumerate(LINES):
        b += text(s, nx, y+small+12, small, t["soft"], 400, extra=f'class="l l{i}" style="animation-delay:{i*4-.8:.1f}s"')
    save(name, theme, w, h, "Kushal Sathe, full-stack .NET engineer with an AI degree. A request travels from React to an ASP.NET Core API, Azure SQL and an ML model.", css, b)

# ---------- project cards, each one acts out what the project does ----------
def card(name, theme, title, lines, tech, css, scene, label, phase):
    """phase: seconds into the loop at which the card starts, so frame one already tells the story."""
    t = THEMES[theme]
    css += ",".join(sorted(set(re.findall(r"(\.[a-z])\{", css)))) + f"{{animation-delay:-{phase}s}}"
    scene = re.sub(r"animation-delay:(-?[\d.]+)s", lambda m: f"animation-delay:{float(m[1])-phase:.2f}s", scene)
    b = scene + f'<path d="M0 150.5H412" stroke="{t["line"]}"/>' + text(title, 22, 184, 20, t["ink"], 650, -.01)
    for i, s in enumerate(lines):
        b += text(s, 22, 209+i*20, 14, t["soft"])
    b += text(tech, 22, 264, 13, t["accent"], 600)
    save(name, theme, 412, 284, label, css, b)

def onboarding(theme):
    t = THEMES[theme]
    css = ('.w{animation:w 5s cubic-bezier(.5,0,.3,1) infinite}@keyframes w{0%{transform:translateX(-120px);opacity:0}10%{opacity:1}34%,100%{transform:none;opacity:1}}'
           '.x{animation:x 5s infinite}@keyframes x{0%,36%{opacity:1}46%,100%{opacity:.28}}'
           '.o{animation:o 5s cubic-bezier(.4,0,.2,1) infinite}@keyframes o{0%,42%{transform:translateX(-96px);opacity:0}48%{opacity:1}66%,100%{transform:none;opacity:1}}'
           '.g{transform-box:fill-box;transform-origin:center;animation:g 5s infinite}@keyframes g{0%,33%{transform:scale(1)}38%{transform:scale(1.08)}46%,100%{transform:scale(1)}}')
    s = ""
    for i, y in enumerate((34, 64, 94)):
        s += f'<g class="{"x" if i != 1 else ""}"><g class="w" style="animation-delay:{i*.12}s"><rect x="26" y="{y}" width="112" height="22" rx="6" fill="{t["cell"]}"/>' + text("payment.paid", 82, y+15.5, 12, t["ink"], 600, anchor="middle") + '</g></g>'
        s += f'<path d="M144 {y+11}C164 {y+11} 164 75 182 75" fill="none" stroke="{t["line"]}" stroke-width="2"/>'
    s += f'<path d="M230 75H286" stroke="{t["line"]}" stroke-width="2"/>'
    s += f'<g class="g"><rect x="182" y="51" width="48" height="48" rx="12" fill="{AMBER}"/>' + text("1×", 206, 82, 20, "#12172A", 700, anchor="middle") + '</g>'
    s += f'<g class="o"><rect x="286" y="59" width="104" height="32" rx="8" fill="none" stroke="{t["ok"]}" stroke-width="2"/>' + text("onboarded", 338, 79.5, 13, t["ok"], 600, anchor="middle") + '</g>'
    card("onboarding", theme, "Onboarding engine", ["The payment webhook can fire three times at", "once. The student is still onboarded only once."], "C#  /  ASP.NET Core 8  /  React", css, s,
         "Onboarding engine: three duplicate payment webhooks become one onboarding. C#, ASP.NET Core 8, React.", 3.8)

def allocation(theme):
    t = THEMES[theme]
    css = '.b{transform-box:fill-box;transform-origin:left;animation:b 7s cubic-bezier(.3,.9,.3,1) infinite}@keyframes b{0%{transform:scaleX(0)}14%,90%{transform:scaleX(1)}100%{transform:scaleX(0)}}'
    s = ""
    rows = [[(0, 5, 0), (5, 3, 1)], [(0, 3, 2), (3, 6, 0)], [(0, 7, 1)], [(0, 4, 0), (4, 4, 2)]]
    fills = [AMBER, t["ink"], t["soft"]]
    for r, row in enumerate(rows):
        y = 26 + r*27
        s += f'<circle cx="35" cy="{y+9}" r="9" fill="{t["cell"]}"/><circle cx="35" cy="{y+6.5}" r="3" fill="{t["soft"]}"/><path d="M29.5 {y+14}a5.5 4.5 0 0 1 11 0z" fill="{t["soft"]}"/>'
        s += f'<rect x="56" y="{y}" width="334" height="18" rx="4" fill="{t["cell"]}"/>'
        for j, (a, n, c) in enumerate(row):
            s += f'<rect class="b" style="animation-delay:{r*.18+j*.5:.2f}s" x="{56+a*33.4+1:.1f}" y="{y}" width="{n*33.4-2:.1f}" height="18" rx="4" fill="{fills[c]}"/>'
    card("allocation", theme, "Allocation dashboard", ["See who is on which project, and who still has", "room. Clean Architecture API with unit tests."], ".NET 8  /  EF Core  /  React", css, s,
         "Allocation dashboard: people assigned across projects. .NET 8, EF Core, React.", 3)

def translit(theme):
    t = THEMES[theme]
    # Which Latin letters each Devanagari syllable comes from.
    groups = [("न", [0, 1], 110), ("म", [2, 3], 190), ("स्ते", [4, 5, 6], 285)]
    css = ('.a{animation:a 6s infinite}@keyframes a{0%{opacity:0}8%,30%{opacity:1}42%,86%{opacity:.35}100%{opacity:0}}'
           '.d{animation:d 6s cubic-bezier(.2,.8,.2,1) infinite}@keyframes d{0%,6%{opacity:0;transform:translateY(-10px)}16%,88%{opacity:1;transform:none}100%{opacity:0;transform:none}}')
    s = ""
    xs = [62 + i*48 for i in range(7)]
    for g, (dev, idx, x) in enumerate(groups):
        dl = f'style="animation-delay:{g*.9:.1f}s"'
        for i in idx:
            s += f'<path class="a" {dl} d="M{xs[i]} 46C{xs[i]} 72 {x} 62 {x} 88" fill="none" stroke="{AMBER}" stroke-width="2.5" stroke-linecap="round"/>'
        s += f'<text class="d" {dl} x="{x}" y="135" text-anchor="middle" font-size="36" font-weight="600" fill="{t["ink"]}" font-family="\'Nirmala UI\',\'Kohinoor Devanagari\',\'Noto Sans Devanagari\',sans-serif">{dev}</text>'
    for i, c in enumerate("namaste"):
        s += text(c, xs[i], 38, 24, t["soft"], 600, anchor="middle")
    card("transliteration", theme, "Transliteration model", ["Type a word in English letters, get it back in", "Devanagari. Sequence to sequence, with attention."], "Python  /  PyTorch  /  LSTM and GRU", css, s,
         "Transliteration model: namaste becomes नमस्ते. Python, PyTorch, LSTM and GRU.", 3.6)

def astrotype(theme):
    t = THEMES[theme]
    css = ('.f{animation:f 6s linear infinite}@keyframes f{0%{transform:translate(26px,-60px)}58%,100%{transform:none}}'
           '.h{animation:h 6s infinite}@keyframes h{0%,58%{opacity:1}62%,100%{opacity:0}}'
           '.c{animation:c 6s infinite}@keyframes c{0%{opacity:0}1%,4%{opacity:1}7%,100%{opacity:0}}'
           '.e{transform-box:fill-box;transform-origin:center;opacity:0;animation:e 6s infinite}@keyframes e{0%,57%{opacity:0;transform:scale(.3)}62%{opacity:1}76%,100%{opacity:0;transform:scale(1.5)}}'
           '.s{animation:s 3s infinite alternate}@keyframes s{from{opacity:.25}to{opacity:.9}}')
    s = ""
    for i, (x, y) in enumerate([(40, 30), (92, 88), (130, 22), (180, 60), (330, 24), (372, 78), (300, 118), (60, 126), (386, 128)]):
        s += f'<circle class="s" style="animation-delay:-{i*.7:.1f}s" cx="{x}" cy="{y}" r="1.5" fill="{t["soft"]}"/>'
    rock = "M-46 -8L-30 -27L2 -31L34 -24L48 -2L38 21L8 30L-26 26L-44 12Z"
    s += f'<g transform="translate(252 58)"><g class="h"><g class="f"><path d="{rock}" fill="{t["cell"]}" stroke="{t["soft"]}" stroke-width="2"/>' + text("deploy", 0, 6, 17, t["ink"], 650, .02, "middle") + '</g></g>'
    s += f'<path class="e" d="M-40 0h-16M40 0h16M0 -26v-14M0 26v14M-28 -20l-11 -10M28 -20l11 -10M-28 20l-11 10M28 20l11 10" stroke="{AMBER}" stroke-width="4" stroke-linecap="round"/></g>'
    for i in range(6):
        k = max(0, 1 - (.08+i*.09)/.58)
        s += f'<path class="c" style="animation-delay:{.5+i*.54:.2f}s;opacity:0" d="M206 124L{252+26*k:.0f} {58-60*k+30:.0f}" stroke="{AMBER}" stroke-width="3" stroke-linecap="round"/>'
    s += f'<path d="M206 116L219 142L206 136L193 142Z" fill="{AMBER}"/>'
    card("astrotype", theme, "Astrotype", ["A typing game. Finish the word before the", "asteroid lands, then survive the boss. Play it live."], "TypeScript  /  React  /  Canvas", css, s,
         "Astrotype: a typing game where words destroy asteroids. TypeScript, React, Canvas.", 2.6)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    names = ["React", "ASP.NET Core", "Azure SQL", "ML model"]
    for th in THEMES:
        hero("hero", th, 860, 340, [(380, 400), (560, 330), (620, 110), (920, 40)], list(zip((.36, .5, .64, .78), names)), (26, 34), 40, 108, 76, False, 17)
        hero("hero-narrow", th, 400, 400, [(-20, 346), (130, 346), (260, 274), (430, 232)], list(zip((.17, .4, .62, .82), names)), (0, 38), 24, 78, 64, True, 14.5)
        for f in (onboarding, allocation, translit, astrotype): f(th)
