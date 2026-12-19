"""Colour palettes for the blueprint look. Every widget is drawn from these tokens.

`levels` are the five contribution tones (empty -> peak). `side` are the shading factors used
for the left/right faces of the isometric skyline cubes.
"""

LIGHT = dict(
    name="light",
    bg="#F4F7FB", panel="#EDF3FA", grid="#C6D8ED", border="#0E2A4D",
    ink="#0E2A4D", ink2="#2C4C74", muted="#567499", soft="#C6D8ED", deep="#0C2340",
    accent="#1D5BB8", cyan="#0284C7", teal="#0F766E", amber="#B45309",
    paper="#FFFFFF", tag_text="#F4F7FB",
    levels=["#E3ECF7", "#B8D3F2", "#6DA6E6", "#1D5BB8", "#0C2340"],
    side=(0.80, 0.64),
)

DARK = dict(
    name="dark",
    bg="#0A1E38", panel="#0D2442", grid="#1B4272", border="#5EA8F0",
    ink="#5EA8F0", ink2="#B3D4F7", muted="#72A2D4", soft="#1B4272", deep="#ECF5FF",
    accent="#38BDF8", cyan="#60A5FA", teal="#2DD4BF", amber="#FBBF24",
    paper="#0D2442", tag_text="#07162A",
    levels=["#10294A", "#164070", "#1E63A6", "#38BDF8", "#FBBF24"],
    side=(0.72, 0.52),
)

THEMES = {"light": LIGHT, "dark": DARK}

MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
SANS = "Inter,'Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif"
