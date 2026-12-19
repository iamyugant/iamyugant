"""Small SVG drawing helpers shared by all widgets."""
import html
import math

from .theme import MONO, SANS


def esc(s):
    return html.escape(str(s), quote=True)


def _k(mono, bold):
    return 0.6 if mono else (0.55 if bold else 0.5)


def tw(s, size, mono=False, bold=False, ls=0):
    """Rough text width in px (no font metrics are available when generating)."""
    return len(str(s)) * (size * _k(mono, bold) + ls)


def fit(s, max_px, size, mono=False, bold=False, ls=0):
    """Truncate with an ellipsis so the text fits in max_px."""
    s = str(s)
    n = max(1, int(max_px // (size * _k(mono, bold) + ls)))
    return s if len(s) <= n else s[: max(1, n - 1)].rstrip() + "\u2026"


def wrap(s, max_px, size, max_lines, bold=True, mono=False):
    n = max(8, int(max_px // (size * _k(mono, bold))))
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
        lines[-1] = fit(lines[-1] + " \u2026", n * size * _k(mono, bold), size, mono, bold)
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


def grid_defs(uid, t):
    """Blueprint paper: 12px minor grid inside a 48px major grid."""
    return (f'<pattern id="gmin-{uid}" width="12" height="12" patternUnits="userSpaceOnUse">'
            f'<path d="M 12 0 L 0 0 0 12" fill="none" stroke="{t["grid"]}" stroke-opacity="0.65" stroke-width="0.6"/></pattern>'
            f'<pattern id="gmaj-{uid}" width="48" height="48" patternUnits="userSpaceOnUse">'
            f'<rect width="48" height="48" fill="url(#gmin-{uid})"/>'
            f'<path d="M 48 0 L 0 0 0 48" fill="none" stroke="{t["grid"]}" stroke-opacity="0.95" stroke-width="0.9"/></pattern>')


def corner_marks(w, h, t):
    g = ""
    for cx, cy in ((12, 12), (w - 12, 12), (12, h - 12), (w - 12, h - 12)):
        g += (f'<circle cx="{cx}" cy="{cy}" r="3"/>'
              f'<line x1="{cx - 5.5}" y1="{cy}" x2="{cx + 5.5}" y2="{cy}"/>'
              f'<line x1="{cx}" y1="{cy - 5.5}" x2="{cx}" y2="{cy + 5.5}"/>')
    return f'<g stroke="{t["border"]}" stroke-opacity="0.65" stroke-width="0.8" fill="none">{g}</g>'


def frame(w, h, t, uid, inner=True, sw=1.2):
    """Panel background with blueprint grid; optional inset border and corner crosshairs."""
    defs = grid_defs(uid, t)
    body = (f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" fill="{t["bg"]}"/>'
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" fill="url(#gmaj-{uid})"/>'
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" fill="none" stroke="{t["border"]}" stroke-width="{sw}"/>')
    if inner:
        body += (f'<rect x="6.5" y="6.5" width="{w - 13}" height="{h - 13}" fill="none" '
                 f'stroke="{t["border"]}" stroke-opacity="0.45" stroke-width="0.8"/>' + corner_marks(w, h, t))
    return defs, body


def chamfer(x, y, w, h, c):
    """Polygon points with the top-left and bottom-right corners cut."""
    return (f"{x + c},{y} {x + w},{y} {x + w},{y + h - c} {x + w - c},{y + h} "
            f"{x},{y + h} {x},{y + c}")


def tag(x, y, w, h, label, t, size=9.5, c=5, ls=0.6):
    return (f'<polygon points="{chamfer(x, y, w, h, c)}" fill="{t["accent"]}"/>'
            + text(x + w / 2, y + h / 2 + size * 0.36, label, size, t["tag_text"], 700,
                   "middle", mono=True, ls=ls))


def tag_w(label, minimum=82, size=9.5, ls=0.6, pad=15):
    return max(minimum, round(len(label) * (size * 0.6 + ls) + pad))


def dashed(x1, x2, y, t, dash="3 3", sw=0.9):
    return (f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{t["grid"]}" '
            f'stroke-dasharray="{dash}" stroke-width="{sw}"/>')


def header(w, left_tag, right_text, t):
    """Tag top-left, mono caption top-right, dashed rule beneath (shared by the small widgets)."""
    out = tag(22, 12, tag_w(left_tag), 18, left_tag, t)
    out += text(w - 24, 24, right_text, 9.5, t["muted"], 400, "end", mono=True, ls=0.5)
    out += dashed(16, w - 16, 35.5, t)
    return out


def css(rules):
    """Embed CSS animation rules; motion is switched off for prefers-reduced-motion."""
    import re
    classes = ",".join(sorted(set(re.findall(r"\.([A-Za-z][\w-]*)\s*\{", rules))))
    off = ("@media (prefers-reduced-motion: reduce){"
           + ",".join("." + c for c in classes.split(",") if c) + "{animation:none!important}}") if classes else ""
    return f"<style>{rules}{off}</style>"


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
