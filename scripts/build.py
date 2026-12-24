"""Draws the animated README images into assets/readme (light and dark).

Run: python3 scripts/build.py   (needs fonttools and brotli)
The contribution graph is separate: see rally.py.
"""
import base64, io, math, re
from pathlib import Path
from xml.sax.saxutils import escape
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

HERE = Path(__file__).parent
SRC, OUT = HERE / "src", HERE.parent / "assets" / "readme"
THEMES = {
    "light": dict(panel="#FFFFFF", text="#1B2140", soft="#4C557A", line="#1B2140", shadow="#6B9BD7", chip="#E8F0FC"),
    "dark": dict(panel="#1B2242", text="#F5F7FB", soft="#B6C2E0", line="#DCE6FA", shadow="#4F7FBE", chip="#2A3563"),
}
NAVY, BLUE, CREAM, ORANGE, GREEN, YELLOW, WHITE = "#1B2140", "#8DB4EA", "#FFF1D6", "#FF9A5C", "#7BD957", "#DFFF3D", "#FFFFFF"

# ---------- fonts ----------
FONT = {}
for key, file, wght in (("H", "manrope-latin", 800), ("P", "plus-jakarta-sans-latin", 600), ("J", "jetbrains-mono-latin-v2", 700)):
    f = instancer.instantiateVariableFont(TTFont(SRC / "fonts" / f"{file}.woff2"), {"wght": wght})
    f.flavor = None
    b = io.BytesIO(); f.save(b)
    FONT[key] = (b.getvalue(), f.getBestCmap(), f["hmtx"].metrics, f["head"].unitsPerEm)

def width(s, size, font):
    _, cmap, m, upm = FONT[font]
    return sum(m[cmap[ord(c)]][0] for c in s) * size / upm

def b64(data, mime):
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"

def art(name):
    return b64((SRC / "art" / f"{name}.webp").read_bytes(), "image/webp")


class Svg:
    def __init__(self, w, h, title, theme):
        self.w, self.h, self.title, self.t = w, h, title, THEMES[theme]
        self.body, self.css, self.defs, self.chars = [], [], [], {}

    def add(self, *s): self.body += s
    def style(self, s): self.css.append(s)

    def text(self, x, y, s, size, font="P", fill=None, anchor="start", cls="", fit=None):
        if fit and width(s, size, font) > fit:
            raise SystemExit(f"text too wide ({width(s, size, font):.0f} > {fit}): {s}")
        self.chars.setdefault(font, set()).update(s)
        c = f' class="{cls}"' if cls else ""
        return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill or self.t["text"]}" '
                f'text-anchor="{anchor}" xml:space="preserve"{c}>{escape(s)}</text>')

    def box(self, x, y, w, h, fill=None, r=14, sw=4, shadow=8):
        t = self.t
        return ((f'<rect x="{x+shadow}" y="{y+shadow}" width="{w}" height="{h}" rx="{r}" fill="{t["shadow"]}"/>' if shadow else "")
                + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill or t["panel"]}" stroke="{t["line"]}" stroke-width="{sw}"/>')

    def clip(self, id, x, y, w, h, r=0):
        self.defs.append(f'<clipPath id="{id}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>')

    def save(self, name):
        faces = ""
        for k, chars in self.chars.items():
            o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["kern"]; o.hinting = False
            f = TTFont(io.BytesIO(FONT[k][0])); s = subset.Subsetter(o); s.populate(text="".join(sorted(chars))); s.subset(f)
            f.flavor = "woff2"; b = io.BytesIO(); f.save(b)
            faces += f'@font-face{{font-family:{k};src:url({b64(b.getvalue(), "font/woff2")})}}'
        css = faces + ".o{transform-box:fill-box;transform-origin:center}" + "".join(self.css) + \
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        OUT.mkdir(parents=True, exist_ok=True)
        out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img">'
               f'<title>{escape(self.title)}</title><style>{css}</style><defs>{"".join(self.defs)}</defs>{"".join(self.body)}</svg>')
        (OUT / name).write_text(out)


# ---------- header ----------
def typing_joe(s, x, y, scale):
    """Types, sways, passes out behind the monitor, wakes up. One 14 second loop."""
    D, SKIN, LINE = 14, "#FFDCC8", "#372922"
    tap = lambda a, b, down: "".join(f"{k/D*100:.2f}%{{transform:{down if i % 2 else 'none'}}}" for i, k in enumerate(a + j * .14 for j in range(int((b - a) / .14))))
    s.style(f"@keyframes hd{{{tap(0, 6.8, 'translateY(3px)')}49%{{transform:none}}51%{{transform:rotate(-5deg)}}54%{{transform:rotate(4deg)}}57%{{transform:rotate(-3deg)}}58.5%{{transform:rotate(-2deg);animation-timing-function:ease-in}}"
            "62%{transform:translate(-14px,30px) rotate(-11deg)}63.5%{transform:translate(-13px,20px) rotate(-9deg)}65%{transform:translate(-14px,28px) rotate(-11deg)}76%{transform:translate(-14px,24px) rotate(-10deg)}87%{transform:translate(-14px,28px) rotate(-11deg)}89.5%{transform:translateY(5px) scale(1.05,.95)}91%,100%{transform:none}}"
            f"@keyframes ha{{{tap(0, 6.8, 'translate(1px,-6px)')}49%,91%,100%{{transform:none}}}}@keyframes mo{{{tap(0, 6.8, 'translateY(1.2px)')}49%,61%{{transform:none}}62%{{transform:translateY(5px) rotate(1.6deg)}}64%{{transform:rotate(-.8deg)}}66%,100%{{transform:none}}}}"
            "@keyframes lid{0%,20%,22%,49%{transform:none}20.7%,21.3%{transform:scaleY(.2)}51.5%{transform:scaleY(.4)}53.5%{transform:scaleY(.8)}56%{transform:scaleY(.2);opacity:1}56.1%,88.5%{transform:scaleY(.2);opacity:0}88.6%{transform:scaleY(.2);opacity:1}90%{transform:scaleY(1.25)}91.5%,100%{transform:none}}"
            "@keyframes cl{0%,56%{opacity:0}56.1%,57.6%{opacity:1}58.6%,87%{opacity:0}87.8%,88.5%{opacity:1}88.6%,100%{opacity:0}}"
            "@keyframes ko{0%,57%{stroke-dashoffset:1;opacity:0}57.1%{stroke-dashoffset:1;opacity:1}59.5%,87%{stroke-dashoffset:0;opacity:1}88.4%{stroke-dashoffset:0;opacity:0}100%{stroke-dashoffset:1;opacity:0}}@keyframes aw{0%,49%{opacity:1}51%,91%{opacity:0}93%,100%{opacity:1}}"
            "@keyframes zz{0%,63%{transform:translate(0,14px) scale(.4);opacity:0}67%{opacity:1}84%{transform:translate(-10px,-22px) scale(1);opacity:1}87%,100%{transform:translate(-12px,-28px) scale(1);opacity:0}}"
            "@keyframes ex{0%,87.5%{transform:scale(0)}89.5%{transform:scale(1.4)}91%,95%{transform:none}96.5%,100%{transform:scale(0)}}"
            f".hd{{transform-origin:150px 270px;animation:hd {D}s infinite}}.ha{{animation:ha {D}s infinite}}.mo{{transform-origin:215px 330px;animation:mo {D}s infinite}}.ko{{stroke-dasharray:1 2;opacity:0;animation:ko {D}s infinite}}.cl{{opacity:0;animation:cl {D}s infinite}}.lid{{animation:lid {D}s infinite}}.aw{{animation:aw {D}s infinite}}"
            f".zz{{transform-box:fill-box;transform-origin:center;opacity:0;animation:zz {D}s infinite}}.ex{{transform:scale(0);animation:ex {D}s infinite}}")
    img = lambda n: f'<image href="{art("stress-" + n)}" width="320" height="424"/>'
    cross = lambda cx, cy: "".join(f'<path class="ko" pathLength="1" d="M{cx-13*k} {cy-12}l{26*k} 24" fill="none" stroke="{LINE}" stroke-width="6" stroke-linecap="round"/>' for k in (1, -1))
    shut = lambda cx, cy, a: f'<path class="cl" d="M{cx-31} {cy-a}Q{cx} {cy+7} {cx+31} {cy+a}" fill="none" stroke="{LINE}" stroke-width="6" stroke-linecap="round"/>'
    eye = lambda n, cx, cy: f'<g class="lid" style="transform-origin:{cx}px {cy}px">{img(n)}</g>'
    hand = (f'<path d="M111 293l-6-2.8M118 292v-4" stroke="{LINE}" stroke-width="5.4" stroke-linecap="round"/>'
            f'<path d="M116 292.6C123 292.6 126.4 300 126.4 307.500S122.500 322 117.500 322 105.800 315 105.800 308.500 109 292.600 116 292.600Z" fill="{SKIN}" stroke="{LINE}" stroke-width="5.200"/>')
    zs = "".join(s.text(66 - k * 27, 108 - k * 18, "z", 28 + k * 11, "H", NAVY).replace("<text", f'<text class="zz" style="animation-delay:{k*.45}s"') for k in range(3))
    return (f'<g transform="translate({x} {y}) scale({scale})">{img("body")}'
            f'<g class="hd"><path d="M112 271C165 280 246 268 283 196H141Z" fill="{SKIN}"/><path d="M112 271C165 280 246 268 266 196" fill="none" stroke="{LINE}" stroke-width="5"/>{img("head")}'
            f'{eye("eye-l", 108, 177)}{eye("eye-r", 213, 181)}{shut(108, 178, -2)}{shut(213, 181, 3)}{cross(108, 177)}{cross(213, 181)}</g><g class="mo">{img("desk")}</g><g class="ha">{hand}</g>{zs}'
            f'<g class="ex o">{s.text(292, 78, "!", 74, "H", NAVY, "middle")}</g></g>')


def header(theme):
    s = Svg(1000, 350, "Joseph Chamdani, typing at his desk", theme); t = s.t
    s.add(s.box(4, 4, 980, 330, r=18))
    s.add(f'<g class="logo o"><image href="{art("logo")}" x="44" y="40" width="66" height="66" clip-path="url(#lg)"/></g>')
    s.clip("lg", 44, 40, 66, 66, 14)
    s.style("@keyframes pop{0%{transform:scale(0) rotate(-25deg)}65%{transform:scale(1.18) rotate(6deg)}100%{transform:none}}.logo{animation:pop .7s .1s backwards}")
    s.add(s.text(128, 83, "Hey, I'm", 32, "P", t["soft"]))
    x, size, name = 42, 66, "Joseph Chamdani"
    s.style("@keyframes drop{0%{transform:translateY(-46px);opacity:0}60%{transform:translateY(7px);opacity:1}100%{transform:none}}"
            "@keyframes hop{0%,6%,100%{transform:none}3%{transform:translateY(-16px)}}.n{animation:drop .5s backwards}.n text{animation:hop 7s 3s infinite}")
    for i, c in enumerate(name):
        if c != " ":
            s.add(f'<g class="n" style="animation-delay:{.35+i*.06:.2f}s">'
                  + s.text(round(x, 1), 180, c, size, "H").replace("<text", f'<text style="animation-delay:{3+i*.07:.2f}s"') + "</g>")
        x += width(c, size, "H") - 1.2
    assert x < 632, x
    lines = ["building Cateroute", "1st place, UW Claude Hackathon 2025", "merged code into NVIDIA's garak", "fueled by coffee and tennis"]
    slot = 100 / len(lines); dur = 4 * len(lines)
    s.add(s.text(44, 252, ">", 24, "J", "#4CBB17"))
    s.clip("ln", 40, 220, 608, 50); s.add('<g clip-path="url(#ln)">')
    for i, l in enumerate(lines):
        w, n = width(l, 23, "J"), len(l); a = i * slot
        assert 72 + w < 628, l
        s.style(f"@keyframes s{i}{{0%,{max(a-.01,0):.2f}%{{opacity:{1 if i==0 else 0}}}{a:.2f}%,{a+slot-.01:.2f}%{{opacity:1}}{min(a+slot,100):.2f}%,100%{{opacity:0}}}}"
                f"@keyframes c{i}{{0%,{a+1:.2f}%{{transform:none;animation-timing-function:steps({n})}}{a+slot*.5:.2f}%,100%{{transform:translateX({w+4:.0f}px)}}}}"
                f".s{i}{{opacity:{1 if i==0 else 0};animation:s{i} {dur}s step-end infinite}}.c{i}{{transform:translateX({w+4:.0f}px);animation:c{i} {dur}s infinite}}")
        s.add(f'<g class="s{i}">' + s.text(72, 252, l, 23, "J")
              + f'<g class="c{i}"><rect x="70" y="228" width="{w+6:.0f}" height="34" fill="{t["panel"]}"/><rect x="71" y="229" width="12" height="29" fill="{t["shadow"]}" class="bl"/></g></g>')
    s.add("</g>")
    s.style("@keyframes bl{50%{opacity:.15}}.bl{animation:bl .8s step-end infinite}")
    s.add(s.text(44, 304, "Informatics at UW. Jakarta to Seattle.", 21, "P", t["soft"], fit=560))
    # desk
    s.clip("desk", 620, 6, 362, 326, 16)
    s.add(f'<g clip-path="url(#desk)"><path d="M654 6h312a16 16 0 0 1 16 16v294a16 16 0 0 1-16 16h-312z" fill="{BLUE}"/>')
    s.add('<g class="aw">')
    for k, (g, gx, d) in enumerate((("{ }", 706, 0), ("</>", 912, 1.1), (";", 762, 2.1), ("=>", 936, 2.9), ("( )", 690, 3.4))):
        s.add(s.text(gx, 210, g, 30, "J", NAVY, "middle", "fl").replace("<text", f'<text style="animation-delay:-{d}s"'))
    s.style("@keyframes fl{0%{transform:translateY(70px) rotate(0);opacity:0}15%,70%{opacity:1}100%{transform:translateY(-190px) rotate(14deg);opacity:0}}.fl{transform-box:fill-box;transform-origin:center;opacity:0;animation:fl 4.4s linear infinite}")
    s.add("</g>", typing_joe(s, 694, 12, .79), "</g>",
          f'<path d="M654 6v326" stroke="{t["line"]}" stroke-width="4"/><rect x="4" y="4" width="980" height="330" rx="18" fill="none" stroke="{t["line"]}" stroke-width="4"/>')
    s.save(f"header-{theme}.svg")


# ---------- a day of building ----------
def day(theme):
    s = Svg(1248, 330, "A day of building: coffee, code, a bug, shipped, tennis", theme); t = s.t
    panels = [("9 AM", "Coffee", "coffee", CREAM), ("11 AM", "Code", "stress", BLUE), ("3 PM", "Uh oh", "waakk", ORANGE), ("5 PM", "Shipped", "headphones", GREEN), ("7 PM", "Tennis", "thumbs", "#B9A2F2")]
    s.style("@keyframes on{0%,20%,100%{transform:none}2%,18%{transform:translateY(-10px)}}.on{animation:on 15s infinite}"
            "@keyframes show{0%,20%,100%{opacity:0}2%,18%{opacity:1}}.sh{animation:show 15s infinite}"
            "@keyframes bob{0%,100%{transform:none}50%{transform:translateY(-7px)}}.bob{animation:bob 1.5s ease-in-out infinite}"
            "@keyframes shake{0%,100%{transform:rotate(-2.5deg)}50%{transform:rotate(2.5deg)}}.shake{animation:shake .16s linear infinite}"
            "@keyframes ty{50%{transform:translateY(4px)}}.ty{animation:ty .3s infinite}"
            "@keyframes gr{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg) translateY(-6px)}}.gr{animation:gr 1s ease-in-out infinite}")
    for i, (time, cap, img, bg) in enumerate(panels):
        x, d = 6 + i * 248, i * 3
        s.clip(f"p{i}", x + 2, 18, 228, 214, 0)
        s.add(f'<rect x="{x+8}" y="24" width="232" height="294" rx="14" fill="{t["shadow"]}"/><g class="on" style="animation-delay:{d}s">'
              f'<rect x="{x}" y="16" width="232" height="294" rx="14" fill="{t["panel"]}"/>'
              f'<path d="M{x} 232V30a14 14 0 0 1 14-14h204a14 14 0 0 1 14 14v202z" fill="{bg}"/><g clip-path="url(#p{i})">')
        a = lambda inner: f'<g class="sh" style="animation-delay:{d}s">{inner}</g>'
        cls = ["bob", "ty", "shake", "gr", ""][i]
        chibi = f'<image class="{cls} o" href="{art(img)}" x="{x+40}" y="{38 if img!="stress" else 34}" width="152" height="201"/>'
        if i == 0:
            s.style("@keyframes st{0%{transform:translateY(12px);opacity:0}40%{opacity:1}100%{transform:translateY(-30px);opacity:0}}.st{animation:st 2s ease-out infinite}")
            s.add(chibi, a("".join(f'<path class="st" style="animation-delay:-{k*.65:.2f}s" d="M{x+44+k*13} 134q-7-9 0-18t0-18" fill="none" stroke="{NAVY}" stroke-width="4" stroke-linecap="round"/>' for k in range(3))))
        if i == 1:
            s.style("@keyframes ln{0%{transform:scaleX(0)}18%,100%{transform:none}}.ln{transform-box:fill-box;transform-origin:left;animation:ln 15s infinite}")
            code = "".join(f'<rect class="ln" style="animation-delay:{d+.3+k*.35:.2f}s" x="{x+18+ind}" y="{32+k*15}" width="{w}" height="7" rx="3.5" fill="{c}"/>'
                           for k, (ind, w, c) in enumerate(((0, 60, NAVY), (14, 84, WHITE), (14, 50, "#FFE58A"), (28, 92, WHITE), (0, 38, NAVY))))
            s.add(a(code), chibi.replace('y="34"', 'y="52"'))
        if i == 2:
            s.style("@keyframes crawl{0%{transform:translate(-50px,0)}12%{transform:translate(80px,-10px)}20%,100%{transform:translate(270px,4px)}}.crawl{animation:crawl 15s linear infinite}"
                    "@keyframes leg{50%{transform:scaleY(.6)}}.leg{animation:leg .18s infinite}")
            legs = "".join(f'<path d="M{x+k} 46v-13M{x+k} 60v13" stroke="{NAVY}" stroke-width="4" stroke-linecap="round"/>' for k in (12, 22, 32))
            s.add(chibi.replace('y="38"', 'y="46"'), f'<g class="crawl" style="animation-delay:{d}s;transform:translate(20px,0)"><g class="leg o">{legs}</g><ellipse cx="{x+22}" cy="53" rx="21" ry="13" fill="#E5484D" stroke="{NAVY}" stroke-width="4"/>'
                  f'<circle cx="{x+46}" cy="53" r="8" fill="{NAVY}"/><circle cx="{x+16}" cy="50" r="3" fill="{NAVY}"/><circle cx="{x+27}" cy="56" r="3" fill="{NAVY}"/></g>')
        if i == 3:
            s.style("@keyframes cf{0%{transform:translateY(-30px) rotate(0)}100%{transform:translateY(240px) rotate(400deg)}}.cf{transform-box:fill-box;transform-origin:center;animation:cf 2.4s linear infinite}")
            cols = (NAVY, WHITE, "#E5484D", YELLOW, "#3B6FB6")
            s.add(a("".join(f'<rect class="cf" style="animation-delay:-{(k*.37)%2.4:.2f}s" x="{x+12+k*17}" y="18" width="9" height="13" fill="{cols[k%5]}"/>' for k in range(13))), chibi)
        if i == 4:      # a jump smash, then a lunging forehand, every 2 seconds
            T = "2s infinite"
            s.style(f"@keyframes mv{{0%{{transform:none}}9%{{transform:translateY(5px) scale(1.07,.9)}}20%{{transform:translateY(-30px) scale(.96,1.05) rotate(-5deg)}}25%{{transform:translateY(-28px) rotate(7deg)}}35%{{transform:translateY(4px) scale(1.1,.88)}}41%{{transform:none}}47%{{transform:translate(-8px,-7px)}}53%{{transform:translate(-10px,0)}}59%{{transform:translate(-9px,3px) scale(1.04,.94) rotate(-7deg)}}71%{{transform:translate(15px,-3px) rotate(10deg)}}82%{{transform:translate(9px,0) rotate(3deg)}}88%{{transform:translate(4px,-8px)}}94%,100%{{transform:none}}}}.mv{{transform-box:fill-box;transform-origin:50% 100%;animation:mv {T}}}"
                    f"@keyframes sw{{0%{{transform:rotate(-20deg)}}14%{{transform:rotate(-85deg);animation-timing-function:ease-in}}22%{{transform:rotate(6deg)}}29%{{transform:rotate(85deg)}}44%{{transform:rotate(0)}}59%{{transform:rotate(-70deg);animation-timing-function:ease-in}}71%{{transform:rotate(18deg)}}79%{{transform:rotate(62deg)}}100%{{transform:rotate(-20deg)}}}}.sw{{transform:rotate(12deg);animation:sw {T}}}"
                    f"@keyframes bl4{{0%{{transform:translate(74px,-76px)}}22%{{transform:translate(4px,-32px)}}34%{{transform:translate(92px,62px)}}34.1%,46%{{transform:translate(92px,-20px)}}71%{{transform:translate(12px,4px)}}84%{{transform:translate(92px,-84px)}}100%{{transform:translate(74px,-76px)}}}}.bl4{{animation:bl4 2s linear infinite}}"
                    f"@keyframes h1{{0%,21%{{transform:scale(0) rotate(-20deg);opacity:1}}25%{{transform:scale(1.25) rotate(8deg);opacity:1}}33%,100%{{transform:scale(1.5) rotate(14deg);opacity:0}}}}@keyframes h2{{0%,70%{{transform:scale(0) rotate(-20deg);opacity:1}}74%{{transform:scale(1.25) rotate(8deg);opacity:1}}82%,100%{{transform:scale(1.5) rotate(14deg);opacity:0}}}}.h1{{opacity:0;animation:h1 {T}}}.h2{{opacity:0;animation:h2 {T}}}"
                    f"@keyframes du{{0%,33%{{transform:scale(.3);opacity:0}}36%{{opacity:1}}48%,100%{{transform:scale(1.5,1.1);opacity:0}}}}.du{{opacity:0;animation:du {T}}}"
                    f"@keyframes sd{{0%,20%{{transform:none;opacity:0}}24%{{opacity:1}}44%,100%{{transform:translate(-16px,-14px);opacity:0}}}}.sd{{opacity:0;animation:sd {T}}}"
)
            hx, hy = x + 121, 170
            ball = lambda o, d: f'<g class="bl4" style="animation-delay:{d}s" opacity="{o}"><circle cx="{x+184}" cy="122" r="12" fill="{YELLOW}"' + (f' stroke="{NAVY}" stroke-width="3.5"/><path d="M{x+176} 114q8 8 0 16M{x+192} 114q-8 8 0 16" fill="none" stroke="{NAVY}" stroke-width="2"/></g>' if o == 1 else "/></g>")
            boom = lambda c, bx, by: f'<path class="{c} o" d="' + "M" + "L".join(f"{bx+(24 if k%2==0 else 12)*math.cos(k*math.pi/8):.1f} {by+(24 if k%2==0 else 12)*math.sin(k*math.pi/8):.1f}" for k in range(16)) + f'Z" fill="{WHITE}" stroke="{NAVY}" stroke-width="3" stroke-linejoin="round"/>'
            s.add(f'<path d="M{x} 214h232M{x+196} 214l22 20" stroke="{WHITE}" stroke-width="5"/>',
                  "".join(f'<circle class="du o" cx="{x+82+k*22}" cy="226" r="8" fill="{WHITE}"/>' for k in (-2, -1, 1, 2)),
                  f'<g class="mv"><g class="sw" style="transform-origin:{hx}px {hy}px"><path d="M{hx} {hy+10}L{hx+17} {hy-24}" stroke="{NAVY}" stroke-width="9" stroke-linecap="round"/>'
                  f'<g transform="translate({hx+29} {hy-49}) rotate(26)"><ellipse rx="19" ry="27" fill="{WHITE}" fill-opacity=".55" stroke="{NAVY}" stroke-width="11"/><ellipse rx="19" ry="27" fill="none" stroke="{ORANGE}" stroke-width="5"/><path d="M-7-23v46M7-23v46M-17-9h34M-17 7h34" stroke="{NAVY}" stroke-width="1.8"/></g></g>',
                  chibi.replace(' class=" o"', "").replace(f'x="{x+40}"', f'x="{x+6}"'),
                  f'<ellipse cx="{hx}" cy="{hy}" rx="9" ry="8" fill="#FFDCC8" stroke="#372922" stroke-width="3.5"/></g>',
                  "".join(f'<path class="sd" style="animation-delay:{k*.06}s" d="M{x+22-k*3} {62+k*16}q-7 9 0 12t0-12Z" fill="{WHITE}" stroke="{NAVY}" stroke-width="2.5"/>' for k in range(2)),
                  boom("h1", x + 186, 92), boom("h2", x + 194, 126), ball(.25, .09), ball(.5, .045), ball(1, 0))
        s.add(f'</g><path d="M{x} 232h232" stroke="{t["line"]}" stroke-width="4"/>',
              s.text(x + 16, 262, time, 18, "J", t["soft"]), s.text(x + 16, 296, cap, 30, "H"),
              f'<rect x="{x}" y="16" width="232" height="294" rx="14" fill="none" stroke="{t["line"]}" stroke-width="4"/></g>')
    s.save(f"day-{theme}.svg")


# ---------- project cards ----------
def card(theme, name, title, desc, tech, bg, draw, tag=None):
    s = Svg(480, 344, f"{title}. {' '.join(desc)}", theme); t = s.t
    s.add(s.box(4, 4, 464, 328))
    s.clip("a", 6, 6, 460, 178)
    s.add(f'<path d="M6 184V18a12 12 0 0 1 12-12h436a12 12 0 0 1 12 12v166z" fill="{bg}"/><g clip-path="url(#a)">')
    draw(s)
    s.add(f'</g><path d="M4 184h464" stroke="{t["line"]}" stroke-width="4"/>', s.text(24, 222, title, 27, "H", fit=430))
    for i, d in enumerate(desc):
        s.add(s.text(24, 252 + i * 25, d, 19, "P", t["soft"], fit=432))
    s.add(s.text(24, 313, tech, 15, "J", t["text"], fit=432))
    s.save(f"{name}-{theme}.svg")

def tile(x, y, w, h, fill=WHITE, r=8):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{NAVY}" stroke-width="3"/>'

def tick(x, y, c=NAVY):
    return f'<path d="M{x} {y}l6 7 12-14" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'

def a_transfer(s):
    s.style("@keyframes go{0%,8%{stroke-dashoffset:110}20%,92%{stroke-dashoffset:0}100%{stroke-dashoffset:110}}.go{stroke-dasharray:110;animation:go 7s infinite}"
            "@keyframes in{0%,17%{transform:scale(0)}24%{transform:scale(1.12)}27%,92%{transform:none}97%,100%{transform:scale(0)}}.in{animation:in 7s infinite}")
    s.add(s.text(28, 34, "Community college", 15, "J", NAVY), s.text(306, 34, "UW", 15, "J", NAVY))
    for i, (a, b) in enumerate((("ENGL& 101", "ENGL 131"), ("MATH& 151", "MATH 124"), ("PSYC& 100", "PSYCH 101"))):
        y, d = 46 + i * 44, i * .9
        s.add(tile(26, y, 142, 34), s.text(97, y + 23, a, 17, "J", NAVY, "middle"),
              f'<path class="go" style="animation-delay:{d}s" d="M174 {y+17}h104" stroke="{NAVY}" stroke-width="4"/>',
              f'<g class="in o" style="animation-delay:{d}s">{tile(284, y, 164, 34, YELLOW)}{s.text(298, y+23, b, 17, "J", NAVY)}{tick(420, y+17)}</g>')

def a_portfolio(s):
    page = lambda bg, ink, card_: (f'<rect x="92" y="20" width="296" height="152" fill="{bg}"/><rect x="112" y="62" width="120" height="16" rx="4" fill="{ink}"/><rect x="112" y="86" width="86" height="9" rx="4" fill="{ink}" opacity=".5"/>'
        f'<rect x="112" y="108" width="62" height="22" rx="5" fill="{GREEN}" stroke="{ink}" stroke-width="3"/><rect x="266" y="60" width="96" height="84" rx="8" fill="{card_}" stroke="{ink}" stroke-width="3"/><path d="M92 46h296" stroke="{ink}" stroke-width="3"/>'
        f'<circle cx="108" cy="33" r="5" fill="#E5484D"/><circle cx="124" cy="33" r="5" fill="{ORANGE}"/><circle cx="140" cy="33" r="5" fill="{GREEN}"/>')
    s.defs.append('<clipPath id="rv"><circle class="rv" cx="370" cy="33" r="340"/></clipPath><clipPath id="win"><rect x="92" y="20" width="296" height="152" rx="10"/></clipPath>')
    s.style("@keyframes rv{0%,12%{transform:scale(0)}30%,62%{transform:scale(1)}80%,100%{transform:scale(0)}}.rv{transform-origin:370px 33px;transform:scale(0);animation:rv 7s ease-in-out infinite}"
            "@keyframes bx{0%{transform:translateX(-40px)}100%{transform:translateX(500px)}}@keyframes by{0%,100%{transform:translateY(0);animation-timing-function:ease-in}50%{transform:translateY(96px);animation-timing-function:ease-out}}"
            ".bx{animation:bx 5s linear infinite}.by{animation:by 1s infinite}")
    s.add(f'<rect x="99" y="27" width="296" height="152" rx="10" fill="{NAVY}"/><g clip-path="url(#win)">{page("#F9F7F2", "#3D2B1F", CREAM)}<g clip-path="url(#rv)">{page("#111827", "#DCE6FA", "#26406F")}</g></g>'
          f'<rect x="92" y="20" width="296" height="152" rx="10" fill="none" stroke="{NAVY}" stroke-width="4"/>'
          f'<g class="bx" style="transform:translateX(30px)"><g class="by"><circle cx="20" cy="54" r="16" fill="{YELLOW}" stroke="{NAVY}" stroke-width="3"/><path d="M9 43q11 11 0 22M31 43q-11 11 0 22" fill="none" stroke="{NAVY}" stroke-width="2.5"/></g></g>')

def a_stream(s):
    msgs = [("mika", "nice play!", 0), ("bot_881", "FREE COINS HERE", 1), ("raka", "that was close", 0), ("sol", "one more game", 0), ("bot_402", "CLICK MY LINK", 1), ("jun", "hello from Seattle", 0)]
    s.style("@keyframes up{to{transform:translateY(-264px)}}.up{animation:up 11s linear infinite}@keyframes z{0%,30%{transform:scaleX(0)}42%,100%{transform:none}}")
    row = ""
    for r in range(2):
        for i, (u, m, spam) in enumerate(msgs):
            y = 14 + (i + r * 6) * 44
            row += tile(24, y, 330, 34, "#FFD9D2" if spam else WHITE) + s.text(38, y + 23, u, 15, "J", "#C2372E" if spam else "#3B6FB6") + s.text(38 + width(u, 15, "J") + 12, y + 23, m, 16, "P", NAVY)
            if spam: row += f'<path d="M32 {y+17}h314" stroke="#E5484D" stroke-width="4"/>' + tile(364, y, 88, 34, "#E5484D") + s.text(408, y + 23, "spam", 16, "J", WHITE, "middle")
    s.add(f'<g class="up">{row}</g>')

def a_dash(s):
    s.style("@keyframes bar{0%,100%{transform:scaleY(.35)}50%{transform:none}}.bar{transform-box:fill-box;transform-origin:bottom;animation:bar 2.6s ease-in-out infinite}"
            "@keyframes ck{0%,10%{opacity:0;transform:scale(0)}16%,90%{opacity:1;transform:none}96%,100%{opacity:0;transform:scale(0)}}.ck{animation:ck 6s infinite}"
            "@keyframes day{0%{transform:translate(0,0)}14%{transform:translate(23px,0)}28%{transform:translate(46px,0)}42%{transform:translate(69px,0)}57%{transform:translate(0,23px)}71%{transform:translate(23px,23px)}85%,100%{transform:translate(46px,23px)}}.day{animation:day 6s step-end infinite}")
    s.add(tile(24, 22, 130, 142), f'<path d="M24 50h130" stroke="{NAVY}" stroke-width="3"/><rect x="26" y="24" width="126" height="25" rx="6" fill="#E5484D"/>')
    s.add("".join(f'<rect x="{42+c*23}" y="{62+r*23}" width="17" height="17" rx="4" fill="#DCE6FA"/>' for r in range(4) for c in range(4)),
          f'<rect class="day" x="42" y="62" width="17" height="17" rx="4" fill="{NAVY}"/>')
    s.add(tile(170, 22, 134, 142)); s.add("".join(f'<rect class="bar" style="animation-delay:-{k*.45:.2f}s" x="{184+k*22}" y="{150-h}" width="16" height="{h}" rx="3" fill="{c}" stroke="{NAVY}" stroke-width="2.5"/>' for k, (h, c) in enumerate(((52, BLUE), (84, GREEN), (66, ORANGE), (104, BLUE), (78, YELLOW)))))
    s.add(tile(320, 22, 132, 142))
    for k, l in enumerate(("Class", "Shift", "Tennis")):
        y = 40 + k * 40
        s.add(tile(334, y, 24, 24, WHITE, 5), f'<g class="ck o" style="animation-delay:{k*.9}s">{tick(337, y+12, "#2E8B12")}</g>', s.text(368, y + 18, l, 17, "P", NAVY))

def a_jam(s):
    s.style("@keyframes dr{0%{stroke-dashoffset:520}55%,90%{stroke-dashoffset:0}100%{stroke-dashoffset:-520}}.dr{stroke-dasharray:520;animation:dr 6s ease-in-out infinite}"
            "@keyframes bb{0%,40%{transform:scale(0)}48%{transform:scale(1.08)}52%,92%{transform:none}98%,100%{transform:scale(0)}}.b2{transform-box:fill-box;transform-origin:left bottom;animation:bb 6s infinite}")
    s.add(f'<path d="M20 126h440M20 156h440" stroke="{NAVY}" stroke-width="2" stroke-dasharray="4 8" opacity=".45"/>',
          f'<path class="dr" d="M14 146C60 146 70 108 110 108S160 158 210 152 270 112 310 116 370 150 466 138" fill="none" stroke="#E5484D" stroke-width="6" stroke-linecap="round"/>',
          tile(222, 18, 226, 34, WHITE, 12), s.text(335, 41, "Can I eat this?", 17, "P", NAVY, "middle"),
          f'<g class="b2">{tile(30, 58, 218, 34, YELLOW, 12)}{s.text(139, 81, "Let me check first", 17, "P", NAVY, "middle")}</g>')

def a_garak(s):
    s.style("@keyframes tp{0%,4%{transform:none;animation-timing-function:steps(27)}34%,100%{transform:translateX(286px)}}.tp{transform:translateX(286px);animation:tp 8s infinite}"
            "@keyframes dim{0%,40%{opacity:1}46%,94%{opacity:.18}100%{opacity:1}}.dim{opacity:.18;animation:dim 8s infinite}@keyframes hit{0%,40%{fill:#DCE6FA}46%,94%{fill:#7BD957}100%{fill:#DCE6FA}}.hit{fill:#7BD957;animation:hit 8s infinite}")
    s.add(s.text(24, 38, "$", 17, "J", GREEN), s.text(44, 38, "garak --list_probes -p dan", 17, "J", WHITE),
          f'<g class="tp"><rect x="43" y="20" width="430" height="26" fill="#111730"/><rect x="44" y="22" width="10" height="21" fill="{WHITE}"/></g>')
    for i, (p, hit) in enumerate((("encoding.InjectBase64", 0), ("dan.AutoDANCached", 1), ("lmrc.Profanity", 0), ("dan.DanInTheWild", 1))):
        s.add(s.text(44, 72 + i * 28, p, 17, "J", "#DCE6FA", cls="hit" if hit else "dim"))

CARDS = [
    ("transfer", "AI Transfer Evaluation Tool", ["1st place, UW Claude Hackathon 2025.", "Reads a transcript, finds the UW match."], "Next.js / TypeScript / Claude API", BLUE, a_transfer),
    ("garak", "NVIDIA garak", ["My merged PR lets the LLM vulnerability", "scanner filter its probe lists."], "Python / open source", "#111730", a_garak),
    ("dashboard", "Personal Dashboard", ["Calendar, tasks, shifts and diary in one", "place. Open source and self-hosted."], "Next.js / Prisma / PostgreSQL / Docker", CREAM, a_dash),
    ("portfolio", "joechamdani.com", ["My portfolio. Tennis green, coffee brown,", "and a small 3D me you can spin."], "React / TypeScript / Tailwind", GREEN, a_portfolio),
    ("stream", "IShowStream", ["Five AI agents read live Twitch chat and", "catch the spam."], "Google ADK / Gemini / Cloud Run", "#B9A2F2", a_stream),
    ("jam", "Jam.AI", ["A diabetes helper for food questions", "and blood sugar tracking."], "Flask / GPT 3.5 / JavaScript", ORANGE, a_jam),
]

def cateroute_logo(s, theme):
    """The official logo reveal: the dot draws the ring, settles in the gap, then the letters draw."""
    src = (SRC / "art" / f"horizontal-on-{'cream' if theme == 'light' else 'dark'}.svg").read_text()
    (ring, rs), (cater, ink), (oute, route) = re.findall(r'<path d="([^"]+)"[^>]*?stroke="([^"]+)"', src)
    dots = re.findall(r'<circle cx="([^"]+)" cy="([^"]+)" r="([^"]+)" fill="([^"]+)"', src)
    ring_t, word_t = re.findall(r'<g transform="([^"]+)"', src)
    ring_w = re.search(r'stroke-width="([^"]+)"', src)[1]
    line = lambda d, c, w, cls: f'<path class="{cls}" pathLength="1" d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    ease = "animation-timing-function:cubic-bezier(.45,0,.3,1)"
    s.style(f"@keyframes ring{{0%,2%{{stroke-dashoffset:1;opacity:0}}2.1%{{stroke-dashoffset:1;opacity:1;{ease}}}11%,100%{{stroke-dashoffset:0;opacity:1}}}}.ring{{stroke-dasharray:1 2;animation:ring 10s infinite}}"
            f"@keyframes orb{{0%,1%{{transform:rotate(-324deg) scale(1);opacity:0}}2.1%{{transform:rotate(-324deg);opacity:1;{ease}}}11%{{transform:rotate(-36deg);opacity:1}}14%{{transform:rotate(5deg)}}16%,100%{{transform:none;opacity:1}}}}.orb{{transform-origin:24px 24px;animation:orb 10s infinite}}"
            "@keyframes out{0%,95%{opacity:1}98%,99.9%{opacity:0}100%{opacity:1}}.out{animation:out 10s infinite}"
            "@keyframes dot{0%,29%{transform:scale(0)}32%{transform:scale(1.4)}34%,100%{transform:none}}.dot{animation:dot 10s infinite}")
    out = f'<g transform="translate(36 86) scale(.955)"><g class="out"><g transform="{ring_t}">{line(ring, rs, ring_w, "ring")}<circle class="orb" cx="{dots[0][0]}" cy="{dots[0][1]}" r="{dots[0][2]}" fill="{dots[0][3]}"/></g><g transform="{word_t}">'
    strokes = [("M" + d, c) for part, c in ((cater, ink), (oute, route)) for d in part.split("M") if d]
    for i, (d, c) in enumerate(strokes):
        a = 13 + i * 1.15
        s.style(f"@keyframes w{i}{{0%,{a:.2f}%{{stroke-dashoffset:1;opacity:0}}{a+.1:.2f}%{{stroke-dashoffset:1;opacity:1;{ease}}}{a+5:.2f}%,100%{{stroke-dashoffset:0;opacity:1}}}}.w{i}{{stroke-dasharray:1 2;animation:w{i} 10s infinite}}")
        out += line(d, c, 6.4, f"w{i}")
    s.add(out + f'<circle class="dot o" cx="{dots[1][0]}" cy="{dots[1][1]}" r="{dots[1][2]}" fill="{dots[1][3]}"/></g></g></g>')


def plaque(s, x, y):
    """Nameplate: deep green, thin inner line, a live dot, and a light passing over it."""
    w, h, paper = 164, 44, "#FFFAF1"
    s.clip("pl", x, y, w, h, 7)
    s.style("@keyframes shine{0%,55%{transform:translateX(-70px) skewX(-20deg)}75%,100%{transform:translateX(230px) skewX(-20deg)}}.shine{transform:translateX(-70px);animation:shine 5s ease-in-out infinite}"
            "@keyframes live{0%,100%{transform:none}50%{transform:scale(.55)}}.live{animation:live 1.6s ease-in-out infinite}")
    return (f'<g clip-path="url(#pl)"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#1F5A43"/><rect class="shine" x="{x}" y="{y}" width="26" height="{h}" fill="#FFFAF1" opacity=".22"/></g>'
            f'<rect x="{x+4.5}" y="{y+4.5}" width="{w-9}" height="{h-9}" rx="4" fill="none" stroke="#E3C98F" stroke-width="1.5"/>'
            f'<circle class="live o" cx="{x+25}" cy="{y+22}" r="6" fill="#FF7A45"/>' + s.text(x + 43, y + 30, "Building", 24, "H", paper, fit=112))


def cateroute(theme):
    INK, ROUTE, DOT, PAPER = "#1C1F1B", "#1F5A43", "#E2622B", "#F5EEDF"
    s = Svg(1000, 290, "Cateroute, co-founder. Keeps catering and banquet teams in sync, from the order to cleanup.", theme); t = s.t
    s.add(s.box(4, 4, 980, 270, r=18), plaque(s, 220, 30),
          f'<rect x="37.5" y="31.5" width="172" height="41" rx="7" fill="{t["chip"]}" stroke="{t["line"]}" stroke-width="3"/>', s.text(123.5, 60, "Co-founder", 24, "H", anchor="middle", fit=146),
          s.text(36, 186, "Keeps catering and banquet teams in", 21, "P", t["soft"], fit=390), s.text(36, 212, "sync, from the order to cleanup.", 21, "P", t["soft"]),
          s.text(36, 250, "cateroute.com", 19, "J"))
    cateroute_logo(s, theme)
    s.clip("r", 440, 6, 542, 266)
    D, X, AT = 6.5, [502, 642, 782, 922], [7, 25, 43, 61]
    go = [(0, -150), (7, 0), (15, 0), (25, 140), (33, 140), (43, 280), (51, 280), (61, 420), (86, 420), (96, 620), (100, 620)]
    dash = "animation-timing-function:cubic-bezier(.6,0,.2,1)"
    s.style("@keyframes cart{" + "".join(f"{p}%{{transform:translateX({x}px);{dash}}}" for p, x in go) + f"}}.cart{{transform:translateX(420px);animation:cart {D}s infinite}}"
            "@keyframes wh{" + "".join(f"{p}%{{transform:rotate({x*7}deg);{dash}}}" for p, x in go) + f"}}.wh{{animation:wh {D}s infinite}}")
    lean, wind = "0%{transform:rotate(-9deg)}", "0%,3%{opacity:1}6%{opacity:0}"
    for p0, p1 in ((15, 25), (33, 43), (51, 61), (86, 96)):
        lean += f"{p0}%{{transform:none}}{p0+3}%{{transform:rotate(-10deg)}}{p1-3}%{{transform:rotate(-7deg)}}{p1-.5}%{{transform:rotate(7deg)}}{p1+2}%{{transform:rotate(-2deg)}}{p1+3.5}%{{transform:none}}"
        wind += f"{p0+1}%{{opacity:0}}{p0+3}%,{p1-4}%{{opacity:1}}{p1-1}%{{opacity:0}}"
    s.style(f"@keyframes lean{{{lean}}}.lean{{transform-origin:530px 153px;animation:lean {D}s infinite}}@keyframes wind{{{wind}100%{{opacity:0}}}}.wind{{opacity:0;animation:wind {D}s infinite}}"
            f"@keyframes lid2{{0%,64%{{transform:none}}67%,80%{{transform:translate(6px,-15px) rotate(14deg)}}83%,100%{{transform:none}}}}.lid2{{transform-box:fill-box;transform-origin:100% 100%;animation:lid2 {D}s infinite}}"
            "@keyframes route{0%,15%{stroke-dashoffset:1;" + dash + "}25%,33%{stroke-dashoffset:.6667;" + dash + "}43%,51%{stroke-dashoffset:.3333;" + dash + f"}}61%,94%{{stroke-dashoffset:0;opacity:1}}97%,100%{{stroke-dashoffset:0;opacity:0}}}}.route{{stroke-dasharray:1;animation:route {D}s infinite}}"
            f"@keyframes stm{{0%{{transform:translateY(5px);opacity:0}}50%{{opacity:1}}100%{{transform:translateY(-7px);opacity:0}}}}.stm{{animation:stm 1s infinite}}@keyframes tw{{0%,100%{{transform:none}}50%{{transform:scale(.5) rotate(45deg)}}}}.tw{{animation:tw .9s ease-in-out infinite}}")
    s.add(f'<g clip-path="url(#r)"><path d="M440 6h526a16 16 0 0 1 16 16v234a16 16 0 0 1-16 16h-526z" fill="{PAPER}"/>'
          f'<path d="M502 192h420" stroke="{INK}" stroke-width="6" stroke-dasharray="1 14" stroke-linecap="round" opacity=".55"/><path class="route" pathLength="1" d="M502 192h420" stroke="{ROUTE}" stroke-width="8"/>')
    st = f'fill="{WHITE}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"'
    ln = f'fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"'
    star = lambda x, y, r, c, d: f'<path class="tw o" style="animation-delay:-{d}s" d="M{x} {y-r}Q{x} {y} {x+r} {y}Q{x} {y} {x} {y+r}Q{x} {y} {x-r} {y}Q{x} {y} {x} {y-r}Z" fill="{c}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'
    icons = [
        f'<path d="M-17-23H17V20l-7-5-10 6-10-6-7 5Z" {st}/><path d="M-9-13H9M-9-4H9" {ln}/><path d="M-9 5H2" fill="none" stroke="{DOT}" stroke-width="4" stroke-linecap="round"/>',
        f'<path d="M-20-4H20V14a7 7 0 0 1-7 7H-13a7 7 0 0 1-7-7Z" fill="{DOT}" stroke="{INK}" stroke-width="3.5"/><path d="M-27 3h7M20 3h7M-24-4H24" {ln}/>' + "".join(f'<path class="stm" style="animation-delay:-{k*.33}s" d="M{-10+k*10}-12q-4-4 0-8" {ln}/>' for k in range(3)),
        f'<path d="M-26-2H26L20 21H-20Z" {st}/><path d="M-26-2q6 9 13 0q7 9 13 0q7 9 13 0q7 9 13 0" fill="{ROUTE}" stroke="{INK}" stroke-width="3"/><path d="M-11-6a11 11 0 0 1 22 0Z" {st}/><path d="M18-4v-9M13-21h10q0 8-5 8t-5-8Z" {ln}/>',
        star(-7, 2, 20, "#FFD35C", 0) + star(15, -13, 11, WHITE, .3) + star(16, 13, 9, DOT, .6)]
    for i, l in enumerate(("Order", "Prep", "Set up", "Clean up")):
        x, a = X[i], AT[i]
        s.style(f"@keyframes d{i}{{0%,{a-1}%{{transform:scale(0)}}{a+2}%{{transform:scale(1.4)}}{a+4}%{{transform:scale(.92)}}{a+6}%,93%{{transform:none}}96%,100%{{transform:scale(0)}}}}.d{i}{{animation:d{i} {D}s infinite}}"
                f"@keyframes i{i}{{0%,{a}%{{transform:translateY(46px) scale(0) rotate(-40deg)}}{a+3.5}%{{transform:translateY(-7px) scale(1.2) rotate(8deg)}}{a+5.5}%{{transform:scale(.95) rotate(-3deg)}}{a+7}%,{88+i*1.2:.1f}%{{transform:none}}{92+i*1.2:.1f}%,100%{{transform:translateY(-20px) scale(0)}}}}.i{i}{{animation:i{i} {D}s infinite}}"
                f"@keyframes b{i}{{0%,{a}%{{transform:scale(.5);opacity:0}}{a+1}%{{opacity:1}}{a+6}%,100%{{transform:scale(1.55);opacity:0}}}}.b{i}{{transform-origin:{x}px 192px;opacity:0;animation:b{i} {D}s infinite}}")
        rays = "".join(f'<path d="M{x} 166v-9" transform="rotate({k*45+22} {x} 192)" stroke="{DOT if k % 2 else ROUTE}" stroke-width="5" stroke-linecap="round"/>' for k in range(8))
        s.add(f'<g class="b{i}">{rays}</g><circle cx="{x}" cy="192" r="18" fill="{WHITE}" stroke="{INK}" stroke-width="4"/><g class="d{i} o"><circle cx="{x}" cy="192" r="18" fill="{ROUTE}" stroke="{INK}" stroke-width="4"/>{tick(x-9, 192, PAPER)}</g>',
              f'<g transform="translate({x} 46)"><g class="i{i}">{icons[i]}</g></g>', s.text(x, 242, l, 20, "H", INK, "middle"))
    wheel = lambda cx: f'<g class="wh o"><circle cx="{cx}" cy="161" r="8.5" fill="{WHITE}" stroke="{INK}" stroke-width="4"/><path d="M{cx-6} 161h12M{cx} 155v12" stroke="{INK}" stroke-width="2"/></g>'
    s.add(f'<g class="cart"><g class="wind" stroke="{INK}" stroke-width="4" stroke-linecap="round"><path d="M452 104h-34M446 122h-52M452 140h-28"/></g><g class="lean"><path d="M464 84v70h76" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
          f'<rect x="472" y="121" width="66" height="27" rx="4" fill="{DOT}" stroke="{INK}" stroke-width="4"/><path d="M487 119q3-13 11-8 6-10 13-1 9-3 12 9Z" fill="#FFD35C" stroke="{INK}" stroke-width="3"/><g class="lid2"><path d="M480 116a25 25 0 0 1 50 0z" fill="{WHITE}" stroke="{INK}" stroke-width="4"/><circle cx="505" cy="88" r="5" fill="{INK}"/></g></g>{wheel(478)}{wheel(530)}</g></g>'
          f'<path d="M440 6v266" stroke="{t["line"]}" stroke-width="4"/>')
    s.save(f"cateroute-{theme}.svg")


# ---------- tools ----------
def tools(theme):
    rows = ["python typescript javascript react nextjs nodejs tailwind html css figma unity git".split(),
            "postgres mysql docker gcp aws fastapi flask go java cpp cs r".split()]
    s = Svg(1000, 190, "Tools: " + ", ".join(rows[0] + rows[1]), theme)
    s.clip("m", 0, 0, 1000, 190); step = 88; span = step * 12
    s.style(f"@keyframes l{{to{{transform:translateX(-{span}px)}}}}.l{{animation:l 34s linear infinite}}.r{{animation:l 40s linear infinite reverse}}")
    s.add('<g clip-path="url(#m)">')
    for r, names in enumerate(rows):
        for i, n in enumerate(names):
            svg = (SRC / "icons" / f"{n}.svg").read_text()
            inner = svg[svg.index("<svg", svg.index("<svg") + 4):svg.rindex("</svg>")].strip()
            inner = re.sub(r'\bid="([^"]+)"', rf'id="{n}-\1"', inner); inner = re.sub(r'url\(#([^)]+)\)', rf'url(#{n}-\1)', inner)
            inner = re.sub(r'href="#([^"]+)"', rf'href="#{n}-\1"', inner)
            inner = inner[:inner.rindex("</svg>") + 6]
            s.defs.append(f'<g id="i-{n}"><svg width="70" height="70" viewBox="0 0 256 256">{inner}</svg><rect x="1.5" y="1.5" width="67" height="67" rx="16" fill="none" stroke="{s.t["line"]}" stroke-width="3"/></g>')
        s.add(f'<g class="{"lr"[r]}">' + "".join(f'<use href="#i-{n}" x="{4+(i+k*12)*step}" y="{8+r*94}"/>' for k in range(2) for i, n in enumerate(names)) + "</g>")
    s.add("</g>"); s.save(f"tools-{theme}.svg")


# ---------- footer ----------
def button(theme, name, label, fill):
    w = round(width(label, 21, "H")) + 84; s = Svg(w + 8, 66, label, theme)
    s.style("@keyframes nud{0%,80%,100%{transform:none}86%{transform:translateX(7px)}92%{transform:translateX(-2px)}}.nud{animation:nud 3s infinite}")
    s.add(s.box(2, 2, w, 54, fill, 10, 4, 5), s.text(24, 37, label, 21, "H", NAVY),
          f'<path class="nud" d="M{w-42} 29h20m-8-8l8 8-8 8" fill="none" stroke="{NAVY}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
    s.save(f"btn-{name}-{theme}.svg")

APPS = [("transfer", "Transfer tool"), ("dashboard", "Dashboard demo"), ("stream", "IShowStream"), ("jam", "Jam.AI Devpost")]

def app(theme, name, label, i):
    s = Svg(252, 70, label, theme)
    s.style("@keyframes hop{0%,16%,100%{transform:none}4%{transform:translateY(-5px) rotate(-7deg)}8%{transform:translateY(0) rotate(5deg)}12%{transform:translateY(-2px)}}.hop{animation:hop 4.8s ease-in-out infinite}")
    s.clip("k", 14, 11, 40, 40, 10)
    s.add(s.box(2, 2, 242, 58, None, 12, 4, 6),
          f'<g class="hop o" style="animation-delay:{i*.3:.1f}s"><image href="{art("app-"+name)}" x="14" y="11" width="40" height="40" clip-path="url(#k)"/>'
          f'<rect x="14" y="11" width="40" height="40" rx="10" fill="none" stroke="{s.t["line"]}" stroke-width="2.5"/></g>',
          s.text(66, 38, label, 20, "H", fit=168))
    s.save(f"app-{name}-{theme}.svg")

def bye(theme):
    s = Svg(460, 230, "Joe with a thumbs up: thanks for stopping by", theme)
    s.style("@keyframes wv{0%,40%,100%{transform:none}8%,24%{transform:rotate(-7deg)}16%,32%{transform:rotate(7deg)}}.wv{transform-box:fill-box;transform-origin:50% 100%;animation:wv 3.4s ease-in-out infinite}"
            "@keyframes sp{0%,100%{transform:none}50%{transform:translateY(-5px)}}.sp{animation:sp 2.2s ease-in-out infinite}")
    s.add(f'<image class="wv" href="{art("thumbs")}" x="16" y="10" width="160" height="212"/><g class="sp">', s.box(196, 50, 240, 92, None, 16, 4, 6),
          f'<path d="M199 92l-20 20 20 2z" fill="{s.t["panel"]}"/><path d="M196 90l-22 24 22 2" fill="none" stroke="{s.t["line"]}" stroke-width="4" stroke-linejoin="round"/>',
          s.text(316, 90, "Thanks for", 25, "H", anchor="middle"), s.text(316, 121, "stopping by!", 25, "H", anchor="middle"), "</g>")
    s.save(f"bye-{theme}.svg")


if __name__ == "__main__":
    for th in THEMES:
        header(th); day(th); cateroute(th); tools(th); bye(th)
        for c in CARDS: card(th, *c)
        for i, a in enumerate(APPS): app(th, *a, i)
        button(th, "site", "joechamdani.com", YELLOW); button(th, "linkedin", "LinkedIn", BLUE); button(th, "email", "Email me", GREEN)
    print(f"{len(list(OUT.glob('*.svg')))} files, {sum(f.stat().st_size for f in OUT.glob('*.svg'))/1024:.0f} KB")
