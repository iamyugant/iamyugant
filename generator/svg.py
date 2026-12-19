"""Small SVG drawing helpers shared by all widgets."""
import html
import math

from .theme import MONO, SANS


def esc(s):
    return html.escape(str(s), quote=True)


def tw(s, size, mono=False, bold=False):
    """Rough text width in px (no font metrics available when generating)."""
    k = 0.6 if mono else (0.54 if bold else 0.5)
    return len(str(s)) * size * k


def fit(s, max_px, size, mono=False, bold=False):
    """Truncate with an ellipsis so the text fits in max_px."""
    s = str(s)
    k = 0.6 if mono else (0.54 if bold else 0.5)
    n = max(1, int(max_px // (size * k)))
    return s if len(s) <= n else s[: max(1, n - 1)].rstrip() + "\u2026"


def wrap(s, max_px, size, max_lines, bold=True, mono=False):
    k = 0.6 if mono else (0.54 if bold else 0.5)
    n = max(8, int(max_px // (size * k)))
    words, lines, cur = str(s).split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if len(trial) <= n:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = fit(lines[-1] + " \u2026", n * size * k, size, mono, bold)
    return lines


def text(x, y, s, size=12, fill="#000", weight=400, anchor="start", mono=False,
         ls=0, opacity=None, extra=""):
    fam = MONO if mono else SANS
    ls_attr = f' letter-spacing="{ls}"' if ls else ""
    op = f' opacity="{opacity}"' if opacity is not None else ""
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{ls_attr}{op} {extra}>'
            f'{esc(s)}</text>')


def doc(w, h, defs, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">'
            f'<title>{esc(label)}</title><defs>{defs}</defs>{body}</svg>\n')


def grid_def(uid, t, op=0.45):
    return (f'<pattern id="g-{uid}" width="12" height="12" patternUnits="userSpaceOnUse">'
            f'<path d="M 12 0 L 0 0 0 12" fill="none" stroke="{t["grid"]}" '
            f'stroke-opacity="{op}" stroke-width="0.6"/></pattern>')


def crosshair(cx, cy, t, r=4.5):
    return (f'<g stroke="{t["muted"]}" stroke-width="1" fill="none" opacity="0.85">'
            f'<circle cx="{cx}" cy="{cy}" r="{r}"/>'
            f'<line x1="{cx - r - 3}" y1="{cy}" x2="{cx + r + 3}" y2="{cy}"/>'
            f'<line x1="{cx}" y1="{cy - r - 3}" x2="{cx}" y2="{cy + r + 3}"/></g>')


def frame(w, h, t, uid, inner=True, grid_op=0.45):
    """Panel background with blueprint grid, optional inner border + corner marks."""
    defs = grid_def(uid, t, grid_op)
    body = (f'<rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" fill="{t["bg"]}" '
            f'stroke="{t["border"]}" stroke-width="1.5"/>'
            f'<rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" fill="url(#g-{uid})"/>')
    if inner:
        body += (f'<rect x="10" y="10" width="{w - 20}" height="{h - 20}" fill="none" '
                 f'stroke="{t["muted"]}" stroke-opacity="0.55" stroke-width="1"/>')
        for cx, cy in ((10, 10), (w - 10, 10), (10, h - 10), (w - 10, h - 10)):
            body += crosshair(cx, cy, t)
    return defs, body


def tag(x, y, w, h, label, t, size=11.5):
    c = 6
    pts = f"{x + c},{y} {x + w},{y} {x + w},{y + h - c} {x + w - c},{y + h} {x},{y + h} {x},{y + c}"
    return (f'<polygon points="{pts}" fill="{t["accent"]}"/>'
            + text(x + w / 2, y + h / 2 + size * 0.36, label, size, t["tag_text"], 800,
                   "middle", mono=True, ls=0.8))


def tag_auto(x, y, label, t, size=11.5, h=22, pad=12):
    w = round(tw(label, size, mono=True) + 0.8 * len(label) + pad * 2)
    return tag(x, y, w, h, label, t, size), w


def dashed(x1, x2, y, t, op=0.9):
    return (f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{t["soft"]}" '
            f'stroke-width="1.2" stroke-dasharray="5 4" opacity="{op}"/>')


def chip(x, y, w, h, t, c=5):
    pts = f"{x + c},{y} {x + w},{y} {x + w},{y + h - c} {x + w - c},{y + h} {x},{y + h} {x},{y + c}"
    return (f'<polygon points="{pts}" fill="{t["paper"]}" stroke="{t["border"]}" stroke-width="1.5"/>')


def header(w, left_tag, right_text, t, y=11):
    """Tag top-left, mono caption top-right, dashed rule beneath (shared by small widgets)."""
    tg, _ = tag_auto(18, y, left_tag, t)
    out = tg + text(w - 18, y + 15, right_text, 11.5, t["muted"], 500, "end", mono=True, ls=0.6)
    out += dashed(14, w - 14, y + 29, t)
    return out


def pixels(grid, pal, x, y, s):
    """Draw a pixel-art block from strings; '.' is transparent."""
    out = []
    for r, row in enumerate(grid):
        c = 0
        while c < len(row):
            ch = row[c]
            if ch == ".":
                c += 1
                continue
            run = c
            while run < len(row) and row[run] == ch:
                run += 1
            out.append(f'<rect x="{x + c * s}" y="{y + r * s}" width="{(run - c) * s}" '
                       f'height="{s}" fill="{pal[ch]}"/>')
            c = run
    return "".join(out)


def shade(hex_color, k):
    """Mix a #rrggbb colour with black (k<1 darkens)."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % (int(r * k), int(g * k), int(b * k))


def polar(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)
