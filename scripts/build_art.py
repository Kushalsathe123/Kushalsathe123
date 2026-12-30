"""Builds every SVG in assets/v2/ (dark + light). Rename the folder when the art changes, so browsers do not mix cached images. Text is outlined, so it looks the same on every device.
Needs fonttools and Segoe UI Variable (Windows 11). Run: python scripts/build_art.py"""
import math
import os
import random
import re
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "v2")
THEMES = {
    "dark": dict(bg="#131419", line="#2C2D35", ink="#F1EFE9", soft="#A3A4AE", accent="#F0625F", tint="#4A2226", cell="#22232B", dot="#7E808C", ok="#F1EFE9"),
    "light": dict(bg="#FCFCFA", line="#E4E3DD", ink="#171820", soft="#5D5E68", accent="#C81E1E", tint="#F8DADA", cell="#F1F1EE", dot="#8A8B93", ok="#171820"),
}
W = "C:/Windows/Fonts/"
FACES = {"sans": TTFont(W + "SegUIVar.ttf"), "mono": TTFont(W + "CascadiaMono.ttf"), "serif": TTFont(W + "georgiai.ttf")}
_fonts = {}

def font(face, w, o):
    if (face, w, o) not in _fonts:
        f = FACES[face]
        loc = {"sans": {"wght": w, "opsz": o}, "mono": {"wght": w}, "serif": None}[face]
        _fonts[face, w, o] = (f.getGlyphSet(location=loc), f.getBestCmap(), f["head"].unitsPerEm)
    return _fonts[face, w, o]

def outline(s, x, y, size, w=400, track=0.0, anchor="start", face="sans"):
    """One SVG path per letter, plus the width of the whole string."""
    gs, cmap, em = font(face, w, 36 if size >= 28 else 14)
    k = size / em
    names = [cmap[ord(c)] for c in s]
    width = sum(gs[n].width * k + track * size for n in names) - track * size
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    out = []
    for n in names:
        pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        gs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        out.append(pen.getCommands())
        x += gs[n].width * k + track * size
    return out, width

def text(s, x, y, size, fill, w=400, track=0.0, anchor="start", extra="", face="sans"):
    return f'<path fill="{fill}" d="{"".join(outline(s, x, y, size, w, track, anchor, face)[0])}" {extra}/>'

def label(s, x, y, fill, size=11, anchor="start"):
    return text(s.upper(), x, y, size, fill, 500, .07, anchor, face="mono")

def save(name, theme, w, h, alt, css, body, panel=True):
    t = THEMES[theme]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{alt}">'
           f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
           + (f'<clipPath id="c"><rect width="{w}" height="{h}" rx="14"/></clipPath><g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{t["bg"]}"/>{body}</g>'
              f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="13.5" fill="none" stroke="{t["line"]}"/>' if panel else body) + "</svg>")
    with open(os.path.join(OUT, f"{name}-{theme}.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)

# ---------- hero: a request finding its way through the stack ----------
WORDS = ["APIs", "interfaces", "pipelines", "ML models"]
STACK = ["React", "ASP.NET", "SQL", "Model"]
ROUTES = [(3, 5, 2, 6), (7, 2, 6, 3), (1, 4, 8, 5)]

def network(t, x, y, w, h, rows=10):
    """Four columns of nodes. Three routes light up in turn."""
    pt = lambda c, r: (x + c*w/3 - r*1.6, y + r*h/(rows-1))
    rnd = random.Random(7)
    thin = "".join("M%.0f %.0fL%.0f %.0f" % (*pt(c, r), *pt(c+1, q)) for c in range(3) for r in range(rows) for q in rnd.sample(range(rows), 3))
    b = f'<path d="{thin}" stroke="{t["dot"]}" stroke-opacity=".22" fill="none"/>'
    b += "".join('<circle cx="%.1f" cy="%.1f" r="3" fill="%s"/>' % (*pt(c, r), t["ink"] if c == 0 else t["dot"]) for c in range(4) for r in range(rows))
    for i, route in enumerate(ROUTES):
        ps = [pt(c, r) for c, r in enumerate(route)]
        d = "M" + "L".join("%.1f %.1f" % p for p in ps)
        b += f'<g class="q q{i}" style="animation-delay:{i*3-.9:.1f}s"><path d="{d}" fill="none" stroke="{t["accent"]}" stroke-width="2"/>'
        b += "".join(f'<circle cx="{a:.1f}" cy="{c:.1f}" r="9" fill="{t["accent"]}" fill-opacity=".18"/><circle cx="{a:.1f}" cy="{c:.1f}" r="4" fill="{t["accent"]}"/>' for a, c in ps)
        b += f'<circle class="p" r="4" fill="{t["bg"]}" stroke="{t["accent"]}" stroke-width="3" style="offset-path:path(\'{d}\');animation-delay:{i*3-.9:.1f}s"/></g>'
    for c, s in enumerate(STACK):
        b += label(s, pt(c, 0)[0], y - 16, t["soft"], 10, "middle")
    return b

def waves(t, w, y, amp):
    """Dotted waves. Each is one path whose dots come from a round-capped dash."""
    b = ""
    for i in range(18):
        red = i == 5
        f = lambda x: y + i*4.2 + amp*(math.sin(x/w*5.2 + i*.16) + .5*math.sin(x/w*9 - i*.23))
        d = "M" + "L".join(f"{x} {f(x):.1f}" for x in range(-24, w+25, 12))
        b += (f'<path class="v" d="{d}" fill="none" stroke="{t["accent"] if red else t["dot"]}" stroke-opacity="{1 if red else .38+.09*(i%5)}" '
              f'stroke-width="{3 if red else 1.8}" stroke-linecap="round" stroke-dasharray="0 {9 if red else 4.5}" style="animation-duration:{9 if red else 16+i}s"/>')
    return b

def hero(name, theme, w, h, x, top, size, narrow):
    t = THEMES[theme]
    css = ('.q{opacity:0;animation:q 9s infinite}.q0{opacity:1}@keyframes q{0%{opacity:0}5%,30%{opacity:1}35%,100%{opacity:0}}'
           '.p{offset-rotate:0deg;animation:p 9s infinite}@keyframes p{0%,4%{offset-distance:0%}28%,100%{offset-distance:100%}}'
           '.v{animation:v 16s linear infinite}@keyframes v{to{stroke-dashoffset:-90}}'
           '.w{opacity:0;animation:w 12s infinite}.w0{opacity:1}@keyframes w{0%{opacity:0;filter:blur(7px);transform:translateX(10px)}4%,22%{opacity:1;filter:none;transform:none}25%,100%{opacity:0;filter:blur(7px);transform:translateX(-6px)}}')
    b = waves(t, w, h - (92 if narrow else 84), 13)
    b += text("Kushal Sathe", x, 46, 21, t["ink"], 700, -.01)
    nw = outline("Kushal Sathe", 0, 0, 21, 700, -.01)[1]
    b += text(".", x+nw+1, 46, 21, t["accent"], 700)
    if not narrow:
        b += label("Pune, India", w-x, 45, t["soft"], 11, "end")
        b += f'<path d="M0 70.5H{w}" stroke="{t["line"]}"/>'
    lh = size*1.04
    b += text("I build", x, top, size, t["ink"], 700, -.035)
    for i, word in enumerate(WORDS):
        for j, d in enumerate(outline(word, x, top+lh, size, 700, -.035)[0]):
            if d: b += f'<path class="w w{i}" fill="{t["accent"]}" d="{d}" style="animation-delay:{i*3-1.2+j*.04:.2f}s"/>'
    b += text("that hold up", x, top+2*lh, size, t["ink"], 700, -.035)
    hw = outline("that hold up", 0, 0, size, 700, -.035)[1]
    b += text(".", x+hw, top+2*lh, size, t["accent"], 700)
    y = top + 2*lh + (32 if narrow else 36)
    for i, s in enumerate(["Full-stack .NET engineer with an AI degree.", "From the database to the release."]):
        b += text(s, x, y+i*22, 15 if narrow else 16, t["soft"], 400)
    if narrow:
        b += network(t, x+16, y+76, w-2*x-22, 118, 9)
    else:
        b += network(t, 520, 142, 292, 180)
        y += 50
        b += f'<path d="M{x} {y}H{x+400}M{x+142} {y}v58M{x+272} {y}v58M{x} {y+58}H{x+400}" stroke="{t["line"]}" fill="none"/>'
        for dx, big, small in ((0, "Production", "Client platforms"), (156, "Published", "Springer 2025"), (286, "GATE 2026", "Qualified")):
            b += text(big, x+dx, y+27, 18, t["ink"], 650, -.015) + label(small, x+dx, y+45, t["soft"], 9)
    save(name, theme, w, h, "Kushal Sathe. I build APIs, interfaces, pipelines and ML models that hold up. Full-stack .NET engineer with an AI degree.", css, b)

def heading(name, theme, num, kicker, title, italic):
    t = THEMES[theme]
    b = label(num, 1, 14, t["accent"]) + label("- " + kicker, 26, 14, t["soft"])
    b += text(title, 0, 50, 30, t["ink"], 700, -.03) + text(italic, 1, 78, 19, t["accent"], face="serif")
    save(name, theme, 412, 88, f"{title} {italic}", "", b, panel=False)

def figure(theme):
    t = THEMES[theme]
    css = '.m{transform-origin:20px 0;animation:m 8s cubic-bezier(.3,.9,.3,1) infinite}@keyframes m{0%{transform:scaleX(0)}12%,100%{transform:none}}'
    b = f'<rect class="m" style="animation-delay:-4s" x="22" y="70" width="122" height="34" fill="{t["tint"]}"/>' + text("51", 30, 104, 104, t["ink"], 700, -.05)
    b += text("REST endpoints, live for a rural NGO.", 28, 138, 19, t["soft"], face="serif")
    x = 28
    for s in ("11 SQL entities", "6 domains", "Azure"):
        w = outline(s, 0, 0, 13, 600)[1] + 26
        b += f'<rect x="{x}" y="160" width="{w:.0f}" height="28" rx="14" fill="none" stroke="{t["line"]}"/>' + text(s, x+13, 178.5, 13, t["ink"], 600)
        x += w + 8
    save("figure", theme, 412, 212, "51 REST endpoints, 11 SQL entities across 6 domains, on Azure, live for a rural NGO.", css, b)

def release(theme):
    t = THEMES[theme]
    css = ("".join(f'.i{n}{{animation:i{n} 8s infinite;animation-delay:-6s}}@keyframes i{n}{{0%,{a}%{{opacity:0}}{a+3}%,96%{{opacity:1}}100%{{opacity:0}}}}' for n, a in enumerate((4, 23, 41, 58)))
           + '.j{transform-origin:40px 0;animation:j 8s linear infinite}@keyframes j{0%,6%{transform:scaleX(0)}60%,96%{transform:none;opacity:1}100%{transform:none;opacity:0}}')
    b = label("How it ships", 28, 40, t["soft"])
    b += f'<path d="M40 84H372" stroke="{t["line"]}" stroke-width="2"/><path class="j" style="animation-delay:-6s" d="M40 84H372" stroke="{t["accent"]}" stroke-width="2"/>'
    for i, (big, small) in enumerate((("Push", "Git"), ("Build", "Actions"), ("Sign-off", "Client"), ("Live", "Azure"))):
        x = 40 + i*110.7
        a = "start" if i == 0 else "end" if i == 3 else "middle"
        tx = 28 if i == 0 else 384 if i == 3 else x
        b += f'<circle cx="{x:.1f}" cy="84" r="9" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="2"/><g class="i{i}"><circle cx="{x:.1f}" cy="84" r="9" fill="{t["accent"]}"/></g>'
        b += text(big, tx, 122, 16, t["ink"], 650, -.01, a) + label(small, tx, 140, t["soft"], 9.5, a)
    b += text("Nothing goes out without a yes.", 28, 182, 19, t["soft"], face="serif")
    save("release", theme, 412, 212, "Release path: push, build in GitHub Actions, client sign-off, live on Azure.", css, b)

# ---------- project cards, each one acts out what the project does ----------
def card(name, theme, num, tag, title, bullets, css, scene, alt, phase):
    """phase: seconds into the loop at which the card starts, so frame one already tells the story."""
    t = THEMES[theme]
    css += ",".join(sorted(set(re.findall(r"(\.[a-z])\{", css)))) + f"{{animation-delay:-{phase}s}}"
    scene = re.sub(r"animation-delay:(-?[\d.]+)s", lambda m: f"animation-delay:{float(m[1])-phase:.2f}s", scene)
    b = f'<g transform="translate(0 38)">{scene}</g><rect width="412" height="46" fill="{t["bg"]}"/>'
    b += text(num, 22, 34, 14, t["ink"], 600, face="mono")
    tw = outline(tag.upper(), 0, 0, 10, 500, .07, face="mono")[1]
    b += f'<rect x="{390-tw-16:.1f}" y="18" width="{tw+16:.1f}" height="22" rx="4" fill="{t["cell"]}"/>' + label(tag, 382, 32.5, t["soft"], 10, "end")
    b += text(title, 22, 224, 22, t["ink"], 700, -.02) + f'<path d="M22 240.5H390" stroke="{t["line"]}"/>'
    for i, s in enumerate(bullets):
        b += f'<rect x="22" y="{258+i*22}" width="5" height="5" fill="{t["accent"]}"/>' + text(s, 38, 265+i*22, 12.5, t["soft"], 400, face="mono")
    save(name, theme, 412, 324, alt, css, b)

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
    s += f'<g class="g"><rect x="182" y="51" width="48" height="48" rx="12" fill="{t["accent"]}"/>' + text("1×", 206, 82, 20, "#FFFFFF", 700, anchor="middle") + '</g>'
    s += f'<g class="o"><rect x="286" y="59" width="104" height="32" rx="8" fill="{t["bg"]}" stroke="{t["ok"]}" stroke-width="2"/>' + text("onboarded", 338, 79.5, 13, t["ok"], 600, anchor="middle") + '</g>'
    card("onboarding", theme, "01", "Backend", "Onboarding engine", ['Webhook fires three times, onboards once', 'Tested for crash recovery', 'C#, ASP.NET Core 8, React'], css, s,
         "Onboarding engine: three duplicate payment webhooks become one onboarding. C#, ASP.NET Core 8, React.", 3.8)

def allocation(theme):
    t = THEMES[theme]
    css = '.b{transform-box:fill-box;transform-origin:left;animation:b 7s cubic-bezier(.3,.9,.3,1) infinite}@keyframes b{0%{transform:scaleX(0)}14%,90%{transform:scaleX(1)}100%{transform:scaleX(0)}}'
    s = ""
    rows = [[(0, 5, 0), (5, 3, 1)], [(0, 3, 2), (3, 6, 0)], [(0, 7, 1)], [(0, 4, 0), (4, 4, 2)]]
    fills = [t["accent"], t["ink"], t["soft"]]
    for r, row in enumerate(rows):
        y = 26 + r*27
        s += f'<circle cx="35" cy="{y+9}" r="9" fill="{t["cell"]}"/><circle cx="35" cy="{y+6.5}" r="3" fill="{t["soft"]}"/><path d="M29.5 {y+14}a5.5 4.5 0 0 1 11 0z" fill="{t["soft"]}"/>'
        s += f'<rect x="56" y="{y}" width="334" height="18" rx="4" fill="{t["cell"]}"/>'
        for j, (a, n, c) in enumerate(row):
            s += f'<rect class="b" style="animation-delay:{r*.18+j*.5:.2f}s" x="{56+a*33.4+1:.1f}" y="{y}" width="{n*33.4-2:.1f}" height="18" rx="4" fill="{fills[c]}"/>'
    card("allocation", theme, "02", "Full stack", "Allocation dashboard", ['Who is on what, and who has room', 'Clean Architecture, unit tested', 'C#, .NET 8, EF Core, React'], css, s,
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
            s += f'<path class="a" {dl} d="M{xs[i]} 46C{xs[i]} 72 {x} 62 {x} 88" fill="none" stroke="{t["accent"]}" stroke-width="2" stroke-linecap="round"/>'
        s += f'<text class="d" {dl} x="{x}" y="135" text-anchor="middle" font-size="36" font-weight="600" fill="{t["ink"]}" font-family="\'Nirmala UI\',\'Kohinoor Devanagari\',\'Noto Sans Devanagari\',sans-serif">{dev}</text>'
    for i, c in enumerate("namaste"):
        s += text(c, xs[i], 38, 24, t["soft"], 600, anchor="middle")
    card("transliteration", theme, "03", "ML", "Transliteration model", ['English letters in, Devanagari out', 'Sequence to sequence with attention', 'Python, PyTorch, LSTM and GRU'], css, s,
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
    s += f'<path class="e" d="M-40 0h-16M40 0h16M0 -26v-14M0 26v14M-28 -20l-11 -10M28 -20l11 -10M-28 20l-11 10M28 20l11 10" stroke="{t["accent"]}" stroke-width="4" stroke-linecap="round"/></g>'
    for i in range(6):
        k = max(0, 1 - (.08+i*.09)/.58)
        s += f'<path class="c" style="animation-delay:{.5+i*.54:.2f}s;opacity:0" d="M206 124L{252+26*k:.0f} {58-60*k+30:.0f}" stroke="{t["accent"]}" stroke-width="3" stroke-linecap="round"/>'
    s += f'<path d="M206 116L219 142L206 136L193 142Z" fill="{t["accent"]}"/>'
    card("astrotype", theme, "04", "Play it live", "Astrotype", ['Finish the word before it lands', 'Levels, boss fights, high scores', 'TypeScript, React, Canvas'], css, s,
         "Astrotype: a typing game where words destroy asteroids. TypeScript, React, Canvas.", 2.6)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for th in THEMES:
        hero("hero", th, 860, 500, 34, 146, 62, False)
        hero("hero-narrow", th, 400, 600, 24, 118, 54, True)
        heading("h-work", th, "01", "Selected work", "Four you can open.", "Each card acts out what it does.")
        heading("h-production", th, "02", "In production", "Built for real users.", "From the schema to the release.")
        heading("h-research", th, "03", "Research", "Speech, published.", "Discover Computing, Springer Nature.")
        heading("h-toolbox", th, "04", "Toolbox", "What I reach for.", "Mostly C#, TypeScript and Python.")
        heading("h-latest", th, "05", "Latest pushes", "Still shipping.", "Updated every day by a GitHub Action.")
        figure(th)
        release(th)
        for f in (onboarding, allocation, translit, astrotype): f(th)
