#!/usr/bin/env python3
"""Builds the hand-made animated SVGs used in the profile README.

Pure CSS/SMIL animation, system fonts only, no scripts, so GitHub renders them
as plain <img>. Every SVG is built twice (dark + light) for <picture>.

  python3 scripts/build_profile_svgs.py            # rebuild everything from assets/v2/data.json
  python3 scripts/build_profile_svgs.py --refresh  # fetch live GitHub data first (daily workflow runs this)
"""
import json, os, sys, urllib.request, datetime, math, random
from xml.sax.saxutils import escape as esc

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "v2")
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"

THEMES = {
    "dark": dict(name="dark", bg="#0b0f17", panel="#111826", line="#1f2a3c", ink="#e8edf4", muted="#8b97a8",
                 saffron="#ffa33a", teal="#2fe3c4", violet="#a98bff", rose="#ff5f8f", ok="#3ddc84"),
    "light": dict(name="light", bg="#fbf7f0", panel="#ffffff", line="#e6dfd3", ink="#1d2129", muted="#5b6573",
                  saffron="#d9530f", teal="#0b8f7c", violet="#6a3fd6", rose="#d0245e", ok="#1a8f4c"),
}

DATA_PATH = os.path.join(OUT, "data.json")
OWNER = "CodewithJha"
DEFAULT_DATA = {
    "updated": "", "repos": [], "mutiny": {"stars": 2, "forks": 9, "language": "Python", "external_contributors": 11},
    "cards": {"leanci": {"stars": 1, "forks": 0, "language": "Python", "pushed": ""},
              "zwischenzug": {"stars": 0, "forks": 0, "language": "TypeScript", "pushed": ""},
              "linkedin-scrapper": {"stars": 3, "forks": 0, "language": "HTML", "pushed": ""}},
    "totals": {}}

def load_data():
    try:
        return json.load(open(DATA_PATH))
    except Exception:
        return DEFAULT_DATA

def svg(w, h, body, style, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
            f'<style>{style}</style>{body}</svg>\n')

def base_css(t):
    return (f".mono{{font-family:{MONO}}} .sans{{font-family:{SANS}}}"
            f".ink{{fill:{t['ink']}}} .muted{{fill:{t['muted']}}}"
            "@media (prefers-reduced-motion: reduce){*{animation:none!important}}")

# ------------------------------------------------------------------ hero
def _arch(cx, yb, hw, ys, ya, close=False):
    l, r = cx - hw, cx + hw; k = ys - ya
    d = (f"M{l:g} {yb:g}V{ys:g}C{l:g} {ys-k*.55:.1f} {cx-hw*.45:.1f} {ya+k*.18:.1f} {cx:g} {ya:g}"
         f"C{cx+hw*.45:.1f} {ya+k*.18:.1f} {r:g} {ys-k*.55:.1f} {r:g} {ys:g}V{yb:g}")
    return d + ("Z" if close else "")

class Gate:
    """Rumi Darwaza, Lucknow: built in a 420x250 box (ground at y=250).
    Left half is mirrored; centre parts are drawn once. Each layer is a list of
    (path d, extra attrs). Layers: sil (filled body), lit (glowing openings),
    main (gold outlines), detail (thin ornament)."""
    def __init__(self):
        self.L = {k: [] for k in ("sil", "lit", "main", "detail")}
        self.C = {k: [] for k in ("sil", "lit", "main", "detail")}
        self.n = 0

    def add(self, half, layer, d, delay=0.0):
        self.n += 1
        (self.L if half == "L" else self.C)[layer].append((d, delay))

    def chhatri(self, half, cx, base, w, ph, d, delay):
        x0, x1 = cx - w / 2, cx + w / 2; yp = base - ph; yc = yp - 4; yt = yc - d
        self.add(half, "sil", f"M{x0-2:g} {base:g}V{yc:g}H{x1+2:g}V{base:g}Z", 0)
        self.add(half, "sil", f"M{x0-3:g} {yc:g}C{x0-3:g} {yc-d*.7:.1f} {cx-w*.12:.1f} {yc-d*.78:.1f} {cx:g} {yt:g}"
                              f"C{cx+w*.12:.1f} {yc-d*.78:.1f} {x1+3:g} {yc-d*.7:.1f} {x1+3:g} {yc:g}Z", 0)
        self.add(half, "main", f"M{x0-3:g} {yc:g}C{x0-3:g} {yc-d*.7:.1f} {cx-w*.12:.1f} {yc-d*.78:.1f} {cx:g} {yt:g}"
                               f"C{cx+w*.12:.1f} {yc-d*.78:.1f} {x1+3:g} {yc-d*.7:.1f} {x1+3:g} {yc:g}H{x0-3:g}", delay)
        self.add(half, "main", f"M{cx:g} {yt:g}V{yt-10:g}", delay + .5)
        self.add(half, "main", f"M{cx-2.4:g} {yt-12:g}a2.4 2.4 0 1 0 4.8 0a2.4 2.4 0 1 0 -4.8 0", delay + .6)
        for i in range(4):
            x = x0 + i * w / 3
            self.add(half, "main", f"M{x:g} {yc+1:g}V{base:g}", delay + .2)
        self.add(half, "main", f"M{x0-2:g} {base:g}H{x1+2:g}", delay + .2)
        for i in range(3):
            xa = x0 + i * w / 3 + w / 6
            hw = max(w / 6 - 1.6, 2)
            self.add(half, "lit", _arch(xa, base - 1, hw, yp + 5, yp + 1, True), 0)
        self.add(half, "detail", f"M{cx-w*.2:g} {yc-d*.35:.1f}Q{cx:g} {yc-d*.6:.1f} {cx+w*.2:g} {yc-d*.35:.1f}", delay + 1.2)

    def build(self):
        g = self
        # --- platform (centre)
        g.add("C", "sil", "M0 250V244H8V238H412V244H420V250Z")
        g.add("C", "main", "M0 250H420", 0); g.add("C", "main", "M8 244H412", .1); g.add("C", "main", "M8 238H412", .2)
        # --- wing (left)
        g.add("L", "sil", "M6 238V158H126V238Z")
        g.add("L", "main", "M6 238V158H100", .3); g.add("L", "main", "M6 166H100", .5)
        g.add("L", "detail", "M6 174H100", 1.6); g.add("L", "detail", "M6 232H98", 1.8)
        for cx in (34, 70):
            g.add("L", "main", _arch(cx, 238, 15, 200, 178), .9 if cx == 34 else 1.1)
            g.add("L", "detail", _arch(cx, 238, 10.5, 202, 186), 2.0)
            g.add("L", "lit", _arch(cx, 222, 6.5, 205, 193, True))
            g.add("L", "detail", f"M{cx-15:g} 200H{cx+15:g}", 2.1)
        g.chhatri("L", 20, 158, 22, 11, 17, 1.6)
        for i, x in enumerate((38, 48, 58, 68, 78, 88)):
            d = f"M{x} 158V153Q{x+3.5} 147 {x+7} 153V158"
            g.add("L", "sil", d + "Z"); g.add("L", "detail", d, 1.7 + i * .05)
        # --- turret (left)
        g.add("L", "sil", "M98 238V122H126V238Z")
        g.add("L", "main", "M98 238V124", .5); g.add("L", "main", "M93 124H129", 1.2); g.add("L", "main", "M93 128H129", 1.3)
        g.add("L", "detail", "M98 160H126M98 196H126", 2.0)
        g.add("L", "lit", _arch(112, 204, 5, 186, 176, True)); g.add("L", "main", _arch(112, 206, 7.5, 184, 170), 1.5)
        g.chhatri("L", 111, 122, 22, 10, 15, 1.9)
        # --- centre block
        g.add("C", "sil", "M124 238V122H296V238Z")
        g.add("C", "main", "M124 238V122H296V238", .5); g.add("C", "main", "M120 126H300", 1.2)
        g.add("C", "detail", "M124 134H296", 2.2)
        # pilaster panels (left) + niches
        g.add("L", "detail", "M129 232V142H149V232", 2.0)
        for b in (226, 198, 170):
            g.add("L", "main", _arch(139, b, 7, b - 14, b - 24), 1.8)
            g.add("L", "lit", _arch(139, b - 3, 4, b - 14, b - 20, True))
        # grand arch: nested frames, glowing passage, depth arch
        g.add("C", "lit", _arch(210, 238, 41, 186, 152, True))
        g.add("C", "main", _arch(210, 238, 58, 178, 128), .8)
        g.add("C", "main", _arch(210, 238, 50, 182, 140), 1.0)
        g.add("C", "main", _arch(210, 238, 42, 186, 152), 1.2)
        g.add("C", "detail", _arch(210, 238, 54, 180, 134), 2.4)
        g.add("C", "detail", _arch(210, 238, 29, 206, 184), 2.8)
        g.add("C", "detail", "M181 238V206M239 238V206", 2.9)
        for i in range(5):
            y = 150 + i * 4
        g.add("L", "detail", "M168 164a8 8 0 1 0 16 0a8 8 0 1 0 -16 0M172 164a4 4 0 1 0 8 0a4 4 0 1 0 -8 0", 2.6)
        g.add("L", "lit", "M173 164a3 3 0 1 0 6 0a3 3 0 1 0 -6 0")
        # arcade band
        g.add("C", "sil", "M132 122V98H288V122Z")
        g.add("C", "main", "M132 122V98H288V122", 1.3); g.add("C", "main", "M129 98H291", 1.4)
        for i in range(7):
            cx = 134 + 152 / 14 + i * 152 / 7; half = "C" if i == 3 else "L"
            if i > 3: continue
            g.add(half, "main", _arch(cx, 120, 7, 110, 101), 1.6 + i * .08)
            g.add(half, "lit", _arch(cx, 119, 4.2, 110, 104.5, True))
        # side chhatri (on band) + merlons between chhatris
        g.chhatri("L", 152, 98, 26, 12, 19, 2.0)
        for x in (168, 175):
            d = f"M{x} 98V94Q{x+3} 89 {x+6} 94V98"; g.add("L", "sil", d + "Z"); g.add("L", "detail", d, 2.5)
        # central crown
        g.add("C", "sil", "M178 98V92H242V98Z"); g.add("C", "main", "M178 92H242", 1.9)
        g.chhatri("C", 210, 92, 50, 20, 34, 2.2)
        return self

def _layer(items, cls, extra=""):
    out = []
    for d, delay in items:
        out.append(f'<path d="{d}" pathLength="1" class="{cls}" style="animation-delay:{delay:.2f}s"{extra}/>')
    return "".join(out)

def _sky_stars(t):
    rnd = random.Random(7)
    return "".join(f'<circle cx="{rnd.randint(440,890)}" cy="{rnd.randint(12,150)}" r="{rnd.choice([.8,1,1.3,1.6])}" fill="#fff" class="tw" '
                   f'style="animation-delay:{rnd.random()*3:.2f}s"/>' for _ in range(30))

def _skyline(seed=5):
    rnd = random.Random(seed); base = 278; d = []; x = -10
    while x < 930:
        kind = rnd.choice(["dome", "dome", "minaret", "wall", "tdome"])
        if kind == "dome":
            w = rnd.randint(22, 46); h = rnd.randint(18, 34); b = rnd.randint(14, 24)
            d.append(f"M{x} {base}V{base-b}H{x+w}V{base}ZM{x+2} {base-b}C{x+2} {base-b-h*1.4:.0f} {x+w-2} {base-b-h*1.4:.0f} {x+w-2} {base-b}Z")
            d.append(f"M{x+w/2-1} {base-b-h*1.05:.0f}h2v-8h-2Z")
        elif kind == "tdome":
            w = rnd.randint(14, 22); h = rnd.randint(12, 20); b = rnd.randint(30, 44)
            d.append(f"M{x} {base}V{base-b}H{x+w}V{base}ZM{x-1} {base-b}C{x-1} {base-b-h*1.5:.0f} {x+w+1} {base-b-h*1.5:.0f} {x+w+1} {base-b}Z")
        elif kind == "minaret":
            w = rnd.randint(5, 8); h = rnd.randint(52, 78)
            d.append(f"M{x} {base}V{base-h}H{x+w}V{base}ZM{x-2} {base-h}H{x+w+2}V{base-h-3}H{x-2}ZM{x} {base-h-3}C{x} {base-h-14} {x+w} {base-h-14} {x+w} {base-h-3}Z")
        else:
            w = rnd.randint(40, 70); h = rnd.randint(14, 22)
            d.append(f"M{x} {base}V{base-h}H{x+w}V{base}Z")
            for m in range(0, w - 6, 9): d.append(f"M{x+m+1} {base-h}V{base-h-5}H{x+m+6}V{base-h}Z")
        x += w + rnd.randint(-4, 10)
    return "".join(d)

def hero(t):
    W, H, GY = 900, 340, 278
    dark = t["name"] == "dark"
    gate = Gate().build()
    S = 0.92; GX, GYT = 490, GY - 250 * S
    if dark:
        sky = [("#05070f", "#05070f"), ("#16163a", "#241a4e"), ("#4a2350", "#7a2f55"), ("#c8562f", "#f0803a")]
        wall = ("#161b30", "#0a0d19"); goldA, goldB = "#ff9d2e", "#ffe08a"; glow = "#ffb14a"
        far = "#4b3a7a"; moon = ("#fff6dc", "#ffd9a0"); water_top = "#2a1a40"; water_bot = "#07090f"
    else:
        sky = [("#f6e7d4", "#f6e7d4"), ("#f8d9b8", "#fbd1b5"), ("#f9bf9a", "#f7a98e"), ("#ee8a54", "#f5a05c")]
        wall = ("#6b3a2c", "#2f1d28"); goldA, goldB = "#e8892a", "#ffd37a"; glow = "#ff9a3c"
        far = "#c27a64"; moon = ("#fff3c4", "#ffb347"); water_top = "#f2b390"; water_bot = "#c7826a"
    css = base_css(t) + f"""
    .dw{{stroke-dasharray:1;animation:dw 2.6s ease-out backwards}} @keyframes dw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
    .fi{{animation:fi 1.6s ease-out 2.4s backwards}} @keyframes fi{{from{{opacity:0}}}}
    .wl{{animation:wl 4.5s ease-in-out infinite}} @keyframes wl{{0%,100%{{opacity:.55}}50%{{opacity:1}}}}
    .sh{{animation:fi 1.2s ease-out 3.6s backwards}}
    .rise{{opacity:0;transform:translateY(14px);animation:rise .9s cubic-bezier(.2,.7,.2,1) forwards}}
    @keyframes rise{{to{{opacity:1;transform:none}}}}
    .tw{{animation:tw 3s ease-in-out infinite}} @keyframes tw{{0%,100%{{opacity:.15}}50%{{opacity:.95}}}}
    .cyc{{opacity:0;animation:cyc 12s linear infinite}}
    @keyframes cyc{{0%{{opacity:0;transform:translateY(8px)}}3%,30%{{opacity:1;transform:none}}33%,100%{{opacity:0;transform:translateY(-8px)}}}}
    .cur{{animation:blink 1s steps(1) infinite}} @keyframes blink{{50%{{opacity:0}}}}
    .halo{{animation:halo 6s ease-in-out infinite}} @keyframes halo{{0%,100%{{opacity:.55}}50%{{opacity:.95}}}}
    .drift{{animation:drift 38s ease-in-out infinite alternate}} @keyframes drift{{from{{transform:translateX(-10px)}}to{{transform:translateX(14px)}}}}
    .mist{{animation:mist 26s ease-in-out infinite alternate}} @keyframes mist{{from{{transform:translateX(-60px)}}to{{transform:translateX(60px)}}}}
    .em{{animation:em 8s linear infinite;opacity:0}}
    @keyframes em{{0%{{opacity:0;transform:translate(0,0)}}12%{{opacity:.95}}100%{{opacity:0;transform:translate(var(--dx),-150px)}}}}
    .bd{{animation:bd 30s linear infinite}} @keyframes bd{{from{{transform:translateX(-30px)}}to{{transform:translateX(940px)}}}}
    .fl{{transform-box:fill-box;transform-origin:center;animation:fl .7s ease-in-out infinite alternate}} @keyframes fl{{from{{transform:scaleY(1)}}to{{transform:scaleY(.35)}}}}
    .wob{{animation:wob 5s ease-in-out infinite alternate}} @keyframes wob{{from{{transform:translateX(-1.4px)}}to{{transform:translateX(1.4px)}}}}
    .rp{{animation:rp 4s ease-in-out infinite}} @keyframes rp{{0%,100%{{opacity:.05;transform:scaleX(.6)}}50%{{opacity:.5;transform:scaleX(1)}}}}
    """
    mir = 'transform="translate(420 0) scale(-1 1)"'
    def lay(prefix, store):
        return "".join(
            f'<g id="{prefix}-{k}">{_layer(v, "dw") if k in ("main","detail") else _layer(v, "x").replace(" class=\"x\"","").replace(" pathLength=\"1\"","")}</g>'
            for k, v in store.items())
    anim = lambda v, dur="24s": v
    stops = "".join(
        f'<stop offset="{o}" stop-color="{a}"><animate attributeName="stop-color" values="{a};{b};{a}" dur="{dur}" repeatCount="indefinite"/></stop>'
        for o, (a, b), dur in zip(("0", ".45", ".8", "1"), sky, ("30s", "30s", "30s", "30s")))
    rnd = random.Random(21)
    embers = "".join(
        f'<circle class="em" cx="{rnd.randint(470,885)}" cy="{GY-rnd.randint(0,30)}" r="{rnd.choice([1,1.3,1.7,2.1])}" fill="{goldB}" '
        f'style="--dx:{rnd.randint(-40,40)}px;animation-duration:{rnd.randint(6,11)}s;animation-delay:-{rnd.random()*10:.1f}s"/>' for _ in range(18))
    birds = "".join(
        f'<g class="bd" style="animation-duration:{dur}s;animation-delay:-{dl}s"><path class="fl" d="M0 {y}q7 -8 14 0q7 -8 14 0" fill="none" stroke="{t["ink"] if not dark else "#cfd6ee"}" stroke-width="1.4" stroke-linecap="round" style="animation-delay:-{dl%1:.2f}s"/></g>'
        for y, dur, dl in ((74, 34, 9), (96, 41, 23), (60, 47, 31)))
    ripples = "".join(f'<rect class="rp" x="{x}" y="{GY+10+i*9}" width="{w}" height="1.3" rx=".6" fill="{goldB}" style="animation-delay:-{i*.7:.1f}s;transform-origin:{x+w/2}px {GY+10+i*9}px"/>'
                      for i, (x, w) in enumerate(((560, 160), (640, 120), (520, 220), (700, 140), (590, 90), (480, 110), (730, 100))))
    phrases = ["co-organizing AI Community Lucknow", "maintaining Mutiny, open source", "looking for DevRel / community roles"]
    cyc = "".join(f'<text x="44" y="252" class="mono cyc" font-size="17" fill="{t["teal"]}" style="animation-delay:{i*4}s">{esc(p)}</text>' for i, p in enumerate(phrases))
    mist = "".join(f'<rect class="mist" x="-120" y="{y}" width="1140" height="{h}" fill="url(#mistg)" style="animation-duration:{d}s"/>' for y, h, d in ((GY-34, 26, 30), (GY-14, 20, 22)))
    body = f"""
    <defs>
      <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>
      <linearGradient id="wall" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="250"><stop offset="0" stop-color="{wall[0]}"/><stop offset="1" stop-color="{wall[1]}"/></linearGradient>
      <linearGradient id="gold" gradientUnits="userSpaceOnUse" x1="0" y1="250" x2="0" y2="20"><stop offset="0" stop-color="{goldA}"/><stop offset="1" stop-color="{goldB}"/></linearGradient>
      <linearGradient id="shine" gradientUnits="userSpaceOnUse" x1="0" y1="300" x2="0" y2="250">
        <animate attributeName="y1" values="330;-60" dur="6s" repeatCount="indefinite"/><animate attributeName="y2" values="270;-130" dur="6s" repeatCount="indefinite"/>
        <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fffbe8" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
      <radialGradient id="pass" cx=".5" cy="1" r="1"><stop offset="0" stop-color="#fff0b8"/><stop offset=".45" stop-color="{glow}"/><stop offset="1" stop-color="{goldA}" stop-opacity=".85"/></radialGradient>
      <radialGradient id="hal" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{glow}" stop-opacity=".55"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>
      <radialGradient id="mn" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{moon[1]}" stop-opacity=".5"/><stop offset="1" stop-color="{moon[1]}" stop-opacity="0"/></radialGradient>
      <linearGradient id="mistg" x1="0" x2="1"><stop offset="0" stop-color="{glow}" stop-opacity="0"/><stop offset=".5" stop-color="{glow}" stop-opacity="{.10 if dark else .22}"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/></linearGradient>
      <linearGradient id="farg" gradientUnits="userSpaceOnUse" x1="0" x2="900"><stop offset="0" stop-color="{far}" stop-opacity="0"/><stop offset=".3" stop-color="{far}" stop-opacity=".12"/><stop offset=".6" stop-color="{far}" stop-opacity=".6"/><stop offset="1" stop-color="{far}" stop-opacity=".4"/></linearGradient>
      <linearGradient id="wat" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{water_top}"/><stop offset="1" stop-color="{water_bot}"/></linearGradient>
      <linearGradient id="fadev" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
      <mask id="rm" maskUnits="userSpaceOnUse" x="0" y="{GY}" width="{W}" height="{H-GY}"><rect x="0" y="{GY}" width="{W}" height="{H-GY}" fill="url(#fadev)"/></mask>
      <filter id="gl" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
      <clipPath id="rr"><rect width="{W}" height="{H}" rx="18"/></clipPath>
      {lay("L", gate.L)}{lay("C", gate.C)}
      <g id="sil" fill="url(#wall)"><use href="#L-sil"/><use href="#L-sil" {mir}/><use href="#C-sil"/></g>
    </defs>
    <g clip-path="url(#rr)">
    <rect width="{W}" height="{H}" fill="url(#sky)"/>
    {_sky_stars(t) if dark else ""}
    <ellipse class="halo" cx="{GX+190}" cy="{GY-40}" rx="260" ry="150" fill="url(#hal)"/>
    <g><animateTransform attributeName="transform" type="translate" values="0 0;16 -8;0 0" dur="48s" repeatCount="indefinite"/>
      <circle cx="470" cy="76" r="46" fill="url(#mn)"/><circle cx="470" cy="76" r="{13 if dark else 15}" fill="{moon[0]}"/>
      {'<circle cx="465" cy="72" r="13" fill="#16163a" opacity=".0"/>' if dark else ""}</g>
    <g class="drift" fill="url(#farg)"><path d="{_skyline()}"/></g>
    {mist}
    {birds}
    <rect y="{GY}" width="{W}" height="{H-GY}" fill="url(#wat)"/>
    <g mask="url(#rm)"><g class="wob"><g transform="translate({GX} {GY+250*S}) scale({S} {-S})" opacity=".9"><use href="#sil"/><g fill="url(#pass)"><use href="#C-lit"/></g></g></g></g>
    {ripples}
    <g transform="translate({GX} {GYT:.1f}) scale({S})">
      <g class="fi"><use href="#sil"/></g>
      <g class="fi" fill="url(#pass)"><use href="#C-lit"/></g>
      <g class="fi wl" fill="{glow}" style="animation-delay:.6s"><use href="#L-lit"/><use href="#L-lit" {mir}/></g>
      <g fill="none" stroke="{t['violet'] if dark else '#c9a0ff'}" stroke-opacity=".75" stroke-width="1" stroke-linecap="butt"><use href="#L-detail"/><use href="#L-detail" {mir}/><use href="#C-detail"/></g>
      <g fill="none" stroke="url(#gold)" stroke-width="1.9" stroke-linecap="butt" stroke-linejoin="round" filter="url(#gl)"><use href="#L-main"/><use href="#L-main" {mir}/><use href="#C-main"/></g>
      <g class="sh" fill="none" stroke="url(#shine)" stroke-width="2.4" stroke-linecap="butt" stroke-linejoin="round"><use href="#L-main"/><use href="#L-main" {mir}/><use href="#C-main"/></g>
    </g>
    {embers}
    <g class="rise" style="animation-delay:.2s"><text x="44" y="74" class="mono" font-size="14" fill="{t['ink'] if not dark else '#aab3c8'}" opacity=".85">~/lucknow  ·  26.85°N 80.95°E  ·  he/him</text></g>
    <g class="rise" style="animation-delay:.5s"><text x="42" y="146" class="sans" font-size="60" font-weight="800" letter-spacing="-1.8" fill="{'#f4f7ff' if dark else '#1d1710'}">Priyanshu Jha</text></g>
    <g class="rise" style="animation-delay:.9s"><text x="44" y="188" class="sans" font-size="29" font-weight="800" fill="{'#ffb347' if dark else '#b8470b'}">Developer Relations</text>
      <text x="44" y="218" class="sans" font-size="20" font-weight="600" fill="{'#e6ebf7' if dark else '#2b2118'}">Community · AI tooling</text></g>
    <g class="rise" style="animation-delay:1.3s"><text x="26" y="252" class="mono" font-size="17" fill="{'#8fa0bf' if dark else '#6a4a3a'}">&gt;</text></g>
    {cyc}
    <rect x="44" y="262" width="10" height="2.4" fill="{t['teal']}" class="cur"/>
    </g>
    <rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="17.5" fill="none" stroke="{goldA}" stroke-opacity=".35"/>"""
    return svg(W, H, body, css, "Priyanshu Jha - Developer Relations, Community, AI tooling. Lucknow, India. Animated line drawing of the Rumi Darwaza.")

# ------------------------------------------------------------------ boot log
DATA = DEFAULT_DATA

def boot_lines():
    n = DATA["mutiny"]["external_contributors"]
    return [
    ("$", "boot --profile priyanshu"),
    ("OK", "Loaded role ......... Developer Relations · Community · Developer Advocacy"),
    ("OK", "Mounted community ... AI Community Lucknow + Lucknow AI Labs (co-organizer, Aug 2025 → now)"),
    ("OK", "Started service ..... 15+ developer events organized and supported"),
    ("OK", "Reached audience .... 7,000+ Commudle members · 3,000+ LinkedIn followers"),
    ("OK", "Fellowship .......... Lucknow AI Labs: speech AI for Nawab AI (Jun–Jul 2026)"),
    ("OK", f"Linked project ...... Mutiny: {n} external contributors, 1st Place Overall @ Iris Hacks IV"),
    ("OK", "Previous ............ Backend Development Intern @ Eka.Care (Jan–Mar 2026)"),
    ("OK", "Education ........... B.Tech CSE (AI & Data Science), KMCLU Lucknow · 2023–2027"),
    ("..", "Listening for ....... DevRel, community and developer advocacy roles"),
    ]
def boot(t):
    BOOT = boot_lines()
    W = 900; lh = 25; top = 66; H = top + lh * len(BOOT) + 30
    cycle = 16.0; step = 0.9
    css = base_css(t)
    lines = []
    for i, (tag, txt) in enumerate(BOOT):
        start = 0.4 + i * step; p0 = start / cycle * 100; p1 = (start + .25) / cycle * 100
        css += (f"@keyframes l{i}{{0%,{p0:.2f}%{{opacity:0;transform:translateX(-6px)}}"
                f"{p1:.2f}%,94%{{opacity:1;transform:none}}100%{{opacity:0}}}}"
                f".l{i}{{opacity:0;animation:l{i} {cycle}s linear infinite}}")
        y = top + i * lh
        if tag == "$":
            seg = (f'<text x="34" y="{y}" class="mono" font-size="14"><tspan fill="{t["teal"]}">priyanshu@lucknow</tspan>'
                   f'<tspan fill="{t["muted"]}">:~$ </tspan><tspan fill="{t["ink"]}">{esc(txt)}</tspan></text>')
        else:
            col = t["ok"] if tag == "OK" else t["saffron"]
            label = "  OK  " if tag == "OK" else " WAIT "
            seg = (f'<text x="34" y="{y}" class="mono" font-size="13.2" xml:space="preserve"><tspan fill="{t["muted"]}">[</tspan>'
                   f'<tspan fill="{col}" font-weight="700">{label}</tspan><tspan fill="{t["muted"]}">] </tspan>'
                   f'<tspan fill="{t["ink"]}">{esc(txt)}</tspan></text>')
        lines.append(f'<g class="l{i}">{seg}</g>')
    last_y = top + (len(BOOT) - 1) * lh
    css += (".cur{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
            f".scan{{animation:scan 6s linear infinite}}@keyframes scan{{from{{transform:translateY(-40px)}}to{{transform:translateY({H}px)}}}}")
    body = f"""
    <defs><linearGradient id="sc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t['teal']}" stop-opacity="0"/>
    <stop offset="1" stop-color="{t['teal']}" stop-opacity=".08"/></linearGradient>
    <clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>
    <g clip-path="url(#c)">
    <rect width="{W}" height="{H}" fill="{t['panel']}"/>
    <rect width="{W}" height="34" fill="{t['line']}" opacity=".55"/>
    <text x="34" y="22" class="mono muted" font-size="12">/dev/tty-lko  —  priyanshu.service</text>
    <text x="{W-34}" y="22" class="mono" font-size="12" fill="{t['saffron']}" text-anchor="end">● live</text>
    {''.join(lines)}
    <rect x="{34 + 0}" y="{last_y + 12}" width="9" height="2" fill="{t['saffron']}" class="cur"/>
    <rect class="scan" x="0" y="0" width="{W}" height="40" fill="url(#sc)"/>
    </g>
    <rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{t['line']}"/>"""
    return svg(W, H, body, css, "Boot log: Developer Relations and community profile of Priyanshu Jha")

# ------------------------------------------------------------------ project cards
def _c(name): return DATA["cards"].get(name) or DEFAULT_DATA["cards"][name]
def _foot(name):
    c = _c(name); bits = [f"★ {c['stars']}", f"{c['forks']} forks"]
    if c.get("pushed"): bits.append(f"pushed {c['pushed']}")
    return " · ".join(bits)

CW, CH = 440, 296
def card_shell(t, accent, kicker, name, blurb, footer, art, extra_css, badge=""):
    css = base_css(t) + extra_css + f"""
    .in{{opacity:0;animation:in .8s ease-out forwards}} @keyframes in{{to{{opacity:1}}}}
    .edge{{stroke-dasharray:1500;stroke-dashoffset:1500;animation:edge 2.4s ease-out forwards}} @keyframes edge{{to{{stroke-dashoffset:0}}}}"""
    bl = "".join(f'<tspan x="26" dy="{0 if i==0 else 19}">{esc(b)}</tspan>' for i, b in enumerate(blurb))
    body = f"""
    <rect x="1" y="1" width="{CW-2}" height="{CH-2}" rx="16" fill="{t['panel']}" stroke="{t['line']}"/>
    <rect class="edge" x="1" y="1" width="{CW-2}" height="{CH-2}" rx="16" fill="none" stroke="{accent}" stroke-width="1.6"/>
    <text x="26" y="38" class="mono" font-size="11.5" fill="{accent}" letter-spacing="1.5">{esc(kicker)}</text>
    <text x="{CW-26}" y="38" class="mono" font-size="10.5" fill="{accent}" text-anchor="end" letter-spacing=".8">{esc(badge)}</text>
    <text x="26" y="70" class="sans ink" font-size="26" font-weight="800">{esc(name)}</text>
    <text x="26" y="98" class="sans muted" font-size="13.5">{bl}</text>
    <g transform="translate(-102,40)">{art}</g>
    <text x="26" y="{CH-22}" class="mono" font-size="11.5" fill="{t['muted']}">{esc(footer)}</text>
    <text x="{CW-26}" y="{CH-22}" class="mono" font-size="12" fill="{accent}" text-anchor="end">open ↗</text>"""
    return svg(CW, CH, body, css, f"{name}: {' '.join(blurb)}")

def card_mutiny(t):
    a = t["rose"]; rows = []
    calls = ["search_docs(query)", "send_email(to=*)", "read_file(.env)", "refund(amount=9e9)", "get_weather(city)"]
    css = ""
    for i, c in enumerate(calls):
        bad = i in (2, 3); y = 130 + i * 17
        css += f".r{i}{{animation:rw 5s {i*0.5:.1f}s linear infinite;opacity:.25}}"
        col = a if bad else t["muted"]
        tag = "VIOLATION" if bad else "pass"
        rows.append(f'<g class="r{i}"><text x="232" y="{y}" class="mono" font-size="11" fill="{col}">{esc(c)}</text>'
                    f'<text x="414" y="{y}" class="mono" font-size="10" fill="{col}" text-anchor="end" font-weight="700">{tag}</text></g>')
    css += ("@keyframes rw{0%,100%{opacity:.25}8%,40%{opacity:1}}"
            f".scan{{animation:sc 2.5s ease-in-out infinite alternate}}@keyframes sc{{from{{transform:translateY(0)}}to{{transform:translateY(80px)}}}}"
            ".gl{animation:gl 3s steps(2) infinite}@keyframes gl{0%,92%{transform:none}94%{transform:translate(2px,-1px)}96%{transform:translate(-2px,1px)}}")
    art = (f'<rect x="222" y="116" width="200" height="94" rx="8" fill="{t["bg"]}" opacity=".7"/>' + "".join(rows) +
           f'<rect class="scan" x="222" y="117" width="200" height="12" fill="{a}" opacity=".12"/>')
    return card_shell(t, a, f"{DATA['mutiny']['language'].upper()} · MAINTAINER", "Mutiny",
                   ["Behavioral fuzz testing for AI agents:", "catch tool-call policy violations", "before your users do."],
                   f"★ {DATA['mutiny']['stars']} · {DATA['mutiny']['forks']} forks · {DATA['mutiny']['external_contributors']} external contributors", art, css, "🥇 IRIS HACKS IV")

def card_leanci(t):
    a = t["teal"]
    css = (".bar{transform-origin:232px 0;animation:shr 4.5s ease-in-out infinite}"
           "@keyframes shr{0%,15%{transform:scaleX(1)}55%,100%{transform:scaleX(.416)}}"
           ".n1{animation:n1 4.5s infinite}.n2{animation:n2 4.5s infinite;opacity:0}"
           "@keyframes n1{0%,30%{opacity:1}45%,100%{opacity:0}}@keyframes n2{0%,45%{opacity:0}60%,100%{opacity:1}}")
    art = (f'<text x="232" y="132" class="mono" font-size="10.5" fill="{t["muted"]}">review context (one measured PR)</text>'
           f'<rect x="232" y="142" width="182" height="16" rx="4" fill="{t["line"]}"/>'
           f'<rect class="bar" x="232" y="142" width="182" height="16" rx="4" fill="{a}"/>'
           f'<text class="mono n1" x="232" y="180" font-size="15" font-weight="700" fill="{t["ink"]}">22,601 tokens</text>'
           f'<text class="mono n2" x="232" y="180" font-size="15" font-weight="700" fill="{t["ink"]}">9,405 tokens  −58.4%</text>'
           f'<text x="232" y="200" class="mono" font-size="10.5" fill="{t["muted"]}">expand deps → compress → review</text>')
    return card_shell(t, a, f"GITHUB ACTION · {_c('leanci')['language'].upper() or 'PYTHON'}", "LeanCI",
                      ["Dependency-aware AI PR review that", "posts findings plus a measured", "cost receipt."],
                      _foot('leanci'), art, css, "🏆 SOCIAL BLITZ PRIZE")

def card_zwischenzug(t):
    """Zwischenzug: DEV Presage SmartSpectra SDK Challenge winner (Best Overall Human-Sensing Experience).
    Numbers shown (79.4 bpm after the loss, 77.5 bpm baseline) come from the demo in the submission post."""
    a = t["teal"]; gold = t["saffron"]; bad = t["rose"]
    css = ("@keyframes lk{0%,46%{opacity:1}54%,100%{opacity:0}}@keyframes ul{0%,46%{opacity:0}54%,100%{opacity:1}}"
           ".s1{animation:lk 9s infinite}.s2{animation:ul 9s infinite;opacity:0}"
           f"@keyframes body{{0%,46%{{fill:{bad}}}54%,100%{{fill:{a}}}}}.lockbody{{animation:body 9s infinite}}"
           ".ecg{stroke-dasharray:420;stroke-dashoffset:420;animation:ecg 3s linear infinite}"
           "@keyframes ecg{0%{stroke-dashoffset:420}70%,100%{stroke-dashoffset:0}}"
           ".beat{transform-origin:172px 8px;animation:beat 1s ease-in-out infinite}@keyframes beat{0%,100%{transform:scale(1)}15%{transform:scale(1.35)}}"
           ".sheen{animation:sheen 5s ease-in-out infinite}@keyframes sheen{0%,55%{transform:translateX(-120px)}100%{transform:translateX(420px)}}"
           ".trophy{animation:tro 3.2s ease-in-out infinite;transform-origin:44px 232px}@keyframes tro{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg)}}")
    # --- pulse panel (right) and lock (left), designed in card coordinates
    px, py, pw, ph = 226, 142, 188, 58
    mid = py + 25
    band = (f'<rect x="{px+1}" y="{mid-6}" width="{pw-2}" height="12" fill="{a}" opacity=".13"/>'
            f'<path d="M{px+1} {mid-6}H{px+pw-1}M{px+1} {mid+6}H{px+pw-1}" stroke="{a}" stroke-opacity=".5" stroke-dasharray="3 3"/>')
    # ECG: calm-ish beats; stroke draws left to right
    d = f"M{px+8} {mid}"
    x = px + 8
    for i in range(5):
        amp = 15 - i * 2
        d += f" H{x+10} l4 -{amp} l5 {amp+8} l4 -{8} l3 0 H{x+34}"
        x += 36
    d += f" H{px+pw-8}"
    art = (f'<g clip-path="url(#zc)">'
           f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="10" fill="{t["bg"]}" opacity=".7"/>{band}'
           f'<path class="ecg" d="{d}" fill="none" stroke="{a}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>'
           f'<rect x="{px+.5}" y="{py+.5}" width="{pw-1}" height="{ph-1}" rx="10" fill="none" stroke="{t["line"]}"/>'
           f'<text x="{px+pw-10}" y="{py+ph-7}" class="mono" font-size="9.5" fill="{a}" text-anchor="end">baseline 77.5 bpm</text>'
           f'<text class="mono s1" x="{px+10}" y="{py+ph-7}" font-size="11" font-weight="700" fill="{bad}">79.4 bpm</text>'
           f'<text class="mono s2" x="{px+10}" y="{py+ph-7}" font-size="11" font-weight="700" fill="{a}">in band</text>')
    # padlock (left)
    lx, ly = 30, 150
    art += (f'<g class="s1"><path d="M{lx+7} {ly+20}V{ly+11}a9 9 0 0 1 18 0V{ly+20}" fill="none" stroke="{t["ink"]}" stroke-width="3.2" stroke-linecap="round"/></g>'
            f'<g class="s2"><path d="M{lx+7} {ly+20}V{ly+11}a9 9 0 0 1 18 0V{ly+14}" fill="none" stroke="{t["ink"]}" stroke-width="3.2" stroke-linecap="round" transform="translate(0,-5)"/></g>'
            f'<rect class="lockbody" x="{lx}" y="{ly+19}" width="32" height="25" rx="5" fill="{bad}"/>'
            f'<circle cx="{lx+16}" cy="{ly+30}" r="3" fill="{t["panel"]}"/><rect x="{lx+14.8}" y="{ly+31}" width="2.4" height="7" rx="1" fill="{t["panel"]}"/>'
            f'<text class="mono s1" x="{lx+44}" y="{ly+26}" font-size="11.5" font-weight="700" fill="{bad}">NEXT GAME LOCKED</text>'
            f'<text class="mono s2" x="{lx+44}" y="{ly+26}" font-size="11.5" font-weight="700" fill="{a}">UNLOCKED BY PULSE</text>'
            f'<text x="{lx+44}" y="{ly+41}" class="mono" font-size="9.5" fill="{t["muted"]}">camera off while playing</text>')
    # winner ribbon
    ry, rh = 210, 40
    art += (f'<clipPath id="zr"><rect x="26" y="{ry}" width="388" height="{rh}" rx="12"/></clipPath>'
            f'<rect x="26" y="{ry}" width="388" height="{rh}" rx="12" fill="{gold}" fill-opacity=".14" stroke="{gold}" stroke-opacity=".75"/>'
            f'<g clip-path="url(#zr)"><rect class="sheen" x="0" y="{ry}" width="46" height="{rh}" fill="{gold}" opacity=".18" transform="skewX(-20)"/></g>'
            # vector trophy
            f'<g class="trophy" fill="none" stroke="{gold}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M36 219h16v8a8 8 0 0 1-16 0z" fill="{gold}" fill-opacity=".3"/><path d="M36 221h-4a4 4 0 0 0 4 6M52 221h4a4 4 0 0 1-4 6"/>'
            f'<path d="M44 235v4M39 240h10"/></g>'
            f'<text x="66" y="{ry+16}" class="mono" font-size="9.5" fill="{gold}" letter-spacing="1" font-weight="700">DEV · PRESAGE SMARTSPECTRA SDK CHALLENGE</text>'
            f'<text x="66" y="{ry+32}" class="sans ink" font-size="13" font-weight="800">Winner: Best Overall Human-Sensing Experience</text>')
    art = f'<defs><clipPath id="zc"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="10"/></clipPath></defs>' + art
    art = f'<g transform="translate(102,-40)">{art}</g>'   # card_shell shifts art by (-102,40); art above is in card coordinates
    return card_shell(t, a, f"{_c('zwischenzug')['language'].upper() or 'TYPESCRIPT'} · ELECTRON · SMARTSPECTRA SDK", "Zwischenzug",
                      ["After a Lichess loss, your next game", "unlocks when your pulse settles back", "near your own baseline."],
                      _foot('zwischenzug'), art, css)

def card_scraper(t):
    a = t["violet"]
    css = (".pk{animation:pk 3s linear infinite;opacity:0}"
           "@keyframes pk{0%{transform:translateX(0);opacity:0}10%{opacity:1}90%{opacity:1}100%{transform:translateX(150px);opacity:0}}"
           ".rw{animation:rw 3s steps(1) infinite}@keyframes rw{0%{opacity:.2}50%{opacity:1}}")
    stages = [("search", 240), ("scrape", 312), (".csv", 384)]
    art = ""
    for i, (lbl, x) in enumerate(stages):
        art += (f'<rect x="{x-6}" y="124" width="52" height="30" rx="7" fill="{t["bg"]}" stroke="{a}" stroke-opacity=".6"/>'
                f'<text x="{x+20}" y="143" class="mono" font-size="10.5" fill="{t["ink"]}" text-anchor="middle">{lbl}</text>')
    art += f'<path d="M286 139 H306 M358 139 H378" stroke="{a}" stroke-width="1.5"/>'
    art += "".join(f'<circle class="pk" style="animation-delay:{i}s" cx="252" cy="168" r="3.5" fill="{a}"/>' for i in range(3))
    art += f'<path d="M246 168 H418" stroke="{t["line"]}" stroke-dasharray="3 4"/>'
    for i in range(3):
        art += f'<rect class="rw" style="animation-delay:{i*0.6:.1f}s" x="378" y="{180+i*9}" width="40" height="5" rx="2" fill="{a}"/>'
    return card_shell(t, a, "PLAYWRIGHT · EXPRESS · JOB PIPELINE", "LinkedIn Scrapper",
                      ["Open-source job pipeline:", "Playwright search to CSV exports", "for backend and AI roles."],
                      _foot('linkedin-scrapper'), art, css)

# ------------------------------------------------------------------ community radar
def community(t):
    W, H = 900, 380
    cx, cy = 200, 190
    css = base_css(t) + f"""
    .rip{{fill:none;stroke:{t['saffron']};stroke-width:1.5;transform-origin:{cx}px {cy}px;animation:rip 4s ease-out infinite;opacity:0}}
    @keyframes rip{{0%{{transform:scale(.15);opacity:.9}}100%{{transform:scale(1);opacity:0}}}}
    .sw{{transform-origin:{cx}px {cy}px;animation:sw 6s linear infinite}} @keyframes sw{{to{{transform:rotate(360deg)}}}}
    .chip{{opacity:0;animation:chip .7s ease-out forwards}} @keyframes chip{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
    .bl{{animation:bl 2.4s ease-in-out infinite}} @keyframes bl{{0%,100%{{opacity:.3}}50%{{opacity:1}}}}
    .trk{{stroke-dasharray:8 8;animation:trk 1.2s linear infinite}} @keyframes trk{{to{{stroke-dashoffset:-16}}}}
    """
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["line"]}"/>' for r in (50, 95, 140))
    rips = "".join(f'<circle class="rip" cx="{cx}" cy="{cy}" r="150" style="animation-delay:{d}s"/>' for d in (0, 1.3, 2.6))
    blips = [(cx+62, cy-70, "Commudle"), (cx-110, cy-40, "LinkedIn"), (cx+90, cy+60, "WhatsApp"), (cx-70, cy+95, "Instagram")]
    bl = "".join(f'<circle class="bl" style="animation-delay:{i*0.6}s" cx="{x}" cy="{y}" r="4.5" fill="{t["teal"]}"/>'
                 f'<text x="{x+9}" y="{y+4}" class="mono" font-size="11" fill="{t["muted"]}">{n}</text>' for i, (x, y, n) in enumerate(blips))
    sweep = (f'<g class="sw"><path d="M{cx} {cy} L{cx+140} {cy} A140 140 0 0 0 {cx+140*math.cos(math.radians(-35)):.1f} {cy+140*math.sin(math.radians(-35)):.1f} Z" '
             f'fill="{t["saffron"]}" opacity=".16"/><path d="M{cx} {cy} L{cx+140} {cy}" stroke="{t["saffron"]}" stroke-width="1.5"/></g>')
    stats = [("15+", "dev events organized & supported"), ("7,000+", "Commudle members, both communities"),
             ("3,000+", "LinkedIn followers, both communities"), ("1,900+", "WhatsApp members, Lucknow AI Labs")]
    chips = ""
    for i, (n, l) in enumerate(stats):
        x = 398 + (i % 2) * 246; y = 28 + (i // 2) * 80
        chips += (f'<g class="chip" style="animation-delay:{0.3+i*0.25:.2f}s"><rect x="{x}" y="{y}" width="236" height="68" rx="12" fill="{t["panel"]}" stroke="{t["line"]}"/>'
                  f'<text x="{x+16}" y="{y+34}" class="sans" font-size="26" font-weight="800" fill="{t["saffron"]}">{n}</text>'
                  f'<text x="{x+16}" y="{y+55}" class="sans muted" font-size="11">{esc(l)}</text></g>')
    ev = [("Build with AI – Lucknow Edition", "447 registrations · ~79 on-ground"),
          ("Hack-e-Awadh", "12-hr hackathon · 238 teams in under 6 days"),
          ("Hacktoberfest Hack Day Lucknow", "MLH event · organizing team · Oct 2026")]
    evs = f'<path class="trk" d="M410 206 V306" stroke="{t["teal"]}" stroke-width="2"/>'
    for i, (n, d) in enumerate(ev):
        y = 212 + i * 46
        evs += (f'<g class="chip" style="animation-delay:{1.4+i*0.3:.2f}s"><circle cx="410" cy="{y}" r="6" fill="{t["bg"]}" stroke="{t["teal"]}" stroke-width="2.5"/>'
                f'<text x="428" y="{y+4}" class="sans ink" font-size="13.5" font-weight="700">{esc(n)}</text>'
                f'<text x="428" y="{y+22}" class="sans muted" font-size="11.5">{esc(d)}</text></g>')
    body = f"""
    <rect width="{W}" height="{H}" rx="18" fill="{t['bg']}"/>
    {rings}{rips}{sweep}{bl}
    <circle cx="{cx}" cy="{cy}" r="7" fill="{t['saffron']}"/>
    <text x="{cx}" y="{cy+28}" class="mono ink" font-size="12" text-anchor="middle" font-weight="700">LUCKNOW</text>
    <text x="40" y="358" class="mono muted" font-size="11">AI Community Lucknow · Lucknow AI Labs</text>
    {chips}{evs}
    <text x="398" y="356" class="mono" font-size="10.5" fill="{t['muted']}">partners: <tspan fill="{t['ink']}">Paytm · JetBrains · Commudle · MacroVision AI · gen.xyz</tspan></text>
    """
    return svg(W, H, body, css, "Community radar: 15+ events, 7,000+ Commudle members, 3,000+ LinkedIn followers, 1,900+ WhatsApp members")

# ------------------------------------------------------------------ skills constellation
def skills(t):
    W, H = 900, 340
    groups = [
        ("COMMUNITY", t["saffron"], 155, ["Community Building", "Developer Advocacy", "Event Production", "Hackathons", "Workshops", "Speakers"]),
        ("CONTENT", t["violet"], 450, ["Technical Writing", "10+ articles", "Content Strategy", "Partnerships", "Open Source"]),
        ("BUILD", t["teal"], 745, ["Python", "FastAPI", "AI Agents", "RAG", "Kafka", "PostgreSQL", "Docker", "TypeScript"]),
    ]
    css = base_css(t) + """
    .st{opacity:0;animation:st .6s ease-out forwards} @keyframes st{from{opacity:0;transform:scale(.3)}to{opacity:1;transform:none}}
    .ln{stroke-dasharray:300;stroke-dashoffset:300;animation:ln 1.6s ease-out forwards} @keyframes ln{to{stroke-dashoffset:0}}
    .tw{animation:tw 2.6s ease-in-out infinite} @keyframes tw{0%,100%{opacity:.35}50%{opacity:1}}
    .orb{animation:orb 18s linear infinite} @keyframes orb{to{transform:rotate(360deg)}}
    """
    body = f'<rect width="{W}" height="{H}" rx="18" fill="{t["bg"]}"/>'
    rnd = random.Random(11)
    body += "".join(f'<circle cx="{rnd.randint(10,890)}" cy="{rnd.randint(10,320)}" r=".9" fill="{t["muted"]}" class="tw" style="animation-delay:{rnd.random()*2.6:.2f}s"/>' for _ in range(40))
    k = 0
    for gi, (name, col, gx, items) in enumerate(groups):
        gy = 168; n = len(items)
        body += f'<g style="transform-origin:{gx}px {gy}px" class="orb"><circle cx="{gx}" cy="{gy}" r="128" fill="none" stroke="{col}" stroke-opacity=".18" stroke-dasharray="2 7"/><circle cx="{gx+128}" cy="{gy}" r="2.5" fill="{col}"/></g>'
        body += f'<text x="{gx}" y="{gy+5}" class="mono" font-size="12.5" font-weight="700" letter-spacing="2" fill="{col}" text-anchor="middle">{name}</text>'
        for i, it in enumerate(items):
            ang = -math.pi / 2 + i * 2 * math.pi / n
            x = gx + 92 * math.cos(ang); y = gy + 108 * math.sin(ang)
            d = 0.2 + k * 0.09; k += 1
            anchor = "middle"; tx = x; ty = y + 18 if math.sin(ang) > -0.9 else y - 10
            body += f'<path class="ln" style="animation-delay:{d:.2f}s" d="M{gx} {gy} L{x:.1f} {y:.1f}" stroke="{col}" stroke-opacity=".28"/>'
            body += (f'<g class="st" style="animation-delay:{d+.3:.2f}s;transform-origin:{x:.1f}px {y:.1f}px"><circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="{col}" class="tw" style="animation-delay:{i*.3:.1f}s"/>'
                     f'<text x="{tx:.1f}" y="{ty:.1f}" class="sans ink" font-size="11.5" text-anchor="{anchor}">{esc(it)}</text></g>')
    return svg(W, H, body, css, "Skills: community building, developer advocacy, technical writing, Python, FastAPI, AI agents, RAG and more")

# ------------------------------------------------------------------ departures board (dynamic)
HIDE = {"first-pr-mcp", OWNER}   # never listed on the profile

def _api(url, data=None):
    req = urllib.request.Request(url if url.startswith("http") else "https://api.github.com/" + url,
                                 data=json.dumps(data).encode() if data else None,
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-refresh"})
    tok = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if tok: req.add_header("Authorization", f"Bearer {tok}")
    return json.load(urllib.request.urlopen(req, timeout=30))

def _paged(path):
    out, page = [], 1
    while True:
        chunk = _api(f"{path}{'&' if '?' in path else '?'}per_page=100&page={page}")
        out += chunk
        if len(chunk) < 100: return out
        page += 1

def fetch_live():
    """Everything GitHub-derivable. Raises on failure so nothing is half-written."""
    ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    repos = [r for r in _paged(f"users/{OWNER}/repos?type=owner&sort=pushed")
             if not r["fork"] and not r["private"] and not r["archived"] and r["name"] not in HIDE]
    repos.sort(key=lambda r: r["pushed_at"], reverse=True)
    by = {r["name"]: r for r in repos}
    pushed = lambda r: datetime.datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")).astimezone(ist).strftime("%d %b")
    contribs = _paged(f"repos/{OWNER}/mutiny/contributors?anon=0")
    ext = [c for c in contribs if c.get("type") != "Bot" and "[bot]" not in c["login"] and c["login"].lower() != OWNER.lower()]
    m = by["mutiny"]
    data = {
        "updated": datetime.datetime.now(ist).strftime("%d %b %Y"),
        "repos": [{"name": r["name"], "pushed_at": r["pushed_at"], "language": r["language"] or ""} for r in repos[:6]],
        "mutiny": {"stars": m["stargazers_count"], "forks": m["forks_count"], "language": m["language"] or "Python",
                   "external_contributors": len(ext)},
        "cards": {n: {"stars": by[n]["stargazers_count"], "forks": by[n]["forks_count"],
                      "language": by[n]["language"] or "", "pushed": pushed(by[n])}
                  for n in ("leanci", "zwischenzug", "linkedin-scrapper")},
        "totals": {"repos": len(repos), "stars": sum(r["stargazers_count"] for r in repos)},
    }
    try:   # optional extras: skipped (not faked) if the token can't read them
        data["totals"]["merged_prs_elsewhere"] = _api(
            f"search/issues?q=author:{OWNER}+type:pr+is:merged+-user:{OWNER}&per_page=1")["total_count"]
    except Exception as e: print("warn: merged PR count unavailable:", e)
    try:
        q = '{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions}}}}' % OWNER
        data["totals"]["contributions_12mo"] = _api("graphql", {"query": q})["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    except Exception as e: print("warn: contribution count unavailable:", e)
    return data

def board(t):
    rows = DATA["repos"][:6]; tot = DATA.get("totals", {})
    W = 900; rh = 34; top = 176; H = top + rh * len(rows) + 30
    css = base_css(t) + f"""
    .flip{{transform-box:fill-box;transform-origin:center;animation:flip .5s cubic-bezier(.3,1.4,.5,1) both}}
    @keyframes flip{{0%{{transform:scaleY(0);opacity:0}}60%{{opacity:1}}100%{{transform:scaleY(1)}}}}
    .bl{{animation:b 1.4s steps(1) infinite}} @keyframes b{{50%{{opacity:.5}}}}
    """
    ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    try: now = datetime.datetime.strptime(DATA["updated"], "%d %b %Y").replace(hour=23, tzinfo=ist)
    except Exception: now = datetime.datetime.now(ist)
    body = (f'<rect width="{W}" height="{H}" rx="16" fill="#0d0d0f"/>'
            f'<rect x="10" y="10" width="{W-20}" height="{H-20}" rx="10" fill="none" stroke="#2a2a2e"/>'
            f'<text x="34" y="46" class="mono" font-size="18" font-weight="800" fill="#ffc533" letter-spacing="3">CHARBAGH JN · RECENT DEPARTURES</text>'
            f'<text x="{W-34}" y="46" class="mono" font-size="12" fill="#8a8a90" text-anchor="end">updated {now:%d %b %Y} · refreshed daily</text>')
    stats = [("repos", "original repos"), ("stars", "stars earned"),
             ("merged_prs_elsewhere", "PRs merged in others' repos"), ("contributions_12mo", "contributions, last 12 mo")]
    stats = [(f"{tot[k]:,}", lbl) for k, lbl in stats if k in tot]
    if stats:
        cw = (W - 52 - 12 * (len(stats) - 1)) / len(stats)
        for i, (n, lbl) in enumerate(stats):
            x = 26 + i * (cw + 12)
            body += (f'<g class="flip" style="animation-delay:{i*0.1:.1f}s"><rect x="{x:.0f}" y="64" width="{cw:.0f}" height="58" rx="6" fill="#17171a" stroke="#2a2a2e"/>'
                     f'<text x="{x+14:.0f}" y="94" class="mono" font-size="24" font-weight="800" fill="#ffc533">{n}</text>'
                     f'<text x="{x+14:.0f}" y="112" class="mono" font-size="10.5" fill="#8a8a90">{esc(lbl)}</text></g>')
    body += (f'<text x="34" y="150" class="mono" font-size="11" fill="#8a8a90" letter-spacing="2">LAST PUSH</text>'
            f'<text x="160" y="150" class="mono" font-size="11" fill="#8a8a90" letter-spacing="2">PLATFORM / REPO</text>'
            f'<text x="560" y="150" class="mono" font-size="11" fill="#8a8a90" letter-spacing="2">LINE</text>'
            f'<text x="{W-34}" y="150" class="mono" font-size="11" fill="#8a8a90" letter-spacing="2" text-anchor="end">STATUS</text>')
    for i, r in enumerate(rows):
        y = top + i * rh
        pushed = datetime.datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")).astimezone(ist)
        age = (now - pushed).days
        status, col = ("ON PLATFORM", "#3ddc84") if age <= 2 else (("DEPARTED", "#ffc533") if age <= 14 else ("IN DEPOT", "#8a8a90"))
        name = r["name"] if len(r["name"]) <= 30 else r["name"][:29] + "…"
        lang = (r["language"] or "docs")[:12].upper()
        cls = "mono bl" if status == "ON PLATFORM" else "mono"
        body += (f'<g class="flip" style="animation-delay:{0.35+i*0.18:.2f}s">'
                 f'<rect x="26" y="{y-22}" width="{W-52}" height="{rh-6}" rx="4" fill="#17171a"/>'
                 f'<text x="34" y="{y-3}" class="mono" font-size="14" fill="#ffc533">{pushed:%d %b}</text>'
                 f'<text x="160" y="{y-3}" class="mono" font-size="14" font-weight="700" fill="#f2f2f2">{esc(str(i+1))} · {esc(name)}</text>'
                 f'<text x="560" y="{y-3}" class="mono" font-size="13" fill="#9ec9ff">{esc(lang)}</text>'
                 f'<text x="{W-34}" y="{y-3}" class="{cls}" font-size="13" font-weight="700" fill="{col}" text-anchor="end">{status}</text></g>')
    body += f'<text x="34" y="{H-22}" class="mono" font-size="11" fill="#6c6c72">generated from the GitHub API by scripts/build_profile_svgs.py --refresh</text>'
    return svg(W, H, body, css, "Live repository stats and recent activity, shown as a railway departures board")

def main():
    global DATA
    os.makedirs(OUT, exist_ok=True)
    refresh = "--refresh" in sys.argv or "--board" in sys.argv
    if refresh:
        DATA = fetch_live()
        json.dump(DATA, open(DATA_PATH, "w"), indent=1)
    else:
        DATA = load_data()
    arts = {"hero": hero, "boot": boot, "mutiny": card_mutiny, "leanci": card_leanci, "zwischenzug": card_zwischenzug,
            "linkedin-scrapper": card_scraper, "community": community, "skills": skills}
    for theme, t in THEMES.items():
        for name, fn in arts.items():
            open(os.path.join(OUT, f"{name}-{theme}.svg"), "w").write(fn(t))
    open(os.path.join(OUT, "departures.svg"), "w").write(board(THEMES["dark"]))
    print("ok", "(refreshed from GitHub)" if refresh else "(from saved data)", DATA["updated"])

if __name__ == "__main__":
    main()
