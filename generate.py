#!/usr/bin/env python3
"""Render every profile widget (light + dark) into ./assets and rebuild README.md.

    python3 generate.py            # fetch live GitHub data, write assets + README
    python3 generate.py --offline  # reuse the last fetched data (no network)

All text, skills, stats and layout come from profile.json.
"""
import argparse
import json
from pathlib import Path

from generator import data as D
from generator import widgets as W
from generator.theme import THEMES

ROOT = Path(__file__).parent


def render_all(cfg, d, out):
    out.mkdir(exist_ok=True)
    jobs = {
        "hero": lambda t: W.hero(cfg, d, t),
        "head-repos": lambda t: W.head(cfg, d, t, "repos"),
        "head-activity": lambda t: W.head(cfg, d, t, "activity"),
        "quote": lambda t: W.quote(cfg, d, t),
        "dock": lambda t: W.dock(cfg, d, t),
        "radar": lambda t: W.radar(cfg, d, t),
        "rhythm": lambda t: W.rhythm(cfg, d, t),
        "streak": lambda t: W.streak(cfg, d, t),
        "tile": lambda t: W.tile(cfg, d, t),
        "sticker": lambda t: W.sticker(cfg, d, t),
        "skyline": lambda t: W.skyline(cfg, d, t),
        "runway": lambda t: W.runway(cfg, d, t),
        "activity": lambda t: W.activity(cfg, d, t),
    }
    for i in range(len(cfg["repos"])):
        jobs[f"card-{i}"] = (lambda i: lambda t: W.card(cfg, d, t, i))(i)
    for name, fn in jobs.items():
        for mode, theme in THEMES.items():
            (out / f"{name}-{mode}.svg").write_text(fn(theme), encoding="utf-8")
    return list(jobs)


def pic(name, alt, width="100%", href=None):
    img = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
           f'<img src="assets/{name}-light.svg" alt="{alt}" width="{width}"></picture>')
    return f'<a href="{href}">{img}</a>' if href else img


def build_readme(cfg):
    login = cfg["login"]
    rows = [f'<p>\n  {pic("hero", login)}\n</p>',
            f'<p>\n  {pic("sticker", "Sticker", "24%")}&nbsp;{pic("quote", "Manifesto", "74%")}\n</p>',
            f'<p>\n  {pic("dock", "Skill dock", "74%")}&nbsp;{pic("streak", "Commit streak", "24%")}\n</p>',
            f'<p>\n  {pic("tile", "Mini tile", "24%")}&nbsp;{pic("skyline", "3D contribution skyline", "74%")}\n</p>',
            f'<p>\n  {pic("head-repos", cfg["sections"]["repos"]["title"])}\n</p>']
    cards = [pic(f"card-{i}", r["name"], "49%", f"https://github.com/{login}/{r['name']}")
             for i, r in enumerate(cfg["repos"])]
    for i in range(0, len(cards), 2):
        rows.append("<p>\n  " + "&nbsp;".join(cards[i:i + 2]) + "\n</p>")
    rows += [f'<p>\n  {pic("runway", "Runway")}\n</p>',
             f'<p>\n  {pic("rhythm", "Coding rhythm", "49%")}&nbsp;{pic("radar", "Skill radar", "49%")}\n</p>',
             f'<p>\n  {pic("head-activity", cfg["sections"]["activity"]["title"])}\n</p>',
             f'<p>\n  {pic("activity", "Contribution space shooter", "100%", f"https://github.com/{login}")}\n</p>']
    return "\n\n".join(rows) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--no-readme", action="store_true")
    args = ap.parse_args()
    cfg = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
    d = D.fetch(cfg, offline=args.offline)
    names = render_all(cfg, d, ROOT / "assets")
    if not args.no_readme:
        (ROOT / "README.md").write_text(build_readme(cfg), encoding="utf-8")
    print(f"rendered {len(names) * 2} svgs for @{d['login']} "
          f"({d['total']} contributions, {len(d['commit_times'])} commits sampled)")


if __name__ == "__main__":
    main()
