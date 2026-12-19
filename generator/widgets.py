"""All widgets. Each takes (cfg, data, theme) and returns one SVG document string."""
import math
from datetime import datetime
from zoneinfo import ZoneInfo

from . import data as D
from .svg import (chip, crosshair, dashed, doc, esc, fit, frame, header, pixels, polar,
                  shade, tag, tag_auto, text, tw, wrap)


def _rgb(hex_color):
    h = hex_color.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def _uid(name, t):
    return f"{name}-{t['name']}"


# ---------------------------------------------------------------- hero ------------------------

def hero(cfg, d, t):
    W, H = 846, 300
    uid = _uid("hero", t)
    h = cfg["hero"]
    defs, body = frame(W, H, t, uid, inner=False, grid_op=0.5)
    year = datetime.now().year
    login = d["login"]
    bio = h.get("bio") or d["bio"] or ""

    # duotone avatar
    lo, hi = _rgb(t["ink"] if t["name"] == "dark" else "#143D80"), _rgb("#E8F1FB" if t["name"] == "light" else "#9CCBFA")
    if t["name"] == "dark":
        lo = _rgb("#0A1E38")
    tv = lambda i: f'{lo[i]:.3f} {hi[i]:.3f}'
    defs += (f'<filter id="duo-{uid}" color-interpolation-filters="sRGB">'
             '<feColorMatrix type="matrix" values="0.33 0.33 0.33 0 0 0.33 0.33 0.33 0 0 0.33 0.33 0.33 0 0 0 0 0 1 0"/>'
             f'<feComponentTransfer><feFuncR type="table" tableValues="{tv(0)}"/>'
             f'<feFuncG type="table" tableValues="{tv(1)}"/><feFuncB type="table" tableValues="{tv(2)}"/>'
             '</feComponentTransfer></filter>'
             f'<clipPath id="clip-{uid}"><circle cx="744" cy="138" r="44"/></clipPath>')

    # header strip
    body += (f'<line x1="0" y1="34" x2="{W}" y2="34" stroke="{t["border"]}" stroke-width="1.2"/>')
    body += text(30, 22, f"DWG NO. GH-{login.upper()} \u00b7 REV {year} \u00b7 SCALE 1:1", 11.5,
                 t["muted"], 700, mono=True, ls=1)
    url = f"github.com/{login}"
    body += text(W - 30, 22, url, 11.5, t["ink"], 700, "end", mono=True)
    body += f'<rect x="{W - 30 - tw(url, 11.5, mono=True) - 14}" y="14" width="8" height="8" fill="{t["teal"]}"/>'
    body += crosshair(14, 14, t, 4) + crosshair(14, H - 14, t, 4)

    # title block
    body += text(30, 64, h.get("kicker", "SPECIFICATION // DEVELOPER IDENTITY"), 11.5, t["accent"], 800, mono=True, ls=1.6)
    body += dashed(30, 440, 74, t)
    title = h.get("title", login.upper())
    body += text(33, 119, title, 46, t["soft"], 900, extra='letter-spacing="-1"')
    body += text(30, 116, title, 46, t["ink"], 900, extra='letter-spacing="-1"')
    body += text(30, 144, fit(bio, 625, 15, bold=True), 15, t["ink2"], 600)

    # note bar (chamfered)
    nx, ny, nh = 30, 160, 34
    label = h.get("note_label", "NOTE 01:")
    note = h.get("note", "")
    inner_w = 540
    note_txt = fit(note, inner_w - tw(label, 13, mono=True) - 28, 13, mono=True)
    nw = round(18 + tw(label, 13, mono=True) + 10 + tw(note_txt, 13, mono=True) + 18)
    c = 10
    pts = f"{nx + c},{ny} {nx + nw},{ny} {nx + nw},{ny + nh - c} {nx + nw - c},{ny + nh} {nx},{ny + nh} {nx},{ny + c}"
    body += f'<polygon points="{pts}" fill="{t["paper"]}" stroke="{t["border"]}" stroke-width="1.5"/>'
    body += text(nx + 18, ny + 22, label, 13, t["accent"], 800, mono=True)
    body += text(nx + 18 + tw(label, 13, mono=True) + 10, ny + 22, note_txt, 13, t["ink"], 500, mono=True)

    # avatar medallion
    cx, cy = 744, 138
    body += text(W - 30, 58, h.get("fig", "FIG 1.0 \u00b7 ISO CORE"), 11, t["muted"], 500, "end", mono=True, ls=0.8)
    body += (f'<line x1="{cx - 92}" y1="{cy}" x2="{cx + 92}" y2="{cy}" stroke="{t["soft"]}" stroke-width="1" opacity="0.7"/>'
             f'<line x1="{cx}" y1="{cy - 92}" x2="{cx}" y2="{cy + 92}" stroke="{t["soft"]}" stroke-width="1" opacity="0.7"/>'
             f'<circle cx="{cx}" cy="{cy}" r="70" fill="none" stroke="{t["soft"]}" stroke-width="1.2" stroke-dasharray="4 4"/>')
    x1, y1 = polar(cx, cy, 63, -90)
    x2, y2 = polar(cx, cy, 63, 12)
    body += (f'<path d="M {x1:.1f} {y1:.1f} A 63 63 0 0 1 {x2:.1f} {y2:.1f}" fill="none" '
             f'stroke="{t["accent"]}" stroke-width="3" stroke-linecap="round"/>'
             f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="4.5" fill="{t["accent"]}"/>')
    body += (f'<circle cx="{cx}" cy="{cy}" r="46" fill="{t["panel"]}"/>'
             f'<image href="{d["avatar"]}" x="{cx - 44}" y="{cy - 44}" width="88" height="88" '
             f'clip-path="url(#clip-{uid})" filter="url(#duo-{uid})" preserveAspectRatio="xMidYMid slice"/>'
             f'<circle cx="{cx}" cy="{cy}" r="44" fill="none" stroke="{t["muted"]}" stroke-width="1.5"/>')

    # facts row
    body += f'<line x1="0" y1="216" x2="{W}" y2="216" stroke="{t["border"]}" stroke-width="1.5"/>'
    for x in (211.5, 423):
        body += f'<line x1="{x}" y1="216" x2="{x}" y2="{H - 1}" stroke="{t["muted"]}" stroke-width="1.2"/>'

    def cell(x, label_, value_svg):
        return text(x, 244, label_, 10.5, t["muted"], 500, mono=True, ls=0.9) + value_svg

    body += cell(28, "AUTHOR / HANDLE",
                 text(28, 273, fit(h.get("author", d["name"]), 172, 17, bold=True), 17, t["ink"], 800))
    cnt = str(d["public_repos"])
    body += cell(239, "PUBLIC REPOSITORIES",
                 text(239, 274, cnt, 20, t["accent"], 800, mono=True)
                 + text(239 + tw(cnt, 20, mono=True) + 8, 274, "REPOS", 13, t["ink"], 800, mono=True))
    # primary stack takes the space the stars/followers cell used to occupy
    stack, shown = h.get("primary_stack", []), ""
    for item in stack:
        trial = (shown + " \u00b7 " + item) if shown else item
        if tw(trial, 12.5, mono=True) > 388:
            break
        shown = trial
    body += cell(439, h.get("stack_label", "PRIMARY STACK"), text(439, 273, shown, 12.5, t["ink"], 800, mono=True))
    return doc(W, H, defs, body, f"{login} \u2014 profile")


# ---------------------------------------------------------------- section header --------------

def head(cfg, d, t, key):
    W, H = 846, 36
    s = cfg["sections"][key]
    out = (f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" fill="{t["bg"]}" '
           f'stroke="{t["border"]}" stroke-width="1.5"/>')
    tg, w = tag_auto(10, 7, s["tag"], t, 11, 22, 10)
    out += tg + text(10 + w + 14, 22.5, s["title"], 12, t["ink"], 800, mono=True, ls=1.4)
    out += text(W - 14, 22.5, s.get("right", ""), 11, t["muted"], 500, "end", mono=True, ls=0.8)
    return doc(W, H, "", out, s["title"])


# ---------------------------------------------------------------- repo card -------------------

def card(cfg, d, t, i):
    W, H = 417, 198
    r = cfg["repos"][i]
    info = d["repos"].get(r["name"], {})
    uid = _uid(f"card{i}", t)
    defs, body = frame(W, H, t, uid, inner=False, grid_op=0.32)
    tg = tag(14, 12, 74, 24, f"DWG-{i + 1:02d}", t, 12.5)
    link = info.get("homepage") or info.get("url") or f"https://github.com/{d['login']}/{r['name']}"
    link = link.replace("https://", "").replace("http://", "").rstrip("/")
    body += tg + text(W - 14, 29, fit(link + " \u2197", 250, 11, mono=True), 11, t["muted"], 500, "end", mono=True)
    body += text(16, 72, r.get("title", r["name"]), 25, t["ink"], 900, extra='letter-spacing="-0.5"')
    desc = r.get("desc") or info.get("description", "")
    for k, line in enumerate(wrap(desc, 292, 13.5, 3, bold=False)):
        body += text(16, 98 + k * 19, line, 13.5, t["ink2"], 500)
    # emblem
    ex, ey = 330, 56
    body += (f'<rect x="{ex}" y="{ey}" width="72" height="64" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.5"/>'
             f'<circle cx="{ex + 36}" cy="{ey + 32}" r="20" fill="none" stroke="{t["accent"]}" stroke-width="1.6"/>'
             f'<rect x="{ex + 26}" y="{ey + 22}" width="20" height="20" fill="none" stroke="{t["ink"]}" stroke-width="1.1" stroke-dasharray="2 2"/>'
             f'<circle cx="{ex + 36}" cy="{ey + 32}" r="4" fill="{t["accent"]}"/>')
    body += dashed(16, W - 16, 150, t)
    foot = r.get("footer") or (
        f"{info.get('language') or 'Code'} \u00b7 \u2605 {info.get('stars', 0)} \u00b7 Forks {info.get('forks', 0)} \u00b7 OSS")
    body += text(16, 175, fit(foot, W - 32, 12, mono=True), 12, t["muted"], 500, mono=True)
    return doc(W, H, defs, body, r["name"])


# ---------------------------------------------------------------- manifesto -------------------

def quote(cfg, d, t):
    W, H = 632, 160
    q = cfg["manifesto"]
    uid = _uid("quote", t)
    defs, body = frame(W, H, t, uid)
    body += header(W, q.get("tag", "MANIFESTO"), q.get("right", "NOTE // 01"), t)
    body += f'<rect x="20" y="54" width="4" height="86" fill="{t["accent"]}"/>'
    lines = wrap(q["text"], 560, 18, 3, bold=True)
    for k, line in enumerate(lines):
        body += text(38, 72 + k * 23, line, 18, t["ink"], 800)
    body += text(38, 134, q.get("attribution", "\u2014 ENGINEERING NOTE \u00b7 2026"), 11.5, t["muted"], 500, mono=True, ls=0.6)
    return doc(W, H, defs, body, q["text"])


# ---------------------------------------------------------------- skill dock ------------------

def dock(cfg, d, t):
    W, H = 632, 160
    k = cfg["dock"]
    uid = _uid("dock", t)
    defs, body = frame(W, H, t, uid)
    skills = k["skills"]
    body += header(W, k.get("tag", "SKILL DOCK"), f"{len(skills):02d} MODULES", t)
    body += text(18, 62, k.get("title", "Core Stack & Daily Toolchain"), 17, t["ink"], 800)
    body += text(W - 18, 60, k.get("right", "PRODUCTION STACK"), 11.5, t["muted"], 500, "end", mono=True, ls=0.8)
    cols = [t["accent"], t["cyan"], t["teal"], t["amber"]]
    x, y = 18, 72
    for i, s in enumerate(skills):
        w = round(31 + tw(s, 12, mono=True, bold=True))
        if x + w > W - 18:
            x, y = 18, y + 26
        body += chip(x, y, w, 21, t)
        body += f'<rect x="{x + 9}" y="{y + 8}" width="5" height="5" fill="{cols[i % 4]}"/>'
        body += text(x + 20, y + 14.5, s, 12, t["ink"], 800, mono=True)
        x += w + 8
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
    cx, cy, R = 92, 98, 31
    for f in (1.0, 0.66, 0.33):
        pts = " ".join("%.1f,%.1f" % polar(cx, cy, R * f, -90 + i * 360 / n) for i in range(n))
        body += (f'<polygon points="{pts}" fill="none" stroke="{t["grid"]}" stroke-width="{1.6 if f == 1 else 1}" '
                 f'{"" if f == 1 else "stroke-dasharray=\"3 3\""}/>')
    for i in range(n):
        x, y = polar(cx, cy, R, -90 + i * 360 / n)
        body += f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{t["grid"]}" stroke-width="1"/>'
    pts, dots = [], ""
    cols = [t["accent"], t["cyan"], t["teal"], t["accent"], t["amber"], t["cyan"]]
    for i, a in enumerate(axes):
        ang = -90 + i * 360 / n
        x, y = polar(cx, cy, R * a["value"] / 100, ang)
        pts.append(f"{x:.1f},{y:.1f}")
        dots += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.4" fill="{t["cyan"] if i % 2 else t["accent"]}" stroke="{t["paper"]}" stroke-width="1.2"/>'
        lx, ly = polar(cx, cy, R + 13, ang)
        anchor = "middle" if abs(lx - cx) < 6 else ("start" if lx > cx else "end")
        body += text(f"{lx:.1f}", f"{ly + 3.5:.1f}", a["label"], 10.5, t["ink2"], 800, anchor, mono=True)
    body += (f'<polygon points="{" ".join(pts)}" fill="{t["accent"]}" fill-opacity="0.22" stroke="{t["accent"]}" '
             f'stroke-width="2" stroke-linejoin="round"/>' + dots)
    avg = round(sum(a["value"] for a in axes) / n)
    body += text(170, 73, f"AVG {avg}/100", 21, t["ink"], 900)
    body += text(W - 18, 71, k.get("matrix", "HEX MATRIX"), 11, t["accent"], 800, "end", mono=True, ls=0.6)
    body += f'<line x1="170" y1="79" x2="{W - 18}" y2="79" stroke="{t["grid"]}" stroke-width="1.5"/>'
    for i, a in enumerate(axes):
        x0, y0 = 170 + (i % 2) * 124, 94 + (i // 2) * 20
        body += text(x0, y0, a["label"], 11.5, t["ink"], 800, mono=True)
        body += text(x0 + 112, y0, a["value"], 11, t["muted"], 500, "end", mono=True)
        body += (f'<rect x="{x0}" y="{y0 + 4}" width="112" height="6" fill="{t["panel"]}"/>'
                 f'<rect x="{x0}" y="{y0 + 4}" width="{112 * a["value"] / 100:.1f}" height="6" fill="{cols[i % 6]}"/>')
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
    body += text(18, 66, k.get("title", "Commit Cadence"), 17, t["ink"], 800)
    badge = k.get("badge") or ("MORNING CODER" if 6 <= peak < 12 else "AFTERNOON CODER" if 12 <= peak < 18
                                else "EVENING CODER" if 18 <= peak < 24 else "NIGHT OWL")
    bw = round(tw(badge, 11.5, mono=True) + 0.7 * len(badge) + 22)
    body += (f'<rect x="{W - 18 - bw}" y="49" width="{bw}" height="22" fill="{t["accent"]}"/>'
             + text(W - 18 - bw / 2, 64, badge, 11.5, t["tag_text"], 800, "middle", mono=True, ls=0.7))
    order = [(6 + i) % 24 for i in range(24)]
    mx = max(hist) or 1
    for i, hr in enumerate(order):
        bh = max(3, 46 * hist[hr] / mx)
        col = t["accent"] if hr == peak else t["cyan"] if hist[hr] >= 0.6 * mx else t["soft"]
        body += f'<rect x="{20 + i * 15.75:.1f}" y="{118 - bh:.1f}" width="12.8" height="{bh:.1f}" fill="{col}"/>'
    body += f'<line x1="20" y1="119.5" x2="{W - 20}" y2="119.5" stroke="{t["ink"]}" stroke-width="1.5"/>'
    for g, (lab, hrs) in enumerate((("06\u201312", range(6, 12)), ("12\u201318", range(12, 18)),
                                    ("18\u201324", range(18, 24)), ("00\u201306", range(0, 6)))):
        pct = round(100 * sum(hist[h_] for h_ in hrs) / total)
        gx = 20 + g * 94.5
        body += text(gx, 138, lab, 10.5, t["muted"], 500, mono=True)
        body += text(gx + 41, 138, f"{pct}%", 10.5, t["ink"], 800, mono=True)
    return doc(W, H, defs, body, "Commit cadence")


# ---------------------------------------------------------------- streak ----------------------

FLAME = ["...c...", "..ccc..", ".ccbcc.", "ccbbbcc", "cbbabbc", "cbaaabc", ".cbbbc.", "..ccc.."]


def streak(cfg, d, t):
    W, H = 204, 160
    uid = _uid("streak", t)
    defs, body = frame(W, H, t, uid)
    cur, best, last = D.streaks(d["weeks"])
    body += header(W, "STREAK", "LIVE" if cur else "IDLE", t)
    body += pixels(FLAME, {"c": t["cyan"], "b": t["accent"], "a": t["amber"]}, 24, 56, 4)
    body += text(64, 92, cur, 38, t["ink"], 900) + text(64 + tw(cur, 38, bold=True) + 3, 92, "d", 13, t["accent"], 800, mono=True)
    body += text(64, 109, f"BEST {best}d", 11.5, t["muted"], 500, mono=True, ls=0.6)
    body += text(20, 128, "LAST 14 DAYS", 10.5, t["muted"], 500, mono=True, ls=0.6)
    for i, day in enumerate(last):
        c = day["count"]
        col = t["soft"] if c == 0 else t["teal"] if c <= 2 else t["cyan"] if c <= 5 else t["accent"]
        body += f'<rect x="{20 + i * 12:.0f}" y="134" width="9" height="9" fill="{col}"/>'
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
    bx, by, bw, bh = 14, 46, 176, 68
    body += (f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.5"/>'
             f'<line x1="{bx}" y1="{by + bh / 2}" x2="{bx + bw}" y2="{by + bh / 2}" stroke="{t["muted"]}" stroke-opacity="0.45"/>'
             f'<line x1="{bx + bw / 2}" y1="{by}" x2="{bx + bw / 2}" y2="{by + bh}" stroke="{t["muted"]}" stroke-opacity="0.45"/>')
    cx = bx + bw / 2
    pal = {"m": t["ink"], "a": t["amber"], "s": t["muted"], "c": t["cyan"], "b": t["accent"], "w": t["paper"]}
    if scene == "coffee":
        mug = ["..s..s....", "...s..s...", ".mmmmmm...", ".maaaamm..", ".maaaam.m.", ".maaaam.m.", ".maaaammm.", "..mmmm...."]
        body += pixels(mug, pal, cx - 20, by + 14, 4)
        body += (f'<g opacity="0.8"><rect x="{cx - 8}" y="{by + 6}" width="3" height="3" fill="{t["muted"]}">'
                 f'<animate attributeName="y" values="{by + 12};{by + 4}" dur="2.4s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0.9;0" dur="2.4s" repeatCount="indefinite"/></rect></g>')
    elif scene == "rain":
        cloud = [".....mmmmmm....", "..mmmmmmmmmmm..", ".mmmmmmmmmmmmm.", ".mmmmmmmmmmmmm."]
        body += pixels(cloud, pal, cx - 30, by + 10, 4)
    elif scene == "sun":
        sun = ["...aaaa...", "..aaaaaa..", ".aaaaaaaa.", ".aaaaaaaa.", "..aaaaaa..", "...aaaa..."]
        body += pixels(sun, pal, cx - 20, by + 16, 4)
    elif scene == "moon":
        moon = ["..mmmm..", ".mm.....", "mm......", "mm......", ".mm.....", "..mmmm.."]
        body += pixels(moon, {"m": t["accent"]}, cx - 14, by + 14, 5)
    else:
        body += text(cx, by + 44, "</>", 30, t["accent"], 800, "middle", mono=True)
    weather = k.get("weather", "rain" if scene == "rain" else "none")
    if weather in ("rain", "snow"):
        for i in range(6):
            x = bx + 22 + i * 27
            if weather == "rain":
                body += (f'<line x1="{x}" y1="{by + 40}" x2="{x - 3}" y2="{by + 48}" stroke="{t["cyan"] if i % 2 else t["accent"]}" stroke-width="2.4">'
                         f'<animateTransform attributeName="transform" type="translate" values="0 -6;0 14" dur="{1.1 + i * 0.07:.2f}s" repeatCount="indefinite"/></line>')
            else:
                body += (f'<rect x="{x}" y="{by + 6}" width="3" height="3" fill="{t["ink2"]}" opacity="0.8">'
                         f'<animateTransform attributeName="transform" type="translate" values="0 0;{(-1) ** i * 5} 56" dur="{3 + i * 0.35:.2f}s" repeatCount="indefinite"/></rect>')
    body += text(W / 2, 132, k.get("title", "Ship Small"), 14.5, t["ink"], 800, "middle")
    body += text(W / 2, 145, k.get("subtitle", ""), 10.5, t["muted"], 500, "middle", mono=True, ls=0.6)
    return doc(W, H, defs, body, k.get("title", "Tile"))


# ---------------------------------------------------------------- sticker ---------------------

ROBOT = [".....cc.....", ".....dd.....", ".dddddddddd.", ".dwwwwwwwwd.", ".dwkkwwkkwd.",
         ".dwkkwwkkwd.", ".dwwwwwwwwd.", ".dwppppppwd.", ".dddddddddd.", "..dd....dd.."]


def robot_pal(t):
    return {"c": t["cyan"], "d": t["ink"], "w": t["paper"], "k": t["accent"], "p": t["amber"]}


def sticker(cfg, d, t):
    W, H = 204, 160
    k = cfg["sticker"]
    uid = _uid("sticker", t)
    defs, body = frame(W, H, t, uid)
    body += header(W, k.get("tag", "CHARM"), k.get("right", "PEEKER"), t)
    x, y, w, h = 34, 44, 136, 98
    c = 9
    pts = f"{x + c},{y} {x + w},{y} {x + w},{y + h - c} {x + w - c},{y + h} {x},{y + h} {x},{y + c}"
    body += f'<polygon points="{pts}" fill="{t["paper"]}" stroke="{t["border"]}" stroke-width="2"/>'
    body += (f'<polygon points="{x + 7 + c},{y + 7} {x + w - 7},{y + 7} {x + w - 7},{y + h - 7 - c} {x + w - 7 - c},{y + h - 7} {x + 7},{y + h - 7} {x + 7},{y + 7 + c}" '
             f'fill="none" stroke="{t["soft"]}" stroke-width="1" stroke-dasharray="3 3"/>')
    body += pixels(ROBOT, robot_pal(t), x + w / 2 - 24, y + 9, 4)
    body += (f'<rect x="{x + 14}" y="{y + 50}" width="{w - 28}" height="2.5" fill="{t["ink"]}"/>'
             f'<rect x="{x + 14}" y="{y + 56}" width="{w - 28}" height="18" fill="{t["accent"]}"/>')
    body += text(x + w / 2, y + 69, k.get("label", "FRONTEND"), 11.5, t["tag_text"], 800, "middle", mono=True, ls=1)
    body += text(x + w / 2, y + 85, k.get("caption", "BUILDING \u00b7 LIVE"), 9.5, t["muted"], 500, "middle", mono=True, ls=0.6)
    return doc(W, H, defs, body, "Sticker")


# ---------------------------------------------------------------- skyline ---------------------

def skyline(cfg, d, t):
    W, H = 632, 160
    uid = _uid("skyline", t)
    defs, body = frame(W, H, t, uid)
    weeks = d["weeks"][-18:]
    total = sum(day["count"] for w in weeks for day in w)
    body += header(W, "3D SKYLINE", f"@{d['login']} \u00b7 {total:,} CONTRIBUTIONS", t)
    mx = max([day["count"] for w in weeks for day in w] + [1])
    dx, dy, maxh = 8.4, 3.7, 26
    ox, oy = W / 2 - 6, 64
    nz = sorted(day["count"] for w in weeks for day in w if day["count"] > 0) or [1]
    qs = [nz[int(len(nz) * f)] for f in (0.25, 0.5, 0.75)]
    cells = []
    for wi, w in enumerate(weeks):
        for di, day in enumerate(w):
            cells.append((wi + di, wi, di, day["count"]))
    for _, wi, di, c in sorted(cells):
        lvl = 0 if c == 0 else 1 + sum(c > q for q in qs)
        col = t["levels"][lvl]
        hh = 1.6 if c == 0 else 4 + maxh * (c / mx) ** 0.5
        px = ox + (wi - di) * dx
        py = oy + (wi + di) * dy
        top = [(px, py - hh - dy), (px + dx, py - hh), (px, py - hh + dy), (px - dx, py - hh)]
        left = [(px - dx, py - hh), (px, py - hh + dy), (px, py + dy), (px - dx, py)]
        right = [(px, py - hh + dy), (px + dx, py - hh), (px + dx, py), (px, py + dy)]
        f = lambda pts: " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        body += (f'<polygon points="{f(left)}" fill="{shade(col, 0.78)}"/>'
                 f'<polygon points="{f(right)}" fill="{shade(col, 0.6)}"/>'
                 f'<polygon points="{f(top)}" fill="{col}"/>')
    body += f'<rect x="20" y="140" width="8" height="8" fill="{t["accent"]}"/>'
    body += text(34, 147, f"ISOMETRIC {len(weeks)}W \u00d7 7D", 10.5, t["muted"], 600, mono=True, ls=0.6)
    body += text(W - 20, 147, "LIVE FROM GITHUB", 10.5, t["muted"], 600, "end", mono=True, ls=0.6)
    return doc(W, H, defs, body, "Contribution skyline")


# ---------------------------------------------------------------- runway ----------------------

def runway(cfg, d, t):
    W, H = 846, 48
    k = cfg["runway"]
    uid = _uid("runway", t)
    defs, body = frame(W, H, t, uid, inner=False, grid_op=0.35)
    body += tag(10, 8, 104, 32, k.get("tag", "PATROL"), t, 11)
    body += dashed(128, 560, 40, t)
    for x in (230, 340, 450):
        body += (f'<rect x="{x}" y="26" width="2" height="14" fill="{t["ink"]}"/>'
                 f'<rect x="{x + 2}" y="26" width="8" height="5" fill="{t["cyan"]}"/>')
    run = pixels(ROBOT, robot_pal(t), 0, 0, 3)
    body += (f'<g transform="translate(130 8)"><g>{run}'
             f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -2;0 0" dur="0.5s" repeatCount="indefinite"/></g>'
             f'<animateTransform attributeName="transform" additive="sum" type="translate" values="0 0;400 0;0 0" keyTimes="0;0.5;1" dur="14s" repeatCount="indefinite"/></g>')
    body += f'<line x1="574" y1="10" x2="574" y2="38" stroke="{t["grid"]}" stroke-width="1.5"/>'
    body += text(590, 29, fit(k.get("text", ""), 240, 11, mono=True), 11, t["muted"], 600, mono=True, ls=0.5)
    return doc(W, H, defs, body, k.get("text", "Runway"))


# ---------------------------------------------------------------- space shooter (animated) -----

def activity(cfg, d, t):
    W, H = 846, 204
    uid = _uid("activity", t)
    defs, body = frame(W, H, t, uid)
    weeks = d["weeks"][-52:]
    total = sum(day["count"] for w in weeks for day in w)
    body += header(W, "SPACE SHOOTER", f"@{d['login']} \u00b7 {total:,} CONTRIBUTIONS", t, y=9)
    n = len(weeks)
    pitch, size, gy = 13.6, 10.8, 48
    gx = (W - n * pitch) / 2 + 18
    step = 0.5
    T = n * step
    for lab, row in (("MON", 1), ("WED", 3), ("FRI", 5)):
        body += text(gx - 8, gy + row * pitch + 9, lab, 9.5, t["muted"], 600, "end", mono=True)
    mx = max([day["count"] for w in weeks for day in w] + [1])
    targets = 0
    for wi, w in enumerate(weeks):
        for di, day in enumerate(w):
            c = day["count"]
            lvl = 0 if c == 0 else min(4, 1 + int(3.999 * c / mx))
            fill = t["levels"][lvl] if lvl else t["levels"][0]
            x, y = gx + wi * pitch, gy + di * pitch
            if c > 0:
                targets += 1
                tc = wi * step
                kt = [0, tc / T, min(0.999, (tc + 0.12) / T), 0.985, 1]
                anim = (f'<animate attributeName="opacity" values="1;1;0.12;0.12;1" '
                        f'keyTimes="{";".join(f"{v:.4f}" for v in kt)}" dur="{T}s" repeatCount="indefinite"/>')
                body += f'<rect x="{x:.1f}" y="{y}" width="{size}" height="{size}" fill="{fill}">{anim}</rect>'
            else:
                body += f'<rect x="{x:.1f}" y="{y}" width="{size}" height="{size}" fill="{fill}" opacity="0.7"/>'
    # ship + bullets
    sy = 163
    xs = ";".join(f"{gx + i * pitch + size / 2:.1f}" for i in range(n))
    kts = ";".join(f"{i / n:.4f}" for i in range(n))
    ship = (f'<polygon points="0,-10 8,6 4,6 4,10 -4,10 -4,6 -8,6" fill="{t["paper"]}" stroke="{t["accent"]}" stroke-width="1.6"/>'
            f'<circle cx="0" cy="0" r="2.2" fill="none" stroke="{t["accent"]}" stroke-width="1.2"/>')
    body += f'<line x1="{gx}" y1="{sy - 13}" x2="{W - 20}" y2="{sy - 13}" stroke="{t["soft"]}" stroke-width="1.2" stroke-dasharray="8 3 2 3"/>'
    body += (f'<g><animateTransform attributeName="transform" type="translate" calcMode="discrete" '
             f'values="{";".join(f"{gx + i * pitch + size / 2:.1f} {sy}" for i in range(n))}" keyTimes="{kts}" dur="{T}s" repeatCount="indefinite"/>{ship}</g>')
    body += (f'<rect width="2.4" height="9" fill="{t["cyan"]}" y="0">'
             f'<animateTransform attributeName="transform" type="translate" calcMode="discrete" '
             f'values="{";".join(f"{gx + i * pitch + size / 2 - 1.2:.1f} 0" for i in range(n))}" keyTimes="{kts}" dur="{T}s" repeatCount="indefinite"/>'
             f'<animate attributeName="y" values="{sy - 12};{gy + 4}" dur="{step}s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="1;0.2" dur="{step}s" repeatCount="indefinite"/></rect>')
    body += f'<rect x="14" y="{H - 28}" width="8" height="8" fill="{t["accent"]}"/>'
    body += text(28, H - 21, f"LIVE FROM GITHUB \u00b7 {targets} TARGETS", 10.5, t["muted"], 600, mono=True, ls=0.5)
    lx = W - 190
    body += text(lx - 14, H - 21, "LESS", 10, t["muted"], 500, "end", mono=True)
    for i, col in enumerate(t["levels"]):
        body += f'<rect x="{lx + i * 15}" y="{H - 29}" width="11" height="11" fill="{col}"/>'
    body += text(lx + 5 * 15 + 8, H - 21, "MORE", 10, t["muted"], 500, mono=True)
    return doc(W, H, defs, body, "Contribution space shooter")
