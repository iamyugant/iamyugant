"""All widgets. Each takes (cfg, data, theme) and returns one SVG document string.

Metrics (sizes, offsets, strokes) follow the blueprint skin this project replaces: 9.5px mono
captions, 1px strokes, 5px chamfers, 12px/48px grid. Weights are kept light on purpose: regular
for captions and body, semibold only for headings, bold only inside solid tags.
"""
import math
from datetime import datetime
from zoneinfo import ZoneInfo

from . import data as D
from .theme import SANS
from .svg import (chamfer, corner_marks, css, dashed, doc, esc, fit, frame, header, pixels, polar,
                  shade, tag, tag_w, text, tw, wrap)

HEAD = 600   # headings (semibold)
BODY = 400


def _rgb(hex_color):
    h = hex_color.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def _uid(name, t):
    return f"{name}-{t['name']}"


def _days(weeks):
    return [day["count"] for w in weeks for day in w]


# ---------------------------------------------------------------- hero ------------------------

def hero(cfg, d, t):
    W, H = 846, 300
    uid = _uid("hero", t)
    h = cfg["hero"]
    defs, body = frame(W, H, t, uid, inner=True, sw=1.4)
    year = datetime.now().year
    login = d["login"]
    bio = h.get("bio") or d["bio"] or ""

    # duotone avatar + halftone screen
    if t["name"] == "dark":
        lo, hi = _rgb("#0A1E38"), _rgb("#9CCBFA")
    else:
        lo, hi = _rgb("#143D80"), _rgb("#E8F1FB")
    tv = lambda i: f'{lo[i]:.3f} {hi[i]:.3f}'
    defs += (f'<filter id="duo-{uid}" color-interpolation-filters="sRGB">'
             '<feColorMatrix type="matrix" values="0.33 0.33 0.33 0 0 0.33 0.33 0.33 0 0 0.33 0.33 0.33 0 0 0 0 0 1 0"/>'
             f'<feComponentTransfer><feFuncR type="table" tableValues="{tv(0)}"/>'
             f'<feFuncG type="table" tableValues="{tv(1)}"/><feFuncB type="table" tableValues="{tv(2)}"/>'
             '</feComponentTransfer></filter>'
             f'<clipPath id="clip-{uid}"><circle cx="706" cy="136" r="44"/></clipPath>'
             f'<pattern id="dots-{uid}" width="3.4" height="3.4" patternUnits="userSpaceOnUse">'
             f'<circle cx="1.7" cy="1.7" r="0.85" fill="{t["bg"]}" fill-opacity="0.5"/></pattern>')

    # header strip
    body += f'<line x1="8.5" y1="36.5" x2="{W - 8.5}" y2="36.5" stroke="{t["border"]}" stroke-opacity="0.6" stroke-width="0.9"/>'
    body += text(30, 26, f"DWG NO. GH-{login.upper()} \u00b7 REV {year} \u00b7 SCALE 1:1", 9.5,
                 t["muted"], 700, mono=True, ls=0.8)
    url = f"github.com/{login}"
    ux = W - 30 - tw(url, 9.5, mono=True)
    body += f'<rect x="{ux - 12:.0f}" y="18" width="6" height="6" fill="{t["teal"]}"/>'
    body += text(round(ux), 25, url, 9.5, t["deep"], 700, mono=True)

    # title block
    body += text(32, 64, h.get("kicker", "SPECIFICATION // DEVELOPER IDENTITY"), 9.5, t["accent"], 700, mono=True, ls=1.2)
    body += dashed(32, 496, 76, t)
    title = h.get("title", login.upper())
    body += text(34, 122, title, 38, t["accent"], 800, extra='letter-spacing="-0.76"')
    body += text(32, 120, title, 38, t["deep"], 800, extra='letter-spacing="-0.76"')
    body += text(32, 146, fit(bio, 560, 12.5), 12.5, t["ink2"], 500)

    # note bar
    label = h.get("note_label", "NOTE 01:")
    note = fit(h.get("note", ""), 514 - 32 - tw(label, 10, mono=True) - 14, 10.5, mono=True)
    body += (f'<polygon points="{chamfer(32, 164, 514, 34, 8)}" fill="{t["paper"]}" fill-opacity="0.82" '
             f'stroke="{t["border"]}" stroke-width="1"/>')
    body += text(48, 185, label, 10, t["accent"], 700, mono=True)
    body += text(48 + tw(label, 10, mono=True) + 8, 185, note, 10.5, t["deep"], BODY, mono=True)

    # avatar medallion
    cx, cy = 706, 136
    body += text(588, 62, h.get("fig", "FIG 1.0 \u00b7 ISO CORE"), 9, t["muted"], BODY, mono=True)
    body += (f'<line x1="{cx - 78}" y1="{cy}" x2="{cx + 78}" y2="{cy}" stroke="{t["grid"]}" stroke-width="0.8"/>'
             f'<line x1="{cx}" y1="{cy - 74}" x2="{cx}" y2="{cy + 74}" stroke="{t["grid"]}" stroke-width="0.8"/>'
             f'<circle cx="{cx}" cy="{cy}" r="64" fill="none" stroke="{t["grid"]}" stroke-dasharray="3 3" stroke-width="1"/>')
    x2, y2 = polar(cx, cy, 64, -32)
    defs += css(f".orbit-{uid}{{transform-origin:{cx}px {cy}px;animation:sweep-{uid} 16s linear infinite}}"
                f"@keyframes sweep-{uid}{{to{{transform:rotate(360deg)}}}}")
    body += (f'<g class="orbit-{uid}"><path d="M {cx} {cy - 64} A 64 64 0 0 1 {x2:.1f} {y2:.1f}" fill="none" '
             f'stroke="{t["accent"]}" stroke-width="2.2"/>'
             f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="3.2" fill="{t["accent"]}"/></g>')
    body += (f'<circle cx="{cx}" cy="{cy}" r="46" fill="{t["panel"]}" stroke="{t["border"]}" stroke-opacity="0.6" stroke-width="1"/>'
             f'<image href="{d["avatar"]}" x="{cx - 44}" y="{cy - 44}" width="88" height="88" '
             f'clip-path="url(#clip-{uid})" filter="url(#duo-{uid})" preserveAspectRatio="xMidYMid slice"/>'
             f'<circle cx="{cx}" cy="{cy}" r="44" fill="url(#dots-{uid})"/>')

    # facts row
    body += f'<line x1="8.5" y1="226.5" x2="{W - 8.5}" y2="226.5" stroke="{t["border"]}" stroke-width="1.1"/>'
    for x in (216.5, 423.5):
        body += f'<line x1="{x}" y1="226.5" x2="{x}" y2="291.5" stroke="{t["border"]}" stroke-opacity="0.6" stroke-width="0.9"/>'

    def cell(x, label_, value_svg):
        return text(x, 246, label_, 8.8, t["muted"], BODY, mono=True, ls=0.4) + value_svg

    body += cell(26, "AUTHOR / HANDLE",
                 text(26, 268, fit(h.get("author", d["name"]), 180, 14, bold=True), 14, t["deep"], HEAD))
    cnt = str(d["public_repos"])
    body += cell(234, "PUBLIC REPOSITORIES",
                 text(234, 268, cnt, 15, t["accent"], 700, mono=True)
                 + text(234 + tw(cnt, 15, mono=True) + 6, 268, "REPOS", 10.5, t["deep"], 500, mono=True))
    # primary stack takes the room of the old stars/followers cell
    shown = ""
    for item in h.get("primary_stack", []):
        trial = (shown + " \u00b7 " + item) if shown else item
        if tw(trial, 12, mono=True) > 380:
            break
        shown = trial
    body += cell(441, h.get("stack_label", "PRIMARY STACK"), text(441, 268, shown, 12, t["deep"], 500, mono=True))
    return doc(W, H, defs, body, f"{login} \u2014 profile")


# ---------------------------------------------------------------- section header --------------

def head(cfg, d, t, key):
    W, H = 846, 36
    s = cfg["sections"][key]
    out = (f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" fill="{t["bg"]}" '
           f'stroke="{t["grid"]}" stroke-width="1"/>')
    w = tag_w(s["tag"], 74, 9.5, 0.6, 15)
    out += tag(10, 7, w, 22, s["tag"], t, 9.5, 5, 0)
    out += text(10 + w + 12, 22, s["title"], 12.5, t["deep"], HEAD, ls=0.4)
    out += text(W - 14, 22, s.get("right", ""), 9.5, t["muted"], BODY, "end", mono=True)
    return doc(W, H, "", out, s["title"])


# ---------------------------------------------------------------- repo card -------------------

def card(cfg, d, t, i):
    W, H = 417, 198
    r = cfg["repos"][i]
    info = d["repos"].get(r["name"], {})
    uid = _uid(f"card{i}", t)
    defs, body = frame(W, H, t, uid, inner=False, sw=1.1)
    body += tag(14, 12, 74, 20, f"DWG-{i + 1:02d}", t, 9.5, 5, 0)
    link = r.get("link") or info.get("homepage") or info.get("url") or f"https://github.com/{d['login']}/{r['name']}"
    link = link.replace("https://", "").replace("http://", "").rstrip("/")
    body += text(403, 25.5, fit(link + " \u2197", 290, 9.5, mono=True), 9.5, t["muted"], BODY, "end", mono=True)
    body += text(16, 62, r.get("title", r["name"]), 18.5, t["deep"], 700)
    desc = r.get("desc") or info.get("description", "")
    for k, line in enumerate(wrap(desc, 290, 12, 3, bold=False)):
        body += text(16, 88 + k * 16, line, 12, t["ink2"], BODY)
    body += (f'<rect x="322" y="52" width="78" height="68" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1"/>'
             f'<circle cx="361" cy="86" r="20" fill="none" stroke="{t["accent"]}" stroke-width="1.2"/>'
             f'<rect x="347" y="72" width="28" height="28" fill="none" stroke="{t["border"]}" stroke-dasharray="2 2" stroke-width="1"/>'
             f'<circle cx="361" cy="86" r="4" fill="{t["accent"]}"/>')
    body += dashed(14, 403, 152, t)
    foot = r.get("footer") or (
        f"{info.get('language') or 'Code'} \u00b7 \u2605 {info.get('stars', 0)} \u00b7 Forks {info.get('forks', 0)} \u00b7 OSS")
    body += text(16, 176, fit(foot, W - 32, 10.5, mono=True), 10.5, t["muted"], BODY, mono=True)
    return doc(W, H, defs, body, r["name"])


# ---------------------------------------------------------------- manifesto -------------------

def quote(cfg, d, t):
    W, H = 632, 160
    q = cfg["manifesto"]
    uid = _uid("quote", t)
    defs, body = frame(W, H, t, uid)
    body += header(W, q.get("tag", "MANIFESTO"), q.get("right", "NOTE // 01"), t)
    body += f'<rect x="20" y="52" width="4" height="90" fill="{t["accent"]}"/>'
    lines = wrap(q["text"], 560, 15, 3, bold=True)
    if len(lines) == 2:                      # balance the two lines instead of filling the first
        words = q["text"].split()
        best = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
        lines = [" ".join(words[:best]), " ".join(words[best:])]
    defs += css(f".cur-{uid}{{animation:blink-{uid} 1.4s steps(1,end) infinite}}"
                f"@keyframes blink-{uid}{{0%,49%{{fill-opacity:1}}50%,100%{{fill-opacity:.15}}}}")
    for k, line in enumerate(lines):
        cur = f'<tspan class="cur-{uid}" fill="{t["accent"]}" dx="4">\u258c</tspan>' if k == len(lines) - 1 else ""
        body += (f'<text x="38" y="{76 + k * 21}" font-family="{SANS}" font-size="15" font-weight="{HEAD}" '
                 f'fill="{t["deep"]}">{esc(line)}{cur}</text>')
    body += text(38, 141, q.get("attribution", "\u2014 ENGINEERING NOTE \u00b7 2026"), 10, t["muted"], BODY, mono=True, ls=0.6)
    return doc(W, H, defs, body, q["text"])


# ---------------------------------------------------------------- skill dock ------------------

def dock(cfg, d, t):
    W, H = 632, 160
    k = cfg["dock"]
    uid = _uid("dock", t)
    defs, body = frame(W, H, t, uid)
    skills = k["skills"]
    body += header(W, k.get("tag", "SKILL DOCK"), f"{len(skills)} MODULES", t)
    body += text(20, 59, k.get("title", "Core Stack & Daily Toolchain"), 15.5, t["deep"], HEAD)
    body += text(612, 59, k.get("right", "PRODUCTION STACK"), 9.5, t["muted"], BODY, "end", mono=True, ls=0.8)
    cols = [t["cyan"], t["teal"], t["amber"], t["accent"]]
    # flow the chips; fall back to tighter rows when more than two lines are needed
    widths = [round(len(s) * 6.3 + 30) for s in skills]
    rows, cur, cx = [], [], 20
    for i, w in enumerate(widths):
        if cur and cx + w > 612:
            rows.append(cur)
            cur, cx = [], 20
        cur.append(i)
        cx += w + 7
    rows.append(cur)
    ch, pitch, y0 = (25, 32, 74) if len(rows) <= 2 else (22, 27, 68)
    for r_i, row in enumerate(rows):
        x, y = 20, y0 + r_i * pitch
        for i in row:
            w = widths[i]
            body += (f'<polygon points="{chamfer(x, y, w, ch, 5)}" fill="{t["paper"]}" '
                     f'stroke="{t["border"]}" stroke-width="1"/>')
            body += f'<rect x="{x + 8}" y="{y + ch / 2 - 2.5:.1f}" width="5" height="5" fill="{cols[i % 4]}"/>'
            body += text(x + 18, y + ch / 2 + 3.8, skills[i], 10.5, t["deep"], 500, mono=True)
            x += w + 7
    return doc(W, H, defs, body, k.get("title", "Skill dock"))


# ---------------------------------------------------------------- radar -----------------------

def radar(cfg, d, t):
    W, H = 418, 160
    k = cfg["radar"]
    uid = _uid("radar", t)
    defs, body = frame(W, H, t, uid)
    body += header(W, k.get("tag", "ABILITY RADAR"), k.get("right", "ENGINEER SPEC"), t)
    axes = k["axes"][:6]
    n = len(axes)
    cx, cy, R = 98, 95, 40
    for f, sw, dash in ((0.35, 0.7, ' stroke-dasharray="2 2"'), (0.68, 0.7, ' stroke-dasharray="2 2"'), (1.0, 1.1, "")):
        pts = " ".join("%.1f,%.1f" % polar(cx, cy, R * f, -90 + i * 360 / n) for i in range(n))
        body += f'<polygon points="{pts}" fill="none" stroke="{t["grid"]}" stroke-width="{sw}"{dash}/>'
    for i in range(n):
        x, y = polar(cx, cy, R, -90 + i * 360 / n)
        body += f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{t["grid"]}" stroke-width="0.7"/>'
    pts, dots = [], ""
    for i, a in enumerate(axes):
        ang = -90 + i * 360 / n
        x, y = polar(cx, cy, R * a["value"] / 100, ang)
        pts.append(f"{x:.1f},{y:.1f}")
        dots += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="{t["cyan"] if i % 2 else t["accent"]}" '
                 f'stroke="{t["paper"]}" stroke-width="0.9"/>')
        lx, ly = polar(cx, cy, R + 13, ang)
        body += text(f"{lx:.1f}", f"{ly + 3:.1f}", a["label"], 8.2, t["ink2"], 700, "middle", mono=True)
    defs += css(f".rpoly-{uid}{{animation:rpls-{uid} 4.2s ease-in-out infinite}}"
                f"@keyframes rpls-{uid}{{0%,100%{{fill-opacity:.2}}50%{{fill-opacity:.36}}}}")
    body += (f'<polygon class="rpoly-{uid}" points="{" ".join(pts)}" fill="{t["accent"]}" fill-opacity="0.2" stroke="{t["accent"]}" '
             f'stroke-width="1.6" stroke-linejoin="round"/>' + dots)
    avg = round(sum(a["value"] for a in axes) / n)
    body += text(186, 58, f"AVG {avg}/100", 14, t["deep"], 700)
    body += text(398, 57, k.get("matrix", "HEX MATRIX"), 8.6, t["accent"], 700, "end", mono=True)
    body += f'<line x1="186" y1="63" x2="398" y2="63" stroke="{t["grid"]}" stroke-width="0.8"/>'
    cols = [t["accent"], t["cyan"], t["teal"], t["amber"], t["accent"], t["cyan"]]
    for i, a in enumerate(axes):
        x0, y0 = 186 + (i % 2) * 111, 74 + (i // 2) * 25
        body += text(x0, y0, a["label"], 8.6, t["deep"], 700, mono=True)
        body += text(x0 + 97, y0, a["value"], 8.4, t["muted"], BODY, "end", mono=True)
        body += (f'<rect x="{x0}" y="{y0 + 4}" width="97" height="5" fill="{t["panel"]}"/>'
                 f'<rect x="{x0}" y="{y0 + 4}" width="{97 * a["value"] / 100:.0f}" height="5" fill="{cols[i % 6]}"/>')
    return doc(W, H, defs, body, k.get("tag", "Radar"))


# ---------------------------------------------------------------- coding rhythm ---------------

def rhythm(cfg, d, t):
    W, H = 418, 160
    k = cfg.get("rhythm", {})
    uid = _uid("rhythm", t)
    defs, body = frame(W, H, t, uid)
    tzn = cfg.get("tz")
    hist = D.hour_histogram(d["commit_times"], tzn)
    total = sum(hist) or 1
    peak = max(range(24), key=lambda i: hist[i])
    try:
        off = datetime.now(ZoneInfo(tzn)).utcoffset().total_seconds() / 3600 if tzn else 0
    except Exception:
        off = 0
    utc = "UTC" + ("%+d" % off if off else "+0")
    body += header(W, k.get("tag", "CODING RHYTHM"), f"{utc} \u00b7 PEAK {peak:02d}:00", t)
    body += text(20, 58, k.get("title", "Commit Cadence"), 14.5, t["deep"], HEAD)
    badge = k.get("badge") or ("MORNING CODER" if 6 <= peak < 12 else "AFTERNOON CODER" if 12 <= peak < 18
                                else "EVENING CODER" if 18 <= peak < 24 else "NIGHT OWL")
    bw = max(89, round(len(badge) * 6.2 + 20))
    body += (f'<rect x="{398 - bw}" y="45" width="{bw}" height="18" fill="{t["accent"]}"/>'
             + text(398 - bw / 2, 57, badge, 9, t["tag_text"], 700, "middle", mono=True, ls=0.5))
    order = [(6 + i) % 24 for i in range(24)]
    mx = max(hist) or 1
    for i, hr in enumerate(order):
        bh = max(4, 50 * hist[hr] / mx)
        col = t["accent"] if hr == peak else t["cyan"] if hist[hr] >= 0.6 * mx else t["soft"]
        body += f'<rect x="{21.5 + i * 15.75:.1f}" y="{122 - bh:.1f}" width="12.8" height="{bh:.1f}" fill="{col}"/>'
    body += f'<line x1="20" y1="123.5" x2="398" y2="123.5" stroke="{t["border"]}" stroke-width="1"/>'
    for g, (lab, hrs) in enumerate((("06\u201312", range(6, 12)), ("12\u201318", range(12, 18)),
                                    ("18\u201324", range(18, 24)), ("00\u201306", range(0, 6)))):
        pct = round(100 * sum(hist[h_] for h_ in hrs) / total)
        gx = 20 + g * 94.5
        body += text(gx, 139, lab, 9, t["muted"], BODY, mono=True)
        body += text(gx + 36, 139, f"{pct}%", 9, t["deep"], 700, mono=True)
    return doc(W, H, defs, body, "Commit cadence")


# ---------------------------------------------------------------- streak ----------------------

FLAME = ["...c...", "..ccc..", ".ccbcc.", "ccbbbcc", "cbbabbc", "cbaaabc", ".cbbbc.", "..ccc.."]


def streak(cfg, d, t):
    W, H = 204, 160
    uid = _uid("streak", t)
    defs, body = frame(W, H, t, uid)
    cur, best, last = D.streaks(d["weeks"])
    body += header(W, "STREAK", "LIVE" if cur else "IDLE", t)
    defs += css(f".flm-{uid}{{animation:flm-{uid} 1.9s ease-in-out infinite}}"
                f"@keyframes flm-{uid}{{0%,100%{{transform:translate(38px,52px) scaleY(1)}}"
                f"50%{{transform:translate(38px,51px) scaleY(1.04)}}}}")
    body += (f'<g class="flm-{uid}" transform="translate(38 52)">'
             + pixels(FLAME, {"c": t["cyan"], "b": t["accent"], "a": t["amber"]}, 0, 0, 4) + '</g>')
    body += text(76, 80, cur, 28, t["deep"], 700) + text(76 + tw(cur, 28, bold=True) + 3, 80, "d", 11, t["accent"], 700, mono=True)
    body += text(76, 95, f"BEST {best}d", 8.8, t["muted"], BODY, mono=True)
    body += text(20, 123, "LAST 14 DAYS", 8.2, t["muted"], BODY, mono=True)
    for i, day in enumerate(last):
        c = day["count"]
        col = t["soft"] if c == 0 else t["teal"] if c <= 2 else t["cyan"] if c <= 5 else t["accent"]
        body += f'<rect x="{20 + i * 11}" y="128" width="8" height="7" fill="{col}"/>'
    return doc(W, H, defs, body, "Commit streak")


# ---------------------------------------------------------------- mini tile -------------------

SCENES = {"coffee": ("BREW", "HOT"), "rain": ("RAIN", "SKY"), "sun": ("SUN", "CLEAR"),
          "moon": ("NIGHT", "QUIET"), "code": ("BUILD", "LIVE")}


def tile(cfg, d, t):
    W, H = 204, 160
    k = cfg["tile"]
    uid = _uid("tile", t)
    defs, body = frame(W, H, t, uid)
    scene = k.get("scene", "coffee")
    ltag, rtxt = SCENES.get(scene, ("TILE", ""))
    body += header(W, k.get("tag", ltag), k.get("right", rtxt), t)
    bx, by, bw, bh = 14, 45, 176, 75
    body += f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1"/>'
    cx = bx + bw / 2
    pal = {"m": t["deep"] if t["name"] == "light" else t["ink2"], "a": t["amber"], "s": t["muted"],
           "c": t["cyan"], "b": t["accent"], "w": t["paper"]}
    if scene == "coffee":
        mug = ["..s..s....", "...s..s...", ".mmmmmm...", ".maaaamm..", ".maaaam.m.", ".maaaam.m.", ".maaaammm.", "..mmmm...."]
        body += pixels(mug, pal, cx - 26, by + 24, 5)
        body += (f'<rect x="{cx - 11}" y="{by + 10}" width="3" height="3" fill="{t["muted"]}">'
                 f'<animate attributeName="y" values="{by + 20};{by + 6}" dur="2.4s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0.9;0" dur="2.4s" repeatCount="indefinite"/></rect>')
    elif scene == "rain":
        cloud = [".....mmmmmm....", "..mmmmmmmmmmm..", ".mmmmmmmmmmmmm.", ".mmmmmmmmmmmmm."]
        body += pixels(cloud, pal, cx - 30, by + 8, 4)
    elif scene == "sun":
        sun = ["...aaaa...", "..aaaaaa..", ".aaaaaaaa.", ".aaaaaaaa.", "..aaaaaa..", "...aaaa..."]
        body += pixels(sun, pal, cx - 20, by + 20, 4)
    elif scene == "moon":
        moon = ["..mmmm..", ".mm.....", "mm......", "mm......", ".mm.....", "..mmmm.."]
        body += pixels(moon, {"m": t["accent"]}, cx - 20, by + 20, 5)
    else:
        body += text(cx, by + 46, "</>", 28, t["accent"], 700, "middle", mono=True)
    weather = k.get("weather", "rain" if scene == "rain" else "none")
    if weather in ("rain", "snow"):
        for i in range(6):
            x = bx + 22 + i * 27
            if weather == "rain":
                if i == 0:
                    defs += css(f".drp-{uid}{{animation:drp-{uid} 1.45s linear infinite}}"
                                f"@keyframes drp-{uid}{{0%{{transform:translate(0,-4px);opacity:0}}30%{{opacity:1}}"
                                f"100%{{transform:translate(-7px,28px);opacity:0}}}}")
                body += (f'<line class="drp-{uid}" style="animation-delay:{i * 0.22:.2f}s" x1="{x}" y1="{by + 28}" '
                         f'x2="{x - 4}" y2="{by + 38}" stroke="{t["cyan"] if i % 2 else t["accent"]}" stroke-width="1.9"/>')
            else:
                body += (f'<rect x="{x}" y="{by + 6}" width="3" height="3" fill="{t["ink2"]}" opacity="0.8">'
                         f'<animateTransform attributeName="transform" type="translate" values="0 0;{(-1) ** i * 5} 62" dur="{3 + i * 0.35:.2f}s" repeatCount="indefinite"/></rect>')
    body += text(102, 137, k.get("title", "Ship Small"), 13, t["deep"], HEAD, "middle")
    body += text(102, 150, k.get("subtitle", ""), 8.8, t["muted"], BODY, "middle", mono=True, ls=0.4)
    return doc(W, H, defs, body, k.get("title", "Tile"))


# ---------------------------------------------------------------- sticker ---------------------

ROBOT = [".....cc.....", ".....dd.....", ".dddddddddd.", ".dwwwwwwwwd.", ".dwkkwwkkwd.",
         ".dwkkwwkkwd.", ".dwwwwwwwwd.", ".dwppppppwd.", ".dddddddddd.", "..dd....dd.."]


RUNNER = ["..c....c..", ".dddddddd.", ".dwkwwkwd.", ".dwwwwwwd.", ".dwppppwd.", ".dddddddd.", "..dd..dd.."]
ROBOT_BLINK = list(ROBOT)
ROBOT_BLINK[4] = ".dwwwwwwwwd."


def robot_pal(t):
    return {"c": t["cyan"], "d": t["deep"] if t["name"] == "light" else t["ink2"],
            "w": t["paper"] if t["name"] == "light" else "#DCEBFA", "k": t["accent"], "p": t["amber"]}


def sticker(cfg, d, t):
    W, H = 204, 160
    k = cfg["sticker"]
    uid = _uid("sticker", t)
    defs, body = frame(W, H, t, uid)
    body += header(W, k.get("tag", "CHARM"), k.get("right", "PEEKER"), t)
    body += (f'<polygon points="{chamfer(38, 47, 130, 90, 8)}" fill="{t["paper"]}" fill-opacity="0.96" '
             f'stroke="{t["border"]}" stroke-width="1.2"/>'
             f'<polygon points="{chamfer(41, 50, 124, 84, 6)}" fill="none" stroke="{t["grid"]}" '
             f'stroke-dasharray="2 2" stroke-width="0.7"/>')
    defs += css(f".stkbob-{uid}{{animation:bob-{uid} 2.8s ease-in-out infinite}}"
                f"@keyframes bob-{uid}{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-2px)}}}}"
                f".stka-{uid}{{animation:sa-{uid} 3.8s steps(1,end) infinite}}"
                f"@keyframes sa-{uid}{{0%,82%,100%{{opacity:1}}83%,99%{{opacity:0}}}}"
                f".stkb-{uid}{{opacity:0;animation:sb-{uid} 3.8s steps(1,end) infinite}}"
                f"@keyframes sb-{uid}{{0%,82%,100%{{opacity:0}}83%,99%{{opacity:1}}}}")
    body += (f'<g class="stkbob-{uid}"><g class="stka-{uid}">{pixels(ROBOT, robot_pal(t), 79, 58, 4)}</g>'
             f'<g class="stkb-{uid}">{pixels(ROBOT_BLINK, robot_pal(t), 79, 58, 4)}</g></g>')
    body += f'<rect x="54" y="104" width="98" height="14" fill="{t["accent"]}"/>'
    body += text(103, 114, k.get("label", "FRONTEND"), 9, t["tag_text"], 700, "middle", mono=True, ls=0.6)
    body += text(103, 129, k.get("caption", "BUILDING \u00b7 LIVE"), 8, t["muted"], BODY, "middle", mono=True)
    return doc(W, H, defs, body, "Sticker")


# ---------------------------------------------------------------- skyline ---------------------

# 3D skyline geometry: week step (+13.8, +5.6), day step (-11.5, +6.2); cube top 12.2 x 5.2.
SKY_H = (4.6, 16.6, 24.6, 32.6, 40.6)


def skyline(cfg, d, t):
    W, H = 632, 160
    uid = _uid("skyline", t)
    defs, body = frame(W, H, t, uid)
    weeks = d["weeks"][-18:]
    year_total = sum(_days(d["weeks"]))
    body += header(W, "3D SKYLINE", f"@{d['login']} \u00b7 {year_total:,} CONTRIBUTIONS", t)
    counts = _days(weeks)
    mx = max(counts + [1])
    nz = sorted(c for c in counts if c > 0) or [1]
    qs = [nz[min(len(nz) - 1, int(len(nz) * f))] for f in (0.25, 0.5, 0.75)]
    cubes = []
    for wi, w in enumerate(weeks):
        for di, day in enumerate(w):
            c = day["count"]
            lvl = 0 if c == 0 else 1 + sum(c > q for q in qs)
            cx = 241.0 + wi * 13.8 - di * 11.5
            by = 78.6 + wi * 5.6 + di * 6.2
            cubes.append((by, cx, lvl))
    f = lambda pts: " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    sk = ""
    for by, cx, lvl in sorted(cubes):
        h = SKY_H[lvl]
        col = t["levels"][lvl]
        ty = by - h
        left = [(cx - 6.1, ty), (cx, ty + 2.6), (cx, by + 2.6), (cx - 6.1, by)]
        right = [(cx, ty + 2.6), (cx + 6.1, ty), (cx + 6.1, by), (cx, by + 2.6)]
        top = [(cx, ty - 2.6), (cx + 6.1, ty), (cx, ty + 2.6), (cx - 6.1, ty)]
        sk += (f'<polygon points="{f(left)}" fill="{shade(col, t["side"][0])}"/>'
               f'<polygon points="{f(right)}" fill="{shade(col, t["side"][1])}"/>'
               f'<polygon points="{f(top)}" fill="{col}"/>')
    body += f"<g>{sk}</g>"
    body += f'<rect x="20" y="133" width="6" height="6" fill="{t["accent"]}"/>'
    body += text(31, 140, f"ISOMETRIC {len(weeks)}W \u00d7 7D \u00b7 PEAK {mx}/DAY", 8.6, t["muted"], 500, mono=True)
    body += text(612, 140, "LIVE FROM GITHUB", 8.6, t["muted"], BODY, "end", mono=True)
    return doc(W, H, defs, body, "Contribution skyline")


# ---------------------------------------------------------------- runway ----------------------

def runway(cfg, d, t):
    W, H = 846, 48
    k = cfg["runway"]
    uid = _uid("runway", t)
    defs, body = frame(W, H, t, uid, inner=False, sw=1.1)
    body += f'<polygon points="{chamfer(8, 10, 76, 28, 5)}" fill="{t["accent"]}"/>'
    body += text(46, 27.5, k.get("tag", "PATROL"), 9.5, t["tag_text"], 700, "middle", mono=True, ls=0.7)
    body += dashed(90, 632, 36.5, t, "4 3", 1.2)
    for x, c in ((209, t["cyan"]), (372, t["accent"]), (534, t["cyan"])):
        body += (f'<rect x="{x}" y="22" width="2" height="14" fill="{t["border"]}"/>'
                 f'<rect x="{x + 2}" y="22" width="7" height="5" fill="{c}"/>')
    defs += css(f".rwalk-{uid}{{animation:rwalk-{uid} 16s ease-in-out infinite}}"
                f"@keyframes rwalk-{uid}{{0%,100%{{transform:translateX(0)}}50%{{transform:translateX(494px)}}}}"
                f".rhop-{uid}{{animation:rhop-{uid} .7s steps(2,end) infinite}}"
                f"@keyframes rhop-{uid}{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-3px)}}}}")
    body += (f'<g class="rwalk-{uid}"><g class="rhop-{uid}"><g transform="translate(98 14)">'
             f'{pixels(RUNNER, robot_pal(t), 0, 0, 3)}</g></g></g>')
    body += f'<line x1="640" y1="11" x2="640" y2="37" stroke="{t["grid"]}" stroke-width="1"/>'
    body += text(828, 27.5, fit(k.get("text", ""), 176, 9.5, mono=True, ls=0.4), 9.5, t["muted"], BODY, "end", mono=True, ls=0.4)
    return doc(W, H, defs, body, k.get("text", "Runway"))


# ---------------------------------------------------------------- space shooter (animated) -----

def activity(cfg, d, t):
    W, H = 846, 204
    uid = _uid("activity", t)
    defs, body = frame(W, H, t, uid)
    weeks = d["weeks"][-52:]
    total = sum(_days(weeks))
    body += header(W, "SPACE SHOOTER", f"@{d['login']} \u00b7 {total:,} CONTRIBUTIONS", t)
    n = len(weeks)
    px, py, cw, chh, gx, gy = 14.2, 11, 10, 9, 62, 46
    step = 0.5
    T = n * step
    for lab, row in (("MON", 1), ("WED", 3), ("FRI", 5)):
        body += text(54, gy + row * py + 7.5, lab, 8, t["muted"], BODY, "end", mono=True)
    mx = max(_days(weeks) + [1])
    targets = 0
    for wi, w in enumerate(weeks):
        for di, day in enumerate(w):
            c = day["count"]
            lvl = 0 if c == 0 else min(4, 1 + int(3.999 * c / mx))
            x, y = gx + wi * px, gy + di * py
            if c > 0:
                targets += 1
                tc = wi * step
                kt = [0, tc / T, min(0.999, (tc + 0.12) / T), 0.985, 1]
                anim = (f'<animate attributeName="opacity" values="1;1;0.15;0.15;1" '
                        f'keyTimes="{";".join(f"{v:.4f}" for v in kt)}" dur="{T}s" repeatCount="indefinite"/>')
                body += f'<rect x="{x:.1f}" y="{y}" width="{cw}" height="{chh}" fill="{t["levels"][lvl]}">{anim}</rect>'
            else:
                body += f'<rect x="{x:.1f}" y="{y}" width="{cw}" height="{chh}" fill="{t["levels"][0]}"/>'
    # ship + laser
    sy = 166
    mid = cw / 2
    kts = ";".join(f"{i / n:.4f}" for i in range(n))
    ship = (f'<polygon points="0,-13 6,-3 14,6 6,6 4,10 -4,10 -6,6 -14,6 -6,-3" fill="{t["bg"]}" '
            f'stroke="{t["accent"]}" stroke-width="1.4" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="-1" r="2.2" fill="none" stroke="{t["accent"]}" stroke-width="1"/>')
    body += dashed(gx, gx + (n - 1) * px + cw, 143, t, "6 3 2 3", 1)
    body += (f'<g><animateTransform attributeName="transform" type="translate" calcMode="discrete" '
             f'values="{";".join(f"{gx + i * px + mid:.1f} {sy}" for i in range(n))}" keyTimes="{kts}" dur="{T}s" repeatCount="indefinite"/>{ship}</g>')
    body += (f'<rect width="2" height="9" fill="{t["cyan"]}" y="0">'
             f'<animateTransform attributeName="transform" type="translate" calcMode="discrete" '
             f'values="{";".join(f"{gx + i * px + mid - 1:.1f} 0" for i in range(n))}" keyTimes="{kts}" dur="{T}s" repeatCount="indefinite"/>'
             f'<animate attributeName="y" values="{sy - 14};{gy + 4}" dur="{step}s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="1;0.2" dur="{step}s" repeatCount="indefinite"/></rect>')
    body += f'<rect x="20" y="178" width="6" height="6" fill="{t["accent"]}"/>'
    body += text(32, 184, f"LIVE FROM GITHUB \u00b7 {targets} TARGETS", 8.6, t["muted"], 500, mono=True)
    lx = W - 24 - 24
    body += text(lx + 4, 184, "MORE", 8, t["muted"], BODY, mono=True)
    for i, col in enumerate(t["levels"]):
        body += f'<rect x="{lx - 66 + i * 12}" y="177" width="9" height="8" fill="{col}"/>'
    body += text(lx - 72, 184, "LESS", 8, t["muted"], BODY, "end", mono=True)
    return doc(W, H, defs, body, "Contribution space shooter")
