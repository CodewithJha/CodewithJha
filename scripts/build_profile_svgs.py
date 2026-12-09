#!/usr/bin/env python3
"""Builds the hand-made animated SVGs used in the profile README.

Pure CSS/SMIL animation, system fonts only, no scripts, so GitHub renders them
as plain <img>. Every SVG is built twice (dark + light) for <picture>.

  python3 scripts/build_profile_svgs.py            # all static art
  python3 scripts/build_profile_svgs.py --board    # also refresh the departures board (GitHub API)
"""
import json, os, sys, urllib.request, datetime, math, random
from xml.sax.saxutils import escape as esc

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "v2")
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"

THEMES = {
    "dark": dict(bg="#0b0f17", panel="#111826", line="#1f2a3c", ink="#e8edf4", muted="#8b97a8",
                 saffron="#ffa33a", teal="#2fe3c4", violet="#a98bff", rose="#ff5f8f", ok="#3ddc84"),
    "light": dict(bg="#fbf7f0", panel="#ffffff", line="#e6dfd3", ink="#1d2129", muted="#5b6573",
                  saffron="#d9530f", teal="#0b8f7c", violet="#6a3fd6", rose="#d0245e", ok="#1a8f4c"),
}

def svg(w, h, body, style, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
            f'<style>{style}</style>{body}</svg>\n')

def base_css(t):
    return (f".mono{{font-family:{MONO}}} .sans{{font-family:{SANS}}}"
            f".ink{{fill:{t['ink']}}} .muted{{fill:{t['muted']}}}"
            "@media (prefers-reduced-motion: reduce){*{animation:none!important}}")

# ------------------------------------------------------------------ hero
def hero(t):
    W, H = 900, 300
    css = base_css(t) + f"""
    .draw{{stroke-dasharray:1200;stroke-dashoffset:1200;animation:draw 3.2s ease-out forwards}}
    .d2{{animation-delay:.6s}} .d3{{animation-delay:1.2s}} .d4{{animation-delay:1.8s}}
    @keyframes draw{{to{{stroke-dashoffset:0}}}}
    .rise{{opacity:0;transform:translateY(14px);animation:rise .9s cubic-bezier(.2,.7,.2,1) forwards}}
    @keyframes rise{{to{{opacity:1;transform:none}}}}
    .tw{{animation:tw 3s ease-in-out infinite}}
    @keyframes tw{{0%,100%{{opacity:.15}}50%{{opacity:1}}}}
    .cyc{{opacity:0;animation:cyc 12s linear infinite}}
    @keyframes cyc{{0%{{opacity:0;transform:translateY(8px)}}3%,30%{{opacity:1;transform:none}}33%,100%{{opacity:0;transform:translateY(-8px)}}}}
    .glow{{animation:glow 4s ease-in-out infinite}}
    @keyframes glow{{0%,100%{{opacity:.35}}50%{{opacity:.8}}}}
    .cur{{animation:blink 1s steps(1) infinite}} @keyframes blink{{50%{{opacity:0}}}}
    """
    rnd = random.Random(7)
    stars = "".join(
        f'<circle cx="{rnd.randint(470,890)}" cy="{rnd.randint(14,150)}" r="{rnd.choice([0.8,1,1.3,1.6])}" '
        f'fill="{t["ink"]}" class="tw" style="animation-delay:{rnd.random()*3:.2f}s"/>' for _ in range(34))
    # Stylised Rumi Darwaza (Lucknow) line art, origin at x=560,y=60
    s = t["saffron"]; v = t["violet"]
    gate = f"""
    <g transform="translate(548,40)" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <path class="draw" stroke="{s}" stroke-width="2.2" d="M10 230 L330 230"/>
      <path class="draw" stroke="{s}" stroke-width="2.2" d="M40 230 L40 120 Q40 70 90 62 L250 62 Q300 70 300 120 L300 230"/>
      <path class="draw d2" stroke="{s}" stroke-width="2.4" d="M120 230 L120 140 Q120 92 170 58 Q220 92 220 140 L220 230"/>
      <path class="draw d2" stroke="{v}" stroke-width="1.6" d="M136 230 L136 146 Q136 108 170 84 Q204 108 204 146 L204 230"/>
      <path class="draw d3" stroke="{s}" stroke-width="2" d="M150 58 L150 34 Q170 4 190 34 L190 58 M170 4 L170 -14"/>
      <circle class="draw d3" stroke="{s}" stroke-width="1.6" cx="170" cy="-18" r="4"/>
      <path class="draw d3" stroke="{v}" stroke-width="1.4" d="M60 230 L60 140 Q60 118 78 112 Q96 118 96 140 L96 230 M244 230 L244 140 Q244 118 262 112 Q280 118 280 140 L280 230"/>
      <path class="draw d4" stroke="{s}" stroke-width="1.8" d="M18 230 L18 92 M8 92 L28 92 L18 70 Z M322 230 L322 92 M312 92 L332 92 L322 70 Z"/>
      <path class="draw d4" stroke="{v}" stroke-width="1.2" d="M60 62 L60 44 Q70 32 80 44 L80 62 M260 62 L260 44 Q270 32 280 44 L280 62 M110 62 L110 50 Q117 42 124 50 L124 62 M216 62 L216 50 Q223 42 230 50 L230 62"/>
      <ellipse class="glow" cx="170" cy="232" rx="150" ry="6" fill="{s}" stroke="none" opacity=".4"/>
    </g>"""
    phrases = ["co-organizing AI Community Lucknow", "maintaining Mutiny, open source",
               "looking for DevRel / community roles"]
    cyc = "".join(f'<text x="70" y="226" class="mono cyc" font-size="15" fill="{t["teal"]}" '
                  f'style="animation-delay:{i*4}s">{esc(p)}</text>' for i, p in enumerate(phrases))
    body = f"""
    <rect width="{W}" height="{H}" rx="18" fill="{t['bg']}"/>
    <defs><pattern id="g" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M28 0H0V28" fill="none" stroke="{t['line']}" stroke-width="1"/></pattern>
      <linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{t['bg']}" stop-opacity="1"/>
      <stop offset=".55" stop-color="{t['bg']}" stop-opacity=".2"/><stop offset="1" stop-color="{t['bg']}" stop-opacity=".9"/></linearGradient></defs>
    <rect width="{W}" height="{H}" rx="18" fill="url(#g)" opacity=".7"/>
    <rect width="{W}" height="{H}" rx="18" fill="url(#fade)"/>
    {stars}{gate}
    <g class="rise" style="animation-delay:.2s"><text x="44" y="70" class="mono" font-size="13" fill="{t['muted']}">~/lucknow  ·  26.85°N 80.95°E  ·  he/him</text></g>
    <g class="rise" style="animation-delay:.5s"><text x="42" y="132" class="sans ink" font-size="54" font-weight="800" letter-spacing="-1.5">Priyanshu Jha</text></g>
    <g class="rise" style="animation-delay:.9s"><text x="44" y="170" class="sans" font-size="19" font-weight="600" fill="{t['saffron']}">Developer Relations · Community · AI tooling</text></g>
    <g class="rise" style="animation-delay:1.3s"><text x="44" y="226" class="mono" font-size="15" fill="{t['muted']}">&gt;</text></g>
    {cyc}
    <rect x="44" y="244" width="9" height="2" fill="{t['teal']}" class="cur"/>
    """
    return svg(W, H, body, css, "Priyanshu Jha - Developer Relations, Community, AI tooling. Lucknow, India.")

# ------------------------------------------------------------------ boot log
BOOT = [
    ("$", "boot --profile priyanshu"),
    ("OK", "Loaded role ......... Developer Relations · Community · Developer Advocacy"),
    ("OK", "Mounted community ... AI Community Lucknow + Lucknow AI Labs (co-organizer, Aug 2025 → now)"),
    ("OK", "Started service ..... 15+ developer events organized and supported"),
    ("OK", "Reached audience .... 7,000+ Commudle members · 3,000+ LinkedIn followers"),
    ("OK", "Fellowship .......... Lucknow AI Labs: speech AI for Nawab AI (Jun–Jul 2026)"),
    ("OK", "Linked project ...... Mutiny: 11 external contributors, 1st Place Overall @ Iris Hacks IV"),
    ("OK", "Previous ............ Backend Development Intern @ Eka.Care (Jan–Mar 2026)"),
    ("OK", "Education ........... B.Tech CSE (AI & Data Science), KMCLU Lucknow · 2023–2027"),
    ("..", "Listening for ....... DevRel, community and developer advocacy roles"),
]
def boot(t):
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
CW, CH = 440, 296
def card_shell(t, accent, kicker, name, blurb, footer, art, extra_css):
    css = base_css(t) + extra_css + f"""
    .in{{opacity:0;animation:in .8s ease-out forwards}} @keyframes in{{to{{opacity:1}}}}
    .edge{{stroke-dasharray:1500;stroke-dashoffset:1500;animation:edge 2.4s ease-out forwards}} @keyframes edge{{to{{stroke-dashoffset:0}}}}"""
    bl = "".join(f'<tspan x="26" dy="{0 if i==0 else 19}">{esc(b)}</tspan>' for i, b in enumerate(blurb))
    body = f"""
    <rect x="1" y="1" width="{CW-2}" height="{CH-2}" rx="16" fill="{t['panel']}" stroke="{t['line']}"/>
    <rect class="edge" x="1" y="1" width="{CW-2}" height="{CH-2}" rx="16" fill="none" stroke="{accent}" stroke-width="1.6"/>
    <text x="26" y="38" class="mono" font-size="11.5" fill="{accent}" letter-spacing="1.5">{esc(kicker)}</text>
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
    return card_shell(t, a, "OPEN SOURCE · PYTHON · MAINTAINER", "Mutiny",
                   ["Behavioral fuzz testing for AI agents:", "catch tool-call policy violations", "before your users do."],
                   "11 external contributors · 🥇 Iris Hacks IV", art, css)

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
    return card_shell(t, a, "GITHUB ACTION · PYTHON", "LeanCI",
                      ["Dependency-aware AI PR review that", "posts findings plus a measured", "cost receipt."],
                      "🏆 Social Blitz Prize Winner", art, css)

def card_map(t):
    a = t["saffron"]; rnd = random.Random(3); pts = []
    for _ in range(26):
        pts.append((rnd.randint(236, 414), rnd.randint(118, 206)))
    hub = (325, 162)
    css = ".p{opacity:0;animation:p 6s ease-out infinite}@keyframes p{0%{opacity:0;transform:scale(.2)}12%,85%{opacity:1;transform:none}100%{opacity:0}}"
    css += ".k{stroke-dasharray:200;stroke-dashoffset:200;animation:k 6s ease-out infinite}@keyframes k{0%{stroke-dashoffset:200}30%,85%{stroke-dashoffset:0}100%{stroke-dashoffset:0;opacity:0}}"
    css += ".hub{animation:hp 2s ease-out infinite;transform-origin:325px 162px}@keyframes hp{from{transform:scale(.4);opacity:.9}to{transform:scale(3.2);opacity:0}}"
    links = "".join(f'<path class="k" style="animation-delay:{i*0.12:.2f}s" d="M{hub[0]} {hub[1]} L{x} {y}" stroke="{a}" stroke-opacity=".35" stroke-width="1"/>'
                    for i, (x, y) in enumerate(pts) if i % 2 == 0)
    dots = "".join(f'<circle class="p" style="animation-delay:{i*0.12:.2f}s;transform-origin:{x}px {y}px" cx="{x}" cy="{y}" r="{rnd.choice([2,2.5,3.2])}" fill="{rnd.choice([a, t["teal"], t["violet"]])}"/>'
                   for i, (x, y) in enumerate(pts))
    art = links + dots + f'<circle class="hub" cx="325" cy="162" r="6" fill="none" stroke="{a}" stroke-width="2"/><circle cx="325" cy="162" r="4.5" fill="{a}"/>'
    return card_shell(t, a, "JAVASCRIPT · LIVE SITE", "Lucknow Startup Map",
                      ["148+ Lucknow organizations:", "startups, communities, incubators", "and AI orgs in one map."],
                      "ecosystem discovery directory", art, css)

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
    return card_shell(t, a, "PLAYWRIGHT · EXPRESS · ★ 3", "LinkedIn Scrapper",
                      ["Open-source job pipeline:", "Playwright search to CSV exports", "for backend and AI roles."],
                      "my own job-hunt engine", art, css)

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
HIDE = {"first-pr-mcp", "CodewithJha"}
def fetch_repos():
    req = urllib.request.Request("https://api.github.com/users/CodewithJha/repos?per_page=100&sort=pushed&type=owner",
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-board"})
    tok = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if tok: req.add_header("Authorization", f"Bearer {tok}")
    data = json.load(urllib.request.urlopen(req, timeout=30))
    rows = [r for r in data if not r["fork"] and not r["private"] and not r["archived"] and r["name"] not in HIDE]
    rows.sort(key=lambda r: r["pushed_at"], reverse=True)
    return rows[:6]

def board(t, rows):
    W = 900; rh = 34; top = 120; H = top + rh * len(rows) + 30
    css = base_css(t) + f"""
    .flip{{transform-box:fill-box;transform-origin:center;animation:flip .5s cubic-bezier(.3,1.4,.5,1) both}}
    @keyframes flip{{0%{{transform:scaleY(0);opacity:0}}60%{{opacity:1}}100%{{transform:scaleY(1)}}}}
    .bl{{animation:b 1.4s steps(1) infinite}} @keyframes b{{50%{{opacity:.5}}}}
    """
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30)))
    body = (f'<rect width="{W}" height="{H}" rx="16" fill="#0d0d0f"/>'
            f'<rect x="10" y="10" width="{W-20}" height="{H-20}" rx="10" fill="none" stroke="#2a2a2e"/>'
            f'<text x="34" y="46" class="mono" font-size="18" font-weight="800" fill="#ffc533" letter-spacing="3">CHARBAGH JN · RECENT DEPARTURES</text>'
            f'<text x="{W-34}" y="46" class="mono" font-size="12" fill="#8a8a90" text-anchor="end">updated {now:%d %b %Y} IST</text>'
            f'<text x="34" y="84" class="mono" font-size="11" fill="#8a8a90" letter-spacing="2">LAST PUSH</text>'
            f'<text x="160" y="84" class="mono" font-size="11" fill="#8a8a90" letter-spacing="2">PLATFORM / REPO</text>'
            f'<text x="560" y="84" class="mono" font-size="11" fill="#8a8a90" letter-spacing="2">LINE</text>'
            f'<text x="{W-34}" y="84" class="mono" font-size="11" fill="#8a8a90" letter-spacing="2" text-anchor="end">STATUS</text>')
    for i, r in enumerate(rows):
        y = top + i * rh
        pushed = datetime.datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")).astimezone(now.tzinfo)
        age = (now - pushed).days
        status, col = ("ON PLATFORM", "#3ddc84") if age <= 2 else (("DEPARTED", "#ffc533") if age <= 14 else ("IN DEPOT", "#8a8a90"))
        name = r["name"] if len(r["name"]) <= 30 else r["name"][:29] + "…"
        lang = (r["language"] or "docs")[:12].upper()
        cls = "mono bl" if status == "ON PLATFORM" else "mono"
        body += (f'<g class="flip" style="animation-delay:{0.15+i*0.18:.2f}s">'
                 f'<rect x="26" y="{y-22}" width="{W-52}" height="{rh-6}" rx="4" fill="#17171a"/>'
                 f'<text x="34" y="{y-3}" class="mono" font-size="14" fill="#ffc533">{pushed:%d %b}</text>'
                 f'<text x="160" y="{y-3}" class="mono" font-size="14" font-weight="700" fill="#f2f2f2">{esc(str(i+1))} · {esc(name)}</text>'
                 f'<text x="560" y="{y-3}" class="mono" font-size="13" fill="#9ec9ff">{esc(lang)}</text>'
                 f'<text x="{W-34}" y="{y-3}" class="{cls}" font-size="13" font-weight="700" fill="{col}" text-anchor="end">{status}</text></g>')
    body += f'<text x="34" y="{H-22}" class="mono" font-size="11" fill="#6c6c72">auto-generated from the GitHub API by scripts/build_profile_svgs.py --board</text>'
    return svg(W, H, body, css, "Recent repository activity, shown as a railway departures board")

def main():
    os.makedirs(OUT, exist_ok=True)
    arts = {"hero": hero, "boot": boot, "mutiny": card_mutiny, "leanci": card_leanci, "startup-map": card_map,
            "linkedin-scrapper": card_scraper, "community": community, "skills": skills}
    for theme, t in THEMES.items():
        for name, fn in arts.items():
            open(os.path.join(OUT, f"{name}-{theme}.svg"), "w").write(fn(t))
    if "--board" in sys.argv:
        open(os.path.join(OUT, "departures.svg"), "w").write(board(THEMES["dark"], fetch_repos()))
    print("ok")

if __name__ == "__main__":
    main()
